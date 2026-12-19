"""JSON-backed data loading, validation, and persistence utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
REQUIRED_CONTENT_KEYS = {
    "title",
    "category",
    "difficulty",
    "duration_hours",
    "prerequisites",
    "description",
    "learning_style_preference",
}
VALID_LEARNING_STYLES = ("Visual", "Auditory", "Kinesthetic", "Reading/Writing")
VALID_SKILL_LEVELS = ("Beginner", "Intermediate", "Advanced")
VALID_PACES = ("Slow", "Medium", "Fast")


def load_learning_content(path: Path | None = None) -> Dict[str, Dict[str, Any]]:
    """Load and validate the learning content catalog from JSON."""
    file_path = path or (DEFAULT_DATA_DIR / "learning_content.json")
    with open(file_path, "r", encoding="utf-8") as handle:
        content: Dict[str, Dict[str, Any]] = json.load(handle)

    validate_learning_content(content)
    return content


def validate_learning_content(content: Dict[str, Dict[str, Any]]) -> None:
    """Validate required fields, difficulty range, and prerequisite references."""
    for module_id, meta in content.items():
        missing = REQUIRED_CONTENT_KEYS - set(meta.keys())
        if missing:
            raise ValueError(f"Module '{module_id}' is missing keys: {sorted(missing)}")
        if meta["difficulty"] not in (1, 2, 3):
            raise ValueError(f"Module '{module_id}' difficulty must be 1, 2, or 3.")
        if meta["learning_style_preference"] not in VALID_LEARNING_STYLES:
            raise ValueError(
                f"Module '{module_id}' has invalid learning style '{meta['learning_style_preference']}'."
            )
        for prereq in meta["prerequisites"]:
            if prereq not in content:
                raise ValueError(
                    f"Module '{module_id}' references unknown prerequisite '{prereq}'."
                )


def load_students(path: Path | None = None) -> List[Dict[str, Any]]:
    """Load student records from JSON and normalize optional fields."""
    file_path = path or (DEFAULT_DATA_DIR / "students.json")
    with open(file_path, "r", encoding="utf-8") as handle:
        students: List[Dict[str, Any]] = json.load(handle)

    for student in students:
        student.setdefault("completed_modules", [])
        student.setdefault("scores", {})
        student.setdefault("engagement", 50)
        student.setdefault("streak_days", 0)
        student.setdefault("skill_level", "Beginner")
        student.setdefault("learning_pace", "Medium")
    return students


def save_students(students: List[Dict[str, Any]], path: Path | None = None) -> None:
    """Persist student records back to JSON."""
    file_path = path or (DEFAULT_DATA_DIR / "students.json")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as handle:
        json.dump(students, handle, indent=2)
