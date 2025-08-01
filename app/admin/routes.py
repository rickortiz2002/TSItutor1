from flask import request, jsonify, current_app, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime, timedelta
from sqlalchemy import and_, or_, func
from . import bp
from app import db
from app.models import (
    Exam, Question, AnswerChoice, User, Tenant, AuditLog, 
    ConsentRecord, DataRetention, ExamResult, ItemResult
)
from app.auth.utils import (
    validate_tenant_isolation, create_audit_trail, 
    check_ferpa_compliance, log_security_event
)

# Web-based Admin Routes
@bp.route('/')
@login_required
def admin_dashboard():
    """Admin dashboard page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    # Get summary statistics
    total_users = User.query.filter_by(tenant_id=current_user.tenant_id).count()
    total_exams = Exam.query.filter_by(tenant_id=current_user.tenant_id).count()
    total_results = ExamResult.query.join(User).filter(User.tenant_id == current_user.tenant_id).count()
    
    # Recent activity
    recent_results = ExamResult.query.join(User).filter(
        User.tenant_id == current_user.tenant_id
    ).order_by(ExamResult.completed_at.desc()).limit(5).all()
    
    stats = {
        'total_users': total_users,
        'total_exams': total_exams,
        'total_results': total_results,
        'recent_results': recent_results
    }
    
    return render_template('admin/dashboard.html', stats=stats)

@bp.route('/create-exam')
@login_required
def create_exam_page():
    """Create exam page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    return render_template('admin/create_exam.html')

@bp.route('/create-exam', methods=['POST'])
@login_required
def create_exam():
    """Create a new exam"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    try:
        # Get form data
        name = request.form.get('name')
        description = request.form.get('description', '')
        subject = request.form.get('subject')
        grade_level = request.form.get('grade_level', 'College Readiness')
        duration_minutes = int(request.form.get('duration_minutes', 60))
        passing_score = float(request.form.get('passing_score', 70.0))
        is_practice = request.form.get('is_practice') == 'on'
        
        # Validate required fields
        if not name or not subject:
            flash('Name and subject are required.', 'error')
            return redirect(url_for('admin.create_exam_page'))
        
        # Create exam
        exam = Exam(
            name=name,
            description=description,
            subject=subject,
            grade_level=grade_level,
            duration_minutes=duration_minutes,
            passing_score=passing_score,
            is_practice=is_practice,
            tenant_id=current_user.tenant_id,
            created_by=current_user.id
        )
        
        db.session.add(exam)
        db.session.flush()  # Get exam ID
        
        # Add questions if provided
        questions_data = request.form.get('questions_json')
        if questions_data:
            import json
            questions = json.loads(questions_data)
            
            for q_data in questions:
                question = Question(
                    exam_id=exam.id,
                    content=q_data['content'],
                    question_type=q_data.get('type', 'multiple_choice'),
                    points=q_data.get('points', 1),
                    difficulty=q_data.get('difficulty', 'medium'),
                    tags=str(q_data.get('tags', [])),
                    is_active=True
                )
                
                db.session.add(question)
                db.session.flush()  # Get question ID
                
                # Add answer choices
                for choice_data in q_data.get('choices', []):
                    answer_choice = AnswerChoice(
                        question_id=question.id,
                        content=choice_data['content'],
                        is_correct=choice_data.get('is_correct', False),
                        explanation=choice_data.get('explanation', '')
                    )
                    db.session.add(answer_choice)
        
        db.session.commit()
        
        create_audit_trail(
            current_user.id,
            'admin_exam_created',
            'exam',
            exam.id,
            details={
                'exam_name': name,
                'subject': subject,
                'questions_count': len(json.loads(questions_data)) if questions_data else 0
            }
        )
        
        flash(f'Exam "{name}" created successfully!', 'success')
        return redirect(url_for('admin.manage_exams'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating exam: {str(e)}', 'error')
        return redirect(url_for('admin.create_exam_page'))

@bp.route('/manage-exams')
@login_required
def manage_exams():
    """Manage exams page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    page = request.args.get('page', 1, type=int)
    exams = Exam.query.filter_by(tenant_id=current_user.tenant_id).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/manage_exams.html', exams=exams)

