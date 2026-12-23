"""
LearnPath AI - Database Management Module
Handles SQLite connection, schema initialization, and data layer operations.
"""

import sqlite3
import os
import json
from datetime import datetime
from flask import g
from werkzeug.security import generate_password_hash, check_password_hash
import careers_data

DATABASE_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'learnpath.db')
SCHEMA_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'schema.sql')


def get_db():
    """Returns a database connection attached to the current application context."""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        # Enable Foreign Key enforcement in SQLite
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


def close_db(e=None):
    """Closes the current database connection if it exists."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Initializes the database schema, ensures column migrations, and seeds initial demo records."""
    db = sqlite3.connect(DATABASE_PATH)
    db.execute("PRAGMA foreign_keys = ON;")
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        db.executescript(f.read())
    
    # Safe migration: ensure 'answers' column exists on skill_assessments
    try:
        db.execute("ALTER TABLE skill_assessments ADD COLUMN answers TEXT;")
        db.commit()
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Safe migration: ensure new metadata columns exist on roadmap_topics
    for col_name, col_type in [
        ('skill_category', "TEXT DEFAULT 'General'"),
        ('prerequisite_info', "TEXT DEFAULT 'None'"),
        ('resource_url', "TEXT DEFAULT 'https://docs.python.org/3/'"),
        ('youtube_url', "TEXT DEFAULT ''")
    ]:
        try:
            db.execute(f"ALTER TABLE roadmap_topics ADD COLUMN {col_name} {col_type};")
            db.commit()
        except sqlite3.OperationalError:
            pass

    db.commit()
    seed_demo_data(db)
    db.close()


# ==============================================================================
# DEMO DATA SEEDING
# ==============================================================================

def seed_demo_data(db):
    """Seeds default demo student (Alex Morgan) if not already existing."""
    db.row_factory = sqlite3.Row
    cursor = db.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", ('alex.morgan@university.edu',))
    existing = cursor.fetchone()
    if existing:
        return  # Demo data already initialized

    # 1. Create Demo User
    demo_password_hash = generate_password_hash('DemoPassword123!')
    cursor.execute(
        "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
        ('Alex Morgan', 'alex.morgan@university.edu', demo_password_hash)
    )
    user_id = cursor.lastrowid

    # 2. Create Profile
    cursor.execute(
        """INSERT INTO student_profiles 
           (user_id, university, major, academic_year, gpa, expected_graduation, key_coursework, technical_skills, learning_pace, learning_modality, target_industry)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            'National Institute of Technology',
            'Computer Science & Engineering',
            '4th Year (Senior Term)',
            '3.82 / 4.0',
            'May 2027',
            'Data Structures & Algorithms, Linear Algebra, Operating Systems, Database Systems',
            'Python, SQL, C++, Pandas, Scikit-Learn, PyTorch (Developing)',
            '10 - 15 hours / week (Recommended Academic Pace)',
            'Project-First (Hands-on Repositories & Labs)',
            'Autonomous Systems, Healthcare AI, Enterprise Analytics'
        )
    )

    # 3. Create Active Selected Career
    career_title = 'Machine Learning Engineer'
    career_info = careers_data.get_career_by_title(career_title)
    cursor.execute(
        "INSERT INTO selected_careers (user_id, career_title, match_affinity, target_deadline, is_active) VALUES (?, ?, ?, ?, ?)",
        (user_id, career_title, career_info['affinity'], 'May 2027', 1)
    )

    # 4. Create Diagnostic Assessment Record
    domain_scores = {
        'Applied Mathematics & Linear Algebra': {'level': 3, 'level_label': 'Advanced', 'percentage': 100},
        'Deep Learning Frameworks (PyTorch)': {'level': 2, 'level_label': 'Intermediate', 'percentage': 67},
        'Model Generalization & Regularization': {'level': 2, 'level_label': 'Intermediate', 'percentage': 67},
        'MLOps & Containerization': {'level': 1, 'level_label': 'Beginner', 'percentage': 33},
        'High-Throughput Model Serving': {'level': 2, 'level_label': 'Intermediate', 'percentage': 67}
    }
    demo_answers = {
        'q_mle_1': '3',
        'q_mle_2': '2',
        'q_mle_3': '2',
        'q_mle_4': '1',
        'q_mle_5': '2'
    }
    cursor.execute(
        """INSERT INTO skill_assessments (user_id, career_path, score, total_questions, summary, domain_scores, answers)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            career_title,
            67,
            5,
            'Strong foundations in Applied Mathematics (Advanced). Priority focus required on MLOps & Containerization (Beginner).',
            json.dumps(domain_scores),
            json.dumps(demo_answers)
        )
    )

    # 5. Create Personalized Roadmap and Topics
    build_roadmap_for_user(db, user_id, career_title, is_demo=True)
    db.commit()


