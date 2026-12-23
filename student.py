
"""
LearnPath AI - Student Management
Registration, authentication, profile and dashboard operations.
"""

import json
from werkzeug.security import generate_password_hash, check_password_hash

import database
import careers_data
from roadmap import get_student_roadmap_details, build_roadmap_for_user


def register_student(full_name, email, password, university, major, academic_year, target_career):
    db = database.get_db()
    cursor = db.cursor()

    cursor.execute("SELECT id FROM users WHERE email = ?", (email.strip().lower(),))
    if cursor.fetchone():
        return None, "A student account with this email address already exists. Please sign in."

    password_hash = generate_password_hash(password)

    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            (full_name.strip(), email.strip().lower(), password_hash)
        )
        user_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO student_profiles
               (user_id, university, major, academic_year, target_industry)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, university, major, academic_year, 'Enterprise Tech & AI')
        )

        career = target_career if target_career else 'Machine Learning Engineer'
        career_info = careers_data.get_career_by_title(career)

        cursor.execute(
            """INSERT INTO selected_careers
               (user_id, career_title, match_affinity, is_active)
               VALUES (?, ?, ?, 1)""",
            (user_id, career, career_info['affinity'])
        )

        build_roadmap_for_user(db, user_id, career, is_demo=False)
        db.commit()
        return user_id, None

    except Exception as e:
        db.rollback()
        return None, f"Database error during registration: {str(e)}"


def authenticate_student(email, password):
    db = database.get_db()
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


def get_student_overview(user_id):
    db = database.get_db()
    cursor = db.cursor()

    cursor.execute(
        """SELECT u.id, u.full_name, u.email, u.created_at,
                  p.university, p.major, p.academic_year, p.gpa,
                  p.expected_graduation, p.key_coursework, p.technical_skills,
                  p.learning_pace, p.learning_modality, p.target_industry
           FROM users u
           LEFT JOIN student_profiles p ON u.id = p.user_id
           WHERE u.id = ?""",
        (user_id,)
    )
    user_data = cursor.fetchone()

    if not user_data:
        return None

    cursor.execute(
        """SELECT career_title, match_affinity, target_deadline
           FROM selected_careers
           WHERE user_id = ? AND is_active = 1
           ORDER BY id DESC LIMIT 1""",
        (user_id,)
    )
    career = cursor.fetchone()

    career_title = career['career_title'] if career else 'Machine Learning Engineer'
    career_info = careers_data.get_career_by_title(career_title)
    career_affinity = career['match_affinity'] if career else career_info['affinity']
    career_deadline = career['target_deadline'] if career else 'May 2027'

    cursor.execute(
        """SELECT score, total_questions, summary, domain_scores, completed_at
           FROM skill_assessments
           WHERE user_id = ? AND career_path = ?
           ORDER BY id DESC LIMIT 1""",
        (user_id, career_title)
    )
    assessment = cursor.fetchone()

    if not assessment:
        cursor.execute(
            """SELECT score, total_questions, summary, domain_scores, completed_at
               FROM skill_assessments
               WHERE user_id = ?
               ORDER BY id DESC LIMIT 1""",
            (user_id,)
        )
        assessment = cursor.fetchone()

    if assessment and assessment['domain_scores']:
        try:
            domain_scores = json.loads(assessment['domain_scores'])
        except (ValueError, TypeError):
            domain_scores = {}
    else:
        domain_scores = {
            s['name']: {
                'level': 2,
                'level_label': 'Intermediate',
                'percentage': 67
            }
            for s in career_info['skills']
        }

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
            'score': assessment['score'] if assessment else 67,
            'domain_scores': domain_scores,
            'summary': assessment['summary'] if assessment else
                'Diagnostic baseline not yet completed. Please take the assessment.',
            'completed_at': assessment['completed_at'] if assessment else None
        },
        'progress_list': roadmap_details['all_topics']
    }


def update_profile(user_id, form_data):
    db = database.get_db()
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

    if form_data.get('full_name'):
        cursor.execute(
            "UPDATE users SET full_name = ? WHERE id = ?",
            (form_data.get('full_name'), user_id)
        )

    db.commit()


def change_career_goal(user_id, new_career_title):
    db = database.get_db()
    cursor = db.cursor()

    career_info = careers_data.get_career_by_title(new_career_title)
    canonical_title = career_info['title']

    cursor.execute(
        "UPDATE selected_careers SET is_active = 0 WHERE user_id = ?",
        (user_id,)
    )

    cursor.execute(
        """INSERT INTO selected_careers
           (user_id, career_title, match_affinity, is_active)
           VALUES (?, ?, ?, 1)""",
        (user_id, canonical_title, career_info['affinity'])
    )

    build_roadmap_for_user(db, user_id, canonical_title, is_demo=False)
    db.commit()

    return canonical_title
