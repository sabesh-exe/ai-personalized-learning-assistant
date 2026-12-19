"""Student profiling with K-Means clustering and learning style detection.

Uses scikit-learn's StandardScaler and KMeans when available, with a pure NumPy
fallback so the project runs cleanly even without scikit-learn installed.
"""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd

try:
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

PACE_TO_NUM = {"Slow": 1, "Medium": 2, "Fast": 3}
SKILL_TO_NUM = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}

CLUSTER_LABELS = {
    "high": "High-Achieving Self-Starter",
    "steady": "Consistent Builder",
    "paced": "Guided Learner",
    "needs_support": "At-Risk / Needs Support",
}


def compute_avg_score(student: Dict[str, Any]) -> float:
    """Return a student's mean module score, or 0.0 if none recorded."""
    scores = student.get("scores", {})
    if not scores:
        return 0.0
    return float(np.mean(list(scores.values())))


def _numpy_standardize(features: np.ndarray) -> np.ndarray:
    """Zero-mean, unit-variance standardization using NumPy."""
    mean = features.mean(axis=0)
    std = features.std(axis=0)
    std = np.where(std == 0, 1.0, std)
    return (features - mean) / std


def _numpy_kmeans(
    data: np.ndarray,
    n_clusters: int,
    random_state: int = 42,
    max_iter: int = 100,
) -> np.ndarray:
    """Lightweight deterministic K-Means clustering implemented in NumPy."""
    rng = np.random.default_rng(random_state)
    indices = rng.choice(len(data), size=n_clusters, replace=False)
    centroids = data[indices].copy()
    labels = np.zeros(len(data), dtype=int)

    for _ in range(max_iter):
        distances = np.linalg.norm(data[:, None, :] - centroids[None, :, :], axis=2)
        new_labels = np.argmin(distances, axis=1)
        if np.array_equal(labels, new_labels):
            break
        labels = new_labels
        for k in range(n_clusters):
            members = data[labels == k]
            if len(members) > 0:
                centroids[k] = members.mean(axis=0)

    return labels