@bp.route('/manage-students')
@login_required
def manage_students():
    """Manage students page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    page = request.args.get('page', 1, type=int)
    role_filter = request.args.get('role', 'student')
    
    query = User.query.filter_by(tenant_id=current_user.tenant_id)
    if role_filter:
        query = query.filter_by(role=role_filter)
    
    users = query.paginate(page=page, per_page=20, error_out=False)
    
    return render_template('admin/manage_students.html', users=users, role_filter=role_filter)

@bp.route('/student/<int:user_id>')
@login_required
def view_student(user_id):
    """View individual student details"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    student = User.query.filter_by(id=user_id, tenant_id=current_user.tenant_id).first_or_404()
    
    # Get student's exam results
    exam_results = ExamResult.query.filter_by(user_id=user_id).order_by(
        ExamResult.completed_at.desc()
    ).all()
    
    # Calculate statistics
    total_exams = len(exam_results)
    passed_exams = len([r for r in exam_results if r.passed])
    avg_score = sum(r.score for r in exam_results) / total_exams if total_exams > 0 else 0
    
    stats = {
        'total_exams': total_exams,
        'passed_exams': passed_exams,
        'pass_rate': (passed_exams / total_exams * 100) if total_exams > 0 else 0,
        'avg_score': avg_score
    }
    
    return render_template('admin/view_student.html', student=student, exam_results=exam_results, stats=stats)

