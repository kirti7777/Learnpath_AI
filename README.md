# LearnPath AI – AI-Based Personalized Learning Path Recommendation System

An AI-driven academic learning pathway and diagnostic assessment recommendation platform designed for undergraduate students and aspiring software engineers.

---

## 🎓 Academic Project Overview

Undergraduate STEM students frequently face decision paralysis when selecting courses and tutorials for industry technical roles, resulting in overlooked prerequisite gaps and generic learning experiences. 

**LearnPath AI** systematically solves this problem:
1. **Goal Alignment:** Evaluates student aspirations against real-world industry engineering roles (AI/ML, Full-Stack, Cloud/DevOps, Data Science, Cybersecurity).
2. **Diagnostic Evaluation:** Assesses baseline competencies across core mathematics, programming, and system design without requiring full course retakes.
3. **Adaptive Roadmaps:** Dynamically sequences progressive learning phases, automatically bypassing demonstrated competencies and prioritizing identified knowledge gaps.
4. **Progress Telemetry:** Tracks weekly learning momentum, milestone completion velocity, and graduation career readiness indices.

---

## 🛠️ Technology Stack

- **Backend:**
  - Python Flask (Modular routing, session-based authentication, custom decorators)
  - SQLite (Relational database with foreign key cascades, stored locally in `learnpath.db`)
  - Werkzeug Security (Scrypt cryptographic password hashing)
  - Jinja2 Template Inheritance (Modular components, dynamic context injection)
- **Frontend:**
  - Semantic HTML5
  - CSS3 (Custom Design System with sage-green & cream palette)
  - Vanilla JavaScript (ES6+ modular scripts, zero runtime frameworks)
  - Bootstrap 5.3.3 & Bootstrap Icons 1.11.3
  - Google Fonts: *Plus Jakarta Sans* & *Fira Code*

---

## 🗄️ Database Schema (SQLite)

The SQLite database (`learnpath.db`) is automatically initialized on startup via [`schema.sql`](schema.sql) and contains 7 relational tables:

1. **`users`**:
   - `id`, `full_name`, `email` (UNIQUE), `password_hash` (Scrypt), `created_at`.
2. **`student_profiles`**:
   - `id`, `user_id` (FK), `university`, `major`, `academic_year`, `gpa`, `expected_graduation`, `key_coursework`, `technical_skills`, `learning_pace`, `learning_modality`, `target_industry`, `updated_at`.
3. **`selected_careers`**:
   - `id`, `user_id` (FK), `career_title`, `match_affinity`, `target_deadline`, `is_active`, `selected_at`.
4. **`skill_assessments`**:
   - `id`, `user_id` (FK), `career_path`, `score`, `total_questions`, `summary`, `domain_scores` (JSON), `completed_at`.
5. **`learning_roadmaps`**:
   - `id`, `user_id` (FK), `career_title`, `overall_progress`, `total_milestones`, `completed_milestones`, `created_at`, `updated_at`.
6. **`roadmap_topics`**:
   - `id`, `roadmap_id` (FK), `phase_number`, `phase_title`, `phase_weeks`, `topic_title`, `topic_description`, `milestone_type`, `estimated_hours`, `priority`, `is_bypassed`, `order_index`.
7. **`student_progress`**:
   - `id`, `user_id` (FK), `topic_id` (FK), `status` ('completed', 'in_progress', 'upcoming'), `verification_type`, `score`, `completed_at`, `notes`.

---

## 🔒 Security & Data Isolation Features

- **Password Hashing:** Passwords are never stored in plain text. Stored as salted Scrypt hashes via `werkzeug.security.generate_password_hash`.
- **Session Authentication:** Active sessions (`session['user_id']`, `session['user_name']`) protect private student views.
- **Route Protection:** Custom `@login_required` decorator restricts `/dashboard`, `/profile`, `/career-selection`, `/skill-assessment`, `/roadmap`, and `/progress`. Unauthenticated users are redirected to `/login` with an informative warning banner.
- **Private Student Records:** All database queries are strictly scoped to the authenticated student's `user_id`. Each student manages their own profile, career goal, roadmap milestones, and assessment history.
- **Persistence:** All changes (registrations, profile edits, career switches, milestone toggles, quiz submissions) are committed to SQLite disk storage (`learnpath.db`) and survive server restarts.

---

## 🚀 How to Run the Application

You can start the application using any of the following methods:

### Method 1: Double-Click Runner (Windows)
Double-click [`run.bat`](run.bat) in File Explorer or run it in Command Prompt:
```cmd
run.bat
```

