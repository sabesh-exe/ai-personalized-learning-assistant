"""Unit tests for the AI Personalized Learning Assistant."""

import unittest
from pathlib import Path
import tempfile

from src.assistant import PersonalizedLearningAssistant


class TestPersonalizedLearningAssistant(unittest.TestCase):
    def setUp(self) -> None:
        self.assistant = PersonalizedLearningAssistant()

    def test_catalog_and_students_loaded(self) -> None:
        self.assertGreaterEqual(len(self.assistant.learning_content), 8)
        self.assertGreaterEqual(len(self.assistant.students), 20)

    def test_profile_and_kmeans_segment(self) -> None:
        profile = self.assistant.get_student_profile("S001")
        self.assertEqual(profile["student_id"], "S001")
        self.assertIn(profile["detected_style"], ("Visual", "Auditory", "Kinesthetic", "Reading/Writing"))
        self.assertTrue(profile["learner_segment"])

    def test_learning_path_respects_prerequisites(self) -> None:
        path = self.assistant.create_personalized_path("S005")
        seen = set()
        for step in path["path"]:
            for prereq in step["prerequisites"]:
                self.assertIn(prereq, seen)
            seen.add(step["content_id"])

    def test_recommendations_exclude_completed(self) -> None:
        completed = set(self.assistant._get_student("S002")["completed_modules"])
        recs = self.assistant.recommend_content("S002", limit=10)
        for rec in recs:
            self.assertNotIn(rec["content_id"], completed)
            self.assertGreaterEqual(rec["match_score"], 0.0)
            self.assertLessEqual(rec["match_score"], 1.0)

    def test_progress_tracking_and_adaptation(self) -> None:
        res = self.assistant.track_progress("S003", "data_wrangling", 90, persist=False)
        self.assertEqual(res["content_id"], "data_wrangling")
        self.assertGreater(res["new_average"], 58)

    def test_report_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = self.assistant.export_report("S001", output_dir=Path(tmp))
            self.assertTrue(out.exists())
            text = out.read_text(encoding="utf-8")
            self.assertIn("Personalized Learning Report", text)


if __name__ == "__main__":
    unittest.main()
