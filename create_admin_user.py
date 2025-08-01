#!/usr/bin/env python3
"""
Create Admin User for FERPA Practice Exam Platform
"""

import os
import sys
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.abspath('.'))

from app import create_app, db
from app.models import Tenant, User

def create_admin_user():
    """Create an admin user for testing"""
    
    app = create_app()
    with app.app_context():
        # Get the demo tenant
        tenant = Tenant.query.filter_by(domain='demo.university.edu').first()
        if not tenant:
            print("Demo tenant not found!")
            return
        
        # Check if admin already exists
        admin_email = 'admin@demo.university.edu'
        existing_admin = User.query.filter_by(
            email_hash=User._hash_email(User, admin_email),
            tenant_id=tenant.id
        ).first()
        
        if existing_admin:
            print(f"Admin user already exists with ID: {existing_admin.id}")
            # Update to admin role if not already
            if existing_admin.role != 'admin':
                existing_admin.role = 'admin'
                db.session.commit()
                print("Updated existing user to admin role")
            return
        
        # Create admin user
        admin = User(email=admin_email, tenant_id=tenant.id, role='admin')
        admin.set_password('admin123')  # Simple password for testing
        admin.set_profile({
            'name': 'System Administrator',
            'email': admin_email
        })
        admin.consent_given = True
        admin.consent_date = datetime.utcnow()
        admin.is_active = True
        
        db.session.add(admin)
        db.session.commit()
        
        print("✅ Created admin user successfully!")
        print(f"   Email: {admin_email}")
        print(f"   Password: admin123")
        print(f"   Institution Domain: {tenant.domain}")
        print(f"   User ID: {admin.id}")
        print(f"   Role: {admin.role}")

if __name__ == '__main__':
    create_admin_user()