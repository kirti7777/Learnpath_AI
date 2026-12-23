
"""
LearnPath AI - Adaptive Roadmap Management
Creates personalized career roadmaps and tracks student progress.
"""

from datetime import datetime
import json

import careers_data
import database


# =========================================================
# 1. SKILL SCORE
# =========================================================

def get_skill_percentage(domain_scores, skill_name):
    """Get the percentage score of a skill."""

    if not domain_scores:
        return None

    for name, data in domain_scores.items():

        if name.strip().lower() != skill_name.strip().lower():
            continue

        if isinstance(data, dict):

            if "percentage" in data:
                return float(data["percentage"])

            if "score" in data:
                return float(data["score"])

            if "level" in data:
                return float(data["level"]) / 3 * 100

        elif isinstance(data, (int, float)):

            value = float(data)
            return value / 3 * 100 if value <= 3 else value

    return None


def get_latest_domain_scores(db, user_id, career_title):
    """Get the latest assessment for a student."""

    columns = [
        row["name"]
        for row in db.execute(
            "PRAGMA table_info(skill_assessments)"
        ).fetchall()
    ]

    if "domain_scores" not in columns or "user_id" not in columns:
        return {}

    query = """
        SELECT domain_scores
        FROM skill_assessments
        WHERE user_id = ?
    """

    params = [user_id]

    if "career_path" in columns:
        query += " AND career_path = ?"
        params.append(career_title)

    elif "career_title" in columns:
        query += " AND career_title = ?"
        params.append(career_title)

    if "id" in columns:
        query += " ORDER BY id DESC"

    elif "completed_at" in columns:
        query += " ORDER BY completed_at DESC"

    row = db.execute(
        query + " LIMIT 1",
        params
    ).fetchone()

    if not row or not row["domain_scores"]:
        return {}

    try:
        result = json.loads(row["domain_scores"])
        return result if isinstance(result, dict) else {}

    except (ValueError, TypeError):
        return {}


# =========================================================
# 2. RANDOM FOREST PRIORITIES
# =========================================================

def get_ml_priorities(career_title, domain_scores):
    """Get skill priorities from the existing ML model."""

    try:

        from ml.recommender import predict_skill_priorities

        result = predict_skill_priorities(
            career_title,
            domain_scores
        )

        return result if isinstance(result, dict) else {}

    except (ImportError, AttributeError, ValueError, TypeError):
        return {}


def get_skill_priority(priorities, skill_name, default="Medium"):
    """Get the predicted priority of a skill."""

    for name, value in priorities.items():

        if name.strip().lower() == skill_name.strip().lower():

            if isinstance(value, dict):
                value = value.get(
                    "priority",
                    value.get("predicted_priority", default)
                )

            if isinstance(value, str):

                value = value.title()

                if value in ("High", "Medium", "Low"):
                    return value

    return default


# =========================================================
# 3. ADAPTIVE TOPICS
# =========================================================

def build_adaptive_topics(career_title, domain_scores, priorities):
    """Filter topics according to individual skill scores."""

    blueprint = careers_data.get_roadmap_blueprint(career_title)

    topics = []

    for item in blueprint:

        (
            phase, phase_title, weeks, title, description,
            kind, hours, priority, prerequisite, order,
            skill, difficulty
        ) = item

        percentage = get_skill_percentage(
            domain_scores,
            skill
        )

        # Skip Basic topics when the skill score is 50% or higher.
        bypassed = (
            percentage is not None
            and percentage >= 50
            and difficulty.strip().lower() == "basic"
        )

        resources = careers_data.get_learning_resources(
            title,
            skill
        )

        topics.append({

            "phase_number": phase,
            "phase_title": phase_title,
            "phase_weeks": weeks,

            "topic_title": title,
            "topic_description": description,

            "milestone_type": kind,
            "estimated_hours": hours,

            "priority": get_skill_priority(
                priorities,
                skill,
                priority
            ),

            "is_bypassed": int(bypassed),
            "order_index": order,

            "skill_category": skill,
            "prerequisite_info": prerequisite,

            "resource_url": resources.get("docs"),
            "youtube_url": resources.get("video"),

            "difficulty_level": difficulty
        })

    return topics


