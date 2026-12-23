
"""
LearnPath AI - AI-Based Personalized Learning Path Recommendation System
Flask Application & SQLite Backend Controller
"""

import os
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)

import database
import careers_data
import ml.recommender as recommender


app = Flask(__name__)
app.config.from_pyfile('config.py', silent=True)


# Ensure Secret Key is loaded for secure session management
if not app.config.get('SECRET_KEY'):
    app.config['SECRET_KEY'] = 'learnpath-ai-academic-capstone-secret-2026'


# Register database teardown
app.teardown_appcontext(database.close_db)


# Ensure database is initialized on startup
with app.app_context():
    database.init_db()


# ==============================================================================
# AUTHENTICATION DECORATORS & CONTEXT PROCESSOR
# ==============================================================================

def login_required(view):
    """Decorator to enforce student authentication on private portal routes."""

    @wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            flash(
                "Please sign in to access your student portal and personalized roadmap.",
                "warning"
            )
            return redirect(url_for('login', next=request.url))

        return view(**kwargs)

    return wrapped_view


def admin_required(view):
    """Restricts access to authenticated administrators only."""

    @wraps(view)
    def wrapped_view(**kwargs):
        if not session.get('admin_logged_in'):
            flash("Please log in as an administrator.", "warning")
            return redirect(url_for('admin_login'))

        return view(**kwargs)

    return wrapped_view


@app.context_processor
def inject_user_context():
    """Injects current logged-in student info and careers into all templates."""

    user_id = session.get('user_id')

    return {
        'is_authenticated': user_id is not None,
        'current_user_name': session.get('user_name', 'Student'),
        'current_user_email': session.get('user_email', ''),
        'all_careers_list': careers_data.get_all_careers()
    }


# ==============================================================================
# PUBLIC MARKETING & STUDENT AUTHENTICATION ROUTES
# ==============================================================================

@app.route('/')
def home():
    """Landing / Home Page."""

    careers = careers_data.get_all_careers()

    return render_template('index.html', careers=careers)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Student Registration."""

    if request.method == 'POST':

        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        university = request.form.get('university', '').strip()
        major = request.form.get('major', '').strip()
        academic_year = request.form.get('academic_year', '').strip()
        target_career = request.form.get('target_career', '').strip()

        # Input Validation
        if not full_name or not email or not password:
            flash(
                "Please fill in all required fields (Name, Email, and Password).",
                "danger"
            )
            return render_template('register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('register.html')

        if password != confirm_password:
            flash(
                "Passwords do not match. Please re-enter your password.",
                "danger"
            )
            return render_template('register.html')

        # Register Student
        user_id, error = database.register_student(
            full_name=full_name,
            email=email,
            password=password,
            university=university or 'University / Institute',
            major=major or 'Computer Science & Engineering',
            academic_year=academic_year or '4th Year (Senior Term)',
            target_career=target_career or 'Machine Learning Engineer'
        )

        if error:
            flash(error, "danger")
            return render_template('register.html')

        # Establish Session
        session.clear()
        session['user_id'] = user_id
        session['user_name'] = full_name
        session['user_email'] = email

        flash(
            f"Welcome to LearnPath AI, {full_name}! "
            "Your account and roadmap have been created.",
            "success"
        )

        return redirect(url_for('dashboard'))

    # If already logged in, redirect to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Student Login."""

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash(
                "Please enter both your student email and password.",
                "danger"
            )
            return render_template('login.html')

        user, error = database.authenticate_student(email, password)

        if error:
            flash(error, "danger")
            return render_template('login.html')

        # Establish Session
        session.clear()
        session['user_id'] = user['id']
        session['user_name'] = user['full_name']
        session['user_email'] = user['email']

        flash(
            f"Welcome back, {user['full_name']}! Signed in successfully.",
            "success"
        )

        next_url = request.args.get('next')

        if next_url and next_url.startswith('/'):
            return redirect(next_url)

        return redirect(url_for('dashboard'))

    # If already logged in, redirect to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Signs out the student."""

    user_name = session.get('user_name', 'Student')

    session.clear()

    flash(
        f"You have been successfully signed out. See you soon, {user_name}!",
        "info"
    )

    return redirect(url_for('login'))


# ==============================================================================
# ADMIN AUTHENTICATION ROUTES
# ==============================================================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Separate login for the LearnPath AI administrator."""

    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':

        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if (
            username == app.config.get('ADMIN_USERNAME')
            and password == app.config.get('ADMIN_PASSWORD')
        ):

            session.clear()
            session['admin_logged_in'] = True
            session['admin_username'] = username

            flash("Admin login successful.", "success")

            return redirect(url_for('admin_dashboard'))

        flash("Invalid admin username or password.", "danger")

    return render_template('admin_login.html')