def build_roadmap_for_user(db, user_id, career_title, is_demo=False):
    """
    Builds or updates a personalized learning roadmap for the student using:
    - Selected career path
    - Assessment responses & identified skill gaps
    - ML-generated skill priority levels (High, Medium, Low)
    - Custom career-skill dataset
    - Prerequisite-based logical learning order
    - Preserves existing student progress across logins/reloads.
    """
    cursor = db.cursor()
    career_info = careers_data.get_career_by_title(career_title)
    canonical_title = career_info['title']

    # 1. Fetch student's assessment for this career (if any)
    cursor.execute(
        "SELECT domain_scores, score FROM skill_assessments WHERE user_id = ? AND career_path = ? ORDER BY id DESC LIMIT 1",
        (user_id, canonical_title)
    )
    asmt_row = cursor.fetchone()
    domain_scores = {}
    if asmt_row and asmt_row['domain_scores']:
        try:
            domain_scores = json.loads(asmt_row['domain_scores'])
        except Exception:
            domain_scores = {}

    # 2. Get ML skill priority predictions from Step 5
    skill_prio_map = {}
    try:
        import ml.recommender as recommender
        ml_skills = recommender.predict_skill_priorities(canonical_title, domain_scores)
        for s in ml_skills:
            skill_prio_map[s['normalized_name']] = s['predicted_priority']
            skill_prio_map[s['skill_name']] = s['predicted_priority']
    except Exception as e:
        ml_skills = []

    # 3. Load topics for this career from custom dataset
    curriculum_topics = []
    topics_df = None
    try:
        import ml.recommender as recommender
        topics_df = recommender.get_topics_dataset()
    except Exception:
        pass

    phase_weeks_map = {
        1: 'Weeks 1 - 4',
        2: 'Weeks 5 - 9',
        3: 'Weeks 10 - 16',
        4: 'Weeks 17 - 22'
    }

    if topics_df is not None and not topics_df.empty:
        c_topics = topics_df[topics_df['career_name'] == canonical_title]
    else:
        c_topics = None

    if c_topics is not None and not c_topics.empty:
        for _, row in c_topics.iterrows():
            t_name = str(row['topic_name']).strip()
            s_name = str(row['skill_name']).strip()
            norm_s_name = s_name
            try:
                norm_s_name = recommender.normalize_skill_name(s_name)
            except Exception:
                pass
            phase = int(row['phase'])
            p_title = str(row['phase_title']).strip()
            p_weeks = phase_weeks_map.get(phase, f'Phase {phase}')
            est_hours = float(row.get('estimated_hours_cs', row.get('estimated_hours_ct', 8.0)))
            prereq = str(row.get('prerequisite_topic_cs', row.get('prerequisite_topic_ct', 'None'))).strip()
            if prereq.lower() in ['', 'nan', 'none']:
                prereq = 'None'
            m_type = str(row.get('milestone_type', 'lab')).strip()
            if phase == 4:
                m_type = 'capstone'
            desc = str(row.get('topic_description', f'Master core competencies in {t_name}.')).strip()
            res_url = str(row.get('resource_url_cs', row.get('resource_url_ct', 'https://docs.python.org/3/'))).strip()
            yt_url = careers_data.get_youtube_url(t_name)

            prio = skill_prio_map.get(norm_s_name, skill_prio_map.get(s_name, 'Medium Priority'))

            curriculum_topics.append({
                'phase_number': phase,
                'phase_title': p_title,
                'phase_weeks': p_weeks,
                'topic_title': t_name,
                'topic_description': desc,
                'milestone_type': m_type,
                'estimated_hours': est_hours,
                'priority': prio,
                'skill_category': s_name,
                'prerequisite_info': prereq,
                'resource_url': res_url,
                'youtube_url': yt_url
            })
    else:
        # Fallback to blueprint from careers_data
        blueprint = careers_data.get_roadmap_blueprint(canonical_title)
        for item in blueprint:
            t_name = item[3]
            phase = item[0]
            curriculum_topics.append({
                'phase_number': phase,
                'phase_title': item[1],
                'phase_weeks': item[2],
                'topic_title': t_name,
                'topic_description': item[4],
                'milestone_type': item[5],
                'estimated_hours': float(item[6]),
                'priority': item[7] if 'Priority' in item[7] else f"{item[7]} Priority",
                'skill_category': item[1],
                'prerequisite_info': 'None' if phase == 1 else 'Phase 1 Foundations',
                'resource_url': 'https://docs.python.org/3/',
                'youtube_url': careers_data.get_youtube_url(t_name)
            })

    # Sort topics in prerequisite-based logical order:
    # 1. Phase number (1 -> 2 -> 3 -> 4)
    # 2. Priority: High Priority (3) before Medium Priority (2) before Low Priority (1)
    # 3. Prerequisite status: 'None' before topics with prerequisites
    # 4. Estimated hours
    prio_weight_map = {'High Priority': 3, 'Medium Priority': 2, 'Low Priority': 1}
    curriculum_topics.sort(
        key=lambda x: (
            x['phase_number'],
            -prio_weight_map.get(x['priority'], 2),
            0 if x['prerequisite_info'] == 'None' else 1,
            x['estimated_hours']
        )
    )

    total_topics = len(curriculum_topics)
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 4. Check if roadmap exists for this user and career
    cursor.execute(
        "SELECT id FROM learning_roadmaps WHERE user_id = ? AND career_title = ?",
        (user_id, canonical_title)
    )
    existing_roadmap = cursor.fetchone()

    if existing_roadmap:
        roadmap_id = existing_roadmap['id']
        # Fetch existing topics and progress states so progress is PERMANENT
        cursor.execute(
            """SELECT t.id, t.topic_title, p.status, p.completed_at, p.verification_type, p.score
               FROM roadmap_topics t
               LEFT JOIN student_progress p ON t.id = p.topic_id AND p.user_id = ?
               WHERE t.roadmap_id = ?""",
            (user_id, roadmap_id)
        )
        existing_rows = {r['topic_title']: dict(r) for r in cursor.fetchall()}

        for order_idx, item in enumerate(curriculum_topics, start=1):
            t_title = item['topic_title']
            if t_title in existing_rows:
                topic_id = existing_rows[t_title]['id']
                cursor.execute(
                    """UPDATE roadmap_topics
                       SET phase_number = ?, phase_title = ?, phase_weeks = ?, topic_description = ?,
                           milestone_type = ?, estimated_hours = ?, priority = ?, skill_category = ?,
                           prerequisite_info = ?, resource_url = ?, youtube_url = ?, order_index = ?
                       WHERE id = ?""",
                    (
                        item['phase_number'], item['phase_title'], item['phase_weeks'], item['topic_description'],
                        item['milestone_type'], item['estimated_hours'], item['priority'], item['skill_category'],
                        item['prerequisite_info'], item['resource_url'], item['youtube_url'], order_idx,
                        topic_id
                    )
                )
                # Ensure student_progress exists for this topic
                if not existing_rows[t_title].get('status'):
                    cursor.execute(
                        "INSERT OR IGNORE INTO student_progress (user_id, topic_id, status, verification_type) VALUES (?, ?, 'not_started', 'Pending Verification')",
                        (user_id, topic_id)
                    )
            else:
                cursor.execute(
                    """INSERT INTO roadmap_topics 
                       (roadmap_id, phase_number, phase_title, phase_weeks, topic_title, topic_description,
                        milestone_type, estimated_hours, priority, is_bypassed, order_index, skill_category,
                        prerequisite_info, resource_url, youtube_url)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?)""",
                    (
                        roadmap_id, item['phase_number'], item['phase_title'], item['phase_weeks'], item['topic_title'],
                        item['topic_description'], item['milestone_type'], item['estimated_hours'], item['priority'],
                        order_idx, item['skill_category'], item['prerequisite_info'], item['resource_url'], item['youtube_url']
                    )
                )
                topic_id = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO student_progress (user_id, topic_id, status, verification_type) VALUES (?, ?, 'not_started', 'Pending Verification')",
                    (user_id, topic_id)
                )
    else:
        # Create new roadmap
        cursor.execute(
            "INSERT INTO learning_roadmaps (user_id, career_title, overall_progress, total_milestones, completed_milestones) VALUES (?, ?, 0, ?, 0)",
            (user_id, canonical_title, total_topics)
        )
        roadmap_id = cursor.lastrowid
        demo_completed_count = int(round(total_topics * 0.60)) if is_demo else 0

        for order_idx, item in enumerate(curriculum_topics, start=1):
            cursor.execute(
                """INSERT INTO roadmap_topics 
                   (roadmap_id, phase_number, phase_title, phase_weeks, topic_title, topic_description,
                    milestone_type, estimated_hours, priority, is_bypassed, order_index, skill_category,
                    prerequisite_info, resource_url, youtube_url)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?)""",
                (
                    roadmap_id, item['phase_number'], item['phase_title'], item['phase_weeks'], item['topic_title'],
                    item['topic_description'], item['milestone_type'], item['estimated_hours'], item['priority'],
                    order_idx, item['skill_category'], item['prerequisite_info'], item['resource_url'], item['youtube_url']
                )
            )
            topic_id = cursor.lastrowid

            if is_demo:
                if order_idx <= demo_completed_count:
                    status = 'completed'
                    vtype = 'Verified in Diagnostics'
                    c_date = now_str
                elif order_idx == demo_completed_count + 1:
                    status = 'in_progress'
                    vtype = 'Active Learning'
                    c_date = None
                else:
                    status = 'not_started'
                    vtype = 'Pending Verification'
                    c_date = None
            else:
                status = 'in_progress' if order_idx == 1 else 'not_started'
                vtype = 'Active Learning' if order_idx == 1 else 'Pending Verification'
                c_date = None

            cursor.execute(
                """INSERT INTO student_progress (user_id, topic_id, status, verification_type, completed_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, topic_id, status, vtype, c_date)
            )

    # 5. Recalculate progress for this roadmap
    cursor.execute(
        """SELECT COUNT(*) as total,
                  SUM(CASE WHEN p.status = 'completed' THEN 1 ELSE 0 END) as completed
           FROM roadmap_topics t
           LEFT JOIN student_progress p ON t.id = p.topic_id AND p.user_id = ?
           WHERE t.roadmap_id = ?""",
        (user_id, roadmap_id)
    )
    counts = cursor.fetchone()
    total = counts['total'] or total_topics
    completed = counts['completed'] or 0
    percent = int(round((completed / total) * 100)) if total > 0 else 0

    cursor.execute(
        "UPDATE learning_roadmaps SET overall_progress = ?, completed_milestones = ?, total_milestones = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (percent, completed, total, roadmap_id)
    )
    db.commit()
    return roadmap_id


# ==============================================================================
# USER AUTHENTICATION & REGISTRATION
# ==============================================================================

def register_student(full_name, email, password, university, major, academic_year, target_career):
    """Registers a new student, generates password hash, creates profile and default roadmap."""
    db = get_db()
    cursor = db.cursor()

    # Check if email is already taken
    cursor.execute("SELECT id FROM users WHERE email = ?", (email.strip().lower(),))
    if cursor.fetchone():
        return None, "A student account with this email address already exists. Please sign in."

    # Hash the password securely
    password_hash = generate_password_hash(password)

    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            (full_name.strip(), email.strip().lower(), password_hash)
        )
        user_id = cursor.lastrowid

        # Create Profile
        cursor.execute(
            """INSERT INTO student_profiles 
               (user_id, university, major, academic_year, target_industry)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, university, major, academic_year, 'Enterprise Tech & AI')
        )

        # Set Selected Career
        career = target_career if target_career else 'Machine Learning Engineer'
        career_info = careers_data.get_career_by_title(career)
        cursor.execute(
            "INSERT INTO selected_careers (user_id, career_title, match_affinity, is_active) VALUES (?, ?, ?, 1)",
            (user_id, career, career_info['affinity'])
        )

        # Build initial roadmap for the user
        build_roadmap_for_user(db, user_id, career, is_demo=False)
        db.commit()
        return user_id, None
    except Exception as e:
        db.rollback()
        return None, f"Database error during registration: {str(e)}"


