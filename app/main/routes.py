from flask import render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_
from . import bp
from app import db
from app.models import Exam, Question, AnswerChoice, ExamResult, ItemResult, StudentProgress
from app.auth.utils import validate_tenant_isolation, create_audit_trail, check_ferpa_compliance
import random
import json

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/login')
def login_form():
    return render_template('login.html')

@bp.route('/login', methods=['POST'])
def handle_login():
    from flask import flash, redirect, url_for
    from app.models import User, Tenant
    from flask_login import login_user
    
    tenant_domain = request.form.get('tenant_domain')
    email = request.form.get('email')
    password = request.form.get('password')
    
    if not tenant_domain or not email or not password:
        flash('All fields are required', 'error')
        return redirect(url_for('main.login_form'))
    
    # Find tenant
    tenant = Tenant.query.filter_by(domain=tenant_domain).first()
    if not tenant:
        flash('Invalid institution domain', 'error')
        return redirect(url_for('main.login_form'))
    
    # Find user
    email_hash = User._hash_email(None, email.lower())
    user = User.query.filter_by(email_hash=email_hash, tenant_id=tenant.id).first()
    
    if not user or not user.check_password(password):
        flash('Invalid email or password', 'error')
        return redirect(url_for('main.login_form'))
    
    if user.is_locked():
        flash('Account is temporarily locked', 'error')
        return redirect(url_for('main.login_form'))
    
    if not user.is_active:
        flash('Account is disabled', 'error')
        return redirect(url_for('main.login_form'))
    
    # Successful login
    user.last_login = datetime.utcnow()
    user.failed_login_attempts = 0
    user.locked_until = None
    db.session.commit()
    
    login_user(user)
    flash('Login successful!', 'success')
    return redirect(url_for('main.dashboard_page'))

@bp.route('/dashboard-page')
@login_required
def dashboard_page():
    return render_template('dashboard.html')

@bp.route('/practice')
@login_required
def practice():
    # Get available practice exams for the user's tenant
    available_exams = Exam.query.filter(
        and_(
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True,
            Exam.is_practice == True
        )
    ).all()
    
    return render_template('practice.html', exams=available_exams)

@bp.route('/exam-list')
@login_required
def exam_list():
    # Get available exams for the user's tenant
    available_exams = Exam.query.filter(
        and_(
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True
        )
    ).all()
    
    return render_template('exam_list.html', exams=available_exams)

@bp.route('/take-exam/<int:exam_id>')
@login_required
def take_exam(exam_id):
    exam = Exam.query.filter(
        and_(
            Exam.id == exam_id,
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True
        )
    ).first()
    
    if not exam:
        flash('Exam not found', 'error')
        return redirect(url_for('main.exam_list'))
    
    # Get questions for this exam
    questions = Question.query.filter(
        and_(
            Question.exam_id == exam_id,
            Question.is_active == True
        )
    ).all()
    
    return render_template('take_exam.html', exam=exam, questions=questions)