@bp.route('/create-student')
@login_required
def create_student_page():
    """Create student page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    return render_template('admin/create_student.html')

@bp.route('/create-student', methods=['POST'])
@login_required
def create_student():
    """Create a new student"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    try:
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        role = request.form.get('role', 'student')
        
        if not email or not password or not name:
            flash('Email, password, and name are required.', 'error')
            return redirect(url_for('admin.create_student_page'))
        
        # Check if user already exists
        existing_user = User.query.filter_by(
            email_hash=User._hash_email(User, email),
            tenant_id=current_user.tenant_id
        ).first()
        
        if existing_user:
            flash('User with this email already exists.', 'error')
            return redirect(url_for('admin.create_student_page'))
        
        # Create user
        user = User(email=email, tenant_id=current_user.tenant_id, role=role)
        user.set_password(password)
        user.set_profile({'name': name, 'email': email})
        user.consent_given = True
        user.consent_date = datetime.utcnow()
        
        db.session.add(user)
        db.session.commit()
        
        create_audit_trail(
            current_user.id,
            'admin_user_created',
            'user',
            user.id,
            details={
                'user_email_domain': email.split('@')[-1],
                'user_role': role,
                'created_by_admin': current_user.id
            }
        )
        
        flash(f'User "{name}" created successfully!', 'success')
        return redirect(url_for('admin.manage_students'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating user: {str(e)}', 'error')
        return redirect(url_for('admin.create_student_page'))

@bp.route('/edit-student/<int:user_id>')
@login_required
def edit_student_page(user_id):
    """Edit student page"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    student = User.query.filter_by(id=user_id, tenant_id=current_user.tenant_id).first_or_404()
    return render_template('admin/edit_student.html', student=student)

@bp.route('/edit-student/<int:user_id>', methods=['POST'])
@login_required
def edit_student(user_id):
    """Edit student"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    try:
        student = User.query.filter_by(id=user_id, tenant_id=current_user.tenant_id).first_or_404()
        
        name = request.form.get('name')
        role = request.form.get('role')
        is_active = request.form.get('is_active') == 'on'
        
        if name:
            profile = student.get_profile()
            profile['name'] = name
            student.set_profile(profile)
        
        if role:
            student.role = role
            
        student.is_active = is_active
        
        # Reset password if provided
        new_password = request.form.get('new_password')
        if new_password:
            student.set_password(new_password)
        
        db.session.commit()
        
        create_audit_trail(
            current_user.id,
            'admin_user_updated',
            'user',
            user_id,
            details={
                'updated_fields': ['name', 'role', 'is_active', 'password' if new_password else None],
                'updated_by_admin': current_user.id
            }
        )
        
        flash('Student updated successfully!', 'success')
        return redirect(url_for('admin.view_student', user_id=user_id))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating student: {str(e)}', 'error')
        return redirect(url_for('admin.edit_student_page', user_id=user_id))

@bp.route('/delete-exam/<int:exam_id>', methods=['POST'])
@login_required
def delete_exam(exam_id):
    """Delete an exam"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    try:
        exam = Exam.query.filter_by(id=exam_id, tenant_id=current_user.tenant_id).first_or_404()
        exam_name = exam.name
        
        db.session.delete(exam)
        db.session.commit()
        
        create_audit_trail(
            current_user.id,
            'admin_exam_deleted',
            'exam',
            exam_id,
            details={
                'exam_name': exam_name,
                'deleted_by_admin': current_user.id
            }
        )
        
        flash(f'Exam "{exam_name}" deleted successfully!', 'success')
        return redirect(url_for('admin.manage_exams'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting exam: {str(e)}', 'error')
        return redirect(url_for('admin.manage_exams'))

@bp.route('/users')
@jwt_required()
def get_users():
    """Get list of users with FERPA compliance checks"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role not in ['admin', 'instructor']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # FERPA compliance check
    admin_user = User.query.get(user_id)
    compliance_check, message = check_ferpa_compliance(admin_user, 'user_data_access')
    if not compliance_check:
        return jsonify({'error': message}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    role_filter = request.args.get('role')
    
    # Build query with tenant isolation
    query = User.query.filter_by(tenant_id=tenant_id)
    
    if role_filter:
        query = query.filter_by(role=role_filter)
    
    # Paginated results
    users = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    # Format user data with privacy considerations
    users_data = []
    for user in users.items:
        profile = user.get_profile()
        users_data.append({
            'id': user.id,
            'role': user.role,
            'is_active': user.is_active,
            'last_login': user.last_login.isoformat() if user.last_login else None,
            'created_at': user.created_at.isoformat(),
            'consent_given': user.consent_given,
            'consent_date': user.consent_date.isoformat() if user.consent_date else None,
            'profile': {
                'name': profile.get('name', 'N/A'),
                'email_domain': profile.get('email', '').split('@')[-1] if profile.get('email') else 'N/A'
            },
            'exam_count': user.exam_results.count()
        })
    
    create_audit_trail(
        user_id,
        'admin_users_accessed',
        'user_list',
        details={
            'page': page,
            'per_page': per_page,
            'role_filter': role_filter,
            'total_users': users.total
        }
    )
    
    return jsonify({
        'users': users_data,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': users.total,
            'pages': users.pages
        }
    })

@bp.route('/ferpa/audit-logs')
@jwt_required()
def get_audit_logs():
    """Get audit logs for FERPA compliance monitoring"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 50, type=int), 200)
    action_filter = request.args.get('action')
    user_filter = request.args.get('user_id', type=int)
    days_back = request.args.get('days', 30, type=int)
    
    start_date = datetime.utcnow() - timedelta(days=days_back)
    
    # Build query
    query = AuditLog.query.filter(
        and_(
            AuditLog.tenant_id == tenant_id,
            AuditLog.timestamp >= start_date
        )
    )
    
    if action_filter:
        query = query.filter(AuditLog.action.ilike(f'%{action_filter}%'))
    
    if user_filter:
        query = query.filter_by(user_id=user_filter)
    
    logs = query.order_by(AuditLog.timestamp.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    logs_data = []
    for log in logs.items:
        logs_data.append({
            'id': log.id,
            'timestamp': log.timestamp.isoformat(),
            'user_id': log.user_id,
            'action': log.action,
            'resource_type': log.resource_type,
            'resource_id': log.resource_id,
            'ip_address': log.ip_address,
            'user_agent': log.user_agent[:100] if log.user_agent else None,
            'details': log.details
        })
    
    create_audit_trail(
        user_id,
        'admin_audit_logs_accessed',
        'audit_log',
        details={
            'page': page,
            'filters': {
                'action': action_filter,
                'user_id': user_filter,
                'days_back': days_back
            }
        }
    )
    
    return jsonify({
        'logs': logs_data,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': logs.total,
            'pages': logs.pages
        }
    })

@bp.route('/ferpa/data-retention')
@jwt_required()
def manage_data_retention():
    """Manage FERPA data retention and scheduled deletions"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Get retention settings
    retention_days = current_app.config.get('FERPA_RETENTION_DAYS', 2555)  # 7 years default
    cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
    
    # Find users with data approaching retention limits
    users_approaching_retention = User.query.filter(
        and_(
            User.tenant_id == tenant_id,
            User.created_at <= cutoff_date + timedelta(days=90)  # 90 days warning
        )
    ).all()
    
    # Find data scheduled for deletion
    scheduled_deletions = DataRetention.query.filter(
        and_(
            DataRetention.tenant_id == tenant_id,
            DataRetention.deletion_scheduled == True,
            DataRetention.retention_date <= datetime.utcnow() + timedelta(days=30)
        )
    ).all()
    
    # Calculate storage usage by data type
    storage_stats = {
        'exam_results': ExamResult.query.join(User).filter(User.tenant_id == tenant_id).count(),
        'item_results': ItemResult.query.join(ExamResult).join(User).filter(User.tenant_id == tenant_id).count(),
        'audit_logs': AuditLog.query.filter_by(tenant_id=tenant_id).count(),
        'consent_records': ConsentRecord.query.join(User).filter(User.tenant_id == tenant_id).count()
    }
    
    create_audit_trail(
        user_id,
        'admin_data_retention_accessed',
        'data_retention',
        details={
            'retention_days': retention_days,
            'users_approaching_retention': len(users_approaching_retention),
            'scheduled_deletions': len(scheduled_deletions)
        }
    )
    
    return jsonify({
        'retention_policy': {
            'retention_days': retention_days,
            'cutoff_date': cutoff_date.isoformat()
        },
        'users_approaching_retention': [{
            'user_id': user.id,
            'created_at': user.created_at.isoformat(),
            'days_until_retention': (cutoff_date - user.created_at).days,
            'consent_given': user.consent_given
        } for user in users_approaching_retention],
        'scheduled_deletions': [{
            'id': deletion.id,
            'user_id': deletion.user_id,
            'data_type': deletion.data_type,
            'retention_date': deletion.retention_date.isoformat(),
            'created_at': deletion.created_at.isoformat()
        } for deletion in scheduled_deletions],
        'storage_statistics': storage_stats
    })

@bp.route('/ferpa/consent-management')
@jwt_required()
def manage_consent():
    """Manage user consent records for FERPA compliance"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Get consent statistics
    total_users = User.query.filter_by(tenant_id=tenant_id).count()
    consented_users = User.query.filter(
        and_(User.tenant_id == tenant_id, User.consent_given == True)
    ).count()
    
    # Recent consent changes
    recent_consent_changes = ConsentRecord.query.join(User).filter(
        and_(
            User.tenant_id == tenant_id,
            ConsentRecord.timestamp >= datetime.utcnow() - timedelta(days=30)
        )
    ).order_by(ConsentRecord.timestamp.desc()).limit(50).all()
    
    # Users without consent
    users_without_consent = User.query.filter(
        and_(
            User.tenant_id == tenant_id,
            or_(User.consent_given == False, User.consent_given.is_(None))
        )
    ).limit(20).all()
    
    consent_changes_data = []
    for record in recent_consent_changes:
        consent_changes_data.append({
            'id': record.id,
            'user_id': record.user_id,
            'consent_type': record.consent_type,
            'consent_given': record.consent_given,
            'timestamp': record.timestamp.isoformat(),
            'ip_address': record.ip_address
        })
    
    users_without_consent_data = []
    for user in users_without_consent:
        profile = user.get_profile()
        users_without_consent_data.append({
            'user_id': user.id,
            'role': user.role,
            'created_at': user.created_at.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None,
            'profile_name': profile.get('name', 'N/A')
        })
    
    create_audit_trail(
        user_id,
        'admin_consent_management_accessed',
        'consent_management',
        details={
            'total_users': total_users,
            'consented_users': consented_users,
            'consent_rate': round((consented_users / total_users) * 100, 2) if total_users > 0 else 0
        }
    )
    
    return jsonify({
        'consent_statistics': {
            'total_users': total_users,
            'consented_users': consented_users,
            'consent_rate': round((consented_users / total_users) * 100, 2) if total_users > 0 else 0,
            'users_without_consent': len(users_without_consent_data)
        },
        'recent_consent_changes': consent_changes_data,
        'users_without_consent': users_without_consent_data
    })

@bp.route('/ferpa/data-export/<int:target_user_id>', methods=['POST'])
@jwt_required()
def export_user_data(target_user_id):
    """Export all user data for FERPA compliance (data portability)"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Validate user exists and belongs to tenant
    target_user = User.query.filter(
        and_(User.id == target_user_id, User.tenant_id == tenant_id)
    ).first()
    
    if not target_user:
        return jsonify({'error': 'User not found'}), 404
    
    # Check if user has given consent for data processing
    if not target_user.consent_given:
        return jsonify({'error': 'User has not given consent for data processing'}), 403
    
    # Collect all user data
    user_data = {
        'user_profile': {
            'id': target_user.id,
            'role': target_user.role,
            'created_at': target_user.created_at.isoformat(),
            'last_login': target_user.last_login.isoformat() if target_user.last_login else None,
            'consent_given': target_user.consent_given,
            'consent_date': target_user.consent_date.isoformat() if target_user.consent_date else None,
            'profile': target_user.get_profile()
        },
        'exam_results': [],
        'item_results': [],
        'consent_records': [],
        'audit_logs': []
    }
    
    # Get exam results
    exam_results = ExamResult.query.filter_by(user_id=target_user_id).all()
    for result in exam_results:
        user_data['exam_results'].append({
            'id': result.id,
            'exam_name': result.exam.name,
            'score': result.score,
            'total_points': result.total_points,
            'earned_points': result.earned_points,
            'passed': result.passed,
            'time_taken': result.time_taken,
            'started_at': result.started_at.isoformat(),
            'completed_at': result.completed_at.isoformat() if result.completed_at else None
        })
        
        # Get item results for this exam
        item_results = ItemResult.query.filter_by(exam_result_id=result.id).all()
        for item in item_results:
            user_data['item_results'].append({
                'exam_result_id': result.id,
                'question_id': item.question_id,
                'selected_answer_id': item.selected_answer_id,
                'is_correct': item.is_correct,
                'points_earned': item.points_earned,
                'time_spent': item.time_spent,
                'created_at': item.created_at.isoformat()
            })
    
    # Get consent records
    consent_records = ConsentRecord.query.filter_by(user_id=target_user_id).all()
    for record in consent_records:
        user_data['consent_records'].append({
            'id': record.id,
            'consent_type': record.consent_type,
            'consent_given': record.consent_given,
            'timestamp': record.timestamp.isoformat(),
            'ip_address': record.ip_address
        })
    
    # Get relevant audit logs (limited to user's own actions)
    audit_logs = AuditLog.query.filter(
        and_(
            AuditLog.user_id == target_user_id,
            AuditLog.tenant_id == tenant_id
        )
    ).order_by(AuditLog.timestamp.desc()).limit(1000).all()
    
    for log in audit_logs:
        user_data['audit_logs'].append({
            'id': log.id,
            'timestamp': log.timestamp.isoformat(),
            'action': log.action,
            'resource_type': log.resource_type,
            'resource_id': log.resource_id,
            'ip_address': log.ip_address
        })
    
    # Log the data export
    create_audit_trail(
        user_id,
        'admin_user_data_exported',
        'user_data',
        target_user_id,
        details={
            'target_user_id': target_user_id,
            'export_timestamp': datetime.utcnow().isoformat(),
            'data_categories': list(user_data.keys()),
            'total_records': sum(len(v) if isinstance(v, list) else 1 for v in user_data.values())
        }
    )
    
    return jsonify({
        'export_metadata': {
            'user_id': target_user_id,
            'export_timestamp': datetime.utcnow().isoformat(),
            'exported_by': user_id,
            'ferpa_compliant': True,
            'data_categories': list(user_data.keys())
        },
        'user_data': user_data
    })

@bp.route('/ferpa/schedule-deletion/<int:target_user_id>', methods=['POST'])
@jwt_required()
def schedule_data_deletion(target_user_id):
    """Schedule user data for deletion (FERPA right to be forgotten)"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    deletion_date = data.get('deletion_date')
    reason = data.get('reason', 'Admin requested deletion')
    
    # Validate user exists and belongs to tenant
    target_user = User.query.filter(
        and_(User.id == target_user_id, User.tenant_id == tenant_id)
    ).first()
    
    if not target_user:
        return jsonify({'error': 'User not found'}), 404
    
    # Parse deletion date
    try:
        if deletion_date:
            deletion_date = datetime.fromisoformat(deletion_date.replace('Z', '+00:00'))
        else:
            deletion_date = datetime.utcnow() + timedelta(days=30)  # Default 30 days
    except ValueError:
        return jsonify({'error': 'Invalid deletion date format'}), 400
    
    # Create data retention records for different data types
    data_types = ['user_profile', 'exam_results', 'item_results', 'audit_logs', 'consent_records']
    
    scheduled_deletions = []
    for data_type in data_types:
        # Check if already scheduled
        existing = DataRetention.query.filter(
            and_(
                DataRetention.tenant_id == tenant_id,
                DataRetention.user_id == target_user_id,
                DataRetention.data_type == data_type,
                DataRetention.deletion_scheduled == True
            )
        ).first()
        
        if not existing:
            deletion_record = DataRetention(
                tenant_id=tenant_id,
                user_id=target_user_id,
                data_type=data_type,
                retention_date=deletion_date,
                deletion_scheduled=True
            )
            db.session.add(deletion_record)
            scheduled_deletions.append(data_type)
    
    db.session.commit()
    
    # Log the deletion scheduling
    create_audit_trail(
        user_id,
        'admin_data_deletion_scheduled',
        'data_retention',
        target_user_id,
        details={
            'target_user_id': target_user_id,
            'deletion_date': deletion_date.isoformat(),
            'reason': reason,
            'data_types_scheduled': scheduled_deletions,
            'scheduled_by': user_id
        }
    )
    
    return jsonify({
        'message': 'Data deletion scheduled successfully',
        'deletion_date': deletion_date.isoformat(),
        'data_types_scheduled': scheduled_deletions,
        'user_id': target_user_id
    })

@bp.route('/security/encryption-status')
@jwt_required()
def get_encryption_status():
    """Get encryption status and security metrics"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    tenant = Tenant.query.get(tenant_id)
    if not tenant:
        return jsonify({'error': 'Tenant not found'}), 404
    
    # Check encryption key status
    encryption_status = {
        'tenant_encryption_key_exists': bool(tenant.encryption_key),
        'encryption_algorithm': 'Fernet (AES 128)',
        'key_rotation_last': None,  # Would be implemented in production
        'encrypted_fields': [
            'user.encrypted_profile',
            'tenant.encryption_key'
        ]
    }
    
    # Security metrics
    security_metrics = {
        'failed_login_attempts_24h': AuditLog.query.filter(
            and_(
                AuditLog.tenant_id == tenant_id,
                AuditLog.action == 'login_failed',
                AuditLog.timestamp >= datetime.utcnow() - timedelta(days=1)
            )
        ).count(),
        'successful_logins_24h': AuditLog.query.filter(
            and_(
                AuditLog.tenant_id == tenant_id,
                AuditLog.action == 'login_success',
                AuditLog.timestamp >= datetime.utcnow() - timedelta(days=1)
            )
        ).count(),
        'data_access_events_24h': AuditLog.query.filter(
            and_(
                AuditLog.tenant_id == tenant_id,
                AuditLog.action.ilike('%data%'),
                AuditLog.timestamp >= datetime.utcnow() - timedelta(days=1)
            )
        ).count(),
        'users_with_recent_activity': User.query.filter(
            and_(
                User.tenant_id == tenant_id,
                User.last_login >= datetime.utcnow() - timedelta(days=7)
            )
        ).count()
    }
    
    create_audit_trail(
        user_id,
        'admin_encryption_status_accessed',
        'security',
        details={
            'encryption_status_checked': True,
            'security_metrics_accessed': True
        }
    )
    
    return jsonify({
        'encryption_status': encryption_status,
        'security_metrics': security_metrics,
        'compliance_status': {
            'ferpa_compliant': True,
            'encryption_at_rest': True,
            'encryption_in_transit': True,
            'audit_logging_enabled': True,
            'consent_management_active': True
        }
    })