from flask import current_app
from sqlalchemy import func, and_, or_
from app import db
from app.models import Question, ExamResult, ItemResult, StudentProgress, AnswerChoice
from collections import Counter, defaultdict
import random
import math
from datetime import datetime, timedelta

class PracticeRecommendationEngine:
    """
    Advanced practice recommendation engine using machine learning-inspired algorithms
    to provide personalized practice questions based on student performance data.
    """
    
    def __init__(self, user_id, tenant_id):
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.min_questions = 5
        self.max_questions = 20
        
    def recommend_practice_questions(self, subject=None, difficulty_preference=None, question_count=15):
        """
        Generate personalized practice questions using multiple recommendation strategies
        """
        # Get student's performance data
        performance_data = self._get_student_performance()
        weak_areas = self._identify_weak_areas(performance_data)
        strong_areas = self._identify_strong_areas(performance_data)
        
        # Generate recommendations using multiple strategies
        recommendations = []
        
        # Strategy 1: Weak area reinforcement (60% of questions)
        weak_area_count = int(question_count * 0.6)
        weak_questions = self._get_weak_area_questions(weak_areas, weak_area_count, subject)
        recommendations.extend(weak_questions)
        
        # Strategy 2: Progressive difficulty (25% of questions)
        progressive_count = int(question_count * 0.25)
        progressive_questions = self._get_progressive_difficulty_questions(
            performance_data, progressive_count, subject
        )
        recommendations.extend(progressive_questions)
        
        # Strategy 3: Review and reinforcement (15% of questions)
        review_count = question_count - len(recommendations)
        review_questions = self._get_review_questions(strong_areas, review_count, subject)
        recommendations.extend(review_questions)
        
        # Remove duplicates and shuffle
        unique_recommendations = self._deduplicate_questions(recommendations)
        random.shuffle(unique_recommendations)
        
        # Limit to requested count
        final_recommendations = unique_recommendations[:question_count]
        
        # Log recommendation generation
        self._log_recommendation_event(len(final_recommendations), weak_areas, strong_areas)
        
        return final_recommendations
    
    def _get_student_performance(self):
        """Get comprehensive student performance data"""
        # Get recent exam results (last 90 days)
        recent_cutoff = datetime.utcnow() - timedelta(days=90)
        
        performance_query = db.session.query(
            ItemResult.question_id,
            Question.tags,
            Question.difficulty,
            Question.subject,
            ItemResult.is_correct,
            ItemResult.points_earned,
            Question.points,
            ExamResult.completed_at
        ).join(
            Question, ItemResult.question_id == Question.id
        ).join(
            ExamResult, ItemResult.exam_result_id == ExamResult.id
        ).filter(
            and_(
                ExamResult.user_id == self.user_id,
                ExamResult.completed_at >= recent_cutoff,
                Question.exam.has(tenant_id=self.tenant_id)
            )
        ).all()
        
        return performance_query
    
    def _identify_weak_areas(self, performance_data):
        """Identify areas where student needs improvement"""
        topic_performance = defaultdict(lambda: {'correct': 0, 'total': 0, 'recent_trend': []})
        
        for result in performance_data:
            tags = result.tags or ['general']
            for tag in tags:
                topic_performance[tag]['total'] += 1
                if result.is_correct:
                    topic_performance[tag]['correct'] += 1
                
                # Track trend (more recent results weighted higher)
                days_ago = (datetime.utcnow() - result.completed_at).days
                weight = max(0.1, 1 - (days_ago / 90))  # Decay over 90 days
                topic_performance[tag]['recent_trend'].append(
                    (result.is_correct, weight)
                )
        
        weak_areas = []
        for topic, performance in topic_performance.items():
            if performance['total'] < 3:  # Not enough data
                continue
                
            accuracy = performance['correct'] / performance['total']
            
            # Calculate weighted recent trend
            if performance['recent_trend']:
                weighted_correct = sum(correct * weight for correct, weight in performance['recent_trend'])
                weighted_total = sum(weight for _, weight in performance['recent_trend'])
                recent_accuracy = weighted_correct / weighted_total if weighted_total > 0 else 0
            else:
                recent_accuracy = accuracy
            
            # Consider area weak if accuracy < 70% or declining trend
            if accuracy < 0.7 or recent_accuracy < accuracy - 0.1:
                weak_areas.append({
                    'topic': topic,
                    'accuracy': accuracy,
                    'recent_accuracy': recent_accuracy,
                    'priority': (0.7 - accuracy) + max(0, accuracy - recent_accuracy)
                })
        
        # Sort by priority (most critical first)
        weak_areas.sort(key=lambda x: x['priority'], reverse=True)
        return weak_areas
    
    def _identify_strong_areas(self, performance_data):
        """Identify areas where student excels"""
        topic_performance = defaultdict(lambda: {'correct': 0, 'total': 0})
        
        for result in performance_data:
            tags = result.tags or ['general']
            for tag in tags:
                topic_performance[tag]['total'] += 1
                if result.is_correct:
                    topic_performance[tag]['correct'] += 1
        
        strong_areas = []
        for topic, performance in topic_performance.items():
            if performance['total'] >= 3:  # Minimum attempts
                accuracy = performance['correct'] / performance['total']
                if accuracy >= 0.85:
                    strong_areas.append({
                        'topic': topic,
                        'accuracy': accuracy,
                        'mastery_level': min(100, accuracy * 100 + 10)
                    })
        
        return strong_areas
    
    def _get_weak_area_questions(self, weak_areas, count, subject_filter):
        """Get questions targeting weak areas"""
        if not weak_areas:
            return []
        
        questions = []
        questions_per_area = max(1, count // len(weak_areas))
        
        for weak_area in weak_areas[:min(len(weak_areas), count)]:
            topic = weak_area['topic']
            
            # Get questions for this weak area
            query = Question.query.filter(
                and_(
                    Question.tags.any(topic),
                    Question.is_active == True,
                    Question.exam.has(tenant_id=self.tenant_id)
                )
            )
            
            if subject_filter:
                query = query.filter(Question.exam.has(subject=subject_filter))
            
            # Prefer easier questions for weak areas
            topic_questions = query.filter(
                Question.difficulty.in_(['easy', 'medium'])
            ).order_by(func.random()).limit(questions_per_area).all()
            
            # If not enough easy/medium, include some hard questions
            if len(topic_questions) < questions_per_area:
                additional_questions = query.filter(
                    Question.difficulty == 'hard'
                ).order_by(func.random()).limit(
                    questions_per_area - len(topic_questions)
                ).all()
                topic_questions.extend(additional_questions)
            
            questions.extend(topic_questions)
        
        return questions
    
    def _get_progressive_difficulty_questions(self, performance_data, count, subject_filter):
        """Get questions with progressive difficulty based on student's current level"""
        if not performance_data:
            return []
        
        # Calculate overall performance level
        total_correct = sum(1 for result in performance_data if result.is_correct)
        total_attempts = len(performance_data)
        
        if total_attempts == 0:
            overall_accuracy = 0.5  # Default for new students
        else:
            overall_accuracy = total_correct / total_attempts
        
        # Determine appropriate difficulty distribution
        if overall_accuracy < 0.5:
            # Beginner: mostly easy questions
            easy_count = int(count * 0.7)
            medium_count = int(count * 0.3)
            hard_count = 0
        elif overall_accuracy < 0.75:
            # Intermediate: balanced with more medium
            easy_count = int(count * 0.3)
            medium_count = int(count * 0.5)
            hard_count = int(count * 0.2)
        else:
            # Advanced: more challenging questions
            easy_count = int(count * 0.1)
            medium_count = int(count * 0.4)
            hard_count = int(count * 0.5)
        
        questions = []
        
        # Get questions for each difficulty level
        base_query = Question.query.filter(
            and_(
                Question.is_active == True,
                Question.exam.has(tenant_id=self.tenant_id)
            )
        )
        
        if subject_filter:
            base_query = base_query.filter(Question.exam.has(subject=subject_filter))
        
        # Easy questions
        if easy_count > 0:
            easy_questions = base_query.filter(
                Question.difficulty == 'easy'
            ).order_by(func.random()).limit(easy_count).all()
            questions.extend(easy_questions)
        
        # Medium questions
        if medium_count > 0:
            medium_questions = base_query.filter(
                Question.difficulty == 'medium'
            ).order_by(func.random()).limit(medium_count).all()
            questions.extend(medium_questions)
        
        # Hard questions
        if hard_count > 0:
            hard_questions = base_query.filter(
                Question.difficulty == 'hard'
            ).order_by(func.random()).limit(hard_count).all()
            questions.extend(hard_questions)
        
        return questions
    
    def _get_review_questions(self, strong_areas, count, subject_filter):
        """Get review questions from strong areas to maintain proficiency"""
        if not strong_areas or count <= 0:
            return []
        
        questions = []
        questions_per_area = max(1, count // len(strong_areas))
        
        for strong_area in strong_areas[:min(len(strong_areas), count)]:
            topic = strong_area['topic']
            
            query = Question.query.filter(
                and_(
                    Question.tags.any(topic),
                    Question.is_active == True,
                    Question.exam.has(tenant_id=self.tenant_id)
                )
            )
            
            if subject_filter:
                query = query.filter(Question.exam.has(subject=subject_filter))
            
            # For strong areas, include more challenging questions
            topic_questions = query.order_by(func.random()).limit(questions_per_area).all()
            questions.extend(topic_questions)
        
        return questions
    
    def _deduplicate_questions(self, questions):
        """Remove duplicate questions from recommendations"""
        seen_ids = set()
        unique_questions = []
        
        for question in questions:
            if question.id not in seen_ids:
                seen_ids.add(question.id)
                unique_questions.append(question)
        
        return unique_questions
    
    def _log_recommendation_event(self, question_count, weak_areas, strong_areas):
        """Log recommendation generation for analytics"""
        from app.auth.utils import create_audit_trail
        
        create_audit_trail(
            self.user_id,
            'practice_recommendations_generated',
            'practice_engine',
            details={
                'question_count': question_count,
                'weak_areas_count': len(weak_areas),
                'strong_areas_count': len(strong_areas),
                'weak_areas': [area['topic'] for area in weak_areas[:5]],  # Top 5
                'timestamp': datetime.utcnow().isoformat()
            }
        )

def calculate_question_difficulty(question_id):
    """Calculate actual difficulty based on student performance"""
    # Get all attempts for this question
    attempts = db.session.query(ItemResult).filter(
        ItemResult.question_id == question_id
    ).all()
    
    if len(attempts) < 10:  # Not enough data
        return None
    
    correct_count = sum(1 for attempt in attempts if attempt.is_correct)
    total_count = len(attempts)
    success_rate = correct_count / total_count
    
    # Map success rate to difficulty
    if success_rate > 0.8:
        return 'easy'
    elif success_rate > 0.5:
        return 'medium'
    else:
        return 'hard'

def calculate_item_discrimination(question_id):
    """Calculate item discrimination index"""
    # Get results for this question
    results = db.session.query(
        ItemResult.is_correct,
        ExamResult.score
    ).join(
        ExamResult, ItemResult.exam_result_id == ExamResult.id
    ).filter(
        ItemResult.question_id == question_id
    ).all()
    
    if len(results) < 20:  # Not enough data
        return None
    
    # Sort by overall exam score
    results.sort(key=lambda x: x.score, reverse=True)
    
    # Take top and bottom 27% (standard for discrimination analysis)
    n = len(results)
    top_group_size = int(n * 0.27)
    bottom_group_size = int(n * 0.27)
    
    top_group = results[:top_group_size]
    bottom_group = results[-bottom_group_size:]
    
    # Calculate proportion correct in each group
    top_correct = sum(1 for result in top_group if result.is_correct) / len(top_group)
    bottom_correct = sum(1 for result in bottom_group if result.is_correct) / len(bottom_group)
    
    # Discrimination index = difference between proportions
    discrimination = top_correct - bottom_correct
    
    return discrimination

def generate_adaptive_practice_set(user_id, tenant_id, target_difficulty='medium', question_count=10):
    """Generate an adaptive practice set that adjusts difficulty based on performance"""
    engine = PracticeRecommendationEngine(user_id, tenant_id)
    
    # Get initial recommendations
    questions = engine.recommend_practice_questions(
        question_count=question_count * 2  # Get more to allow for adaptation
    )
    
    if not questions:
        return []
    
    # Simulate adaptive selection (in a real implementation, this would happen during the exam)
    adaptive_questions = []
    current_difficulty = target_difficulty
    
    for i, question in enumerate(questions):
        if len(adaptive_questions) >= question_count:
            break
            
        # For adaptive practice, adjust difficulty based on previous performance
        if i > 0 and i % 3 == 0:  # Every 3 questions, reassess
            recent_performance = adaptive_questions[-3:]
            # This would be implemented based on actual responses in a real scenario
            # For now, we'll use the original difficulty
        
        adaptive_questions.append(question)
    
    return adaptive_questions

def analyze_learning_path(user_id, subject=None):
    """Analyze student's learning path and suggest next steps"""
    # Get student progress
    progress_query = StudentProgress.query.filter(
        StudentProgress.user_id == user_id
    )
    
    if subject:
        progress_query = progress_query.filter(StudentProgress.subject == subject)
    
    progress_records = progress_query.all()
    
    if not progress_records:
        return {
            'status': 'beginner',
            'recommendations': ['Start with basic practice exams'],
            'focus_areas': [],
            'next_steps': ['Complete diagnostic assessment']
        }
    
    # Analyze mastery levels
    mastery_levels = {record.topic: record.mastery_level for record in progress_records}
    avg_mastery = sum(mastery_levels.values()) / len(mastery_levels)
    
    # Identify learning status
    if avg_mastery < 50:
        status = 'beginner'
    elif avg_mastery < 75:
        status = 'intermediate'
    else:
        status = 'advanced'
    
    # Generate recommendations
    weak_topics = [record.topic for record in progress_records if record.mastery_level < 70]
    strong_topics = [record.topic for record in progress_records if record.mastery_level > 85]
    
    recommendations = []
    if weak_topics:
        recommendations.append(f"Focus on improving: {', '.join(weak_topics[:3])}")
    if strong_topics:
        recommendations.append(f"Continue practicing: {', '.join(strong_topics[:2])}")
    if avg_mastery > 80:
        recommendations.append("Consider taking advanced practice exams")
    
    return {
        'status': status,
        'overall_mastery': round(avg_mastery, 1),
        'recommendations': recommendations,
        'focus_areas': weak_topics,
        'strong_areas': strong_topics,
        'next_steps': generate_next_steps(status, weak_topics, strong_topics)
    }

def generate_next_steps(status, weak_topics, strong_topics):
    """Generate personalized next steps for the student"""
    next_steps = []
    
    if status == 'beginner':
        next_steps = [
            'Complete diagnostic assessment',
            'Start with foundational topics',
            'Take at least 3 practice exams per week'
        ]
    elif status == 'intermediate':
        next_steps = [
            'Focus on weak areas identified',
            'Increase practice frequency',
            'Try mixed-topic practice sessions'
        ]
    else:  # advanced
        next_steps = [
            'Take challenging practice exams',
            'Help other students (peer tutoring)',
            'Focus on speed and accuracy'
        ]
    
    if weak_topics:
        next_steps.insert(0, f"Prioritize studying: {weak_topics[0]}")
    
    return next_steps