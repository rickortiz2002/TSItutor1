from flask import request, jsonify, current_app
from flask_login import login_required, current_user
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, and_, or_, desc, distinct
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from . import bp
from app import db
from app.models import (
    Exam, Question, AnswerChoice, ExamResult, ItemResult, 
    StudentProgress, User, Tenant, AuditLog
)
from app.auth.utils import validate_tenant_isolation, create_audit_trail, check_ferpa_compliance
from app.practice import calculate_question_difficulty, calculate_item_discrimination
import json

@bp.route('/analytics/dashboard')
@jwt_required()
def analytics_dashboard():
    """Main analytics dashboard with key metrics"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if not validate_tenant_isolation(user_id, tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    user = User.query.get(user_id)
    compliance_check, message = check_ferpa_compliance(user, 'analytics_access')
    if not compliance_check:
        return jsonify({'error': message}), 403
    
    # Date range filter
    days_back = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow() - timedelta(days=days_back)
    
    dashboard_data = {}
    
    if user_role == 'student':
        dashboard_data = get_student_analytics(user_id, tenant_id, start_date)
    elif user_role in ['instructor', 'admin']:
        dashboard_data = get_instructor_analytics(user_id, tenant_id, start_date)
    else:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    create_audit_trail(
        user_id,
        'analytics_dashboard_accessed',
        'analytics',
        details={'role': user_role, 'days_back': days_back}
    )
    
    return jsonify(dashboard_data)

def get_student_analytics(user_id, tenant_id, start_date):
    """Get analytics data for student users"""
    # Performance metrics
    exam_results = ExamResult.query.filter(
        and_(
            ExamResult.user_id == user_id,
            ExamResult.completed_at >= start_date
        )
    ).all()
    
    if not exam_results:
        return {
            'message': 'No exam data available for the selected period',
            'metrics': {
                'total_exams': 0,
                'average_score': 0,
                'improvement_trend': 0,
                'time_spent_minutes': 0
            }
        }
    
    # Calculate basic metrics
    total_exams = len(exam_results)
    scores = [result.score for result in exam_results]
    average_score = sum(scores) / len(scores)
    total_time = sum(result.time_taken or 0 for result in exam_results)
    
    # Calculate improvement trend
    if len(scores) >= 2:
        recent_scores = scores[-5:]  # Last 5 exams
        earlier_scores = scores[:-5] if len(scores) > 5 else scores[:-1]
        
        recent_avg = sum(recent_scores) / len(recent_scores)
        earlier_avg = sum(earlier_scores) / len(earlier_scores) if earlier_scores else recent_avg
        
        improvement_trend = recent_avg - earlier_avg
    else:
        improvement_trend = 0
    
    # Subject performance breakdown
    subject_performance = defaultdict(lambda: {'scores': [], 'count': 0, 'time': 0})
    
    for result in exam_results:
        subject = result.exam.subject or 'General'
        subject_performance[subject]['scores'].append(result.score)
        subject_performance[subject]['count'] += 1
        subject_performance[subject]['time'] += result.time_taken or 0
    
    subject_data = {}
    for subject, data in subject_performance.items():
        subject_data[subject] = {
            'average_score': sum(data['scores']) / len(data['scores']),
            'exam_count': data['count'],
            'total_time_minutes': data['time'],
            'best_score': max(data['scores']),
            'latest_score': data['scores'][-1]
        }
    
    # Performance over time
    performance_timeline = []
    for result in sorted(exam_results, key=lambda x: x.completed_at):
        performance_timeline.append({
            'date': result.completed_at.isoformat(),
            'score': result.score,
            'exam_name': result.exam.name,
            'subject': result.exam.subject,
            'passed': result.passed
        })
    
    # Weak and strong areas
    progress_data = StudentProgress.query.filter_by(user_id=user_id).all()
    weak_areas = [p for p in progress_data if p.mastery_level < 70]
    strong_areas = [p for p in progress_data if p.mastery_level > 85]
    
    return {
        'metrics': {
            'total_exams': total_exams,
            'average_score': round(average_score, 1),
            'improvement_trend': round(improvement_trend, 1),
            'time_spent_minutes': total_time,
            'pass_rate': len([r for r in exam_results if r.passed]) / total_exams * 100
        },
        'subject_performance': subject_data,
        'performance_timeline': performance_timeline,
        'weak_areas': [{
            'topic': area.topic,
            'subject': area.subject,
            'mastery_level': area.mastery_level,
            'attempts': area.attempts
        } for area in weak_areas],
        'strong_areas': [{
            'topic': area.topic,
            'subject': area.subject,
            'mastery_level': area.mastery_level,
            'attempts': area.attempts
        } for area in strong_areas]
    }

def get_instructor_analytics(user_id, tenant_id, start_date):
    """Get analytics data for instructor users"""
    # Class-wide performance metrics
    exam_results = ExamResult.query.join(Exam).filter(
        and_(
            Exam.tenant_id == tenant_id,
            ExamResult.completed_at >= start_date
        )
    ).all()
    
    if not exam_results:
        return {
            'message': 'No class data available for the selected period',
            'class_metrics': {},
            'exam_analytics': [],
            'student_progress': []
        }
    
    # Class-wide metrics
    unique_students = len(set(result.user_id for result in exam_results))
    total_exams_taken = len(exam_results)
    class_average = sum(result.score for result in exam_results) / len(exam_results)
    pass_rate = len([r for r in exam_results if r.passed]) / len(exam_results) * 100
    
    # Exam-specific analytics
    exam_analytics = {}
    for result in exam_results:
        exam_id = result.exam_id
        exam_name = result.exam.name
        
        if exam_id not in exam_analytics:
            exam_analytics[exam_id] = {
                'exam_name': exam_name,
                'subject': result.exam.subject,
                'attempts': 0,
                'scores': [],
                'completion_times': [],
                'question_analytics': defaultdict(lambda: {'correct': 0, 'total': 0})
            }
        
        exam_analytics[exam_id]['attempts'] += 1
        exam_analytics[exam_id]['scores'].append(result.score)
        if result.time_taken:
            exam_analytics[exam_id]['completion_times'].append(result.time_taken)
        
        # Question-level analytics
        item_results = ItemResult.query.filter_by(exam_result_id=result.id).all()
        for item in item_results:
            question_id = item.question_id
            exam_analytics[exam_id]['question_analytics'][question_id]['total'] += 1
            if item.is_correct:
                exam_analytics[exam_id]['question_analytics'][question_id]['correct'] += 1
    
    # Process exam analytics
    processed_exam_analytics = []
    for exam_id, data in exam_analytics.items():
        scores = data['scores']
        completion_times = data['completion_times']
        
        # Question difficulty analysis
        question_difficulties = []
        for question_id, stats in data['question_analytics'].items():
            if stats['total'] > 0:
                success_rate = stats['correct'] / stats['total']
                question_difficulties.append({
                    'question_id': question_id,
                    'success_rate': success_rate,
                    'difficulty_rating': get_difficulty_rating(success_rate)
                })
        
        processed_exam_analytics.append({
            'exam_id': exam_id,
            'exam_name': data['exam_name'],
            'subject': data['subject'],
            'attempts': data['attempts'],
            'average_score': sum(scores) / len(scores),
            'score_distribution': {
                'min': min(scores),
                'max': max(scores),
                'median': sorted(scores)[len(scores)//2],
                'std_dev': calculate_std_dev(scores)
            },
            'average_completion_time': sum(completion_times) / len(completion_times) if completion_times else 0,
            'question_difficulties': sorted(question_difficulties, key=lambda x: x['success_rate'])
        })
    
    # Student progress tracking
    student_progress = []
    students_in_tenant = User.query.filter(
        and_(
            User.tenant_id == tenant_id,
            User.role == 'student'
        )
    ).all()
    
    for student in students_in_tenant:
        student_results = [r for r in exam_results if r.user_id == student.id]
        if student_results:
            student_scores = [r.score for r in student_results]
            student_progress.append({
                'student_id': student.id,
                'student_profile': student.get_profile(),
                'exam_count': len(student_results),
                'average_score': sum(student_scores) / len(student_scores),
                'latest_score': student_scores[-1],
                'trend': calculate_trend(student_scores),
                'last_activity': max(r.completed_at for r in student_results).isoformat()
            })
    
    # Sort students by performance
    student_progress.sort(key=lambda x: x['average_score'], reverse=True)
    
    return {
        'class_metrics': {
            'unique_students': unique_students,
            'total_exams_taken': total_exams_taken,
            'class_average': round(class_average, 1),
            'pass_rate': round(pass_rate, 1),
            'active_students_last_week': get_active_students_count(tenant_id, 7)
        },
        'exam_analytics': processed_exam_analytics,
        'student_progress': student_progress,
        'performance_trends': get_performance_trends(exam_results, start_date)
    }

@bp.route('/analytics/question/<int:question_id>')
@jwt_required()
def question_analytics(question_id):
    """Detailed analytics for a specific question"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role not in ['instructor', 'admin']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    question = Question.query.join(Exam).filter(
        and_(
            Question.id == question_id,
            Exam.tenant_id == tenant_id
        )
    ).first()
    
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    # Get all attempts for this question
    item_results = db.session.query(
        ItemResult,
        ExamResult.score.label('overall_score'),
        User.id.label('user_id')
    ).join(
        ExamResult, ItemResult.exam_result_id == ExamResult.id
    ).join(
        User, ExamResult.user_id == User.id
    ).filter(
        and_(
            ItemResult.question_id == question_id,
            User.tenant_id == tenant_id
        )
    ).all()
    
    if not item_results:
        return jsonify({
            'question_id': question_id,
            'question_content': question.content,
            'message': 'No response data available'
        })
    
    # Calculate statistics
    total_attempts = len(item_results)
    correct_attempts = sum(1 for result in item_results if result.ItemResult.is_correct)
    success_rate = correct_attempts / total_attempts
    
    # Answer choice analysis
    answer_analysis = {}
    for choice in question.answer_choices:
        answer_analysis[choice.id] = {
            'content': choice.content,
            'is_correct': choice.is_correct,
            'selection_count': 0,
            'selection_rate': 0
        }
    
    for result in item_results:
        selected_id = result.ItemResult.selected_answer_id
        if selected_id and selected_id in answer_analysis:
            answer_analysis[selected_id]['selection_count'] += 1
    
    # Calculate selection rates
    for choice_id, data in answer_analysis.items():
        data['selection_rate'] = data['selection_count'] / total_attempts * 100
    
    # Performance correlation with overall exam score
    score_correlation = analyze_score_correlation(item_results)
    
    # Discrimination index
    discrimination_index = calculate_item_discrimination(question_id)
    
    # Time analysis
    time_data = [result.ItemResult.time_spent for result in item_results if result.ItemResult.time_spent]
    avg_time = sum(time_data) / len(time_data) if time_data else 0
    
    return jsonify({
        'question_id': question_id,
        'question_content': question.content,
        'difficulty': question.difficulty,
        'tags': question.tags,
        'statistics': {
            'total_attempts': total_attempts,
            'success_rate': round(success_rate * 100, 1),
            'discrimination_index': round(discrimination_index, 3) if discrimination_index else None,
            'average_time_seconds': round(avg_time, 1),
            'score_correlation': score_correlation
        },
        'answer_analysis': answer_analysis,
        'recommendations': generate_question_recommendations(success_rate, discrimination_index)
    })

