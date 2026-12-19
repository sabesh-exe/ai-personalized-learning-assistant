"""High-level facade combining profiling, adaptive paths, tracking, and reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from .data_manager import load_learning_content, load_students, save_students
from .profiler import StudentProfiler
from .recommender import AdaptiveRecommender
from .tracker import (
    format_report,
    get_cohort_analytics,
    get_student_analytics,
    record_module_completion,
)


class PersonalizedLearningAssistant:
    """Adaptive learning system powered by K-Means profiling and rule-based personalization."""

    def __init__(
        self,
        content_path: Path | None = None,
        students_path: Path | None = None,
    ) -> None:
        self.content_path = content_path
        self.students_path = students_path
        self.learning_content = load_learning_content(content_path)
        self.students = load_students(students_path)
        self.profiler = StudentProfiler(self.students)
        self.recommender = AdaptiveRecommender(self.learning_content)

    def _get_student(self, student_id: str) -> Dict[str, Any]:
        for student in self.students:
            if student["student_id"].upper() == student_id.upper():
                return student
        raise KeyError(f"Student '{student_id}' not found.")

    def list_students(self) -> List[Dict[str, Any]]:
        """Return summary list of all students."""
        return [
            {
                "student_id": s["student_id"],
                "name": s["name"],
                "skill_level": s["skill_level"],
                "learning_style": s["learning_style"],
                "completed_count": len(s.get("completed_modules", [])),
            }
            for s in self.students
        ]

    def get_student_profile(self, student_id: str) -> Dict[str, Any]:
        student = self._get_student(student_id)
        return self.profiler.get_profile(student)

    def detect_learning_style(self, student_id: str) -> Dict[str, Any]:
        student = self._get_student(student_id)
        return self.profiler.detect_learning_style(student)

    def create_personalized_path(
        self,
        student_id: str,
        include_completed: bool = False,
    ) -> Dict[str, Any]:
        student = self._get_student(student_id)
        style_info = self.profiler.detect_learning_style(student)
        return self.recommender.create_learning_path(
            student,
            detected_style=style_info["detected_style"],
            include_completed=include_completed,
        )

    def recommend_content(
        self,
        student_id: str,
        topic: Optional[str] = None,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        student = self._get_student(student_id)
        style_info = self.profiler.detect_learning_style(student)
        return self.recommender.recommend_content(
            student,
            detected_style=style_info["detected_style"],
            topic=topic,
            limit=limit,
        )

    def track_progress(
        self,
        student_id: str,
        content_id: str,
        score: float,
        persist: bool = False,
    ) -> Dict[str, Any]:
        if content_id not in self.learning_content:
            raise KeyError(f"Module '{content_id}' not found in learning catalog.")
        student = self._get_student(student_id)
        result = record_module_completion(student, content_id, score)
        self.profiler.refresh(self.students)
        if persist:
            save_students(self.students, self.students_path)
        return result

    def get_analytics(self, student_id: str) -> Dict[str, Any]:
        student = self._get_student(student_id)
        profile = self.profiler.get_profile(student)
        return get_student_analytics(student, profile, len(self.learning_content))

    def get_cohort_analytics(self) -> Dict[str, Any]:
        return get_cohort_analytics(
            self.students,
            len(self.learning_content),
            self.profiler.get_cluster_summary(),
        )

    def generate_report(self, student_id: str) -> str:
        profile = self.get_student_profile(student_id)
        analytics = self.get_analytics(student_id)
        path = self.create_personalized_path(student_id)
        recommendations = self.recommend_content(student_id, limit=5)
        return format_report(profile, analytics, path, recommendations)

    def export_report(self, student_id: str, output_dir: Path | None = None) -> Path:
        report = self.generate_report(student_id)
        target_dir = output_dir or (Path(__file__).resolve().parent.parent / "reports")
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / f"report_{student_id.upper()}.md"
        out_path.write_text(report, encoding="utf-8")
        return out_path