@app.route('/admin/logout')
@admin_required
def admin_logout():
    """Logs out the administrator."""

    session.clear()

    flash("Admin logged out successfully.", "info")

    return redirect(url_for('admin_login'))


# ==============================================================================
# ADMIN DASHBOARD & STUDENT ACCOUNT MANAGEMENT
# ==============================================================================

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Displays student records for the administrator."""

    db = database.get_db()

    students = db.execute("""
        SELECT
            u.id,
            u.full_name,
            u.email,
            sp.university,
            sp.major
        FROM users u
        LEFT JOIN student_profiles sp
            ON u.id = sp.user_id
        ORDER BY u.id DESC
    """).fetchall()

    return render_template(
        'admin_dashboard.html',
        students=students
    )


@app.route('/admin/delete-student/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_student(user_id):
    """Permanently deletes a student and related records."""

    db = database.get_db()

    student = db.execute(
        "SELECT id, full_name FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if student is None:
        flash("Student account not found.", "warning")
        return redirect(url_for('admin_dashboard'))

    db.execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )

    db.commit()

    flash(
        f"Student '{student['full_name']}' deleted successfully.",
        "success"
    )

    return redirect(url_for('admin_dashboard'))


# ==============================================================================
# PROTECTED STUDENT PORTAL ROUTES
# ==============================================================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Student Dashboard."""

    user_id = session['user_id']

    overview = database.get_student_overview(user_id)

    if not overview:
        session.clear()

        flash(
            "Student session expired. Please sign in again.",
            "warning"
        )

        return redirect(url_for('login'))

    # Generate ML recommendations for this student
    recommendations = recommender.get_student_recommendations(user_id)

    return render_template(
        'dashboard.html',
        overview=overview,
        recommendations=recommendations
    )


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Student Profile."""

    user_id = session['user_id']

    if request.method == 'POST':

        database.update_profile(user_id, request.form)

        if request.form.get('full_name'):
            session['user_name'] = request.form.get('full_name').strip()

        flash(
            "Your student profile and academic preferences have been updated successfully.",
            "success"
        )

        return redirect(url_for('profile'))

    overview = database.get_student_overview(user_id)

    return render_template(
        'profile.html',
        overview=overview
    )


@app.route('/career-selection', methods=['GET', 'POST'])
@login_required
def career_selection():
    """Career Selection."""

    user_id = session['user_id']

    if request.method == 'POST':

        selected_career = request.form.get('career_title')

        if selected_career:

            canonical_title = database.change_career_goal(
                user_id,
                selected_career
            )

            flash(
                f"Target Career Goal updated to: {canonical_title}. "
                "Take the diagnostic assessment below to calibrate your roadmap.",
                "success"
            )

            return redirect(
                url_for('skill_assessment', career=canonical_title)
            )

    overview = database.get_student_overview(user_id)
    all_careers = careers_data.get_all_careers()

    return render_template(
        'career_selection.html',
        overview=overview,
        careers=all_careers
    )


@app.route('/skill-assessment', methods=['GET', 'POST'])
@login_required
def skill_assessment():
    """Skill Assessment."""

    user_id = session['user_id']

    overview = database.get_student_overview(user_id)

    # Determine which career to assess
    career_param = request.args.get('career')

    if career_param:
        career_info = careers_data.get_career_by_title(career_param)
    else:
        active_title = (
            overview['career']['title']
            if overview else 'Machine Learning Engineer'
        )

        career_info = careers_data.get_career_by_title(active_title)

    career_title = career_info['title']

    if request.method == 'POST':

        # Collect answers from form submission
        answers = {}

        for q in career_info['questions']:
            q_id = q['id']
            answers[q_id] = request.form.get(q_id, '1')

        # Evaluate and save to SQLite
        eval_result = database.save_skill_assessment(
            user_id,
            career_title,
            answers
        )

        flash(
            f"Assessment complete for {career_title}! "
            f"Overall score: {eval_result['overall_score']}%.",
            "success"
        )

        return redirect(
            url_for('assessment_summary', career=career_title)
        )

    # Retrieve previously saved assessment
    saved_assessment = database.get_student_assessment(
        user_id,
        career_title
    )

    saved_answers = (
        saved_assessment['answers']
        if saved_assessment else {}
    )

    return render_template(
        'assessment.html',
        overview=overview,
        career=career_info,
        saved_assessment=saved_assessment,
        saved_answers=saved_answers
    )


@app.route('/assessment-summary')
@login_required
def assessment_summary():
    """Assessment Summary."""

    user_id = session['user_id']

    overview = database.get_student_overview(user_id)

    career_param = request.args.get('career')

    career_title = (
        career_param
        if career_param
        else overview['career']['title']
    )

    career_info = careers_data.get_career_by_title(career_title)

    assessment = database.get_student_assessment(
        user_id,
        career_title
    )

    if not assessment:
        flash(
            f"No completed assessment found for {career_title}. "
            "Please complete the assessment first.",
            "info"
        )

        return redirect(
            url_for('skill_assessment', career=career_title)
        )

    # Evaluate ML skill priorities
    ml_skills = recommender.predict_skill_priorities(
        career_title,
        assessment.get('domain_scores')
    )

    return render_template(
        'assessment_summary.html',
        overview=overview,
        career=career_info,
        assessment=assessment,
        ml_skills=ml_skills
    )


@app.route('/roadmap')
@login_required
def roadmap():
    """Personalized Learning Roadmap."""

    user_id = session['user_id']

    overview = database.get_student_overview(user_id)
    roadmap_details = database.get_student_roadmap_details(user_id)

    return render_template(
        'roadmap.html',
        overview=overview,
        roadmap=roadmap_details
    )


@app.route('/progress')
@login_required
def progress():
    """Progress Tracking."""

    user_id = session['user_id']

    overview = database.get_student_overview(user_id)
    roadmap_details = database.get_student_roadmap_details(user_id)

    return render_template(
        'progress.html',
        overview=overview,
        roadmap=roadmap_details
    )


# ==============================================================================
# API ENDPOINTS FOR ML RECOMMENDATIONS & MILESTONES
# ==============================================================================

@app.route('/api/recommendations', methods=['GET'])
@login_required
def api_recommendations():
    """Returns personalized ML skill priority predictions."""

    user_id = session['user_id']

    recs = recommender.get_student_recommendations(user_id)

    if not recs:
        return jsonify({
            'error': 'Student records not found'
        }), 404

    return jsonify({
        'success': True,
        'recommendations': recs
    })


@app.route('/api/roadmap/update-status', methods=['POST'])
@login_required
def api_update_roadmap_status():
    """Updates a student's persistent topic status."""

    data = request.get_json() or {}

    topic_id = data.get('topic_id')
    status = data.get('status')

    if not topic_id or not status:
        return jsonify({
            'success': False,
            'error': 'Missing topic_id or status'
        }), 400

    try:
        topic_id_int = int(topic_id)
    except (ValueError, TypeError):
        return jsonify({
            'success': False,
            'error': 'Invalid topic_id'
        }), 400

    result = database.update_topic_status(
        session['user_id'],
        topic_id_int,
        status
    )

    if not result.get('success'):
        return jsonify(result), 403

    return jsonify({
        'success': True,
        'topic_id': result['topic_id'],
        'status': result['status'],
        'completed_at': result['completed_at'],
        'verification_type': result['verification_type'],
        'overall_progress': result['progress'],
        'completed_milestones': result['completed'],
        'in_progress_milestones': result['in_progress'],
        'not_started_milestones': result['not_started'],
        'total_milestones': result['total']
    })