# =========================================================
# 4. PROGRESS CALCULATION
# =========================================================

def recalculate_roadmap_progress(db, roadmap_id):
    """Calculate roadmap completion and study hours."""

    topics = db.execute("""
        SELECT
            t.estimated_hours,
            p.status
        FROM roadmap_topics t
        LEFT JOIN student_progress p
            ON p.topic_id = t.id
        WHERE t.roadmap_id = ?
          AND COALESCE(t.is_bypassed, 0) = 0
    """, (roadmap_id,)).fetchall()

    total = len(topics)

    completed = 0
    in_progress = 0

    completed_hours = 0
    in_progress_hours = 0
    total_hours = 0

    for topic in topics:

        hours = topic["estimated_hours"] or 0
        status = topic["status"] or "not_started"

        total_hours += hours

        if status == "completed":

            completed += 1
            completed_hours += hours

        elif status == "in_progress":

            in_progress += 1
            in_progress_hours += hours

    percentage = (
        round(completed / total * 100)
        if total else 0
    )

    db.execute("""
        UPDATE learning_roadmaps
        SET overall_progress = ?,
            total_milestones = ?,
            completed_milestones = ?,
            updated_at = ?
        WHERE id = ?
    """, (
        percentage,
        total,
        completed,
        datetime.now().isoformat(),
        roadmap_id
    ))

    return {

        "overall_progress": percentage,

        "total_milestones": total,
        "completed_milestones": completed,
        "in_progress_milestones": in_progress,

        "not_started_milestones": (
            total - completed - in_progress
        ),

        "total_hours": total_hours,
        "completed_hours": completed_hours,
        "in_progress_hours": in_progress_hours,

        "not_started_hours": (
            total_hours - completed_hours - in_progress_hours
        )
    }


# =========================================================
# 5. CREATE OR UPDATE ROADMAP
# =========================================================

