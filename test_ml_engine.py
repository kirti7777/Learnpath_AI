"""
LearnPath AI - ML Recommendation Engine Verification Suite
===========================================================
Validates:
1. Model artifacts existence and joblib loading
2. Feature names, classes, and genuine evaluation metrics
3. Priority prediction differentiation across different skill gaps
4. Recommendations across all 6 career paths
5. Graceful handling of missing/invalid assessment data
6. Integration with student SQLite records
"""

import os
import unittest
import joblib
import database
from app import app
import ml.recommender as rec


class MLRecommendationEngineTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        cls.client = app.test_client()
        cls.ctx = app.app_context()
        cls.ctx.push()
        database.init_db()

    @classmethod
    def tearDownClass(cls):
        cls.ctx.pop()

    def test_01_model_bundle_exists_and_loads(self):
        """Verify recommendation model joblib bundle exists and loads with valid metadata."""
        bundle = rec.load_recommendation_model()
        self.assertIsNotNone(bundle, "Failed to load model bundle")
        self.assertIn("model", bundle)
        self.assertIn("feature_names", bundle)
        self.assertIn("career_encoder", bundle)
        self.assertIn("skill_encoder", bundle)
        self.assertIn("target_classes", bundle)
        self.assertIn("metrics", bundle)

        classes = bundle["target_classes"]
        self.assertIn("High Priority", classes)
        self.assertIn("Medium Priority", classes)
        self.assertIn("Low Priority", classes)

        metrics = bundle["metrics"]
        self.assertIn("test_accuracy", metrics)
        self.assertGreaterEqual(metrics["test_accuracy"], 0.85)
        print(f"[TEST PASS] Model loaded successfully. Reported Test Accuracy: {metrics['test_accuracy'] * 100:.2f}%.")

    def test_02_predict_differentiation_for_different_skill_gaps(self):
        """Verify that different skill gaps produce distinctly different priority predictions."""
        career = "Data Scientist"

        # Student A: Beginner in Python (Level 1, Gap 2), Advanced in SQL (Level 3, Gap 0)
        asmt_a = {
            "Python & Data Wrangling": {"level": 1, "percentage": 33},
            "SQL & Analytical Querying": {"level": 3, "percentage": 100},
            "Statistical Modeling & Inference": {"level": 2, "percentage": 67},
            "Machine Learning Algorithms": {"level": 2, "percentage": 67},
            "Data Visualization & Storytelling": {"level": 2, "percentage": 67}
        }
        res_a = rec.predict_skill_priorities(career, asmt_a)
        res_a_dict = {s["skill_name"]: s["predicted_priority"] for s in res_a}

        # Python should be High Priority (gap=2), SQL should be Low Priority (gap=0)
        self.assertEqual(res_a_dict["Python & Data Wrangling"], "High Priority")
        self.assertEqual(res_a_dict["SQL & Analytical Querying"], "Low Priority")

        # Student B: Inverted profile! Advanced in Python (Level 3, Gap 0), Beginner in SQL (Level 1, Gap 2)
        asmt_b = {
            "Python & Data Wrangling": {"level": 3, "percentage": 100},
            "SQL & Analytical Querying": {"level": 1, "percentage": 33},
            "Statistical Modeling & Inference": {"level": 2, "percentage": 67},
            "Machine Learning Algorithms": {"level": 2, "percentage": 67},
            "Data Visualization & Storytelling": {"level": 2, "percentage": 67}
        }
        res_b = rec.predict_skill_priorities(career, asmt_b)
        res_b_dict = {s["skill_name"]: s["predicted_priority"] for s in res_b}

        # Python should now be Low Priority, SQL should now be High Priority
        self.assertEqual(res_b_dict["Python & Data Wrangling"], "Low Priority")
        self.assertEqual(res_b_dict["SQL & Analytical Querying"], "High Priority")

        print("[TEST PASS] Adaptive priority predictions verified: different skill gaps yield different priorities.")

    def test_03_topic_recommendation_prioritization(self):
        """Verify recommended learning activities prioritize high-priority gaps first."""
        career = "Machine Learning Engineer"
        # Student weak in MLOps (Level 1) but strong in Deep Learning (Level 3)
        asmt = {
            "MLOps & Containerization": {"level": 1, "percentage": 33},
            "Deep Learning Frameworks (PyTorch)": {"level": 3, "percentage": 100},
            "Applied Mathematics & Linear Algebra": {"level": 3, "percentage": 100},
            "Model Generalization & Regularization": {"level": 2, "percentage": 67},
            "High-Throughput Model Serving": {"level": 2, "percentage": 67}
        }
        activities = rec.predict_topic_recommendations(career, asmt, limit=4)
        self.assertGreater(len(activities), 0)

        # First recommended activity should be High Priority
        self.assertEqual(activities[0]["priority"], "High Priority")
        # Ensure priority weights are non-increasing (High Priority before Low Priority)
        weights = [a["priority_weight"] for a in activities]
        self.assertEqual(weights, sorted(weights, reverse=True))

        print(f"[TEST PASS] Topic recommendations prioritized correctly (Top activity: {activities[0]['topic_name']} - {activities[0]['priority']}).")

    def test_04_graceful_missing_data_handling(self):
        """Verify model handles empty or missing assessment data without throwing exceptions."""
        # Empty assessment dict
        res_empty = rec.predict_skill_priorities("Web Developer", {})
        self.assertEqual(len(res_empty), 5)
        for s in res_empty:
            self.assertIn(s["predicted_priority"], ["High Priority", "Medium Priority", "Low Priority"])

        # None assessment data
        res_none = rec.predict_skill_priorities("Software Developer", None)
        self.assertEqual(len(res_none), 5)

        # Corrupted input
        res_corrupt = rec.predict_skill_priorities("Python Developer", {"invalid_key": "not_a_number"})
        self.assertGreater(len(res_corrupt), 0)

        print("[TEST PASS] Missing and malformed assessment data handled gracefully.")

    def test_05_all_six_careers_support(self):
        """Verify ML recommendation functions work for all 6 target career paths."""
        careers = [
            "Data Scientist",
            "Machine Learning Engineer",
            "Python Developer",
            "Web Developer",
            "Data Analyst",
            "Software Developer"
        ]
        for c in careers:
            skills = rec.predict_skill_priorities(c)
            self.assertGreaterEqual(len(skills), 4, f"Career {c} should have at least 4 skills")
            activities = rec.predict_topic_recommendations(c, limit=3)
            self.assertEqual(len(activities), 3, f"Career {c} should return 3 activities")

        print("[TEST PASS] ML engine verified across all 6 career paths.")

    def test_06_student_sqlite_integration(self):
        """Verify end-to-end integration with logged-in student database records."""
        # Save specific diagnostic assessment for Alex Morgan (user_id=1) in Machine Learning Engineer
        database.save_skill_assessment(1, "Machine Learning Engineer", {
            'q_mle_1': '3',  # Applied Mathematics: Advanced (Level 3)
            'q_mle_2': '2',  # Deep Learning: Intermediate (Level 2)
            'q_mle_3': '2',  # Generalization: Intermediate (Level 2)
            'q_mle_4': '1',  # MLOps: Beginner (Level 1)
            'q_mle_5': '2'   # Model Serving: Intermediate (Level 2)
        })

        # Fetch recommendations for user 1
        student_recs = rec.get_student_recommendations(user_id=1)
        self.assertIsNotNone(student_recs)
        self.assertEqual(student_recs["user_id"], 1)
        self.assertEqual(student_recs["career_title"], "Machine Learning Engineer")
        self.assertIn("skills_breakdown", student_recs)
        self.assertIn("recommended_activities", student_recs)
        self.assertIn("model_metadata", student_recs)

        # Alex has Beginner in MLOps (Level 1, gap=2) -> MLOps should be High Priority
        mlops = next((s for s in student_recs["skills_breakdown"] if "MLOps" in s["skill_name"]), None)
        self.assertIsNotNone(mlops)
        self.assertEqual(mlops["predicted_priority"], "High Priority")

        # Alex has Advanced in Mathematics (Level 3, gap=0) -> should be Low Priority
        math_skill = next((s for s in student_recs["skills_breakdown"] if "Mathematics" in s["skill_name"]), None)
        self.assertIsNotNone(math_skill)
        self.assertEqual(math_skill["predicted_priority"], "Low Priority")

        print(f"[TEST PASS] End-to-end SQLite integration verified for student Alex Morgan (Accuracy: {student_recs['model_metadata']['test_accuracy']}%).")


if __name__ == '__main__':
    unittest.main()
