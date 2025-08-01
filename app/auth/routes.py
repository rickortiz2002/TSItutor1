from flask import request, jsonify, session, redirect, url_for, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import requests
from authlib.integrations.flask_client import OAuth
from . import bp
from app import db, login_manager
from app.models import User, Tenant, AuditLog, ConsentRecord
from app.auth.utils import log_security_event, check_rate_limit, validate_tenant

oauth = OAuth()

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    email = data['email'].lower()
    password = data['password']
    tenant_domain = data.get('tenant_domain')
    
    # Rate limiting check
    if not check_rate_limit(request.remote_addr, 'login'):
        log_security_event('rate_limit_exceeded', {'ip': request.remote_addr, 'action': 'login'})
        return jsonify({'error': 'Too many login attempts. Please try again later.'}), 429
    
    # Validate tenant
    tenant = validate_tenant(tenant_domain)
    if not tenant:
        return jsonify({'error': 'Invalid tenant domain'}), 400
    
    # Find user by email hash
    email_hash = User._hash_email(None, email)
    user = User.query.filter_by(email_hash=email_hash, tenant_id=tenant.id).first()
    
    if not user or not user.check_password(password):
        log_security_event('login_failed', {
            'email_hash': email_hash,
            'ip': request.remote_addr,
            'tenant_id': tenant.id
        })
        if user:
            user.record_failed_login()
            db.session.commit()
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if user.is_locked():
        return jsonify({'error': 'Account is temporarily locked'}), 423
    
    if not user.is_active:
        return jsonify({'error': 'Account is disabled'}), 403
    
    if not user.consent_given:
        return jsonify({'error': 'Data use consent required', 'consent_required': True}), 403
    
    # Successful login
    user.last_login = datetime.utcnow()
    user.failed_login_attempts = 0
    user.locked_until = None
    db.session.commit()
    
    # Create JWT tokens
    access_token = create_access_token(
        identity=user.id,
        additional_claims={'tenant_id': tenant.id, 'role': user.role}
    )
    refresh_token = create_refresh_token(identity=user.id)
    
    # Log successful login
    log_security_event('login_success', {
        'user_id': user.id,
        'tenant_id': tenant.id,
        'ip': request.remote_addr
    })
    
    login_user(user)
    
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': {
            'id': user.id,
            'role': user.role,
            'profile': user.get_profile()
        }
    })

@bp.route('/logout', methods=['POST', 'GET'])
@login_required
def logout():
    from flask import flash, redirect, url_for
    
    log_security_event('logout', {
        'user_id': current_user.id,
        'tenant_id': current_user.tenant_id,
        'ip': request.remote_addr
    })
    
    logout_user()
    session.clear()
    
    if request.method == 'GET':
        flash('You have been logged out successfully', 'info')
        return redirect(url_for('main.index'))
    
    return jsonify({'message': 'Logged out successfully'})

@bp.route('/oauth/login/<provider>')
def oauth_login(provider):
    tenant_domain = request.args.get('tenant_domain')
    tenant = validate_tenant(tenant_domain)
    
    if not tenant:
        return jsonify({'error': 'Invalid tenant domain'}), 400
    
    session['tenant_id'] = tenant.id
    
    if provider == 'saml':
        return redirect(url_for('auth.saml_login'))
    
    oauth_client = oauth.create_client(provider)
    redirect_uri = url_for('auth.oauth_callback', provider=provider, _external=True)
    
    return oauth_client.authorize_redirect(redirect_uri)

@bp.route('/oauth/callback/<provider>')
def oauth_callback(provider):
    tenant_id = session.get('tenant_id')
    if not tenant_id:
        return jsonify({'error': 'Invalid session'}), 400
    
    tenant = Tenant.query.get(tenant_id)
    if not tenant:
        return jsonify({'error': 'Invalid tenant'}), 400
    
    oauth_client = oauth.create_client(provider)
    token = oauth_client.authorize_access_token()
    
    if provider == 'google':
        user_info = token.get('userinfo')
        email = user_info.get('email')
        name = user_info.get('name')
    elif provider == 'microsoft':
        resp = oauth_client.get('https://graph.microsoft.com/v1.0/me', token=token)
        user_info = resp.json()
        email = user_info.get('mail') or user_info.get('userPrincipalName')
        name = user_info.get('displayName')
    
    if not email:
        return jsonify({'error': 'Unable to retrieve email from OAuth provider'}), 400
    
    # Find or create user
    email_hash = User._hash_email(None, email)
    user = User.query.filter_by(email_hash=email_hash, tenant_id=tenant.id).first()
    
    if not user:
        user = User(email=email, tenant_id=tenant.id)
        user.set_profile({'name': name, 'email': email, 'auth_provider': provider})
        db.session.add(user)
        db.session.commit()
    
    if not user.consent_given:
        session['pending_user_id'] = user.id
        return redirect(url_for('auth.consent_form'))
    
    # Login user
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    login_user(user)
    
    log_security_event('oauth_login_success', {
        'user_id': user.id,
        'tenant_id': tenant.id,
        'provider': provider,
        'ip': request.remote_addr
    })
    
    return redirect(url_for('main.dashboard'))

@bp.route('/saml/login')
def saml_login():
    tenant_id = session.get('tenant_id')
    if not tenant_id:
        return jsonify({'error': 'Invalid session'}), 400
    
    tenant = Tenant.query.get(tenant_id)
    if not tenant:
        return jsonify({'error': 'Invalid tenant'}), 400
    
    # Initialize SAML auth
    from onelogin.saml2.auth import OneLogin_Saml2_Auth
    
    req = init_saml_auth(request)
    auth = OneLogin_Saml2_Auth(req)
    
    return redirect(auth.login())

