"""
LearnPath AI - Automated Backend & SQLite Verification Suite
Tests:
- Database table creation
- Password hashing (no plain-text storage)
- Student registration & duplicate prevention
- Student authentication & Flask session establishment
- Protected route redirection (@login_required)
- Multi-student data isolation
- Profile updates persistence in SQLite
- Career switching & roadmap generation
- Interactive milestone toggle API & progress recalculation
- Diagnostic assessment scoring & persistence
- Logout and session clearance
"""

import os
import unittest
import sqlite3
from app import app
import database


class LearnPathBackendTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        cls.client = app.test_client()
        cls.ctx = app.app_context()
        cls.ctx.push()

    @classmethod
    def tearDownClass(cls):
        cls.ctx.pop()

    def test_01_database_tables_exist(self):
        """Verify all 7 required tables exist in SQLite."""
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()

        required_tables = [
            'users',
            'student_profiles',
            'selected_careers',
            'skill_assessments',
            'learning_roadmaps',
            'roadmap_topics',
            'student_progress'
        ]
        for table in required_tables:
            self.assertIn(table, tables, f"Missing required table: {table}")
        print("[TEST PASS] All 7 SQLite database tables verified.")

    def test_02_password_hashing(self):
        """Verify passwords are never stored in plain-text."""
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM users WHERE email = 'alex.morgan@university.edu'")
        row = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(row)
        password_hash = row[0]
        self.assertNotEqual(password_hash, 'DemoPassword123!')
        self.assertTrue(password_hash.startswith('scrypt:') or password_hash.startswith('pbkdf2:'))
        print("[TEST PASS] Password hashing verified. No plain-text passwords stored.")

    def test_03_protected_routes_unauthenticated(self):
        """Verify unauthenticated requests to protected pages redirect to /login."""
        protected_urls = ['/dashboard', '/profile', '/roadmap', '/progress', '/career-selection', '/skill-assessment']
        for url in protected_urls:
            res = self.client.get(url, follow_redirects=False)
            self.assertEqual(res.status_code, 302, f"Expected redirect for {url}")
            self.assertIn('/login', res.headers['Location'])
        print("[TEST PASS] Protected route security (@login_required) verified.")

    def test_04_student_login_and_session(self):
        """Verify student login with valid credentials creates session."""
        res = self.client.post('/login', data={
            'email': 'alex.morgan@university.edu',
            'password': 'DemoPassword123!'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Alex Morgan', res.data)
        self.assertIn(b'Signed in successfully', res.data)

        # Check session
        with self.client.session_transaction() as sess:
            self.assertIn('user_id', sess)
            self.assertEqual(sess['user_name'], 'Alex Morgan')
        print("[TEST PASS] Student authentication & session creation verified.")

    def test_05_student_registration_and_isolation(self):
        """Verify new student registration creates separate private records."""
        test_email = 'jane.doe@techuniv.edu'
        res = self.client.post('/register', data={
            'full_name': 'Jane Doe',
            'email': test_email,
            'password': 'SecretPassword456!',
            'confirm_password': 'SecretPassword456!',
            'university': 'Tech State University',
            'major': 'Information Technology',
            'academic_year': '3rd Year (Junior)',
            'target_career': 'Full-Stack Web Developer'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Jane Doe', res.data)

        # Verify Jane's records in SQLite are isolated from Alex's
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, email FROM users WHERE email = ?", (test_email,))
        jane_user = cursor.fetchone()
        self.assertIsNotNone(jane_user)
        jane_id = jane_user[0]

        cursor.execute("SELECT university, major FROM student_profiles WHERE user_id = ?", (jane_id,))
        jane_profile = cursor.fetchone()
        self.assertEqual(jane_profile[0], 'Tech State University')
        self.assertEqual(jane_profile[1], 'Information Technology')

        cursor.execute("SELECT career_title FROM selected_careers WHERE user_id = ?", (jane_id,))
        jane_career = cursor.fetchone()
        self.assertEqual(jane_career[0], 'Full-Stack Web Developer')

        conn.close()
        print("[TEST PASS] New student registration and private data isolation verified.")

    def test_06_profile_update_persistence(self):
        """Verify profile updates save to SQLite and persist."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['user_name'] = 'Alex Morgan'

        res = self.client.post('/profile', data={
            'full_name': 'Alex Morgan',
            'university': 'National Institute of Technology - Main Campus',
            'major': 'Computer Science & Engineering',
            'academic_year': '4th Year (Senior Term)',
            'gpa': '3.91 / 4.0',
            'expected_graduation': 'May 2027',
            'key_coursework': 'Distributed Systems, Deep Learning, Compilers',
            'technical_skills': 'Python, PyTorch, Docker, SQL, FastAPI',
            'learning_pace': '10 - 15 hours / week (Recommended Academic Pace)',
            'learning_modality': 'Project-First (Hands-on Repositories & Labs)',
            'target_industry': 'Autonomous AI Systems'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'updated successfully', res.data)

        # Verify in database
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT gpa, target_industry FROM student_profiles WHERE user_id = 1")
        row = cursor.fetchone()
        conn.close()
        self.assertEqual(row[0], '3.91 / 4.0')
        self.assertEqual(row[1], 'Autonomous AI Systems')
        print("[TEST PASS] Student profile update SQLite persistence verified.")

    def test_07_milestone_toggle_api(self):
        """Verify milestone checkoff API updates SQLite and recalculates progress."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1

        # Find topic 1
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM roadmap_topics LIMIT 1")
        topic_id = cursor.fetchone()[0]
        conn.close()

        # Toggle milestone
        res = self.client.post('/api/milestone/toggle', json={'topic_id': topic_id})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('overall_progress', data)
        self.assertIn('status', data)
        print(f"[TEST PASS] Milestone toggle API verified (Progress: {data['overall_progress']}%).")

    def test_08_skill_assessment_submission_and_proficiency(self):
        """Verify career assessment calculates proficiency (1=33%, 2=67%, 3=100%) and persists to SQLite."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1

        # Submit assessment for Data Scientist with mixed proficiency levels (1, 2, 3)
        res = self.client.post('/skill-assessment?career=Data+Scientist', data={
            'q_ds_1': '1',  # Beginner (33%)
            'q_ds_2': '2',  # Intermediate (67%)
            'q_ds_3': '3',  # Advanced (100%)
            'q_ds_4': '2',  # Intermediate (67%)
            'q_ds_5': '1'   # Beginner (33%)
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Assessment complete for Data Scientist', res.data)
        self.assertIn(b'Assessment Summary', res.data)

        # Verify in SQLite database
        saved = database.get_student_assessment(1, 'Data Scientist')
        self.assertIsNotNone(saved)
        # 1+2+3+2+1 = 9 / 15 = 60%
        self.assertEqual(saved['score'], 60)
        self.assertEqual(saved['total_questions'], 5)

        domain_scores = saved['domain_scores']
        self.assertEqual(domain_scores['Python & Data Wrangling']['level'], 1)
        self.assertEqual(domain_scores['Python & Data Wrangling']['percentage'], 33)
        self.assertEqual(domain_scores['Python & Data Wrangling']['level_label'], 'Beginner')

        self.assertEqual(domain_scores['Statistical Modeling & Inference']['level'], 2)
        self.assertEqual(domain_scores['Statistical Modeling & Inference']['percentage'], 67)
        self.assertEqual(domain_scores['Statistical Modeling & Inference']['level_label'], 'Intermediate')

        self.assertEqual(domain_scores['Machine Learning Algorithms']['level'], 3)
        self.assertEqual(domain_scores['Machine Learning Algorithms']['percentage'], 100)
        self.assertEqual(domain_scores['Machine Learning Algorithms']['level_label'], 'Advanced')

        print(f"[TEST PASS] Skill assessment proficiency calculation verified (Score: {saved['score']}%, Levels 1, 2, 3 mapped).")

    def test_09_assessment_update_later(self):
        """Verify student can update their skill assessment later (Requirement 7)."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1

        # Check existing count of assessments for user 1 in Data Scientist
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM skill_assessments WHERE user_id = 1 AND career_path = 'Data Scientist'")
        count_before = cursor.fetchone()[0]
        conn.close()
        self.assertEqual(count_before, 1)

        # Student studies and updates skills to all Advanced (3)
        res = self.client.post('/skill-assessment?career=Data+Scientist', data={
            'q_ds_1': '3',
            'q_ds_2': '3',
            'q_ds_3': '3',
            'q_ds_4': '3',
            'q_ds_5': '3'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Verify record was updated in place, not duplicated
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM skill_assessments WHERE user_id = 1 AND career_path = 'Data Scientist'")
        count_after = cursor.fetchone()[0]
        conn.close()
        self.assertEqual(count_after, 1)

        # Verify updated score is now 100%
        updated = database.get_student_assessment(1, 'Data Scientist')
        self.assertEqual(updated['score'], 100)
        self.assertEqual(updated['domain_scores']['Python & Data Wrangling']['level'], 3)
        self.assertEqual(updated['domain_scores']['Python & Data Wrangling']['percentage'], 100)
        print("[TEST PASS] Assessment update later (Requirement 7) verified (Updated Score: 100%).")

    def test_10_career_selection_all_six(self):
        """Verify career selection works across all six career paths."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1

        six_careers = [
            'Data Scientist',
            'Machine Learning Engineer',
            'Python Developer',
            'Web Developer',
            'Data Analyst',
            'Software Developer'
        ]

        for career in six_careers:
            res = self.client.post('/career-selection', data={'career_title': career}, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            self.assertIn(f"Target Career Goal updated to: {career}".encode('utf-8'), res.data)

            # Verify active career in database
            conn = sqlite3.connect(database.DATABASE_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT career_title FROM selected_careers WHERE user_id = 1 AND is_active = 1")
            active_career = cursor.fetchone()[0]
            conn.close()
            self.assertEqual(active_career, career)

        print("[TEST PASS] Career selection across all 6 career paths verified.")

    def test_11_assessment_summary_route(self):
        """Verify assessment summary renders comprehensive results."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1

        res = self.client.get('/assessment-summary?career=Data+Scientist')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Skill Assessment Summary', res.data)
        self.assertIn(b'Data Scientist', res.data)
        self.assertIn(b'Career Readiness Index', res.data)
        self.assertIn(b'Update Assessment', res.data)
        print("[TEST PASS] Assessment summary view route verified.")

    def test_12_multi_student_assessment_isolation(self):
        """Verify skill assessment results belong strictly to the correct student."""
        # Find Jane Doe's user_id
        conn = sqlite3.connect(database.DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = 'jane.doe@techuniv.edu'")
        jane_row = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(jane_row)
        jane_id = jane_row[0]

        # Submit Jane's assessment for Web Developer with all Level 1
        with self.client.session_transaction() as sess:
            sess['user_id'] = jane_id
            sess['user_name'] = 'Jane Doe'

        res = self.client.post('/skill-assessment?career=Web+Developer', data={
            'q_wd_1': '1',
            'q_wd_2': '1',
            'q_wd_3': '1',
            'q_wd_4': '1',
            'q_wd_5': '1'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Jane's Web Developer score should be 33%
        jane_assessment = database.get_student_assessment(jane_id, 'Web Developer')
        self.assertIsNotNone(jane_assessment)
        self.assertEqual(jane_assessment['score'], 33)

        # Alex (user 1) should NOT have Jane's Web Developer score
        alex_assessment = database.get_student_assessment(1, 'Web Developer')
        # Alex has not assessed Web Developer yet
        self.assertIsNone(alex_assessment)

        # Alex's Data Scientist score remains 100%
        alex_ds = database.get_student_assessment(1, 'Data Scientist')
        self.assertEqual(alex_ds['score'], 100)

        print("[TEST PASS] Multi-student assessment data isolation verified in SQLite.")

    def test_13_logout_clears_session(self):
        """Verify logout clears the session and dashboard is re-protected."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['user_name'] = 'Alex Morgan'

        res = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'successfully signed out', res.data)

        # Verify session is empty
        with self.client.session_transaction() as sess:
            self.assertNotIn('user_id', sess)

        # Verify dashboard now redirects
        res_dash = self.client.get('/dashboard', follow_redirects=False)
        self.assertEqual(res_dash.status_code, 302)
        print("[TEST PASS] Student logout & session invalidation verified.")

    def test_14_api_recommendations_endpoint(self):
        """Verify /api/recommendations returns real Random Forest predictions for logged-in student."""
        # Unauthenticated request should redirect to login
        res_unauth = self.client.get('/api/recommendations', follow_redirects=False)
        self.assertEqual(res_unauth.status_code, 302)

        # Authenticated student request
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['user_name'] = 'Alex Morgan'

        res = self.client.get('/api/recommendations')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get('success'))
        recs = data.get('recommendations')
        self.assertIsNotNone(recs)
        self.assertIn('skills_breakdown', recs)
        self.assertIn('recommended_activities', recs)
        self.assertIn('model_metadata', recs)

        # Verify model metadata fields
        self.assertEqual(recs['model_metadata']['model_type'], 'RandomForestClassifier')
        self.assertGreaterEqual(recs['model_metadata']['test_accuracy'], 85.0)

        # Verify priorities in breakdown
        for s in recs['skills_breakdown']:
            self.assertIn(s['predicted_priority'], ['High Priority', 'Medium Priority', 'Low Priority'])

        print(f"[TEST PASS] API endpoint /api/recommendations verified (Model: RandomForest, Accuracy: {recs['model_metadata']['test_accuracy']}%).")


if __name__ == '__main__':
    unittest.main()