def build_roadmap_for_user(db, user_id, career_title, is_demo=False):
    """Create or update the student's personalized roadmap."""

    career = careers_data.get_career_by_title(career_title)
    career_title = career["title"]

    domain_scores = get_latest_domain_scores(
        db,
        user_id,
        career_title
    )

    priorities = get_ml_priorities(
        career_title,
        domain_scores
    )

    topics = build_adaptive_topics(
        career_title,
        domain_scores,
        priorities
    )

    roadmap = db.execute("""
        SELECT id
        FROM learning_roadmaps
        WHERE user_id = ? AND career_title = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id, career_title)).fetchone()

    now = datetime.now().isoformat()

    if roadmap:

        roadmap_id = roadmap["id"]

    else:

        cursor = db.execute("""
            INSERT INTO learning_roadmaps (
                user_id,
                career_title,
                overall_progress,
                total_milestones,
                completed_milestones,
                updated_at
            )
            VALUES (?, ?, 0, 0, 0, ?)
        """, (
            user_id,
            career_title,
            now
        ))

        roadmap_id = cursor.lastrowid

    for topic in topics:

        title = topic["topic_title"]

        existing = db.execute("""
            SELECT id
            FROM roadmap_topics
            WHERE roadmap_id = ?
              AND topic_title = ?
        """, (
            roadmap_id,
            title
        )).fetchone()

        values = (
            topic["phase_number"],
            topic["phase_title"],
            topic["phase_weeks"],
            topic["topic_description"],
            topic["milestone_type"],
            topic["estimated_hours"],
            topic["priority"],
            topic["is_bypassed"],
            topic["order_index"],
            topic["skill_category"],
            topic["prerequisite_info"],
            topic["resource_url"],
            topic["youtube_url"]
        )

        if existing:

            topic_id = existing["id"]

            db.execute("""
                UPDATE roadmap_topics
                SET phase_number = ?,
                    phase_title = ?,
                    phase_weeks = ?,
                    topic_description = ?,
                    milestone_type = ?,
                    estimated_hours = ?,
                    priority = ?,
                    is_bypassed = ?,
                    order_index = ?,
                    skill_category = ?,
                    prerequisite_info = ?,
                    resource_url = ?,
                    youtube_url = ?
                WHERE id = ?
            """, values + (topic_id,))

        else:

            cursor = db.execute("""
                INSERT INTO roadmap_topics (
                    roadmap_id,
                    phase_number,
                    phase_title,
                    phase_weeks,
                    topic_title,
                    topic_description,
                    milestone_type,
                    estimated_hours,
                    priority,
                    is_bypassed,
                    order_index,
                    skill_category,
                    prerequisite_info,
                    resource_url,
                    youtube_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                roadmap_id,
                topic["phase_number"],
                topic["phase_title"],
                topic["phase_weeks"],
                title,
                topic["topic_description"],
                topic["milestone_type"],
                topic["estimated_hours"],
                topic["priority"],
                topic["is_bypassed"],
                topic["order_index"],
                topic["skill_category"],
                topic["prerequisite_info"],
                topic["resource_url"],
                topic["youtube_url"]
            ))

            topic_id = cursor.lastrowid

        # Create progress only when it does not already exist.
        db.execute("""
            INSERT OR IGNORE INTO student_progress (
                user_id,
                topic_id,
                status,
                verification_type,
                completed_at
            )
            VALUES (?, ?, 'not_started', 'manual', NULL)
        """, (
            user_id,
            topic_id
        ))

    recalculate_roadmap_progress(
        db,
        roadmap_id
    )

    db.commit()

    return roadmap_id


# =========================================================
# 6. GET STUDENT ROADMAP DETAILS
# =========================================================

