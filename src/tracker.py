"""Progress tracking, gamification, analytics, and report generation."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import numpy as np


def calculate_gamification(student: Dict[str, Any], total_modules: int) -> Dict[str, Any]:
    """Compute XP, level, and earned badges from completed modules and streaks."""
    scores = student.get("scores", {})
    completed = student.get("completed_modules", [])
    streak = int(student.get("streak_days", 0))

    xp = 0
    for mid in completed:
        score = scores.get(mid, 60)
        xp += 100 + int(score * 1.5)
    xp += streak * 15

    level = max(1, xp // 300 + 1)
    badges: List[str] = []
    if len(completed) >= 1:
        badges.append("First Step")
    if len(completed) >= 3:
        badges.append("Momentum Builder")
    if len(completed) >= 5:
        badges.append("Halfway Hero")
    if len(completed) >= total_modules and total_modules > 0:
        badges.append("Curriculum Master")
    if scores and float(np.mean(list(scores.values()))) >= 85:
        badges.append("Top Scorer")
    if streak >= 7:
        badges.append("7-Day Streak")

    return {
        "xp": xp,
        "level": level,
        "streak_days": streak,
        "badges": badges,
    }


def record_module_completion(
    student: Dict[str, Any],
    content_id: str,
    score: float,
) -> Dict[str, Any]:
    """Update a student's completed modules, score, engagement, and streak."""
    clamped_score = max(0.0, min(100.0, float(score)))
    completed = student.setdefault("completed_modules", [])
    scores = student.setdefault("scores", {})

    if content_id not in completed:
        completed.append(content_id)
    scores[content_id] = round(clamped_score, 1)

    # Real-time engagement adjustment based on participation and performance
    delta = 4 if clamped_score >= 75 else 1
    student["engagement"] = int(min(100, student.get("engagement", 50) + delta))
    student["streak_days"] = int(student.get("streak_days", 0) + 1)

    # Auto-promote skill level when learner demonstrates strong mastery
    avg = float(np.mean(list(scores.values())))
    previous_level = student.get("skill_level", "Beginner")
    if student["skill_level"] == "Beginner" and len(completed) >= 3 and avg >= 75:
        student["skill_level"] = "Intermediate"
    elif student["skill_level"] == "Intermediate" and len(completed) >= 6 and avg >= 82:
        student["skill_level"] = "Advanced"

    return {
        "content_id": content_id,
        "score": round(clamped_score, 1),
        "new_average": round(avg, 2),
        "skill_level": student["skill_level"],
        "promoted": student["skill_level"] != previous_level,
    }


def get_student_analytics(
    student: Dict[str, Any],
    profile: Dict[str, Any],
    total_modules: int,
) -> Dict[str, Any]:
    """Aggregate individual learning analytics and gamification metrics."""
    completed = student.get("completed_modules", [])
    scores = student.get("scores", {})
    progress_pct = (len(completed) / total_modules * 100) if total_modules else 0.0
    avg_score = float(np.mean(list(scores.values()))) if scores else 0.0
    gamification = calculate_gamification(student, total_modules)

    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "learner_segment": profile["learner_segment"],
        "learning_style": profile["detected_style"],
        "skill_level": student["skill_level"],
        "learning_pace": student["learning_pace"],
        "completed_count": len(completed),
        "total_modules": total_modules,
        "progress_pct": round(progress_pct, 1),
        "average_score": round(avg_score, 1),
        "engagement_score": student.get("engagement", 50),
        "gamification": gamification,
    }


def get_cohort_analytics(
    students: List[Dict[str, Any]],
    total_modules: int,
    cluster_summary: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute cohort-wide KPIs and leaderboard."""
    if not students:
        return {}

    completion_rates = [len(s.get("completed_modules", [])) / total_modules * 100 for s in students]
    avg_scores = [
        float(np.mean(list(s["scores"].values()))) for s in students if s.get("scores")
    ]
    engagements = [float(s.get("engagement", 50)) for s in students]

    leaderboard = []
    for s in students:
        gam = calculate_gamification(s, total_modules)
        leaderboard.append(
            {
                "student_id": s["student_id"],
                "name": s["name"],
                "xp": gam["xp"],
                "level": gam["level"],
                "completed": len(s.get("completed_modules", [])),
                "streak_days": gam["streak_days"],
            }
        )
    leaderboard.sort(key=lambda x: x["xp"], reverse=True)

    return {
        "total_students": len(students),
        "avg_completion_pct": round(float(np.mean(completion_rates)), 1),
        "avg_score": round(float(np.mean(avg_scores)) if avg_scores else 0.0, 1),
        "avg_engagement": round(float(np.mean(engagements)), 1),
        "clusters": cluster_summary,
        "top_learners": leaderboard[:5],
    }


def format_report(
    profile: Dict[str, Any],
    analytics: Dict[str, Any],
    path: Dict[str, Any],
    recommendations: List[Dict[str, Any]],
) -> str:
    """Format a comprehensive personalized learning report as clean text/Markdown."""
    gam = analytics["gamification"]
    badges = ", ".join(gam["badges"]) if gam["badges"] else "None yet"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        f"# Personalized Learning Report — {profile['name']} ({profile['student_id']})",
        f"Generated: {timestamp}",
        "",
        "## Learner Profile",
        f"- Skill Level: {profile['skill_level']}",
        f"- Learning Pace: {profile['learning_pace']}",
        f"- Declared Style: {profile['declared_style']}",
        f"- Detected Style: {profile['detected_style']} ({profile['style_confidence']})",
        f"- Style Basis: {profile['style_reason']}",
        f"- K-Means Segment: {profile['learner_segment']} (Cluster {profile['cluster_id']})",
        "",
        "## Progress & Analytics",
        f"- Completion: {analytics['completed_count']}/{analytics['total_modules']} modules ({analytics['progress_pct']:.1f}%)",
        f"- Average Score: {analytics['average_score']:.1f}%",
        f"- Engagement Score: {analytics['engagement_score']}/100",
        f"- Gamification: Level {gam['level']} | {gam['xp']} XP | {gam['streak_days']}-day streak",
        f"- Badges: {badges}",
        "",
        "## Adaptive Learning Path",
        f"- Target Max Difficulty: {path['target_max_difficulty']}/3",
        f"- Adaptation Note: {path['adaptation_note']}",
        f"- Total Steps: {path['total_steps']} ({path['estimated_time']})",
    ]

    if path["path"]:
        for step in path["path"]:
            star = " [Style Match]" if step["style_match"] else ""
            lines.append(
                f"  {step['step']}. {step['title']} ({step['category']}, Difficulty {step['difficulty']}/3, {step['duration']}){star}"
            )
    else:
        lines.append("  All modules at this level are completed!")

    lines.extend(["", "## Top Content Recommendations"])
    if recommendations:
        for idx, rec in enumerate(recommendations, start=1):
            lines.append(
                f"  {idx}. {rec['title']} — {rec['match_score'] * 100:.1f}% match ({rec['reason']})"
            )
    else:
        lines.append("  No remaining recommendations for this filter.")

    lines.extend(
        [
            "",
            "## Study Tips",
            "- Study in focused 25-40 minute blocks with short breaks.",
            "- Build a small mini-project after each module to reinforce concepts.",
            "- Review prerequisite topics whenever a quiz score drops below 70%.",
        ]
    )
    return "\n".join(lines)