def authenticate_student(email, password):
    """Authenticates student credentials and returns user dict or None."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, full_name, email, password_hash FROM users WHERE email = ?",
        (email.strip().lower(),)
    )
    user = cursor.fetchone()
    if not user:
        return None, "No student account found with this email address."

    if not check_password_hash(user['password_hash'], password):
        return None, "Invalid password. Please check your credentials."

    return dict(user), None


# ==============================================================================
# STUDENT DATA ACCESS & UPDATES
# ==============================================================================

def get_student_overview(user_id):
    """Returns complete student context (profile, career, roadmap, stats) for the dashboard."""
    db = get_db()
    cursor = db.cursor()

    # Fetch User & Profile
    cursor.execute(
        """SELECT u.id, u.full_name, u.email, u.created_at,
                  p.university, p.major, p.academic_year, p.gpa, p.expected_graduation,
                  p.key_coursework, p.technical_skills, p.learning_pace, p.learning_modality, p.target_industry
           FROM users u
           LEFT JOIN student_profiles p ON u.id = p.user_id
           WHERE u.id = ?""",
        (user_id,)
    )
    user_data = cursor.fetchone()
    if not user_data:
        return None

    # Fetch Active Career
    cursor.execute(
        "SELECT career_title, match_affinity, target_deadline FROM selected_careers WHERE user_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1",
        (user_id,)
    )
    career = cursor.fetchone()
    career_title = career['career_title'] if career else 'Machine Learning Engineer'
    career_info = careers_data.get_career_by_title(career_title)
    career_affinity = career['match_affinity'] if career else career_info['affinity']
    career_deadline = career['target_deadline'] if career else 'May 2027'

    # Fetch Roadmap & Milestones
    cursor.execute(
        "SELECT id, overall_progress, total_milestones, completed_milestones FROM learning_roadmaps WHERE user_id = ? AND career_title = ? ORDER BY id DESC LIMIT 1",
        (user_id, career_title)
    )
    roadmap = cursor.fetchone()
    if not roadmap:
        # Fallback to any latest roadmap for this user
        cursor.execute(
            "SELECT id, overall_progress, total_milestones, completed_milestones FROM learning_roadmaps WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (user_id,)
        )
        roadmap = cursor.fetchone()

    # Fetch Latest Assessment for this active career
    cursor.execute(
        "SELECT score, total_questions, summary, domain_scores, completed_at, answers FROM skill_assessments WHERE user_id = ? AND career_path = ? ORDER BY id DESC LIMIT 1",
        (user_id, career_title)
    )
    assessment = cursor.fetchone()

    # Fallback to any latest assessment if none for current career
    if not assessment:
        cursor.execute(
            "SELECT score, total_questions, summary, domain_scores, completed_at, answers FROM skill_assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (user_id,)
        )
        assessment = cursor.fetchone()

    if assessment and assessment['domain_scores']:
        try:
            domain_scores = json.loads(assessment['domain_scores'])
        except Exception:
            domain_scores = {}
    else:
        # Generate default skills for this career
        domain_scores = {}
        for s in career_info['skills']:
            domain_scores[s['name']] = {'level': 2, 'level_label': 'Intermediate', 'percentage': 67}

    assessment_score = assessment['score'] if assessment else 67

    # Fetch Progress List and Roadmap Details
    roadmap_details = get_student_roadmap_details(user_id, career_title)

    return {
        'user': dict(user_data),
        'career': {
            'title': career_title,
            'match_affinity': career_affinity,
            'deadline': career_deadline,
            'info': career_info
        },
        'roadmap': {
            'id': roadmap_details['roadmap_id'],
            'overall_progress': roadmap_details['overall_progress'],
            'completed_milestones': roadmap_details['completed_milestones'],
            'total_milestones': roadmap_details['total_milestones'],
            'in_progress_milestones': roadmap_details['in_progress_milestones'],
            'not_started_milestones': roadmap_details['not_started_milestones'],
            'total_hours': roadmap_details['total_hours'],
            'completed_hours': roadmap_details['completed_hours'],
            'in_progress_hours': roadmap_details['in_progress_hours'],
            'not_started_hours': roadmap_details['not_started_hours']
        },
        'roadmap_phases': roadmap_details['phases'],
        'roadmap_details': roadmap_details,
        'assessment': {
            'score': assessment_score,
            'domain_scores': domain_scores,
            'summary': assessment['summary'] if assessment else 'Diagnostic baseline not yet completed. Please take the assessment.',
            'completed_at': assessment['completed_at'] if assessment else None
        },
        'progress_list': roadmap_details['all_topics']
    }


def update_profile(user_id, form_data):
    """Updates student profile fields from form submission."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """UPDATE student_profiles
           SET university = ?, major = ?, academic_year = ?, gpa = ?,
               expected_graduation = ?, key_coursework = ?, technical_skills = ?,
               learning_pace = ?, learning_modality = ?, target_industry = ?,
               updated_at = CURRENT_TIMESTAMP
           WHERE user_id = ?""",
        (
            form_data.get('university'),
            form_data.get('major'),
            form_data.get('academic_year'),
            form_data.get('gpa'),
            form_data.get('expected_graduation'),
            form_data.get('key_coursework'),
            form_data.get('technical_skills'),
            form_data.get('learning_pace'),
            form_data.get('learning_modality'),
            form_data.get('target_industry'),
            user_id
        )
    )
    # Also update full_name if provided
    if form_data.get('full_name'):
        cursor.execute("UPDATE users SET full_name = ? WHERE id = ?", (form_data.get('full_name'), user_id))
    db.commit()


def change_career_goal(user_id, new_career_title):
    """Switches active target career and generates/updates student's private roadmap."""
    db = get_db()
    cursor = db.cursor()

    career_info = careers_data.get_career_by_title(new_career_title)
    canonical_title = career_info['title']

    # Deactivate current careers for this user
    cursor.execute("UPDATE selected_careers SET is_active = 0 WHERE user_id = ?", (user_id,))
    
    cursor.execute(
        "INSERT INTO selected_careers (user_id, career_title, match_affinity, is_active) VALUES (?, ?, ?, 1)",
        (user_id, canonical_title, career_info['affinity'])
    )

    # Re-build roadmap for this user and new career
    build_roadmap_for_user(db, user_id, canonical_title, is_demo=False)
    db.commit()
    return canonical_title