@bp.route('/saml/acs', methods=['POST'])
def saml_acs():
    from onelogin.saml2.auth import OneLogin_Saml2_Auth
    
    req = init_saml_auth(request)
    auth = OneLogin_Saml2_Auth(req)
    auth.process_response()
    
    errors = auth.get_errors()
    if not errors:
        session['samlUserdata'] = auth.get_attributes()
        session['samlNameId'] = auth.get_nameid()
        
        email = auth.get_nameid()
        attributes = auth.get_attributes()
        
        tenant_id = session.get('tenant_id')
        tenant = Tenant.query.get(tenant_id)
        
        if tenant and email:
            email_hash = User._hash_email(None, email)
            user = User.query.filter_by(email_hash=email_hash, tenant_id=tenant.id).first()
            
            if not user:
                user = User(email=email, tenant_id=tenant.id)
                user.set_profile({
                    'name': attributes.get('displayName', [''])[0],
                    'email': email,
                    'auth_provider': 'saml'
                })
                db.session.add(user)
                db.session.commit()
            
            if user.consent_given:
                user.last_login = datetime.utcnow()
                db.session.commit()
                login_user(user)
                
                log_security_event('saml_login_success', {
                    'user_id': user.id,
                    'tenant_id': tenant.id,
                    'ip': request.remote_addr
                })
                
                return redirect(url_for('main.dashboard'))
            else:
                session['pending_user_id'] = user.id
                return redirect(url_for('auth.consent_form'))
    
    return jsonify({'error': 'SAML authentication failed'}), 400

@bp.route('/consent', methods=['GET', 'POST'])
def consent_form():
    if request.method == 'GET':
        return jsonify({
            'consent_text': get_consent_text(),
            'privacy_policy_url': url_for('main.privacy_policy'),
            'terms_of_service_url': url_for('main.terms_of_service')
        })
    
    data = request.get_json()
    user_id = session.get('pending_user_id')
    
    if not user_id:
        return jsonify({'error': 'Invalid session'}), 400
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    consent_given = data.get('consent_given', False)
    
    # Record consent
    consent_record = ConsentRecord(
        user_id=user.id,
        consent_type='data_use',
        consent_given=consent_given,
        consent_text=get_consent_text(),
        ip_address=request.remote_addr
    )
    db.session.add(consent_record)
    
    if consent_given:
        user.consent_given = True
        user.consent_date = datetime.utcnow()
        db.session.commit()
        
        login_user(user)
        session.pop('pending_user_id', None)
        
        return jsonify({'message': 'Consent recorded successfully'})
    else:
        db.session.commit()
        return jsonify({'error': 'Consent is required to use this platform'}), 403

@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user or not user.is_active:
        return jsonify({'error': 'Invalid user'}), 401
    
    new_token = create_access_token(
        identity=current_user_id,
        additional_claims={'tenant_id': user.tenant_id, 'role': user.role}
    )
    
    return jsonify({'access_token': new_token})

@bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    data = request.get_json()
    
    if not data.get('current_password') or not data.get('new_password'):
        return jsonify({'error': 'Current and new passwords required'}), 400
    
    if not current_user.check_password(data['current_password']):
        log_security_event('password_change_failed', {
            'user_id': current_user.id,
            'reason': 'incorrect_current_password',
            'ip': request.remote_addr
        })
        return jsonify({'error': 'Current password is incorrect'}), 401
    
    # Password strength validation
    if len(data['new_password']) < 8:
        return jsonify({'error': 'Password must be at least 8 characters long'}), 400
    
    current_user.set_password(data['new_password'])
    db.session.commit()
    
    log_security_event('password_changed', {
        'user_id': current_user.id,
        'ip': request.remote_addr
    })
    
    return jsonify({'message': 'Password changed successfully'})

def init_saml_auth(req):
    saml_settings = {
        'sp': {
            'entityId': current_app.config.get('SAML_SP_ENTITY_ID'),
            'assertionConsumerService': {
                'url': url_for('auth.saml_acs', _external=True),
                'binding': 'urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST'
            }
        },
        'idp': {
            'entityId': current_app.config.get('SAML_IDP_ENTITY_ID'),
            'singleSignOnService': {
                'url': current_app.config.get('SAML_SSO_URL'),
                'binding': 'urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect'
            }
        }
    }
    
    auth_req = {
        'https': 'on' if req.scheme == 'https' else 'off',
        'http_host': req.host,
        'server_port': req.environ.get('SERVER_PORT'),
        'script_name': req.path,
        'get_data': req.args.copy(),
        'post_data': req.form.copy()
    }
    
    return auth_req

def get_consent_text():
    return """
    By clicking "I Agree", you consent to the collection, use, and disclosure of your educational data 
    in accordance with FERPA regulations. This includes:
    
    - Your exam scores and performance data
    - Learning analytics to improve your educational experience  
    - Anonymous aggregated data for institutional reporting
    
    You have the right to:
    - Access your personal data
    - Request corrections to inaccurate data
    - Request deletion of your data (subject to legal requirements)
    - Withdraw consent (which may limit platform functionality)
    
    Your data will be retained for the duration required by institutional policy and FERPA regulations.
    """