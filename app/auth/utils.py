from flask import request, current_app
from datetime import datetime, timedelta
from app import db, redis_client
from app.models import AuditLog, Tenant
import hashlib
import json

def log_security_event(action, details=None, user_id=None, tenant_id=None):
    """Log security-related events for audit purposes"""
    try:
        audit_log = AuditLog(
            tenant_id=tenant_id or getattr(request, 'tenant_id', None),
            user_id=user_id,
            action=action,
            resource_type='auth',
            ip_address=request.remote_addr if request else None,
            user_agent=request.headers.get('User-Agent') if request else None,
            details=details or {}
        )
        db.session.add(audit_log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f"Failed to log security event: {e}")

def check_rate_limit(identifier, action, limit=5, window=300):
    """Check if an action is rate limited"""
    try:
        key = f"rate_limit:{action}:{identifier}"
        current_count = redis_client.get(key)
        
        if current_count is None:
            redis_client.setex(key, window, 1)
            return True
        
        if int(current_count) >= limit:
            return False
        
        redis_client.incr(key)
        return True
    except Exception as e:
        current_app.logger.error(f"Rate limiting check failed: {e}")
        return True  # Fail open for availability

def validate_tenant(domain):
    """Validate and return tenant by domain"""
    if not domain:
        return None
    
    try:
        tenant = Tenant.query.filter_by(domain=domain, is_active=True).first()
        return tenant
    except Exception as e:
        current_app.logger.error(f"Tenant validation failed: {e}")
        return None

def generate_secure_token(length=32):
    """Generate a cryptographically secure random token"""
    import secrets
    return secrets.token_urlsafe(length)

def hash_sensitive_data(data, salt=None):
    """Hash sensitive data with optional salt"""
    if salt is None:
        salt = current_app.config.get('SALT', 'default-salt')
    
    combined = f"{data}{salt}"
    return hashlib.sha256(combined.encode()).hexdigest()

def validate_password_strength(password):
    """Validate password meets security requirements"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        return False, "Password must contain at least one special character"
    
    return True, "Password meets requirements"

def check_session_timeout(user):
    """Check if user session has timed out"""
    if not user.last_login:
        return True
    
    timeout_duration = current_app.config.get('SESSION_TIMEOUT', 3600)
    expiry_time = user.last_login + timedelta(seconds=timeout_duration)
    
    return datetime.utcnow() > expiry_time

def sanitize_input(data):
    """Sanitize user input to prevent injection attacks"""
    if isinstance(data, str):
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', 'script', 'javascript']
        for char in dangerous_chars:
            data = data.replace(char, '')
    
    return data

def validate_email_domain(email, allowed_domains=None):
    """Validate email domain against allowed domains"""
    if not allowed_domains:
        return True
    
    domain = email.split('@')[-1].lower()
    return domain in [d.lower() for d in allowed_domains]

def create_audit_trail(user_id, action, resource_type, resource_id=None, details=None):
    """Create detailed audit trail entry"""
    audit_data = {
        'timestamp': datetime.utcnow().isoformat(),
        'user_id': user_id,
        'action': action,
        'resource_type': resource_type,
        'resource_id': resource_id,
        'ip_address': request.remote_addr if request else None,
        'user_agent': request.headers.get('User-Agent') if request else None,
        'details': details or {}
    }
    
    try:
        # Store in Redis for immediate access
        redis_key = f"audit:{user_id}:{datetime.utcnow().timestamp()}"
        redis_client.setex(redis_key, 86400, json.dumps(audit_data))  # 24 hour expiry
        
        # Also store in database for long-term retention
        log_security_event(action, details, user_id)
        
    except Exception as e:
        current_app.logger.error(f"Failed to create audit trail: {e}")

def check_ferpa_compliance(user, data_access_type):
    """Check if data access complies with FERPA requirements"""
    if not user.consent_given:
        return False, "User consent required for FERPA compliance"
    
    # Check if user is within retention period
    if user.created_at:
        retention_days = current_app.config.get('FERPA_RETENTION_DAYS', 2555)
        if datetime.utcnow() > user.created_at + timedelta(days=retention_days):
            return False, "Data retention period exceeded"
    
    # Log access for audit purposes
    create_audit_trail(
        user.id, 
        f'ferpa_data_access_{data_access_type}', 
        'user_data',
        user.id,
        {'access_type': data_access_type, 'compliance_check': True}
    )
    
    return True, "FERPA compliance verified"

def encrypt_pii(data, tenant):
    """Encrypt personally identifiable information"""
    try:
        if isinstance(data, dict):
            data = json.dumps(data)
        
        encrypted_data = tenant.encrypt_data(data)
        return encrypted_data
    except Exception as e:
        current_app.logger.error(f"PII encryption failed: {e}")
        raise

def decrypt_pii(encrypted_data, tenant):
    """Decrypt personally identifiable information"""
    try:
        decrypted_data = tenant.decrypt_data(encrypted_data)
        return json.loads(decrypted_data)
    except Exception as e:
        current_app.logger.error(f"PII decryption failed: {e}")
        raise

def validate_tenant_isolation(user_id, resource_tenant_id):
    """Ensure strict tenant isolation"""
    from app.models import User
    
    user = User.query.get(user_id)
    if not user:
        return False
    
    if user.tenant_id != resource_tenant_id:
        log_security_event('tenant_isolation_violation', {
            'user_id': user_id,
            'user_tenant_id': user.tenant_id,
            'attempted_resource_tenant_id': resource_tenant_id
        })
        return False
    
    return True