def get_student_roadmap_details(user_id, career_title=None):
    """Return roadmap information and topics grouped by phase."""

    db = database.get_db()

    if not career_title:

        selected = db.execute("""
            SELECT career_title
            FROM selected_careers
            WHERE user_id = ?
              AND is_active = 1
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,)).fetchone()

        if selected:
            career_title = selected["career_title"]

    if not career_title:

        return {
            "roadmap_id": None,
            "roadmap": {},
            "phases": [],
            "all_topics": [],
            "overall_progress": 0,
            "completed_milestones": 0,
            "total_milestones": 0,
            "in_progress_milestones": 0,
            "not_started_milestones": 0,
            "total_hours": 0,
            "completed_hours": 0,
            "in_progress_hours": 0,
            "not_started_hours": 0
        }

    career_title = careers_data.get_career_by_title(
        career_title
    )["title"]

    roadmap_id = build_roadmap_for_user(
        db,
        user_id,
        career_title
    )

    summary = recalculate_roadmap_progress(
        db,
        roadmap_id
    )

    roadmap_row = db.execute("""
        SELECT *
        FROM learning_roadmaps
        WHERE id = ?
    """, (roadmap_id,)).fetchone()

    roadmap_info = (
        dict(roadmap_row)
        if roadmap_row else {}
    )

    roadmap_info.update(summary)

    rows = db.execute("""
        SELECT
            t.*,
            COALESCE(p.status, 'not_started') AS status,
            p.verification_type,
            p.completed_at
        FROM roadmap_topics t
        LEFT JOIN student_progress p
            ON p.topic_id = t.id
            AND p.user_id = ?
        WHERE t.roadmap_id = ?
          AND COALESCE(t.is_bypassed, 0) = 0
        ORDER BY t.phase_number, t.order_index
    """, (
        user_id,
        roadmap_id
    )).fetchall()

    all_topics = [
        dict(row)
        for row in rows
    ]

    phase_map = {}

    for topic in all_topics:

        number = topic["phase_number"]

        if number not in phase_map:

            phase_map[number] = {

                "phase_number": number,
                "phase_title": topic["phase_title"],
                "phase_weeks": topic["phase_weeks"],

                "topics": [],

                "total_topics": 0,
                "completed_topics": 0,

                "progress": 0
            }

        phase = phase_map[number]

        phase["topics"].append(topic)
        phase["total_topics"] += 1

        if topic["status"] == "completed":
            phase["completed_topics"] += 1

    phases = list(phase_map.values())

    for phase in phases:

        if phase["total_topics"]:

            phase["progress"] = round(
                phase["completed_topics"]
                / phase["total_topics"] * 100
            )

    return {

        "roadmap_id": roadmap_id,
        "roadmap": roadmap_info,

        "phases": phases,
        "all_topics": all_topics,

        **summary
    }


# =========================================================
# 7. UPDATE TOPIC STATUS
# =========================================================

def update_topic_status(user_id, topic_id, new_status):
    """Update a topic and return updated roadmap statistics."""

    allowed_statuses = (
        "not_started",
        "in_progress",
        "completed"
    )

    if new_status not in allowed_statuses:

        return {
            "success": False,
            "error": "Invalid topic status."
        }

    db = database.get_db()

    # Verify that the topic belongs to this student.
    topic = db.execute("""
        SELECT
            t.id,
            t.roadmap_id
        FROM roadmap_topics t
        JOIN learning_roadmaps r
            ON r.id = t.roadmap_id
        WHERE t.id = ?
          AND r.user_id = ?
    """, (
        topic_id,
        user_id
    )).fetchone()

    if not topic:

        return {
            "success": False,
            "error": "Topic not found or access denied."
        }

    completed_at = (
        datetime.now().isoformat()
        if new_status == "completed"
        else None
    )

    try:

        # Save the selected status in SQLite.
        db.execute("""
            INSERT INTO student_progress (
                user_id,
                topic_id,
                status,
                verification_type,
                completed_at
            )
            VALUES (?, ?, ?, 'manual', ?)

            ON CONFLICT(user_id, topic_id)
            DO UPDATE SET
                status = excluded.status,
                verification_type = 'manual',
                completed_at = excluded.completed_at
        """, (
            user_id,
            topic_id,
            new_status,
            completed_at
        ))

        # Recalculate roadmap progress.
        progress = recalculate_roadmap_progress(
            db,
            topic["roadmap_id"]
        )

        db.commit()

        return {

            "success": True,

            "topic_id": topic_id,
            "status": new_status,

            "completed_at": completed_at,
            "verification_type": "manual",

            "progress": progress["overall_progress"],

            "completed": progress["completed_milestones"],
            "in_progress": progress["in_progress_milestones"],
            "not_started": progress["not_started_milestones"],

            "total": progress["total_milestones"]
        }

    except Exception as error:

        db.rollback()

        print("Topic status update error:", error)

        return {
            "success": False,
            "error": "Unable to save topic progress."
        }


# =========================================================
# 8. TOGGLE MILESTONE
# =========================================================

def toggle_milestone(user_id, topic_id):
    """Toggle a topic between completed and not started."""

    db = database.get_db()

    row = db.execute("""
        SELECT
            COALESCE(p.status, 'not_started') AS status
        FROM roadmap_topics t
        JOIN learning_roadmaps r
            ON r.id = t.roadmap_id
        LEFT JOIN student_progress p
            ON p.topic_id = t.id
            AND p.user_id = ?
        WHERE t.id = ?
          AND r.user_id = ?
    """, (
        user_id,
        topic_id,
        user_id
    )).fetchone()

    if not row:

        return {
            "success": False,
            "error": "Topic not found."
        }

    new_status = (
        "not_started"
        if row["status"] == "completed"
        else "completed"
    )

    return update_topic_status(
        user_id,
        topic_id,
        new_status
    )