@app.route('/api/progress/stats', methods=['GET'])
@login_required
def api_progress_stats():
    """Returns real-time roadmap statistics for Chart.js."""

    user_id = session['user_id']

    details = database.get_student_roadmap_details(user_id)

    return jsonify({
        'success': True,
        'career_title': details['career_title'],
        'overall_progress': details['overall_progress'],
        'completed_milestones': details['completed_milestones'],
        'in_progress_milestones': details['in_progress_milestones'],
        'not_started_milestones': details['not_started_milestones'],
        'total_milestones': details['total_milestones'],
        'total_hours': details['total_hours'],
        'completed_hours': details['completed_hours'],
        'in_progress_hours': details['in_progress_hours'],
        'not_started_hours': details['not_started_hours'],
        'phases': details['phases']
    })


@app.route('/api/milestone/toggle', methods=['POST'])
@login_required
def api_toggle_milestone():
    """Toggles milestone completion status asynchronously."""

    data = request.get_json() or {}

    topic_id = data.get('topic_id')

    if not topic_id:
        return jsonify({
            'error': 'Missing topic_id'
        }), 400

    try:
        topic_id_int = int(topic_id)
    except (ValueError, TypeError):
        return jsonify({
            'error': 'Invalid topic_id'
        }), 400

    result = database.toggle_milestone(
        session['user_id'],
        topic_id_int
    )

    if not result.get('success'):
        return jsonify(result), 403

    return jsonify({
        'success': True,
        'status': result['status'],
        'overall_progress': result['progress'],
        'completed_milestones': result['completed'],
        'in_progress_milestones': result['in_progress'],
        'not_started_milestones': result['not_started'],
        'total_milestones': result['total']
    })


# ==============================================================================
# APPLICATION RUNNER
# ==============================================================================

if __name__ == '__main__':

    port = int(os.environ.get('PORT', 5000))

    app.run(
        host='127.0.0.1',
        port=port,
        debug=True
    )
