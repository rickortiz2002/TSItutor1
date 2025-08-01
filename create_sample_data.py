#!/usr/bin/env python3
"""
Create sample data for FERPA Practice Exam Platform
This script creates a demo tenant, users, exams, and questions for testing
"""

from app import create_app, db
from app.models import Tenant, User, Exam, Question, AnswerChoice
from cryptography.fernet import Fernet
import json

def create_sample_data():
    app = create_app()
    
    with app.app_context():
        print("Creating sample data for FERPA Practice Exam Platform...")
        
        # Create Demo Tenant
        demo_tenant = Tenant(
            name="Demo University",
            domain="demo.university.edu"
        )
        db.session.add(demo_tenant)
        db.session.commit()
        print(f"Created tenant: {demo_tenant.name}")
        
        # Create Admin User  
        admin_user = User(
            email="admin@demo.university.edu",
            tenant_id=demo_tenant.id,
            role="admin"
        )
        admin_user.set_password("admin123")
        admin_user.consent_given = True
        admin_user.consent_date = db.func.now()
        
        # Set encrypted profile
        profile_data = {
            "name": "Admin User",
            "email": "admin@demo.university.edu",
            "auth_provider": "local"
        }
        admin_user.set_profile(profile_data)
        
        db.session.add(admin_user)
        db.session.commit()
        print(f"Created admin user: admin@demo.university.edu / admin123")
        
        # Create Student User
        student_user = User(
            email="student@demo.university.edu", 
            tenant_id=demo_tenant.id,
            role="student"
        )
        student_user.set_password("student123")
        student_user.consent_given = True
        student_user.consent_date = db.func.now()
        
        # Set encrypted profile
        student_profile = {
            "name": "Demo Student",
            "email": "student@demo.university.edu",
            "auth_provider": "local"
        }
        student_user.set_profile(student_profile)
        
        db.session.add(student_user)
        db.session.commit()
        print(f"Created student user: student@demo.university.edu / student123")
        
        # Create Instructor User
        instructor_user = User(
            email="instructor@demo.university.edu",
            tenant_id=demo_tenant.id, 
            role="instructor"
        )
        instructor_user.set_password("instructor123")
        instructor_user.consent_given = True
        instructor_user.consent_date = db.func.now()
        
        # Set encrypted profile
        instructor_profile = {
            "name": "Demo Instructor", 
            "email": "instructor@demo.university.edu",
            "auth_provider": "local"
        }
        instructor_user.set_profile(instructor_profile)
        
        db.session.add(instructor_user)
        db.session.commit()
        print(f"Created instructor user: instructor@demo.university.edu / instructor123")
        
        # Create Sample Exams
        math_exam = Exam(
            tenant_id=demo_tenant.id,
            name="Mathematics Fundamentals Practice",
            description="Practice exam covering basic mathematics concepts including arithmetic, algebra, and geometry",
            subject="Mathematics",
            grade_level="College",
            duration_minutes=60,
            is_active=True,
            is_practice=True,
            passing_score=70.0,
            created_by=admin_user.id
        )
        db.session.add(math_exam)
        db.session.commit()
        print(f"Created exam: {math_exam.name}")
        
        # Create Sample Questions for Math Exam
        questions_data = [
            {
                "content": "What is 15 + 27?",
                "type": "multiple_choice",
                "difficulty": "easy", 
                "points": 1,
                "tags": json.dumps(["arithmetic", "addition"]),
                "choices": [
                    {"content": "42", "is_correct": True, "explanation": "15 + 27 = 42"},
                    {"content": "32", "is_correct": False, "explanation": "Incorrect calculation"},
                    {"content": "52", "is_correct": False, "explanation": "Incorrect calculation"},
                    {"content": "41", "is_correct": False, "explanation": "Incorrect calculation"}
                ]
            },
            {
                "content": "Solve for x: 2x + 5 = 13",
                "type": "multiple_choice", 
                "difficulty": "medium",
                "points": 2,
                "tags": json.dumps(["algebra", "linear_equations"]),
                "choices": [
                    {"content": "x = 4", "is_correct": True, "explanation": "2x + 5 = 13, so 2x = 8, therefore x = 4"},
                    {"content": "x = 9", "is_correct": False, "explanation": "This would give 2(9) + 5 = 23"},
                    {"content": "x = 6", "is_correct": False, "explanation": "This would give 2(6) + 5 = 17"},
                    {"content": "x = 3", "is_correct": False, "explanation": "This would give 2(3) + 5 = 11"}
                ]
            },
            {
                "content": "What is the area of a circle with radius 3?",
                "type": "multiple_choice",
                "difficulty": "medium", 
                "points": 2,
                "tags": json.dumps(["geometry", "circles", "area"]),
                "choices": [
                    {"content": "9π", "is_correct": True, "explanation": "Area = πr² = π(3)² = 9π"},
                    {"content": "6π", "is_correct": False, "explanation": "This would be the circumference formula 2πr"},
                    {"content": "3π", "is_correct": False, "explanation": "Incorrect formula application"},
                    {"content": "12π", "is_correct": False, "explanation": "Incorrect calculation"}
                ]
            },
            {
                "content": "What is the derivative of x²?",
                "type": "multiple_choice",
                "difficulty": "hard",
                "points": 3,
                "tags": json.dumps(["calculus", "derivatives"]),
                "choices": [
                    {"content": "2x", "is_correct": True, "explanation": "Using the power rule: d/dx(x²) = 2x¹ = 2x"},
                    {"content": "x", "is_correct": False, "explanation": "This would be the derivative of ½x²"},
                    {"content": "x²", "is_correct": False, "explanation": "The derivative of x² is not x² itself"},
                    {"content": "2", "is_correct": False, "explanation": "This would be the derivative of 2x"}
                ]
            },
            {
                "content": "If a triangle has sides of length 3, 4, and 5, what type of triangle is it?",
                "type": "multiple_choice",
                "difficulty": "medium",
                "points": 2, 
                "tags": json.dumps(["geometry", "triangles", "pythagorean_theorem"]),
                "choices": [
                    {"content": "Right triangle", "is_correct": True, "explanation": "3² + 4² = 9 + 16 = 25 = 5², so it satisfies the Pythagorean theorem"},
                    {"content": "Equilateral triangle", "is_correct": False, "explanation": "All sides would need to be equal"},
                    {"content": "Isosceles triangle", "is_correct": False, "explanation": "Two sides would need to be equal"},
                    {"content": "Obtuse triangle", "is_correct": False, "explanation": "This is actually a right triangle"}
                ]
            }
        ]
        
        for q_data in questions_data:
            question = Question(
                exam_id=math_exam.id,
                content=q_data["content"],
                question_type=q_data["type"],
                difficulty=q_data["difficulty"],
                points=q_data["points"],
                tags=q_data["tags"],
                is_active=True
            )
            db.session.add(question)
            db.session.commit()
            
            for i, choice_data in enumerate(q_data["choices"]):
                choice = AnswerChoice(
                    question_id=question.id,
                    content=choice_data["content"],
                    is_correct=choice_data["is_correct"],
                    explanation=choice_data.get("explanation"),
                    order_position=i + 1
                )
                db.session.add(choice)
            
            print(f"Created question: {question.content[:50]}...")
        
        db.session.commit()
        
        # Create Science Exam
        science_exam = Exam(
            tenant_id=demo_tenant.id,
            name="General Science Practice",
            description="Practice exam covering basic science concepts in biology, chemistry, and physics",
            subject="Science", 
            grade_level="High School",
            duration_minutes=45,
            is_active=True,
            is_practice=True,
            passing_score=75.0,
            created_by=admin_user.id
        )
        db.session.add(science_exam)
        db.session.commit()
        print(f"Created exam: {science_exam.name}")
        
        # Create Sample Science Questions
        science_questions = [
            {
                "content": "What is the chemical symbol for water?",
                "type": "multiple_choice",
                "difficulty": "easy",
                "points": 1,
                "tags": json.dumps(["chemistry", "molecules"]),
                "choices": [
                    {"content": "H2O", "is_correct": True, "explanation": "Water consists of 2 hydrogen atoms and 1 oxygen atom"},
                    {"content": "CO2", "is_correct": False, "explanation": "This is carbon dioxide"},
                    {"content": "O2", "is_correct": False, "explanation": "This is oxygen gas"},
                    {"content": "H2", "is_correct": False, "explanation": "This is hydrogen gas"}
                ]
            },
            {
                "content": "Which organ in the human body produces insulin?",
                "type": "multiple_choice", 
                "difficulty": "medium",
                "points": 2,
                "tags": json.dumps(["biology", "human_body", "endocrine_system"]),
                "choices": [
                    {"content": "Pancreas", "is_correct": True, "explanation": "The pancreas produces insulin to regulate blood sugar"},
                    {"content": "Liver", "is_correct": False, "explanation": "The liver has many functions but doesn't produce insulin"},
                    {"content": "Kidney", "is_correct": False, "explanation": "Kidneys filter blood but don't produce insulin"},
                    {"content": "Heart", "is_correct": False, "explanation": "The heart pumps blood but doesn't produce insulin"}
                ]
            },
            {
                "content": "What is the speed of light in a vacuum?",
                "type": "multiple_choice",
                "difficulty": "hard",
                "points": 3,
                "tags": json.dumps(["physics", "light", "constants"]),
                "choices": [
                    {"content": "3.0 × 10⁸ m/s", "is_correct": True, "explanation": "The speed of light in vacuum is approximately 299,792,458 m/s"},
                    {"content": "3.0 × 10⁶ m/s", "is_correct": False, "explanation": "This is too slow by a factor of 100"},
                    {"content": "3.0 × 10¹⁰ m/s", "is_correct": False, "explanation": "This is too fast by a factor of 100"},
                    {"content": "1.0 × 10⁸ m/s", "is_correct": False, "explanation": "This is too slow by a factor of 3"}
                ]
            }
        ]
        
        for q_data in science_questions:
            question = Question(
                exam_id=science_exam.id,
                content=q_data["content"],
                question_type=q_data["type"],
                difficulty=q_data["difficulty"],
                points=q_data["points"],
                tags=q_data["tags"],
                is_active=True
            )
            db.session.add(question)
            db.session.commit()
            
            for i, choice_data in enumerate(q_data["choices"]):
                choice = AnswerChoice(
                    question_id=question.id,
                    content=choice_data["content"],
                    is_correct=choice_data["is_correct"], 
                    explanation=choice_data.get("explanation"),
                    order_position=i + 1
                )
                db.session.add(choice)
            
            print(f"Created question: {question.content[:50]}...")
        
        db.session.commit()
        
        print("\n✅ Sample data created successfully!")
        print("\n🔐 Login Credentials:")
        print("Admin: admin@demo.university.edu / admin123")
        print("Instructor: instructor@demo.university.edu / instructor123") 
        print("Student: student@demo.university.edu / student123")
        print("\n🏢 Tenant Domain: demo.university.edu")
        print("\n📚 Sample Exams:")
        print("- Mathematics Fundamentals Practice (5 questions)")
        print("- General Science Practice (3 questions)")
        print("\n🚀 Start the application with: python app.py")
        print("📍 Access at: http://localhost:5000")

if __name__ == "__main__":
    create_sample_data()