def update_topic_status(user_id, topic_id, new_status):
    """
    Updates the persistent status of a roadmap topic for a specific student.
    Enforces student data isolation (students can only modify their own roadmap topics).
    Supported statuses: 'not_started', 'in_progress', 'completed'.
    """
    valid_statuses = ('not_started', 'in_progress', 'completed')
    if new_status not in valid_statuses:
        return {'success': False, 'error': f"Invalid status '{new_status}'. Must be one of {valid_statuses}"}

    db = get_db()
    cursor = db.cursor()

    # Verify that topic exists and belongs to a roadmap owned by user_id
    cursor.execute(
        """SELECT t.id, t.roadmap_id, r.user_id, t.topic_title
           FROM roadmap_topics t
           JOIN learning_roadmaps r ON t.roadmap_id = r.id
           WHERE t.id = ? AND r.user_id = ?""",
        (topic_id, user_id)
    )
    topic_row = cursor.fetchone()
    if not topic_row:
        return {'success': False, 'error': 'Topic not found or unauthorized access'}

    roadmap_id = topic_row['roadmap_id']
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if new_status == 'completed':
        completed_at = now_str
        vtype = 'Student Checkoff'
    elif new_status == 'in_progress':
        completed_at = None
        vtype = 'Active Learning'
    else:  # 'not_started'
        completed_at = None
        vtype = 'Pending'

    # Check if student_progress row already exists
    cursor.execute(
        "SELECT id FROM student_progress WHERE user_id = ? AND topic_id = ?",
        (user_id, topic_id)
    )
    existing_prog = cursor.fetchone()

    if existing_prog:
        cursor.execute(
            """UPDATE student_progress
               SET status = ?, verification_type = ?, completed_at = ?
               WHERE user_id = ? AND topic_id = ?""",
            (new_status, vtype, completed_at, user_id, topic_id)
        )
    else:
        cursor.execute(
            """INSERT INTO student_progress (user_id, topic_id, status, verification_type, completed_at)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, topic_id, new_status, vtype, completed_at)
        )

    # Dynamically recalculate roadmap statistics for this roadmap
    cursor.execute(
        """SELECT COUNT(*) as total,
                  SUM(CASE WHEN p.status = 'completed' THEN 1 ELSE 0 END) as completed,
                  SUM(CASE WHEN p.status = 'in_progress' THEN 1 ELSE 0 END) as in_progress,
                  SUM(CASE WHEN p.status = 'not_started' OR p.status IS NULL THEN 1 ELSE 0 END) as not_started
           FROM roadmap_topics t
           LEFT JOIN student_progress p ON t.id = p.topic_id AND p.user_id = ?
           WHERE t.roadmap_id = ?""",
        (user_id, roadmap_id)
    )
    counts = cursor.fetchone()
    total = counts['total'] or 0
    completed = counts['completed'] or 0
    in_prog = counts['in_progress'] or 0
    not_start = counts['not_started'] or 0
    percent = int(round((completed / total) * 100)) if total > 0 else 0

    cursor.execute(
        """UPDATE learning_roadmaps
           SET overall_progress = ?, completed_milestones = ?, total_milestones = ?, updated_at = CURRENT_TIMESTAMP
           WHERE id = ?""",
        (percent, completed, total, roadmap_id)
    )
    db.commit()

    return {
        'success': True,
        'topic_id': topic_id,
        'status': new_status,
        'completed_at': completed_at,
        'verification_type': vtype,
        'progress': percent,
        'completed': completed,
        'in_progress': in_prog,
        'not_started': not_start,
        'total': total
    }


def toggle_milestone(user_id, topic_id):
    """
    Toggles milestone completion status (completed <-> not_started) and updates progress.
    Maintained for API backwards compatibility.
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT status FROM student_progress WHERE user_id = ? AND topic_id = ?",
        (user_id, topic_id)
    )
    row = cursor.fetchone()
    curr_status = row['status'] if row else 'not_started'
    target_status = 'not_started' if curr_status == 'completed' else 'completed'
    return update_topic_status(user_id, topic_id, target_status)


