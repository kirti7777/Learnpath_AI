
"""
LearnPath AI - Database Management
Handles SQLite connection, initialization, migrations and demo data.
"""

import os
import sqlite3
import json

from flask import g
from werkzeug.security import generate_password_hash
import careers_data


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'learnpath.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'schema.sql')


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_db():
    """Get the database connection for the current Flask session."""

    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(e=None):
    """Close the current database connection."""

    db = g.pop('db', None)

    if db is not None:
        db.close()


# --------------------------------------------------
# DATABASE MIGRATIONS
# --------------------------------------------------

def ensure_column(db, table, column, definition):
    """Add a column only when it does not already exist."""

    existing_columns = {
        row['name']
        for row in db.execute(f"PRAGMA table_info({table})")
    }

    if column not in existing_columns:
        db.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def init_db():
    """Create tables, apply migrations and seed demo data."""

    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    try:
        with open(SCHEMA_PATH, 'r', encoding='utf-8') as file:
            db.executescript(file.read())

        # Keep older database versions compatible.
        ensure_column(db, 'skill_assessments', 'answers', 'TEXT')

        ensure_column(
            db, 'roadmap_topics',
            'skill_category', "TEXT DEFAULT 'General'"
        )
        ensure_column(
            db, 'roadmap_topics',
            'prerequisite_info', "TEXT DEFAULT 'None'"
        )
        ensure_column(
            db, 'roadmap_topics',
            'resource_url', "TEXT DEFAULT 'https://docs.python.org/3/'"
        )
        ensure_column(
            db, 'roadmap_topics',
            'youtube_url', "TEXT DEFAULT ''"
        )

        db.commit()

        seed_demo_data(db)

    finally:
        db.close()


# --------------------------------------------------
# DEMO DATA
# --------------------------------------------------

def seed_demo_data(db):
    """Create the demo student only if it does not exist."""

    cursor = db.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        ('alex.morgan@university.edu',)
    )

    if cursor.fetchone():
        return

    career_title = 'Machine Learning Engineer'
    career_info = careers_data.get_career_by_title(career_title)

    cursor.execute(
        """
        INSERT INTO users (full_name, email, password_hash)
        VALUES (?, ?, ?)
        """,
        (
            'Alex Morgan',
            'alex.morgan@university.edu',
            generate_password_hash('DemoPassword123!')
        )
    )

    user_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO student_profiles
        (user_id, university, major, academic_year, gpa,
         expected_graduation, key_coursework, technical_skills,
         learning_pace, learning_modality, target_industry)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            'National Institute of Technology',
            'Computer Science & Engineering',
            '4th Year (Senior Term)',
            '3.82 / 4.0',
            'May 2027',
            'Data Structures & Algorithms, Linear Algebra, Operating Systems, Database Systems',
            'Python, SQL, C++, Pandas, Scikit-Learn, PyTorch',
            '10 - 15 hours / week',
            'Project-First Learning',
            'Autonomous Systems, Healthcare AI, Enterprise Analytics'
        )
    )

    cursor.execute(
        """
        INSERT INTO selected_careers
        (user_id, career_title, match_affinity, target_deadline, is_active)
        VALUES (?, ?, ?, ?, 1)
        """,
        (
            user_id,
            career_title,
            career_info['affinity'],
            'May 2027'
        )
    )

    domain_scores = {
        'Applied Mathematics & Linear Algebra': {
            'level': 3,
            'level_label': 'Advanced',
            'percentage': 100
        },
        'Deep Learning Frameworks (PyTorch)': {
            'level': 2,
            'level_label': 'Intermediate',
            'percentage': 67
        },
        'Model Generalization & Regularization': {
            'level': 2,
            'level_label': 'Intermediate',
            'percentage': 67
        },
        'MLOps & Containerization': {
            'level': 1,
            'level_label': 'Beginner',
            'percentage': 33
        },
        'High-Throughput Model Serving': {
            'level': 2,
            'level_label': 'Intermediate',
            'percentage': 67
        }
    }

    demo_answers = {
        'q_mle_1': '3',
        'q_mle_2': '2',
        'q_mle_3': '2',
        'q_mle_4': '1',
        'q_mle_5': '2'
    }

    cursor.execute(
        """
        INSERT INTO skill_assessments
        (user_id, career_path, score, total_questions,
         summary, domain_scores, answers)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            career_title,
            67,
            5,
            'Strong foundations in Applied Mathematics. Priority focus required on MLOps.',
            json.dumps(domain_scores),
            json.dumps(demo_answers)
        )
    )

    # Import here to avoid circular imports.
    from roadmap import build_roadmap_for_user

    build_roadmap_for_user(
        db, user_id, career_title, is_demo=True
    )

    db.commit()


# --------------------------------------------------
# MODULE CONNECTIONS
# Preserve compatibility with app.py
# --------------------------------------------------

def register_student(*args, **kwargs):
    from student import register_student as fn
    return fn(*args, **kwargs)


def authenticate_student(*args, **kwargs):
    from student import authenticate_student as fn
    return fn(*args, **kwargs)


def get_student_overview(*args, **kwargs):
    from student import get_student_overview as fn
    return fn(*args, **kwargs)


def update_profile(*args, **kwargs):
    from student import update_profile as fn
    return fn(*args, **kwargs)


def change_career_goal(*args, **kwargs):
    from student import change_career_goal as fn
    return fn(*args, **kwargs)


def get_student_assessment(*args, **kwargs):
    from assessment import get_student_assessment as fn
    return fn(*args, **kwargs)


def save_skill_assessment(*args, **kwargs):
    from assessment import save_skill_assessment as fn
    return fn(*args, **kwargs)


def build_roadmap_for_user(*args, **kwargs):
    from roadmap import build_roadmap_for_user as fn
    return fn(*args, **kwargs)


def get_student_roadmap_details(*args, **kwargs):
    from roadmap import get_student_roadmap_details as fn
    return fn(*args, **kwargs)


def update_topic_status(*args, **kwargs):
    from roadmap import update_topic_status as fn
    return fn(*args, **kwargs)


def toggle_milestone(*args, **kwargs):
    from roadmap import toggle_milestone as fn
    return fn(*args, **kwargs)