class StudentProfiler:
    """Clusters students using K-Means and detects refined learning styles."""

    def __init__(self, students: List[Dict[str, Any]], n_clusters: int = 4) -> None:
        self.n_clusters = min(n_clusters, max(1, len(students)))
        self.backend = "scikit-learn" if HAS_SKLEARN else "numpy-fallback"
        self.scaler = StandardScaler() if HAS_SKLEARN else None
        self.kmeans = None
        self.cluster_names: Dict[int, str] = {}
        self.df = self._build_dataframe(students)
        self.fit_clusters()

    def _build_dataframe(self, students: List[Dict[str, Any]]) -> pd.DataFrame:
        rows = []
        for s in students:
            rows.append(
                {
                    "student_id": s["student_id"],
                    "name": s["name"],
                    "declared_style": s["learning_style"],
                    "skill_level": s["skill_level"],
                    "skill_num": SKILL_TO_NUM.get(s["skill_level"], 1),
                    "learning_pace": s["learning_pace"],
                    "pace_num": PACE_TO_NUM.get(s["learning_pace"], 2),
                    "completed_count": len(s.get("completed_modules", [])),
                    "avg_score": round(compute_avg_score(s), 2),
                    "engagement": float(s.get("engagement", 50)),
                    "streak_days": int(s.get("streak_days", 0)),
                }
            )
        return pd.DataFrame(rows)

    def refresh(self, students: List[Dict[str, Any]]) -> None:
        """Rebuild feature matrix and refit clusters after student updates."""
        self.n_clusters = min(self.n_clusters, max(1, len(students)))
        self.df = self._build_dataframe(students)
        self.fit_clusters()

    def fit_clusters(self) -> None:
        """Standardize learner metrics and assign interpretable K-Means segments."""
        feature_cols = ["avg_score", "engagement", "completed_count", "pace_num", "skill_num"]
        features = self.df[feature_cols].to_numpy(dtype=float)

        if len(self.df) < self.n_clusters or self.n_clusters <= 1:
            self.df["cluster"] = 0
            self.df["learner_segment"] = CLUSTER_LABELS["steady"]
            self.cluster_names = {0: CLUSTER_LABELS["steady"]}
            return

        if HAS_SKLEARN and self.scaler is not None:
            scaled = self.scaler.fit_transform(features)
            self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
            labels = self.kmeans.fit_predict(scaled)
        else:
            scaled = _numpy_standardize(features)
            labels = _numpy_kmeans(scaled, self.n_clusters, random_state=42)

        self.df["cluster"] = labels

        # Rank clusters by combined score + engagement + completions for readable names
        summary = (
            self.df.groupby("cluster")[["avg_score", "engagement", "completed_count"]]
            .mean()
            .assign(index=lambda d: d["avg_score"] * 0.45 + d["engagement"] * 0.4 + d["completed_count"] * 3.0)
            .sort_values("index", ascending=False)
        )
        ordered_keys = ["high", "steady", "paced", "needs_support"]
        self.cluster_names = {}
        for rank, cluster_id in enumerate(summary.index):
            label_key = ordered_keys[min(rank, len(ordered_keys) - 1)]
            self.cluster_names[int(cluster_id)] = CLUSTER_LABELS[label_key]

        self.df["learner_segment"] = self.df["cluster"].map(self.cluster_names)

    def detect_learning_style(self, student: Dict[str, Any]) -> Dict[str, Any]:
        """Combine declared learning style with behavioral signals to refine preference."""
        declared = student.get("learning_style", "Visual")
        avg_score = compute_avg_score(student)
        engagement = float(student.get("engagement", 50))
        pace = student.get("learning_pace", "Medium")
        has_scores = len(student.get("scores", {})) > 0

        if not has_scores:
            detected = declared
            reason = "Using declared preference (no completed module scores yet)."
        elif avg_score >= 82 and engagement >= 75:
            detected = "Visual"
            reason = "High accuracy and strong engagement indicate strong visual pattern mastery."
        elif avg_score >= 75 and engagement >= 60:
            detected = "Reading/Writing"
            reason = "Consistent scores with steady engagement align well with structured notes."
        elif pace == "Fast" and engagement >= 55:
            detected = "Kinesthetic"
            reason = "Fast learning pace with active engagement favors hands-on practice."
        else:
            detected = "Auditory"
            reason = "Moderate pace and score profile benefit from guided walkthroughs and explanation."

        return {
            "declared_style": declared,
            "detected_style": detected,
            "confidence": "High" if detected == declared or not has_scores else "Adaptive",
            "reason": reason,
        }

    def get_profile(self, student: Dict[str, Any]) -> Dict[str, Any]:
        """Return full learner profile including K-Means segment and style analysis."""
        row = self.df[self.df["student_id"] == student["student_id"]]
        segment = row.iloc[0]["learner_segment"] if not row.empty else CLUSTER_LABELS["steady"]
        cluster_id = int(row.iloc[0]["cluster"]) if not row.empty else 0
        style_info = self.detect_learning_style(student)

        return {
            "student_id": student["student_id"],
            "name": student["name"],
            "skill_level": student["skill_level"],
            "learning_pace": student["learning_pace"],
            "declared_style": style_info["declared_style"],
            "detected_style": style_info["detected_style"],
            "style_confidence": style_info["confidence"],
            "style_reason": style_info["reason"],
            "cluster_id": cluster_id,
            "learner_segment": segment,
            "clustering_backend": self.backend,
            "avg_score": round(compute_avg_score(student), 2),
            "engagement": student.get("engagement", 50),
            "streak_days": student.get("streak_days", 0),
        }

    def get_cluster_summary(self) -> List[Dict[str, Any]]:
        """Summarize cohort clusters for analytics and dashboard views."""
        summary = []
        for cluster_id, group in self.df.groupby("cluster"):
            summary.append(
                {
                    "cluster_id": int(cluster_id),
                    "segment": self.cluster_names.get(int(cluster_id), "Learner"),
                    "student_count": int(len(group)),
                    "avg_score": round(float(group["avg_score"].mean()), 1),
                    "avg_engagement": round(float(group["engagement"].mean()), 1),
                    "avg_completed": round(float(group["completed_count"].mean()), 1),
                }
            )
        return sorted(summary, key=lambda x: x["avg_score"], reverse=True)
