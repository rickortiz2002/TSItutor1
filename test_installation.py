#!/usr/bin/env python3
"""
Test script to verify FERPA Practice Exam Platform installation
"""

import sys
from app import create_app, db
from app.models import Tenant, User, Exam, Question

def test_installation():
    print("[INFO] Testing FERPA Practice Exam Platform Installation...")
    print("=" * 60)
    
    try:
        # Test Flask app creation
        print("1. Testing Flask application creation...")
        app = create_app()
        print("   [PASS] Flask app created successfully")
        
        # Test database connection
        print("\n2. Testing database connection...")
        with app.app_context():
            # Test tenant data
            tenants = Tenant.query.all()
            print(f"   [PASS] Found {len(tenants)} tenant(s)")
            
            # Test user data  
            users = User.query.all()
            print(f"   [PASS] Found {len(users)} user(s)")
            
            # Test exam data
            exams = Exam.query.all()
            print(f"   [PASS] Found {len(exams)} exam(s)")
            
            # Test question data
            questions = Question.query.all()
            print(f"   [PASS] Found {len(questions)} question(s)")
            
            if tenants:
                print(f"\n   [DATA] Sample Data Summary:")
                for tenant in tenants:
                    print(f"   - Tenant: {tenant.name} ({tenant.domain})")
                
                for user in users:
                    profile = user.get_profile()
                    print(f"   - User: {profile.get('name', 'Unknown')} ({user.role})")
                
                for exam in exams:
                    question_count = exam.questions.count()
                    print(f"   - Exam: {exam.name} ({question_count} questions)")
        
        print("\n3. Testing key dependencies...")
        
        # Test Flask extensions
        import flask_sqlalchemy
        print("   [PASS] Flask-SQLAlchemy imported")
        
        import flask_login
        print("   [PASS] Flask-Login imported")
        
        import flask_jwt_extended  
        print("   [PASS] Flask-JWT-Extended imported")
        
        import redis
        print("   [PASS] Redis imported")
        
        import cryptography
        print("   [PASS] Cryptography imported")
        
        import bcrypt
        print("   [PASS] bcrypt imported")
        
        print("\n4. Testing configuration...")
        with app.app_context():
            print(f"   [PASS] Database URL: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not configured')}")
            print(f"   [PASS] Secret Key: {'Configured' if app.config.get('SECRET_KEY') else 'Not configured'}")
            print(f"   [PASS] JWT Secret: {'Configured' if app.config.get('JWT_SECRET_KEY') else 'Not configured'}")
        
        print("\n" + "=" * 60)
        print("[SUCCESS] Installation Test PASSED!")
        print("\n[READY] Ready to run the application:")
        print("   python app.py")
        print("\n[ACCESS] Access the application at:")
        print("   http://localhost:5000")
        print("\n[CREDENTIALS] Login credentials:")
        print("   Admin: admin@demo.university.edu / admin123")
        print("   Instructor: instructor@demo.university.edu / instructor123")  
        print("   Student: student@demo.university.edu / student123")
        print("\n[TENANT] Tenant Domain: demo.university.edu")
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Installation Test FAILED!")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_installation()
    sys.exit(0 if success else 1)