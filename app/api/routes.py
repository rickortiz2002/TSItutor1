from flask import jsonify
from . import bp
from . import analytics, practice

@bp.route('/')
def api_index():
    """API endpoint index"""
    return jsonify({
        'message': 'FERPA Practice Exam Platform API',
        'version': '1.0.0',
        'endpoints': {
            'analytics': {
                'dashboard': '/api/analytics/dashboard',
                'question_analytics': '/api/analytics/question/<question_id>',
                'export': '/api/analytics/export'
            },
            'practice': {
                'recommendations': '/api/practice/recommendations',
                'adaptive': '/api/practice/adaptive',
                'submit': '/api/practice/submit',
                'progress': '/api/practice/progress'
            }
        },
        'authentication': 'JWT Bearer token required',
        'documentation': '/api/docs'
    })

@bp.route('/docs')
def api_documentation():
    """API documentation"""
    return jsonify({
        'title': 'FERPA Practice Exam Platform API Documentation',
        'description': 'RESTful API for managing practice exams, analytics, and student progress',
        'base_url': '/api',
        'authentication': {
            'type': 'JWT Bearer',
            'header': 'Authorization: Bearer <token>',
            'obtain_token': '/auth/login'
        },
        'endpoints': {
            'GET /analytics/dashboard': {
                'description': 'Get analytics dashboard data',
                'parameters': {
                    'days': 'Number of days to look back (default: 30)'
                },
                'response': 'Dashboard metrics and charts data',
                'permissions': 'student, instructor, admin'
            },
            'GET /analytics/question/<id>': {
                'description': 'Get detailed analytics for a specific question',
                'parameters': {
                    'id': 'Question ID (path parameter)'
                },
                'response': 'Question performance statistics',
                'permissions': 'instructor, admin'
            },
            'GET /analytics/export': {
                'description': 'Export analytics data',
                'parameters': {
                    'format': 'Export format (json, csv)',
                    'type': 'Data type (summary, student_performance, exam_results, question_analytics)'
                },
                'response': 'Exported data in requested format',
                'permissions': 'instructor, admin'
            },
            'GET /practice/recommendations': {
                'description': 'Get personalized practice question recommendations',
                'parameters': {
                    'subject': 'Subject filter (optional)',
                    'difficulty': 'Difficulty preference (easy, medium, hard)',
                    'count': 'Number of questions (5-50, default: 15)'
                },
                'response': 'Recommended practice questions with learning path',
                'permissions': 'student'
            },
            'GET /practice/adaptive': {
                'description': 'Get adaptive practice set',
                'parameters': {
                    'difficulty': 'Target difficulty (easy, medium, hard)',
                    'count': 'Number of questions (5-25, default: 10)'
                },
                'response': 'Adaptive question set with instructions',
                'permissions': 'student'
            },
            'POST /practice/submit': {
                'description': 'Submit practice answers and get feedback',
                'body': {
                    'answers': 'Array of answer objects',
                    'session_type': 'Session type (practice, adaptive)'
                },
                'response': 'Detailed feedback and performance analysis',
                'permissions': 'student'
            },
            'GET /practice/progress': {
                'description': 'Get student practice progress',
                'response': 'Comprehensive progress data and recommendations',
                'permissions': 'student'
            }
        },
        'data_models': {
            'Answer': {
                'question_id': 'integer',
                'selected_answer_id': 'integer (nullable)',
                'time_spent': 'integer (seconds)'
            },
            'Question': {
                'id': 'integer',
                'content': 'string',
                'type': 'string',
                'difficulty': 'string',
                'points': 'integer',
                'tags': 'array of strings',
                'answer_choices': 'array of AnswerChoice objects'
            },
            'AnswerChoice': {
                'id': 'integer',
                'content': 'string',
                'order_position': 'integer'
            }
        },
        'error_codes': {
            '400': 'Bad Request - Invalid parameters',
            '401': 'Unauthorized - Invalid or missing JWT token',
            '403': 'Forbidden - Insufficient permissions or FERPA compliance issue',
            '404': 'Not Found - Resource not found',
            '429': 'Too Many Requests - Rate limit exceeded',
            '500': 'Internal Server Error - Server error'
        },
        'rate_limits': {
            'practice_recommendations': '10 requests per minute',
            'practice_submissions': '5 requests per minute',
            'analytics_exports': '2 requests per minute'
        },
        'compliance': {
            'ferpa': 'All endpoints comply with FERPA regulations',
            'data_encryption': 'PII is encrypted at rest and in transit',
            'audit_logging': 'All API calls are logged for audit purposes',
            'tenant_isolation': 'Strict multi-tenant data isolation enforced'
        }
    })