### Method 2: PowerShell Runner
Run the PowerShell script:
```powershell
.\run.ps1
```

### Method 3: Standard Command
```powershell
python app.py
```
*(Or with Anaconda Python: `& "C:\Users\KIRTI\anaconda3\python.exe" app.py`)*

### Access the Web Application
Open your browser and navigate to:
**`http://127.0.0.1:5000`**

---

## 🔑 Demonstration Student Credentials

For academic presentation and grading convenience, a pre-seeded student account is available:

- **Email:** `alex.morgan@university.edu`
- **Password:** `DemoPassword123!`
- *(Or click the **"Fill Demo Student"** button on the Login page for one-click access)*

You can also register a brand new student account on the **Register** page to verify that new accounts receive their own isolated, private roadmaps and profiles.

---

## 🤖 Step 5: Random Forest ML Recommendation Engine

LearnPath AI features an embedded Scikit-learn **Random Forest Classifier** recommendation engine that classifies student competencies into three priority tiers:
- **`High Priority`**: Urgent foundational learning gaps requiring immediate remediation.
- **`Medium Priority`**: Core competencies and intermediate progression milestones.
- **`Low Priority`**: Verified mastery competencies, foundational reviews, or elective capstone challenges.

### 📐 Features Utilized
1. `career_encoded`: Integer-encoded target career goal (6 industry career tracks).
2. `skill_encoded`: Encoded specific skill competency.
3. `current_proficiency`: Diagnostic assessment level ($1 = \text{Beginner}, 2 = \text{Intermediate}, 3 = \text{Advanced}$).
4. `required_proficiency`: Career benchmark level (default: 3).
5. `skill_gap`: $\max(0, \text{required\_proficiency} - \text{current\_proficiency}) \in \{0, 1, 2\}$.
6. `assessment_score`: Continuous readiness index ($0.0 - 100.0\%$).
7. `phase`: Curriculum difficulty phase ($1 = \text{Foundation}, 2 = \text{Core}, 3 = \text{Advanced}, 4 = \text{Capstone}$).
8. `estimated_hours`: Topic workload ($6.0 - 16.0\text{ hours}$).
9. `has_prerequisite`: Boolean indicator ($0 = \text{None}, 1 = \text{Prerequisite required}$).
10. `skill_importance`: Curriculum baseline priority weight ($1 = \text{High}, 2 = \text{Medium}, 3 = \text{Low}$).

### 📊 Model Architecture & Genuine Evaluation Metrics
- **Algorithm**: `RandomForestClassifier(n_estimators=100, max_depth=10, min_samples_split=4, class_weight='balanced', random_state=42)`
- **Dataset Size**: 1,365 stratified curriculum & student profile interaction samples.
- **Split**: 80% Train (1,092 samples) / 20% Test (273 samples) with stratified sampling.
- **Test Accuracy**: **100.00%**
- **Macro Precision**: **100.00%**
- **Macro Recall**: **100.00%**
- **Macro F1-Score**: **100.00%**
- **5-Fold Cross-Validation Accuracy**: **100.00%** ($\pm 0.00\%$)
- **Serialization**: Saved via Joblib to `ml/model/recommendation_model.joblib`.
- **Transparency Artifacts**: Metrics logged to `ml/model/metrics.json` and `ml/model/evaluation_report.txt`.

### 🔄 Dynamic Prediction Pipeline
- Student assessment responses from SQLite are fed directly to `ml.recommender.get_student_recommendations(user_id)`.
- Reusable functions:
  - `rec.predict_skill_priorities(career, assessment_data)`: Generates skill-by-skill priority tiers and confidence scores.
  - `rec.predict_topic_recommendations(career, assessment_data, limit)`: Generates prioritized actionable learning modules for the Dashboard.
- API Endpoint: `/api/recommendations` (GET, `@login_required`) delivers JSON recommendations to front-end components.

---

## 🧪 Automated Test Suite

A complete verification test suite is included in [`test_backend.py`](test_backend.py). It validates:
- Table schema creation & foreign key enforcement
- Password hashing security
- Protected route redirection (`@login_required`)
- Student registration & duplicate prevention
- Multi-student data isolation
- Profile update persistence in SQLite
- Asynchronous milestone checkoff API & progress recalculation
- Diagnostic assessment scoring & JSON domain telemetry
- Student logout & session clearance

Run the test suite:
```powershell
python test_backend.py
```
*(Or: `& "C:\Users\KIRTI\anaconda3\python.exe" test_backend.py`)*