@bp.route('/analytics/export')
@jwt_required()
def export_analytics():
    """Export analytics data in various formats"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    user_role = claims.get('role')
    
    if user_role not in ['instructor', 'admin']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    export_format = request.args.get('format', 'json')
    data_type = request.args.get('type', 'summary')
    
    # Get export data based on type
    if data_type == 'student_performance':
        export_data = export_student_performance_data(tenant_id)
    elif data_type == 'exam_results':
        export_data = export_exam_results_data(tenant_id)
    elif data_type == 'question_analytics':
        export_data = export_question_analytics_data(tenant_id)
    else:
        export_data = export_summary_data(tenant_id)
    
    create_audit_trail(
        user_id,
        'analytics_data_exported',
        'export',
        details={
            'format': export_format,
            'data_type': data_type,
            'record_count': len(export_data) if isinstance(export_data, list) else 1
        }
    )
    
    if export_format == 'csv':
        return generate_csv_response(export_data, data_type)
    else:
        return jsonify(export_data)

def get_difficulty_rating(success_rate):
    """Convert success rate to difficulty rating"""
    if success_rate > 0.8:
        return 'easy'
    elif success_rate > 0.5:
        return 'medium'
    else:
        return 'hard'

def calculate_std_dev(scores):
    """Calculate standard deviation of scores"""
    if len(scores) < 2:
        return 0
    
    mean = sum(scores) / len(scores)
    variance = sum((score - mean) ** 2 for score in scores) / len(scores)
    return variance ** 0.5

def calculate_trend(scores):
    """Calculate performance trend"""
    if len(scores) < 2:
        return 0
    
    # Simple linear trend calculation
    n = len(scores)
    x_mean = (n - 1) / 2
    y_mean = sum(scores) / n
    
    numerator = sum((i - x_mean) * (scores[i] - y_mean) for i in range(n))
    denominator = sum((i - x_mean) ** 2 for i in range(n))
    
    return numerator / denominator if denominator != 0 else 0

def get_active_students_count(tenant_id, days_back):
    """Get count of students active in the last N days"""
    cutoff_date = datetime.utcnow() - timedelta(days=days_back)
    
    active_count = db.session.query(distinct(ExamResult.user_id)).join(
        Exam, ExamResult.exam_id == Exam.id
    ).filter(
        and_(
            Exam.tenant_id == tenant_id,
            ExamResult.completed_at >= cutoff_date
        )
    ).count()
    
    return active_count

def get_performance_trends(exam_results, start_date):
    """Get performance trends over time"""
    # Group results by week
    weekly_data = defaultdict(lambda: {'scores': [], 'count': 0})
    
    for result in exam_results:
        week_start = result.completed_at - timedelta(days=result.completed_at.weekday())
        week_key = week_start.strftime('%Y-%m-%d')
        
        weekly_data[week_key]['scores'].append(result.score)
        weekly_data[week_key]['count'] += 1
    
    trends = []
    for week, data in sorted(weekly_data.items()):
        if data['scores']:
            trends.append({
                'week': week,
                'average_score': sum(data['scores']) / len(data['scores']),
                'exam_count': data['count'],
                'pass_rate': len([s for s in data['scores'] if s >= 70]) / len(data['scores']) * 100
            })
    
    return trends

def analyze_score_correlation(item_results):
    """Analyze correlation between question performance and overall exam score"""
    if len(item_results) < 10:
        return None
    
    correct_scores = [r.overall_score for r in item_results if r.ItemResult.is_correct]
    incorrect_scores = [r.overall_score for r in item_results if not r.ItemResult.is_correct]
    
    if not correct_scores or not incorrect_scores:
        return None
    
    correct_avg = sum(correct_scores) / len(correct_scores)
    incorrect_avg = sum(incorrect_scores) / len(incorrect_scores)
    
    return {
        'correct_answer_avg_score': round(correct_avg, 1),
        'incorrect_answer_avg_score': round(incorrect_avg, 1),
        'score_difference': round(correct_avg - incorrect_avg, 1)
    }

def generate_question_recommendations(success_rate, discrimination_index):
    """Generate recommendations for question improvement"""
    recommendations = []
    
    if success_rate < 0.3:
        recommendations.append("Question may be too difficult - consider revising or providing hints")
    elif success_rate > 0.9:
        recommendations.append("Question may be too easy - consider increasing difficulty")
    
    if discrimination_index and discrimination_index < 0.2:
        recommendations.append("Low discrimination - question may not effectively differentiate student ability")
    
    if not recommendations:
        recommendations.append("Question performs well - no changes needed")
    
    return recommendations

def export_student_performance_data(tenant_id):
    """Export comprehensive student performance data"""
    # Implementation would include detailed student performance metrics
    # This is a simplified version
    students = User.query.filter(
        and_(User.tenant_id == tenant_id, User.role == 'student')
    ).all()
    
    export_data = []
    for student in students:
        results = ExamResult.query.filter_by(user_id=student.id).all()
        if results:
            scores = [r.score for r in results]
            export_data.append({
                'student_id': student.id,
                'profile': student.get_profile(),
                'total_exams': len(results),
                'average_score': sum(scores) / len(scores),
                'best_score': max(scores),
                'latest_score': scores[-1],
                'last_activity': max(r.completed_at for r in results).isoformat()
            })
    
    return export_data

def export_exam_results_data(tenant_id):
    """Export detailed exam results data"""
    results = ExamResult.query.join(Exam).filter(
        Exam.tenant_id == tenant_id
    ).all()
    
    export_data = []
    for result in results:
        export_data.append({
            'exam_id': result.exam_id,
            'exam_name': result.exam.name,
            'student_id': result.user_id,
            'score': result.score,
            'passed': result.passed,
            'time_taken': result.time_taken,
            'completed_at': result.completed_at.isoformat()
        })
    
    return export_data

def export_question_analytics_data(tenant_id):
    """Export question-level analytics data"""
    questions = Question.query.join(Exam).filter(
        Exam.tenant_id == tenant_id
    ).all()
    
    export_data = []
    for question in questions:
        item_results = ItemResult.query.filter_by(question_id=question.id).all()
        if item_results:
            total_attempts = len(item_results)
            correct_attempts = sum(1 for r in item_results if r.is_correct)
            success_rate = correct_attempts / total_attempts
            
            export_data.append({
                'question_id': question.id,
                'exam_name': question.exam.name,
                'content': question.content[:100] + '...',  # Truncated for export
                'difficulty': question.difficulty,
                'total_attempts': total_attempts,
                'success_rate': success_rate,
                'discrimination': calculate_item_discrimination(question.id)
            })
    
    return export_data

def export_summary_data(tenant_id):
    """Export high-level summary data"""
    # Get key metrics for the tenant
    total_students = User.query.filter(
        and_(User.tenant_id == tenant_id, User.role == 'student')
    ).count()
    
    total_exams = Exam.query.filter_by(tenant_id=tenant_id).count()
    
    recent_results = ExamResult.query.join(Exam).filter(
        and_(
            Exam.tenant_id == tenant_id,
            ExamResult.completed_at >= datetime.utcnow() - timedelta(days=30)
        )
    ).all()
    
    return {
        'tenant_id': tenant_id,
        'total_students': total_students,
        'total_exams': total_exams,
        'recent_exam_attempts': len(recent_results),
        'average_recent_score': sum(r.score for r in recent_results) / len(recent_results) if recent_results else 0,
        'generated_at': datetime.utcnow().isoformat()
    }

def generate_csv_response(data, data_type):
    """Generate CSV response from data"""
    import csv
    import io
    
    output = io.StringIO()
    
    if isinstance(data, list) and data:
        fieldnames = data[0].keys()
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    response_data = output.getvalue()
    output.close()
    
    from flask import Response
    return Response(
        response_data,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={data_type}_export.csv'}
    )