def get_student_roadmap_details(user_id, career_title=None):
    """
    Retrieves full roadmap structure, phases, topics, priorities, prerequisites,
    resources, and permanent student progress for the given user.
    """
    db = get_db()
    cursor = db.cursor()

    if not career_title:
        # Look up user's active career
        cursor.execute(
            "SELECT career_title FROM selected_careers WHERE user_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1",
            (user_id,)
        )
        row = cursor.fetchone()
        if row:
            career_title = row['career_title']
        else:
            career_title = 'Machine Learning Engineer'

    canonical_title = careers_data.get_career_by_title(career_title)['title']

    # Find the roadmap record
    cursor.execute(
        "SELECT id, overall_progress, total_milestones, completed_milestones FROM learning_roadmaps WHERE user_id = ? AND career_title = ? ORDER BY id DESC LIMIT 1",
        (user_id, canonical_title)
    )
    roadmap = cursor.fetchone()

    if not roadmap:
        # Build one if missing
        build_roadmap_for_user(db, user_id, canonical_title, is_demo=False)
        cursor.execute(
            "SELECT id, overall_progress, total_milestones, completed_milestones FROM learning_roadmaps WHERE user_id = ? AND career_title = ? ORDER BY id DESC LIMIT 1",
            (user_id, canonical_title)
        )
        roadmap = cursor.fetchone()

    roadmap_id = roadmap['id'] if roadmap else None
    if not roadmap_id:
        return {
            'roadmap_id': None,
            'career_title': canonical_title,
            'overall_progress': 0,
            'completed_milestones': 0,
            'in_progress_milestones': 0,
            'not_started_milestones': 0,
            'total_milestones': 0,
            'total_hours': 0,
            'completed_hours': 0,
            'in_progress_hours': 0,
            'not_started_hours': 0,
            'phases': [],
            'all_topics': []
        }

    # Fetch all topics for this roadmap joined with student_progress
    cursor.execute(
        """SELECT t.id, t.roadmap_id, t.phase_number, t.phase_title, t.phase_weeks,
                  t.topic_title, t.topic_description, t.milestone_type, t.estimated_hours,
                  t.priority, t.is_bypassed, t.order_index, t.skill_category,
                  t.prerequisite_info, t.resource_url, t.youtube_url,
                  COALESCE(p.status, 'not_started') as status,
                  COALESCE(p.verification_type, 'Pending') as verification_type,
                  p.completed_at
           FROM roadmap_topics t
           LEFT JOIN student_progress p ON t.id = p.topic_id AND p.user_id = ?
           WHERE t.roadmap_id = ?
           ORDER BY t.phase_number ASC, t.order_index ASC, t.id ASC""",
        (user_id, roadmap_id)
    )
    rows = cursor.fetchall()

    phases_map = {}
    all_topics = []
    total_hours = 0
    completed_hours = 0
    in_progress_hours = 0
    not_started_hours = 0
    completed_count = 0
    in_progress_count = 0
    not_started_count = 0

    for r in rows:
        topic_dict = {
            'id': r['id'],
            'roadmap_id': r['roadmap_id'],
            'phase_number': r['phase_number'],
            'phase_title': r['phase_title'],
            'phase_weeks': r['phase_weeks'],
            'topic_title': r['topic_title'],
            'topic_description': r['topic_description'],
            'milestone_type': r['milestone_type'],
            'estimated_hours': r['estimated_hours'] or 15,
            'priority': r['priority'] or 'Medium Priority',
            'is_bypassed': r['is_bypassed'],
            'order_index': r['order_index'],
            'skill_category': r['skill_category'] or 'Core Technical Skill',
            'prerequisite_info': r['prerequisite_info'] or 'None',
            'resource_url': r['resource_url'] or '#',
            'youtube_url': r['youtube_url'] or '#',
            'status': r['status'],
            'verification_type': r['verification_type'],
            'completed_at': r['completed_at']
        }
        all_topics.append(topic_dict)

        hours = topic_dict['estimated_hours']
        total_hours += hours

        if topic_dict['status'] == 'completed':
            completed_hours += hours
            completed_count += 1
        elif topic_dict['status'] == 'in_progress':
            in_progress_hours += hours
            in_progress_count += 1
        else:
            not_started_hours += hours
            not_started_count += 1

        p_num = topic_dict['phase_number']
        if p_num not in phases_map:
            phases_map[p_num] = {
                'phase_number': p_num,
                'phase_title': topic_dict['phase_title'],
                'phase_weeks': topic_dict['phase_weeks'],
                'total_hours': 0,
                'completed_hours': 0,
                'topics': []
            }
        phases_map[p_num]['total_hours'] += hours
        if topic_dict['status'] == 'completed':
            phases_map[p_num]['completed_hours'] += hours
        phases_map[p_num]['topics'].append(topic_dict)

    phases = [phases_map[k] for k in sorted(phases_map.keys())]
    for p in phases:
        p_total = len(p['topics'])
        p_comp = sum(1 for t in p['topics'] if t['status'] == 'completed')
        p['percent'] = int(round((p_comp / p_total) * 100)) if p_total > 0 else 0

    total_milestones = len(all_topics)
    overall_progress = int(round((completed_count / total_milestones) * 100)) if total_milestones > 0 else 0

    # Ensure learning_roadmaps record reflects up-to-date counts
    cursor.execute(
        """UPDATE learning_roadmaps 
           SET overall_progress = ?, completed_milestones = ?, total_milestones = ?, updated_at = CURRENT_TIMESTAMP
           WHERE id = ?""",
        (overall_progress, completed_count, total_milestones, roadmap_id)
    )
    db.commit()

    return {
        'roadmap_id': roadmap_id,
        'career_title': canonical_title,
        'overall_progress': overall_progress,
        'completed_milestones': completed_count,
        'in_progress_milestones': in_progress_count,
        'not_started_milestones': not_started_count,
        'total_milestones': total_milestones,
        'total_hours': total_hours,
        'completed_hours': completed_hours,
        'in_progress_hours': in_progress_hours,
        'not_started_hours': not_started_hours,
        'phases': phases,
        'all_topics': all_topics
    }


