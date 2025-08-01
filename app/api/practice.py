from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime
from . import bp
from app import db
from app.models import Question, ExamResult, ItemResult, StudentProgress, Exam
from app.auth.utils import validate_tenant_isolation, create_audit_trail, check_ferpa_compliance
from app.practice import (
    PracticeRecommendationEngine, 
    generate_adaptive_practice_set, 
    analyze_learning_path
)

@bp.route('/practice/recommendations')
@jwt_required()
def get_practice_recommendations():
    """Get personalized practice question recommendations"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    
    if not validate_tenant_isolation(user_id, tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    # Get request parameters
    subject = request.args.get('subject')
    difficulty = request.args.get('difficulty', 'medium')
    count = request.args.get('count', 15, type=int)
    
    # Validate count parameter
    if count < 5 or count > 50:
        return jsonify({'error': 'Question count must be between 5 and 50'}), 400
    
    try:
        # Initialize recommendation engine
        engine = PracticeRecommendationEngine(user_id, tenant_id)
        
        # Get recommendations
        questions = engine.recommend_practice_questions(
            subject=subject,
            difficulty_preference=difficulty,
            question_count=count
        )
        
        if not questions:
            return jsonify({
                'message': 'No suitable practice questions found',
                'recommendations': [],
                'learning_path': analyze_learning_path(user_id, subject)
            })
        
        # Format questions for response
        formatted_questions = []
        for question in questions:
            formatted_questions.append({
                'id': question.id,
                'content': question.content,
                'type': question.question_type,
                'difficulty': question.difficulty,
                'points': question.points,
                'tags': question.tags,
                'subject': question.exam.subject,
                'answer_choices': [{
                    'id': choice.id,
                    'content': choice.content,
                    'order_position': choice.order_position
                } for choice in question.answer_choices.order_by('order_position')]
            })
        
        # Get learning path analysis
        learning_path = analyze_learning_path(user_id, subject)
        
        create_audit_trail(
            user_id,
            'practice_recommendations_requested',
            'practice',
            details={
                'subject': subject,
                'difficulty': difficulty,
                'count': count,
                'questions_found': len(questions)
            }
        )
        
        return jsonify({
            'recommendations': formatted_questions,
            'learning_path': learning_path,
            'metadata': {
                'generated_at': datetime.utcnow().isoformat(),
                'subject_filter': subject,
                'difficulty_preference': difficulty,
                'total_questions': len(formatted_questions)
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Practice recommendation error: {e}")
        return jsonify({'error': 'Unable to generate recommendations'}), 500

@bp.route('/practice/adaptive')
@jwt_required()
def get_adaptive_practice():
    """Get adaptive practice set that adjusts to student performance"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    
    if not validate_tenant_isolation(user_id, tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    target_difficulty = request.args.get('difficulty', 'medium')
    question_count = request.args.get('count', 10, type=int)
    
    if question_count < 5 or question_count > 25:
        return jsonify({'error': 'Question count must be between 5 and 25'}), 400
    
    try:
        # Generate adaptive practice set
        questions = generate_adaptive_practice_set(
            user_id, 
            tenant_id, 
            target_difficulty, 
            question_count
        )
        
        if not questions:
            return jsonify({
                'message': 'No suitable questions found for adaptive practice',
                'adaptive_set': []
            })
        
        # Format questions
        formatted_questions = []
        for i, question in enumerate(questions):
            formatted_questions.append({
                'sequence_number': i + 1,
                'id': question.id,
                'content': question.content,
                'type': question.question_type,
                'difficulty': question.difficulty,
                'points': question.points,
                'estimated_time_minutes': estimate_question_time(question),
                'answer_choices': [{
                    'id': choice.id,
                    'content': choice.content,
                    'order_position': choice.order_position
                } for choice in question.answer_choices.order_by('order_position')]
            })
        
        create_audit_trail(
            user_id,
            'adaptive_practice_generated',
            'practice',
            details={
                'target_difficulty': target_difficulty,
                'question_count': len(formatted_questions)
            }
        )
        
        return jsonify({
            'adaptive_set': formatted_questions,
            'instructions': {
                'title': 'Adaptive Practice Session',
                'description': 'This practice set adapts to your performance. Answer each question to the best of your ability.',
                'estimated_time_minutes': sum(q['estimated_time_minutes'] for q in formatted_questions),
                'difficulty_level': target_difficulty
            },
            'metadata': {
                'generated_at': datetime.utcnow().isoformat(),
                'session_id': f"adaptive_{user_id}_{int(datetime.utcnow().timestamp())}"
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Adaptive practice error: {e}")
        return jsonify({'error': 'Unable to generate adaptive practice set'}), 500

@bp.route('/practice/submit', methods=['POST'])
@jwt_required()
def submit_practice_answers():
    """Submit answers for practice questions and get immediate feedback"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    
    if not validate_tenant_isolation(user_id, tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    if not data or 'answers' not in data:
        return jsonify({'error': 'Answer data required'}), 400
    
    answers = data['answers']
    session_type = data.get('session_type', 'practice')
    
    try:
        feedback = []
        total_questions = len(answers)
        correct_count = 0
        total_time = 0
        
        for answer_data in answers:
            question_id = answer_data.get('question_id')
            selected_answer_id = answer_data.get('selected_answer_id')
            time_spent = answer_data.get('time_spent', 0)
            
            total_time += time_spent
            
            # Get question and validate tenant access
            question = Question.query.join(Exam).filter(
                Question.id == question_id,
                Exam.tenant_id == tenant_id
            ).first()
            
            if not question:
                continue
            
            # Get selected answer and correct answer
            selected_answer = None
            if selected_answer_id:
                selected_answer = question.answer_choices.filter_by(id=selected_answer_id).first()
            
            correct_answer = question.answer_choices.filter_by(is_correct=True).first()
            is_correct = selected_answer and selected_answer.is_correct
            
            if is_correct:
                correct_count += 1
            
            # Generate feedback
            question_feedback = {
                'question_id': question_id,
                'question_content': question.content,
                'selected_answer': {
                    'id': selected_answer.id,
                    'content': selected_answer.content
                } if selected_answer else None,
                'correct_answer': {
                    'id': correct_answer.id,
                    'content': correct_answer.content,
                    'explanation': correct_answer.explanation
                } if correct_answer else None,
                'is_correct': is_correct,
                'time_spent': time_spent,
                'difficulty': question.difficulty,
                'tags': question.tags,
                'feedback_message': generate_feedback_message(is_correct, question.difficulty)
            }
            
            feedback.append(question_feedback)
        
        # Calculate overall performance
        score_percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0
        
        # Update student progress
        update_practice_progress(user_id, feedback)
        
        # Generate next steps recommendations
        next_steps = generate_next_practice_steps(user_id, score_percentage, feedback)
        
        create_audit_trail(
            user_id,
            'practice_session_completed',
            'practice',
            details={
                'session_type': session_type,
                'total_questions': total_questions,
                'correct_answers': correct_count,
                'score_percentage': score_percentage,
                'total_time_seconds': total_time
            }
        )
        
        return jsonify({
            'results': {
                'total_questions': total_questions,
                'correct_answers': correct_count,
                'score_percentage': round(score_percentage, 1),
                'total_time_seconds': total_time,
                'average_time_per_question': round(total_time / total_questions, 1) if total_questions > 0 else 0
            },
            'feedback': feedback,
            'next_steps': next_steps,
            'performance_level': get_performance_level(score_percentage),
            'completed_at': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Practice submission error: {e}")
        return jsonify({'error': 'Unable to process practice submission'}), 500

@bp.route('/practice/progress')
@jwt_required()
def get_practice_progress():
    """Get detailed practice progress for the student"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    tenant_id = claims.get('tenant_id')
    
    if not validate_tenant_isolation(user_id, tenant_id):
        return jsonify({'error': 'Access denied'}), 403
    
    # Get student progress records
    progress_records = StudentProgress.query.filter_by(user_id=user_id).all()
    
    if not progress_records:
        return jsonify({
            'message': 'No practice progress data available',
            'overall_progress': {},
            'subject_progress': [],
            'recommendations': ['Complete some practice sessions to see your progress']
        })
    
    # Calculate overall progress
    overall_mastery = sum(p.mastery_level for p in progress_records) / len(progress_records)
    total_attempts = sum(p.attempts for p in progress_records)
    total_correct = sum(p.correct_answers for p in progress_records)
    
    # Group by subject
    subject_progress = {}
    for record in progress_records:
        subject = record.subject
        if subject not in subject_progress:
            subject_progress[subject] = {
                'topics': [],
                'average_mastery': 0,
                'total_attempts': 0,
                'weak_areas': [],
                'strong_areas': []
            }
        
        subject_progress[subject]['topics'].append({
            'topic': record.topic,
            'mastery_level': record.mastery_level,
            'attempts': record.attempts,
            'correct_answers': record.correct_answers,
            'last_attempt': record.last_attempt.isoformat() if record.last_attempt else None
        })
        
        subject_progress[subject]['total_attempts'] += record.attempts
        
        if record.weak_areas:
            subject_progress[subject]['weak_areas'].extend(record.weak_areas)
        if record.strong_areas:
            subject_progress[subject]['strong_areas'].extend(record.strong_areas)
    
    # Calculate average mastery per subject
    for subject, data in subject_progress.items():
        topic_masteries = [topic['mastery_level'] for topic in data['topics']]
        data['average_mastery'] = sum(topic_masteries) / len(topic_masteries) if topic_masteries else 0
        data['weak_areas'] = list(set(data['weak_areas']))  # Remove duplicates
        data['strong_areas'] = list(set(data['strong_areas']))
    
    # Generate recommendations
    recommendations = generate_progress_recommendations(progress_records)
    
    return jsonify({
        'overall_progress': {
            'average_mastery': round(overall_mastery, 1),
            'total_practice_attempts': total_attempts,
            'total_correct_answers': total_correct,
            'overall_accuracy': round((total_correct / total_attempts) * 100, 1) if total_attempts > 0 else 0,
            'subjects_practiced': len(subject_progress)
        },
        'subject_progress': subject_progress,
        'recommendations': recommendations,
        'last_updated': max(
            (p.updated_at for p in progress_records if p.updated_at),
            default=datetime.utcnow()
        ).isoformat()
    })

def estimate_question_time(question):
    """Estimate time needed for a question based on type and difficulty"""
    base_time = {
        'multiple_choice': 1.5,
        'true_false': 1.0,
        'short_answer': 3.0,
        'essay': 10.0
    }
    
    difficulty_multiplier = {
        'easy': 0.8,
        'medium': 1.0,
        'hard': 1.5
    }
    
    question_type = question.question_type or 'multiple_choice'
    difficulty = question.difficulty or 'medium'
    
    estimated_time = base_time.get(question_type, 2.0) * difficulty_multiplier.get(difficulty, 1.0)
    
    return round(estimated_time, 1)

def generate_feedback_message(is_correct, difficulty):
    """Generate personalized feedback message"""
    if is_correct:
        if difficulty == 'easy':
            return "Correct! Good job on this foundational concept."
        elif difficulty == 'medium':
            return "Excellent! You're demonstrating solid understanding."
        else:
            return "Outstanding! You've mastered this challenging concept."
    else:
        if difficulty == 'easy':
            return "Not quite right. Review the basic concepts and try similar questions."
        elif difficulty == 'medium':
            return "Incorrect. Consider reviewing the related material and practicing more."
        else:
            return "This was a challenging question. Don't worry - review the explanation and keep practicing."

def update_practice_progress(user_id, feedback):
    """Update student progress based on practice session feedback"""
    topic_performance = {}
    
    # Aggregate performance by topic
    for item in feedback:
        tags = item.get('tags', ['general'])
        is_correct = item.get('is_correct', False)
        
        for tag in tags:
            if tag not in topic_performance:
                topic_performance[tag] = {'correct': 0, 'total': 0}
            
            topic_performance[tag]['total'] += 1
            if is_correct:
                topic_performance[tag]['correct'] += 1
    
    # Update progress records
    for topic, performance in topic_performance.items():
        # Try to find existing progress record
        progress = StudentProgress.query.filter_by(
            user_id=user_id,
            topic=topic
        ).first()
        
        if not progress:
            progress = StudentProgress(
                user_id=user_id,
                subject='Practice',  # Default subject for practice sessions
                topic=topic
            )
            db.session.add(progress)
        
        # Update metrics
        progress.attempts += performance['total']
        progress.correct_answers += performance['correct']
        progress.last_attempt = datetime.utcnow()
        
        # Recalculate mastery level
        accuracy = progress.correct_answers / progress.attempts if progress.attempts > 0 else 0
        progress.mastery_level = accuracy * 100
        
        # Update weak/strong areas
        if accuracy < 0.7:
            if not progress.weak_areas:
                progress.weak_areas = []
            if topic not in progress.weak_areas:
                progress.weak_areas.append(topic)
        elif accuracy > 0.85:
            if not progress.strong_areas:
                progress.strong_areas = []
            if topic not in progress.strong_areas:
                progress.strong_areas.append(topic)
    
    db.session.commit()

def generate_next_practice_steps(user_id, score_percentage, feedback):
    """Generate next steps based on practice performance"""
    next_steps = []
    
    if score_percentage < 50:
        next_steps.append("Focus on reviewing fundamental concepts")
        next_steps.append("Try easier practice questions to build confidence")
        next_steps.append("Consider additional study materials")
    elif score_percentage < 75:
        next_steps.append("Good progress! Continue practicing regularly")
        next_steps.append("Focus on areas where you got questions wrong")
        next_steps.append("Try some medium difficulty questions")
    else:
        next_steps.append("Excellent work! You're ready for more challenges")
        next_steps.append("Try harder questions to further develop skills")
        next_steps.append("Consider helping other students")
    
    # Add specific topic recommendations
    incorrect_topics = set()
    for item in feedback:
        if not item.get('is_correct', False):
            tags = item.get('tags', [])
            incorrect_topics.update(tags)
    
    if incorrect_topics:
        next_steps.append(f"Review these topics: {', '.join(list(incorrect_topics)[:3])}")
    
    return next_steps

def get_performance_level(score_percentage):
    """Get performance level description"""
    if score_percentage >= 90:
        return "Excellent"
    elif score_percentage >= 80:
        return "Good"
    elif score_percentage >= 70:
        return "Satisfactory"
    elif score_percentage >= 60:
        return "Needs Improvement"
    else:
        return "Requires Attention"

def generate_progress_recommendations(progress_records):
    """Generate recommendations based on overall progress"""
    recommendations = []
    
    # Analyze weak areas
    all_weak_areas = []
    for record in progress_records:
        if record.weak_areas:
            all_weak_areas.extend(record.weak_areas)
    
    if all_weak_areas:
        most_common_weak = max(set(all_weak_areas), key=all_weak_areas.count)
        recommendations.append(f"Focus extra attention on: {most_common_weak}")
    
    # Analyze mastery levels
    avg_mastery = sum(r.mastery_level for r in progress_records) / len(progress_records)
    
    if avg_mastery < 60:
        recommendations.append("Schedule more frequent practice sessions")
    elif avg_mastery > 85:
        recommendations.append("You're doing great! Try more challenging material")
    
    # Analyze recent activity
    recent_activity = [r for r in progress_records if r.last_attempt and 
                      (datetime.utcnow() - r.last_attempt).days < 7]
    
    if len(recent_activity) < len(progress_records) / 2:
        recommendations.append("Try to practice more regularly for better retention")
    
    return recommendations if recommendations else ["Keep up the good work with regular practice!"]