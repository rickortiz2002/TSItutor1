from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.dialects.postgresql import ARRAY, JSON
from sqlalchemy import Text
from cryptography.fernet import Fernet
import bcrypt
import hashlib
import os
from app import db

class Tenant(db.Model):
    __tablename__ = 'tenants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)
    domain = db.Column(db.String(128), nullable=False, unique=True)
    encryption_key = db.Column(db.LargeBinary, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    users = db.relationship('User', backref='tenant', lazy='dynamic')
    exams = db.relationship('Exam', backref='tenant', lazy='dynamic')
    audit_logs = db.relationship('AuditLog', backref='tenant', lazy='dynamic')
    
    def __init__(self, name, domain):
        self.name = name
        self.domain = domain
        self.encryption_key = Fernet.generate_key()
    
    def get_cipher(self):
        return Fernet(self.encryption_key)
    
    def encrypt_data(self, data):
        cipher = self.get_cipher()
        return cipher.encrypt(data.encode() if isinstance(data, str) else data)
    
    def decrypt_data(self, encrypted_data):
        cipher = self.get_cipher()
        return cipher.decrypt(encrypted_data).decode()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)
    email_hash = db.Column(db.String(128), nullable=False, unique=True)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(32), nullable=False, default='student')
    encrypted_profile = db.Column(db.LargeBinary)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    failed_login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)
    consent_given = db.Column(db.Boolean, default=False)
    consent_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    exam_results = db.relationship('ExamResult', backref='user', lazy='dynamic')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic')
    
    def __init__(self, email, tenant_id, role='student'):
        self.email_hash = self._hash_email(email)
        self.tenant_id = tenant_id
        self.role = role
    
    def _hash_email(self, email):
        return hashlib.sha256(email.lower().encode()).hexdigest()
    
    def set_password(self, password):
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def check_password(self, password):
        if not self.password_hash:
            return False
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def set_profile(self, profile_data):
        if self.tenant:
            encrypted_data = self.tenant.encrypt_data(str(profile_data))
            self.encrypted_profile = encrypted_data
    
    def get_profile(self):
        if self.encrypted_profile and self.tenant:
            return eval(self.tenant.decrypt_data(self.encrypted_profile))
        return {}
    
    def is_locked(self):
        return self.locked_until and self.locked_until > datetime.utcnow()
    
    def lock_account(self, duration_minutes=30):
        self.locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
        self.failed_login_attempts = 0
    
    def record_failed_login(self):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.lock_account()

class Exam(db.Model):
    __tablename__ = 'exams'
    
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    subject = db.Column(db.String(64))
    grade_level = db.Column(db.String(32))
    duration_minutes = db.Column(db.Integer, default=60)
    is_active = db.Column(db.Boolean, default=True)
    is_practice = db.Column(db.Boolean, default=True)
    passing_score = db.Column(db.Float, default=70.0)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    questions = db.relationship('Question', backref='exam', lazy='dynamic', cascade='all, delete-orphan')
    exam_results = db.relationship('ExamResult', backref='exam', lazy='dynamic')

class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(32), nullable=False, default='multiple_choice')
    difficulty = db.Column(db.String(16), default='medium')
    points = db.Column(db.Integer, default=1)
    tags = db.Column(Text)  # Store as JSON string for SQLite compatibility
    question_metadata = db.Column(JSON)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    answer_choices = db.relationship('AnswerChoice', backref='question', lazy='dynamic', cascade='all, delete-orphan')
    item_results = db.relationship('ItemResult', backref='question', lazy='dynamic')

class AnswerChoice(db.Model):
    __tablename__ = 'answer_choices'
    
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    explanation = db.Column(db.Text)
    order_position = db.Column(db.Integer, default=0)

class ExamResult(db.Model):
    __tablename__ = 'exam_results'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    score = db.Column(db.Float, nullable=False)
    total_points = db.Column(db.Integer, nullable=False)
    earned_points = db.Column(db.Integer, nullable=False)
    time_taken = db.Column(db.Integer)
    passed = db.Column(db.Boolean)
    started_at = db.Column(db.DateTime, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    item_results = db.relationship('ItemResult', backref='exam_result', lazy='dynamic', cascade='all, delete-orphan')

class ItemResult(db.Model):
    __tablename__ = 'item_results'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_result_id = db.Column(db.Integer, db.ForeignKey('exam_results.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    selected_answer_id = db.Column(db.Integer, db.ForeignKey('answer_choices.id'))
    is_correct = db.Column(db.Boolean, nullable=False)
    points_earned = db.Column(db.Integer, default=0)
    time_spent = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StudentProgress(db.Model):
    __tablename__ = 'student_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(64), nullable=False)
    topic = db.Column(db.String(128), nullable=False)
    mastery_level = db.Column(db.Float, default=0.0)
    attempts = db.Column(db.Integer, default=0)
    correct_answers = db.Column(db.Integer, default=0)
    last_attempt = db.Column(db.DateTime)
    weak_areas = db.Column(Text)  # Store as JSON string for SQLite compatibility
    strong_areas = db.Column(Text)  # Store as JSON string for SQLite compatibility
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(128), nullable=False)
    resource_type = db.Column(db.String(64))
    resource_id = db.Column(db.Integer)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(256))
    details = db.Column(JSON)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class DataRetention(db.Model):
    __tablename__ = 'data_retention'
    
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey('tenants.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_type = db.Column(db.String(64), nullable=False)
    retention_date = db.Column(db.DateTime, nullable=False)
    deletion_scheduled = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ConsentRecord(db.Model):
    __tablename__ = 'consent_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    consent_type = db.Column(db.String(64), nullable=False)
    consent_given = db.Column(db.Boolean, nullable=False)
    consent_text = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)