# ==============================================================================
# CAREER-SPECIFIC SKILL ASSESSMENT EVALUATION & STORAGE
# ==============================================================================

def get_student_assessment(user_id, career_title):
    """Retrieves the student's saved assessment for a specific career path."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """SELECT id, career_path, score, total_questions, summary, domain_scores, answers, completed_at
           FROM skill_assessments
           WHERE user_id = ? AND career_path = ?
           ORDER BY id DESC LIMIT 1""",
        (user_id, career_title)
    )
    row = cursor.fetchone()
    if not row:
        return None

    domain_scores = json.loads(row['domain_scores']) if row['domain_scores'] else {}
    answers = json.loads(row['answers']) if row['answers'] else {}

    return {
        'id': row['id'],
        'career_path': row['career_path'],
        'score': row['score'],
        'total_questions': row['total_questions'],
        'summary': row['summary'],
        'domain_scores': domain_scores,
        'answers': answers,
        'completed_at': row['completed_at']
    }


def save_skill_assessment(user_id, career_title, answers):
    """
    Evaluates assessment answers based on the 3 proficiency levels (1, 2, 3),
    computes skill-by-skill proficiency and overall score, and persists to SQLite.
    Allows students to update their assessment at any time.
    """
    career_info = careers_data.get_career_by_title(career_title)
    canonical_title = career_info['title']
    questions = career_info['questions']

    total_questions = len(questions)
    total_earned_points = 0
    max_possible_points = total_questions * 3

    domain_scores = {}
    strengths = []
    developing = []
    gaps = []

    level_labels = {
        1: 'Beginner',
        2: 'Intermediate',
        3: 'Advanced'
    }

    # Percentages mapped from level (1: 33%, 2: 67%, 3: 100%)
    level_percentages = {
        1: 33,
        2: 67,
        3: 100
    }

    for q in questions:
        q_id = q['id']
        raw_val = answers.get(q_id, '1')
        try:
            level = int(raw_val)
            if level not in (1, 2, 3):
                level = 1
        except (ValueError, TypeError):
            level = 1

        total_earned_points += level
        skill_name = q['skill']
        label = level_labels[level]
        pct = level_percentages[level]

        domain_scores[skill_name] = {
            'level': level,
            'level_label': label,
            'percentage': pct,
            'question_id': q_id,
            'selected_option': level
        }

        if level == 3:
            strengths.append(skill_name)
        elif level == 2:
            developing.append(skill_name)
        else:
            gaps.append(skill_name)

    # Calculate overall readiness percentage (0 - 100)
    overall_score = int(round((total_earned_points / max_possible_points) * 100))

    # Formulate cohesive summary narrative
    summary_parts = [f"Assessed {total_questions} core competencies for {canonical_title}."]
    summary_parts.append(f"Overall Career Readiness Index: {overall_score}%.")

    if strengths:
        summary_parts.append(f"Demonstrated advanced mastery in: {', '.join(strengths)}.")
    if developing:
        summary_parts.append(f"Solid working proficiency in: {', '.join(developing)}.")
    if gaps:
        summary_parts.append(f"Targeted priority learning gaps: {', '.join(gaps)} (Beginner level).")

    summary_text = " ".join(summary_parts)

    db = get_db()
    cursor = db.cursor()

    # Check if an assessment already exists for this student and career (Requirement 7: Update later)
    cursor.execute(
        "SELECT id FROM skill_assessments WHERE user_id = ? AND career_path = ?",
        (user_id, canonical_title)
    )
    existing = cursor.fetchone()
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if existing:
        cursor.execute(
            """UPDATE skill_assessments 
               SET score = ?, total_questions = ?, summary = ?, domain_scores = ?, answers = ?, completed_at = ?
               WHERE id = ?""",
            (overall_score, total_questions, summary_text, json.dumps(domain_scores), json.dumps(answers), now_str, existing['id'])
        )
    else:
        cursor.execute(
            """INSERT INTO skill_assessments (user_id, career_path, score, total_questions, summary, domain_scores, answers, completed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, canonical_title, overall_score, total_questions, summary_text, json.dumps(domain_scores), json.dumps(answers), now_str)
        )

    # Ensure this career is active in selected_careers
    cursor.execute("UPDATE selected_careers SET is_active = 0 WHERE user_id = ?", (user_id,))
    cursor.execute(
        """INSERT INTO selected_careers (user_id, career_title, match_affinity, is_active)
           VALUES (?, ?, ?, 1)""",
        (user_id, canonical_title, career_info['affinity'])
    )

    # Build or update the student's roadmap for this career
    build_roadmap_for_user(db, user_id, canonical_title, is_demo=False)
    db.commit()

    return {
        'career_title': canonical_title,
        'overall_score': overall_score,
        'total_questions': total_questions,
        'summary': summary_text,
        'domain_scores': domain_scores,
        'strengths': strengths,
        'developing': developing,
        'gaps': gaps,
        'answers': answers,
        'completed_at': now_str
    }
