-- ==============================================================================
-- LearnPath AI - Database Schema (SQLite)
-- Architecture for Personalized Learning Path Recommendation System
-- ==============================================================================

PRAGMA foreign_keys = ON;

-- 1. Students / Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Student Profiles Table
CREATE TABLE IF NOT EXISTS student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    university TEXT DEFAULT 'National Institute of Technology',
    major TEXT DEFAULT 'Computer Science & Engineering',
    academic_year TEXT DEFAULT '4th Year (Senior Term)',
    gpa TEXT DEFAULT '3.82 / 4.0',
    expected_graduation TEXT DEFAULT 'May 2027',
    key_coursework TEXT DEFAULT 'Data Structures & Algorithms, Linear Algebra, Operating Systems, Database Management Systems',
    technical_skills TEXT DEFAULT 'Python, SQL, C++, Pandas, Scikit-Learn',
    learning_pace TEXT DEFAULT '10 - 15 hours / week (Recommended Academic Pace)',
    learning_modality TEXT DEFAULT 'Project-First (Hands-on Repositories & Labs)',
    target_industry TEXT DEFAULT 'Autonomous Systems, Healthcare AI, Enterprise Analytics',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. Selected Careers Table
CREATE TABLE IF NOT EXISTS selected_careers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    career_title TEXT NOT NULL,
    match_affinity INTEGER DEFAULT 85,
    target_deadline TEXT DEFAULT 'May 2027',
    is_active INTEGER DEFAULT 1,
    selected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 4. Skill Assessments Table
CREATE TABLE IF NOT EXISTS skill_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    career_path TEXT NOT NULL,
    score INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    summary TEXT,
    domain_scores TEXT, -- Stored as JSON string
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5. Learning Roadmaps Table
CREATE TABLE IF NOT EXISTS learning_roadmaps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    career_title TEXT NOT NULL,
    overall_progress INTEGER DEFAULT 0,
    total_milestones INTEGER DEFAULT 0,
    completed_milestones INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 6. Roadmap Topics Table
CREATE TABLE IF NOT EXISTS roadmap_topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roadmap_id INTEGER NOT NULL,
    phase_number INTEGER NOT NULL,
    phase_title TEXT NOT NULL,
    phase_weeks TEXT NOT NULL,
    topic_title TEXT NOT NULL,
    topic_description TEXT,
    milestone_type TEXT DEFAULT 'lab', -- 'lecture', 'quiz', 'lab', 'capstone'
    estimated_hours REAL DEFAULT 3.0,
    priority TEXT DEFAULT 'Medium', -- 'Low', 'Medium', 'High', 'Critical'
    is_bypassed INTEGER DEFAULT 0,
    order_index INTEGER DEFAULT 0,
    skill_category TEXT DEFAULT 'General',
    prerequisite_info TEXT DEFAULT 'None',
    resource_url TEXT DEFAULT 'https://docs.python.org/3/',
    youtube_url TEXT DEFAULT '',
    FOREIGN KEY (roadmap_id) REFERENCES learning_roadmaps(id) ON DELETE CASCADE
);

-- 7. Student Progress Table
CREATE TABLE IF NOT EXISTS student_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    topic_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'upcoming', -- 'completed', 'in_progress', 'upcoming'
    verification_type TEXT DEFAULT 'Pending Verification',
    score INTEGER DEFAULT NULL,
    completed_at TIMESTAMP,
    notes TEXT,
    UNIQUE(user_id, topic_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (topic_id) REFERENCES roadmap_topics(id) ON DELETE CASCADE
);

-- Indexes for fast scoped queries
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_profiles_user ON student_profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_selected_careers_user ON selected_careers(user_id);
CREATE INDEX IF NOT EXISTS idx_assessments_user ON skill_assessments(user_id);
CREATE INDEX IF NOT EXISTS idx_roadmaps_user ON learning_roadmaps(user_id);
CREATE INDEX IF NOT EXISTS idx_topics_roadmap ON roadmap_topics(roadmap_id);
CREATE INDEX IF NOT EXISTS idx_progress_user ON student_progress(user_id);
