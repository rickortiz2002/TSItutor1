-- Database initialization script for FERPA Practice Exam Platform
-- This script sets up the initial database structure and default data

-- Enable necessary PostgreSQL extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create initial tenant (example institution)
INSERT INTO tenants (name, domain, encryption_key, is_active, created_at, updated_at)
VALUES (
    'Demo University',
    'demo.university.edu',
    decode(encode(gen_random_bytes(32), 'base64'), 'base64'),
    true,
    NOW(),
    NOW()
) ON CONFLICT (domain) DO NOTHING;

-- Create default admin user
-- Note: In production, this should be done through proper admin setup process
DO $$
DECLARE
    tenant_id_var INTEGER;
    admin_email_hash VARCHAR(128);
BEGIN
    -- Get the tenant ID
    SELECT id INTO tenant_id_var FROM tenants WHERE domain = 'demo.university.edu' LIMIT 1;
    
    -- Hash the admin email
    admin_email_hash := encode(digest('admin@demo.university.edu', 'sha256'), 'hex');
    
    -- Insert admin user if not exists
    INSERT INTO users (
        tenant_id,
        email_hash,
        password_hash,
        role,
        is_active,
        consent_given,
        consent_date,
        created_at,
        updated_at
    )
    VALUES (
        tenant_id_var,
        admin_email_hash,
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeVMstdMWT9/FbC2.',  -- password: admin123
        'admin',
        true,
        true,
        NOW(),
        NOW(),
        NOW()
    ) ON CONFLICT (email_hash) DO NOTHING;
END $$;

-- Create sample subjects and exams
DO $$
DECLARE
    tenant_id_var INTEGER;
    admin_user_id INTEGER;
    exam_id_var INTEGER;
    question_id_var INTEGER;
BEGIN
    -- Get IDs
    SELECT id INTO tenant_id_var FROM tenants WHERE domain = 'demo.university.edu' LIMIT 1;
    SELECT id INTO admin_user_id FROM users WHERE role = 'admin' AND tenant_id = tenant_id_var LIMIT 1;
    
    -- Create sample exam
    INSERT INTO exams (
        tenant_id,
        name,
        description,
        subject,
        grade_level,
        duration_minutes,
        is_active,
        is_practice,
        passing_score,
        created_by,
        created_at,
        updated_at
    )
    VALUES (
        tenant_id_var,
        'Mathematics Fundamentals Practice',
        'Basic mathematics concepts for college-level students',
        'Mathematics',
        'College',
        60,
        true,
        true,
        70.0,
        admin_user_id,
        NOW(),
        NOW()
    ) RETURNING id INTO exam_id_var;
    
    -- Create sample questions
    INSERT INTO questions (
        exam_id,
        content,
        question_type,
        difficulty,
        points,
        tags,
        is_active,
        created_at
    )
    VALUES 
    (
        exam_id_var,
        'What is 15 + 27?',
        'multiple_choice',
        'easy',
        1,
        ARRAY['arithmetic', 'addition'],
        true,
        NOW()
    ),
    (
        exam_id_var,
        'Solve for x: 2x + 5 = 13',
        'multiple_choice',
        'medium',
        2,
        ARRAY['algebra', 'linear_equations'],
        true,
        NOW()
    ),
    (
        exam_id_var,
        'What is the derivative of x²?',
        'multiple_choice',
        'hard',
        3,
        ARRAY['calculus', 'derivatives'],
        true,
        NOW()
    );
    
    -- Add answer choices for first question
    SELECT id INTO question_id_var FROM questions WHERE content = 'What is 15 + 27?' LIMIT 1;
    INSERT INTO answer_choices (question_id, content, is_correct, order_position)
    VALUES 
    (question_id_var, '42', true, 1),
    (question_id_var, '32', false, 2),
    (question_id_var, '52', false, 3),
    (question_id_var, '41', false, 4);
    
    -- Add answer choices for second question
    SELECT id INTO question_id_var FROM questions WHERE content = 'Solve for x: 2x + 5 = 13' LIMIT 1;
    INSERT INTO answer_choices (question_id, content, is_correct, explanation, order_position)
    VALUES 
    (question_id_var, 'x = 4', true, '2x + 5 = 13, so 2x = 8, therefore x = 4', 1),
    (question_id_var, 'x = 9', false, 'Incorrect: This would give 2(9) + 5 = 23', 2),
    (question_id_var, 'x = 6', false, 'Incorrect: This would give 2(6) + 5 = 17', 3),
    (question_id_var, 'x = 3', false, 'Incorrect: This would give 2(3) + 5 = 11', 4);
    
    -- Add answer choices for third question
    SELECT id INTO question_id_var FROM questions WHERE content = 'What is the derivative of x²?' LIMIT 1;
    INSERT INTO answer_choices (question_id, content, is_correct, explanation, order_position)
    VALUES 
    (question_id_var, '2x', true, 'Using the power rule: d/dx(x²) = 2x¹ = 2x', 1),
    (question_id_var, 'x', false, 'Incorrect: This would be the derivative of ½x²', 2),
    (question_id_var, 'x²', false, 'Incorrect: The derivative of x² is not x² itself', 3),
    (question_id_var, '2', false, 'Incorrect: This would be the derivative of 2x', 4);
    
END $$;

-- Create database indexes for performance
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_tenant_id ON users(tenant_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_email_hash ON users(email_hash);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_role ON users(role);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exams_tenant_id ON exams(tenant_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exams_subject ON exams(subject);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exams_active ON exams(is_active);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_questions_exam_id ON questions(exam_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_questions_active ON questions(is_active);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_questions_difficulty ON questions(difficulty);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exam_results_user_id ON exam_results(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exam_results_exam_id ON exam_results(exam_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_exam_results_completed_at ON exam_results(completed_at);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_item_results_exam_result_id ON item_results(exam_result_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_item_results_question_id ON item_results(question_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_audit_logs_tenant_id ON audit_logs(tenant_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_student_progress_user_id ON student_progress(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_student_progress_subject ON student_progress(subject);

-- Enable row level security (RLS) for multi-tenancy
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE exams ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- Create RLS policies (these would be managed by the application in production)
-- For demonstration purposes only

-- Display success message
SELECT 'Database initialization completed successfully!' as message;