@bp.route('/analytics')
@login_required
def analytics():
    if current_user.role not in ['instructor', 'admin']:
        flash('Access denied', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    return render_template('analytics.html')

@bp.route('/admin-panel')
@login_required
def admin_panel():
    if current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    return render_template('admin_panel.html')

@bp.route('/submit-exam', methods=['POST'])
@login_required
def submit_exam_form():
    from flask import flash, redirect, url_for
    
    exam_id = request.form.get('exam_id')
    start_time_str = request.form.get('start_time')
    
    if not exam_id:
        flash('Invalid exam submission', 'error')
        return redirect(url_for('main.exam_list'))
    
    exam = Exam.query.filter(
        and_(
            Exam.id == exam_id,
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True
        )
    ).first()
    
    if not exam:
        flash('Exam not found', 'error')
        return redirect(url_for('main.exam_list'))
    
    # Calculate time taken
    if start_time_str:
        try:
            start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
            time_taken = int((datetime.utcnow() - start_time).total_seconds() / 60)
        except:
            time_taken = 0
    else:
        time_taken = 0
    
    # Create exam result
    exam_result = ExamResult(
        user_id=current_user.id,
        exam_id=exam_id,
        score=0,
        total_points=sum(q.points for q in exam.questions),
        earned_points=0,
        started_at=datetime.utcnow() - timedelta(minutes=time_taken),
        completed_at=datetime.utcnow(),
        time_taken=time_taken
    )
    
    db.session.add(exam_result)
    db.session.flush()  # Get the ID
    
    total_earned = 0
    correct_count = 0
    
    # Process answers
    for question in exam.questions:
        answer_key = f'question_{question.id}'
        selected_answer = request.form.get(answer_key)
        
        is_correct = False
        points_earned = 0
        selected_answer_id = None
        
        if question.question_type == 'multiple_choice':
            if selected_answer:
                selected_answer_id = int(selected_answer)
                correct_choice = AnswerChoice.query.filter_by(
                    question_id=question.id, 
                    is_correct=True
                ).first()
                if correct_choice and selected_answer_id == correct_choice.id:
                    is_correct = True
                    points_earned = question.points
        
        elif question.question_type == 'true_false':
            if selected_answer:
                correct_choice = AnswerChoice.query.filter_by(
                    question_id=question.id, 
                    is_correct=True
                ).first()
                if correct_choice:
                    if (selected_answer == 'true' and 'true' in correct_choice.content.lower()) or \
                       (selected_answer == 'false' and 'false' in correct_choice.content.lower()):
                        is_correct = True
                        points_earned = question.points
        
        total_earned += points_earned
        if is_correct:
            correct_count += 1
        
        # Create item result
        item_result = ItemResult(
            exam_result_id=exam_result.id,
            question_id=question.id,
            selected_answer_id=selected_answer_id,
            is_correct=is_correct,
            points_earned=points_earned,
            time_spent=0  # Could be tracked with JavaScript
        )
        db.session.add(item_result)
    
    # Calculate final score
    final_score = (total_earned / exam_result.total_points) * 100 if exam_result.total_points > 0 else 0
    passed = final_score >= exam.passing_score
    
    # Update exam result
    exam_result.earned_points = total_earned
    exam_result.score = final_score
    exam_result.passed = passed
    
    db.session.commit()
    
    flash(f'Exam submitted successfully! Score: {final_score:.1f}% {"(Passed)" if passed else "(Failed)"}', 
          'success' if passed else 'warning')
    
    return redirect(url_for('main.exam_results', result_id=exam_result.id))

@bp.route('/results/<int:result_id>')
@login_required
def exam_results(result_id):
    exam_result = ExamResult.query.filter(
        and_(
            ExamResult.id == result_id,
            ExamResult.user_id == current_user.id
        )
    ).first()
    
    if not exam_result:
        flash('Results not found', 'error')
        return redirect(url_for('main.dashboard_page'))
    
    # Get detailed results
    item_results = db.session.query(ItemResult, Question)\
        .join(Question, ItemResult.question_id == Question.id)\
        .filter(ItemResult.exam_result_id == result_id)\
        .all()
    
    return render_template('exam_results.html', exam_result=exam_result, item_results=item_results)

@bp.route('/dashboard')
@login_required
def dashboard():
    # Check FERPA compliance
    compliance_check, message = check_ferpa_compliance(current_user, 'dashboard_access')
    if not compliance_check:
        return jsonify({'error': message}), 403
    
    # Get user's recent exam results
    recent_results = ExamResult.query.filter_by(user_id=current_user.id)\
        .order_by(ExamResult.completed_at.desc())\
        .limit(10).all()
    
    # Get user's progress data
    progress_data = StudentProgress.query.filter_by(user_id=current_user.id).all()
    
    # Get available practice exams
    available_exams = Exam.query.filter(
        and_(
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True,
            Exam.is_practice == True
        )
    ).all()
    
    # Calculate performance metrics
    if recent_results:
        avg_score = sum(r.score for r in recent_results) / len(recent_results)
        latest_score = recent_results[0].score if recent_results else 0
        improvement = latest_score - avg_score if len(recent_results) > 1 else 0
    else:
        avg_score = 0
        latest_score = 0
        improvement = 0
    
    dashboard_data = {
        'user': {
            'id': current_user.id,
            'role': current_user.role,
            'profile': current_user.get_profile()
        },
        'metrics': {
            'average_score': round(avg_score, 1),
            'latest_score': round(latest_score, 1),
            'improvement': round(improvement, 1),
            'total_exams_taken': len(recent_results)
        },
        'recent_results': [{
            'exam_name': r.exam.name,
            'score': r.score,
            'completed_at': r.completed_at.isoformat(),
            'passed': r.passed
        } for r in recent_results],
        'available_exams': [{
            'id': e.id,
            'name': e.name,
            'description': e.description,
            'subject': e.subject,
            'duration_minutes': e.duration_minutes,
            'question_count': e.questions.count()
        } for e in available_exams],
        'progress_areas': [{
            'subject': p.subject,
            'topic': p.topic,
            'mastery_level': p.mastery_level,
            'last_attempt': p.last_attempt.isoformat() if p.last_attempt else None
        } for p in progress_data]
    }
    
    create_audit_trail(
        current_user.id,
        'dashboard_access',
        'dashboard',
        details={'timestamp': datetime.utcnow().isoformat()}
    )
    
    return jsonify(dashboard_data)

@bp.route('/exam/<int:exam_id>')
@login_required
def get_exam(exam_id):
    if not validate_tenant_isolation(current_user.id, current_user.tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    exam = Exam.query.filter(
        and_(
            Exam.id == exam_id,
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True
        )
    ).first()
    
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404
    
    # Check FERPA compliance
    compliance_check, message = check_ferpa_compliance(current_user, 'exam_access')
    if not compliance_check:
        return jsonify({'error': message}), 403
    
    questions = Question.query.filter(
        and_(
            Question.exam_id == exam_id,
            Question.is_active == True
        )
    ).all()
    
    exam_data = {
        'id': exam.id,
        'name': exam.name,
        'description': exam.description,
        'subject': exam.subject,
        'grade_level': exam.grade_level,
        'duration_minutes': exam.duration_minutes,
        'passing_score': exam.passing_score,
        'questions': [{
            'id': q.id,
            'content': q.content,
            'type': q.question_type,
            'points': q.points,
            'answer_choices': [{
                'id': ac.id,
                'content': ac.content,
                'order_position': ac.order_position
            } for ac in q.answer_choices.order_by(AnswerChoice.order_position)]
        } for q in questions]
    }
    
    create_audit_trail(
        current_user.id,
        'exam_accessed',
        'exam',
        exam_id,
        {'exam_name': exam.name}
    )
    
    return jsonify(exam_data)

@bp.route('/exam/<int:exam_id>/start', methods=['POST'])
@login_required
def start_exam(exam_id):
    if not validate_tenant_isolation(current_user.id, current_user.tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    exam = Exam.query.filter(
        and_(
            Exam.id == exam_id,
            Exam.tenant_id == current_user.tenant_id,
            Exam.is_active == True
        )
    ).first()
    
    if not exam:
        return jsonify({'error': 'Exam not found'}), 404
    
    # Check if user already has an active session for this exam
    active_result = ExamResult.query.filter(
        and_(
            ExamResult.user_id == current_user.id,
            ExamResult.exam_id == exam_id,
            ExamResult.completed_at.is_(None)
        )
    ).first()
    
    if active_result:
        return jsonify({'error': 'Exam session already active'}), 400
    
    # Create new exam result record
    exam_result = ExamResult(
        user_id=current_user.id,
        exam_id=exam_id,
        score=0,
        total_points=sum(q.points for q in exam.questions),
        earned_points=0,
        started_at=datetime.utcnow(),
        completed_at=None
    )
    
    db.session.add(exam_result)
    db.session.commit()
    
    create_audit_trail(
        current_user.id,
        'exam_started',
        'exam_result',
        exam_result.id,
        {'exam_id': exam_id, 'exam_name': exam.name}
    )
    
    return jsonify({
        'exam_result_id': exam_result.id,
        'started_at': exam_result.started_at.isoformat(),
        'duration_minutes': exam.duration_minutes
    })

@bp.route('/exam-result/<int:result_id>/submit', methods=['POST'])
@login_required
def submit_exam(result_id):
    exam_result = ExamResult.query.filter(
        and_(
            ExamResult.id == result_id,
            ExamResult.user_id == current_user.id
        )
    ).first()
    
    if not exam_result:
        return jsonify({'error': 'Exam result not found'}), 404
    
    if exam_result.completed_at:
        return jsonify({'error': 'Exam already submitted'}), 400
    
    data = request.get_json()
    answers = data.get('answers', [])
    
    total_earned = 0
    correct_count = 0
    
    # Process each answer
    for answer_data in answers:
        question_id = answer_data.get('question_id')
        selected_answer_id = answer_data.get('selected_answer_id')
        time_spent = answer_data.get('time_spent', 0)
        
        question = Question.query.get(question_id)
        if not question or question.exam_id != exam_result.exam_id:
            continue
        
        selected_answer = AnswerChoice.query.get(selected_answer_id) if selected_answer_id else None
        is_correct = selected_answer and selected_answer.is_correct
        points_earned = question.points if is_correct else 0
        
        total_earned += points_earned
        if is_correct:
            correct_count += 1
        
        # Create item result
        item_result = ItemResult(
            exam_result_id=exam_result.id,
            question_id=question_id,
            selected_answer_id=selected_answer_id,
            is_correct=is_correct,
            points_earned=points_earned,
            time_spent=time_spent
        )
        db.session.add(item_result)
    
    # Calculate final score
    final_score = (total_earned / exam_result.total_points) * 100 if exam_result.total_points > 0 else 0
    passed = final_score >= exam_result.exam.passing_score
    
    # Update exam result
    exam_result.earned_points = total_earned
    exam_result.score = final_score
    exam_result.passed = passed
    exam_result.completed_at = datetime.utcnow()
    exam_result.time_taken = int((exam_result.completed_at - exam_result.started_at).total_seconds() / 60)
    
    db.session.commit()
    
    # Update student progress
    update_student_progress(current_user.id, exam_result)
    
    create_audit_trail(
        current_user.id,
        'exam_submitted',
        'exam_result',
        exam_result.id,
        {
            'exam_id': exam_result.exam_id,
            'score': final_score,
            'passed': passed,
            'total_questions': len(answers),
            'correct_answers': correct_count
        }
    )
    
    return jsonify({
        'score': final_score,
        'passed': passed,
        'total_points': exam_result.total_points,
        'earned_points': total_earned,
        'time_taken': exam_result.time_taken,
        'completed_at': exam_result.completed_at.isoformat()
    })

@bp.route('/results/<int:result_id>')
@login_required
def get_exam_results(result_id):
    exam_result = ExamResult.query.filter(
        and_(
            ExamResult.id == result_id,
            ExamResult.user_id == current_user.id
        )
    ).first()
    
    if not exam_result:
        return jsonify({'error': 'Results not found'}), 404
    
    if not exam_result.completed_at:
        return jsonify({'error': 'Exam not yet completed'}), 400
    
    # Get detailed item results
    item_results = db.session.query(ItemResult, Question, AnswerChoice)\
        .join(Question, ItemResult.question_id == Question.id)\
        .outerjoin(AnswerChoice, ItemResult.selected_answer_id == AnswerChoice.id)\
        .filter(ItemResult.exam_result_id == result_id)\
        .all()
    
    # Get correct answers for comparison
    correct_answers = {}
    for item_result, question, _ in item_results:
        correct_answer = AnswerChoice.query.filter(
            and_(
                AnswerChoice.question_id == question.id,
                AnswerChoice.is_correct == True
            )
        ).first()
        correct_answers[question.id] = correct_answer
    
    results_data = {
        'exam_result': {
            'id': exam_result.id,
            'exam_name': exam_result.exam.name,
            'score': exam_result.score,
            'passed': exam_result.passed,
            'total_points': exam_result.total_points,
            'earned_points': exam_result.earned_points,
            'time_taken': exam_result.time_taken,
            'completed_at': exam_result.completed_at.isoformat()
        },
        'item_results': [{
            'question': {
                'id': question.id,
                'content': question.content,
                'points': question.points,
                'difficulty': question.difficulty,
                'tags': question.tags
            },
            'selected_answer': {
                'id': selected_answer.id,
                'content': selected_answer.content
            } if selected_answer else None,
            'correct_answer': {
                'id': correct_answers[question.id].id,
                'content': correct_answers[question.id].content,
                'explanation': correct_answers[question.id].explanation
            } if correct_answers.get(question.id) else None,
            'is_correct': item_result.is_correct,
            'points_earned': item_result.points_earned,
            'time_spent': item_result.time_spent
        } for item_result, question, selected_answer in item_results]
    }
    
    create_audit_trail(
        current_user.id,
        'results_accessed',
        'exam_result',
        result_id,
        {'exam_id': exam_result.exam_id}
    )
    
    return jsonify(results_data)

def update_student_progress(user_id, exam_result):
    """Update student progress based on exam results"""
    exam = exam_result.exam
    item_results = exam_result.item_results.all()
    
    # Group results by tags/topics
    topic_performance = {}
    
    for item_result in item_results:
        question = item_result.question
        tags = question.tags or ['general']
        
        for tag in tags:
            if tag not in topic_performance:
                topic_performance[tag] = {
                    'correct': 0,
                    'total': 0,
                    'points_earned': 0,
                    'total_points': 0
                }
            
            topic_performance[tag]['total'] += 1
            topic_performance[tag]['total_points'] += question.points
            
            if item_result.is_correct:
                topic_performance[tag]['correct'] += 1
                topic_performance[tag]['points_earned'] += question.points
    
    # Update or create progress records
    for topic, performance in topic_performance.items():
        mastery_level = (performance['points_earned'] / performance['total_points']) * 100
        
        progress = StudentProgress.query.filter(
            and_(
                StudentProgress.user_id == user_id,
                StudentProgress.subject == exam.subject,
                StudentProgress.topic == topic
            )
        ).first()
        
        if not progress:
            progress = StudentProgress(
                user_id=user_id,
                subject=exam.subject,
                topic=topic
            )
            db.session.add(progress)
        
        # Update progress metrics
        progress.attempts += 1
        progress.correct_answers += performance['correct']
        progress.mastery_level = mastery_level
        progress.last_attempt = datetime.utcnow()
        
        # Categorize as weak or strong area
        if mastery_level < 70:
            if not progress.weak_areas:
                progress.weak_areas = []
            if topic not in progress.weak_areas:
                progress.weak_areas.append(topic)
            
            if progress.strong_areas and topic in progress.strong_areas:
                progress.strong_areas.remove(topic)
        
        elif mastery_level > 85:
            if not progress.strong_areas:
                progress.strong_areas = []
            if topic not in progress.strong_areas:
                progress.strong_areas.append(topic)
            
            if progress.weak_areas and topic in progress.weak_areas:
                progress.weak_areas.remove(topic)
    
    db.session.commit()

@bp.route('/privacy-policy')
def privacy_policy():
    return jsonify({
        'title': 'Privacy Policy',
        'content': """
        This platform is designed to comply with FERPA (Family Educational Rights and Privacy Act) regulations.
        We collect and use educational data solely for the purpose of providing practice exams and analytics
        to improve student learning outcomes.
        
        Data Collection:
        - Exam scores and performance metrics
        - Learning progress and analytics
        - Account information and preferences
        
        Data Usage:
        - Personalized practice recommendations
        - Institutional reporting and analytics
        - Platform improvement and research (anonymized)
        
        Data Rights:
        - Access your personal data
        - Request corrections to inaccurate data  
        - Request deletion of your data
        - Data portability
        
        Data Retention:
        Educational records are retained according to institutional policy and FERPA requirements.
        """
    })

@bp.route('/terms-of-service')
def terms_of_service():
    return jsonify({
        'title': 'Terms of Service',
        'content': """
        By using this platform, you agree to:
        
        1. Provide accurate information during registration
        2. Use the platform for educational purposes only
        3. Respect the privacy and data of other users
        4. Follow academic integrity policies
        5. Report any security vulnerabilities or misuse
        
        Platform Rules:
        - No sharing of exam content outside the platform
        - No attempts to circumvent security measures
        - No harassment or inappropriate behavior
        - Compliance with institutional policies
        
        Availability:
        We strive for 99.9% uptime but cannot guarantee uninterrupted service.
        Educational data is backed up and protected according to FERPA standards.
        """
    })