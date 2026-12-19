"""Adaptive learning path generation and deterministic content recommendation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .profiler import compute_avg_score

SKILL_MAX_DIFFICULTY = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}


def recommended_max_difficulty(student: Dict[str, Any]) -> int:
    """Adjust target difficulty dynamically using skill level and recent scores."""
    base = SKILL_MAX_DIFFICULTY.get(student.get("skill_level", "Beginner"), 1)
    scores = student.get("scores", {})
    if not scores:
        return base

    avg_score = compute_avg_score(student)
    if avg_score >= 85 and base < 3:
        return base + 1
    if avg_score < 60 and base > 1:
        return base - 1
    return base


class AdaptiveRecommender:
    """Generates prerequisite-valid learning paths and scored recommendations."""

    def __init__(self, learning_content: Dict[str, Dict[str, Any]]) -> None:
        self.content = learning_content

    def _topological_sort(self, candidate_ids: List[str]) -> List[str]:
        """Order modules so prerequisites come before dependent modules."""
        candidate_set = set(candidate_ids)
        ordered: List[str] = []
        remaining = set(candidate_ids)

        while remaining:
            ready = [
                mid
                for mid in remaining
                if all(p not in candidate_set or p in ordered for p in self.content[mid]["prerequisites"])
            ]
            if not ready:
                # Fallback if cyclic or unmet external prereqs exist
                ready = sorted(remaining, key=lambda m: (self.content[m]["difficulty"], m))
            ready.sort(key=lambda m: (self.content[m]["difficulty"], self.content[m]["duration_hours"], m))
            next_id = ready[0]
            ordered.append(next_id)
            remaining.remove(next_id)

        return ordered

    def create_learning_path(
        self,
        student: Dict[str, Any],
        detected_style: str,
        include_completed: bool = False,
    ) -> Dict[str, Any]:
        """Build a personalized, prerequisite-aware, adaptive learning path."""
        completed = set(student.get("completed_modules", []))
        target_diff = recommended_max_difficulty(student)

        eligible: List[str] = []
        for mid, meta in self.content.items():
            if not include_completed and mid in completed:
                continue
            if meta["difficulty"] <= target_diff:
                eligible.append(mid)

        # Ensure any required prerequisite of an eligible module is included if not yet completed
        queue = list(eligible)
        seen = set(eligible)
        while queue:
            current = queue.pop()
            for prereq in self.content[current]["prerequisites"]:
                if prereq not in seen and (include_completed or prereq not in completed):
                    seen.add(prereq)
                    eligible.append(prereq)
                    queue.append(prereq)

        ordered_ids = self._topological_sort(eligible)
        steps = []
        total_hours = 0
        for idx, mid in enumerate(ordered_ids, start=1):
            meta = self.content[mid]
            total_hours += int(meta["duration_hours"])
            style_match = meta["learning_style_preference"] == detected_style
            steps.append(
                {
                    "step": idx,
                    "content_id": mid,
                    "title": meta["title"],
                    "category": meta["category"],
                    "difficulty": meta["difficulty"],
                    "duration": f"{meta['duration_hours']} hours",
                    "duration_hours": meta["duration_hours"],
                    "prerequisites": meta["prerequisites"],
                    "learning_style_preference": meta["learning_style_preference"],
                    "style_match": style_match,
                    "description": meta["description"],
                }
            )

        adaptation_note = self._adaptation_message(student, target_diff)
        return {
            "student_id": student["student_id"],
            "student_name": student["name"],
            "skill_level": student["skill_level"],
            "target_max_difficulty": target_diff,
            "adaptation_note": adaptation_note,
            "learning_style": detected_style,
            "learning_pace": student["learning_pace"],
            "total_steps": len(steps),
            "estimated_hours": total_hours,
            "estimated_time": f"{total_hours} hours",
            "path": steps,
        }

    def _adaptation_message(self, student: Dict[str, Any], target_diff: int) -> str:
        base = SKILL_MAX_DIFFICULTY.get(student.get("skill_level", "Beginner"), 1)
        avg_score = compute_avg_score(student)
        if not student.get("scores"):
            return f"Standard difficulty cap ({target_diff}/3) based on {student['skill_level']} skill level."
        if target_diff > base:
            return (
                f"Accelerated to difficulty {target_diff}/3 (strong {avg_score:.1f}% average score)."
            )
        if target_diff < base:
            return (
                f"Adjusted down to difficulty {target_diff}/3 to reinforce fundamentals ({avg_score:.1f}% avg)."
            )
        return f"Holding steady at difficulty {target_diff}/3 ({avg_score:.1f}% average score)."

    def recommend_content(
        self,
        student: Dict[str, Any],
        detected_style: str,
        topic: Optional[str] = None,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """Score and rank uncompleted modules deterministically."""
        completed = set(student.get("completed_modules", []))
        target_diff = recommended_max_difficulty(student)
        recommendations: List[Dict[str, Any]] = []

        for mid, meta in self.content.items():
            if mid in completed:
                continue
            if topic and meta["category"].lower() != topic.lower():
                continue

            # Transparent weighted scoring (0.0 to 1.0)
            score = 0.0
            reasons: List[str] = []

            # 1. Learning style alignment (35%)
            if meta["learning_style_preference"] == detected_style:
                score += 0.35
                reasons.append(f"matches {detected_style} style")
            else:
                score += 0.12

            # 2. Prerequisite readiness (35%)
            prereqs = meta["prerequisites"]
            if not prereqs:
                score += 0.35
                reasons.append("no prerequisites")
            else:
                met = sum(1 for p in prereqs if p in completed)
                ratio = met / len(prereqs)
                score += 0.35 * ratio
                if ratio == 1.0:
                    reasons.append("all prerequisites met")
                elif met > 0:
                    reasons.append(f"{met}/{len(prereqs)} prerequisites met")
                else:
                    reasons.append("needs prerequisites")

            # 3. Difficulty fit (30%)
            diff_gap = abs(meta["difficulty"] - target_diff)
            if meta["difficulty"] <= target_diff:
                diff_score = 0.30 if diff_gap == 0 else max(0.18, 0.30 - 0.08 * diff_gap)
                reasons.append(f"fits level {target_diff}/3")
            else:
                diff_score = max(0.05, 0.20 - 0.10 * diff_gap)
                reasons.append("stretch module")
            score += diff_score

            recommendations.append(
                {
                    "content_id": mid,
                    "title": meta["title"],
                    "category": meta["category"],
                    "difficulty": meta["difficulty"],
                    "duration": f"{meta['duration_hours']} hours",
                    "learning_style_preference": meta["learning_style_preference"],
                    "match_score": round(min(score, 0.99), 3),
                    "reason": ", ".join(reasons),
                    "description": meta["description"],
                }
            )

        recommendations.sort(key=lambda r: (r["match_score"], -r["difficulty"]), reverse=True)
        return recommendations[:limit]
