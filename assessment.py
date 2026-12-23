"""
LearnPath AI - Assessment Management Module
Handles student skill assessments and assessment results.
"""

import json
from datetime import datetime
import careers_data
import database
import roadmap
def get_student_assessment(user_id, career_title):
    """Retrieves the student's saved assessment for a specific career path."""
    db = database.get_db()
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

    db = database.get_db()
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
    roadmap.build_roadmap_for_user(db, user_id, canonical_title, is_demo=False)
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
