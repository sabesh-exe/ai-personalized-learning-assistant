"""Interactive CLI for the AI Personalized Learning Assistant (Task AI-LT-002)."""

from __future__ import annotations

import sys

from src.assistant import PersonalizedLearningAssistant


def print_header(title: str) -> None:
    print(f"\n{'=' * 64}")
    print(f"  {title}")
    print(f"{'=' * 64}")


def show_students(assistant: PersonalizedLearningAssistant) -> None:
    print_header("Registered Students")
    for s in assistant.list_students():
        print(
            f"  {s['student_id']} | {s['name']:<24} | {s['skill_level']:<12} | "
            f"{s['learning_style']:<15} | {s['completed_count']} completed"
        )


def show_profile(assistant: PersonalizedLearningAssistant, student_id: str) -> None:
    profile = assistant.get_student_profile(student_id)
    print_header(f"Learner Profile — {profile['name']} ({profile['student_id']})")
    print(f"  Skill Level      : {profile['skill_level']}")
    print(f"  Learning Pace    : {profile['learning_pace']}")
    print(f"  Declared Style   : {profile['declared_style']}")
    print(f"  Detected Style   : {profile['detected_style']} ({profile['style_confidence']})")
    print(f"  Style Basis      : {profile['style_reason']}")
    print(f"  K-Means Segment  : {profile['learner_segment']} (Cluster {profile['cluster_id']})")
    print(f"  Average Score    : {profile['avg_score']:.1f}%")
    print(f"  Engagement       : {profile['engagement']}/100")
    print(f"  Active Streak    : {profile['streak_days']} days")


def show_path(assistant: PersonalizedLearningAssistant, student_id: str) -> None:
    path = assistant.create_personalized_path(student_id)
    print_header(f"Adaptive Learning Path — {path['student_name']}")
    print(f"  Skill Level      : {path['skill_level']} | Target Max Difficulty: {path['target_max_difficulty']}/3")
    print(f"  Adaptation Note  : {path['adaptation_note']}")
    print(f"  Learning Style   : {path['learning_style']} | Estimated Time: {path['estimated_time']}")
    print()
    if not path["path"]:
        print("  All modules at this target difficulty are completed!")
        return
    for step in path["path"]:
        badge = " [Style Match]" if step["style_match"] else ""
        print(
            f"  {step['step']:>2}. {step['title']} ({step['category']}, "
            f"Diff {step['difficulty']}/3, {step['duration']}){badge}"
        )


def show_recommendations(
    assistant: PersonalizedLearningAssistant,
    student_id: str,
    topic: str | None = None,
) -> None:
    recs = assistant.recommend_content(student_id, topic=topic)
    title = f"Content Recommendations — {student_id.upper()}"
    if topic:
        title += f" (Topic: {topic})"
    print_header(title)
    if not recs:
        print("  No matching uncompleted modules found.")
        return
    for idx, rec in enumerate(recs, start=1):
        print(
            f"  {idx}. {rec['title']} [{rec['category']}] — {rec['match_score'] * 100:.1f}% match\n"
            f"     Diff {rec['difficulty']}/3 | {rec['duration']} | {rec['reason']}"
        )


def log_progress(assistant: PersonalizedLearningAssistant, student_id: str) -> None:
    print_header(f"Record Module Completion — {student_id.upper()}")
    print("  Available module IDs:")
    for mid, meta in assistant.learning_content.items():
        print(f"    - {mid:<22} ({meta['title']}, Diff {meta['difficulty']}/3)")
    content_id = input("\n  Enter module ID: ").strip()
    raw_score = input("  Enter score (0-100): ").strip()
    save_choice = input("  Save permanently to data/students.json? (y/N): ").strip().lower()
    result = assistant.track_progress(
        student_id,
        content_id,
        float(raw_score),
        persist=(save_choice == "y"),
    )
    print(f"\n  Recorded {result['content_id']} with score {result['score']}%.")
    print(f"  New Average Score : {result['new_average']:.1f}%")
    if result["promoted"]:
        print(f"  Skill Promoted!   : New level -> {result['skill_level']}")


def show_cohort_analytics(assistant: PersonalizedLearningAssistant) -> None:
    cohort = assistant.get_cohort_analytics()
    print_header("Cohort Analytics & K-Means Segments")
    print(f"  Total Students     : {cohort['total_students']}")
    print(f"  Avg Completion     : {cohort['avg_completion_pct']:.1f}%")
    print(f"  Avg Module Score   : {cohort['avg_score']:.1f}%")
    print(f"  Avg Engagement     : {cohort['avg_engagement']:.1f}/100")
    print("\n  K-Means Learner Segments:")
    for c in cohort["clusters"]:
        print(
            f"    - {c['segment']:<30} | n={c['student_count']:<2} | "
            f"Avg Score={c['avg_score']:>5.1f}% | Eng={c['avg_engagement']:>5.1f}"
        )
    print("\n  Top 5 Gamification Leaderboard:")
    for rank, row in enumerate(cohort["top_learners"], start=1):
        print(
            f"    {rank}. {row['name']:<24} ({row['student_id']}) | "
            f"Lv {row['level']} | {row['xp']} XP | Streak {row['streak_days']}d"
        )


def run_demo(assistant: PersonalizedLearningAssistant) -> None:
    print_header("FULL DEMO — AI Personalized Learning Assistant (AI-LT-002)")
    show_profile(assistant, "S001")
    show_path(assistant, "S001")
    show_recommendations(assistant, "S001")
    print_header("Simulating Real-Time Adaptation (S001 completes python_intermediate: 91%)")
    res = assistant.track_progress("S001", "python_intermediate", 91, persist=False)
    print(f"  Updated Average Score: {res['new_average']:.1f}% | Level: {res['skill_level']}")
    show_path(assistant, "S001")
    show_cohort_analytics(assistant)
    report_path = assistant.export_report("S001")
    print(f"\n  Exported sample report to: {report_path}")


def main() -> None:
    assistant = PersonalizedLearningAssistant()
    if "--demo" in sys.argv:
        run_demo(assistant)
        return

    print_header("AI Personalized Learning Assistant (Task AI-LT-002)")
    print("  Student: Sabeshwaran M A | Code: DAS017639 | Data Alcott Systems")

    while True:
        print("\nChoose an option:")
        print("  1. List all students")
        print("  2. View student profile & K-Means segment")
        print("  3. Generate adaptive learning path")
        print("  4. Get content recommendations")
        print("  5. Record module progress (real-time adaptation)")
        print("  6. View cohort analytics & leaderboard")
        print("  7. Generate & export full Markdown report")
        print("  8. Run automated showcase demo")
        print("  0. Exit")

        choice = input("\nEnter choice (0-8): ").strip()
        try:
            if choice == "0":
                print("Goodbye!")
                break
            if choice == "1":
                show_students(assistant)
            elif choice == "2":
                sid = input("Student ID (e.g. S001): ").strip()
                show_profile(assistant, sid)
            elif choice == "3":
                sid = input("Student ID (e.g. S001): ").strip()
                show_path(assistant, sid)
            elif choice == "4":
                sid = input("Student ID (e.g. S001): ").strip()
                topic = input("Optional topic filter (Programming/Data Science/Machine Learning/NLP/Deep Learning or blank): ").strip()
                show_recommendations(assistant, sid, topic=topic or None)
            elif choice == "5":
                sid = input("Student ID (e.g. S001): ").strip()
                log_progress(assistant, sid)
            elif choice == "6":
                show_cohort_analytics(assistant)
            elif choice == "7":
                sid = input("Student ID (e.g. S001): ").strip()
                report = assistant.generate_report(sid)
                print(f"\n{report}")
                saved = assistant.export_report(sid)
                print(f"\nSaved report to: {saved}")
            elif choice == "8":
                run_demo(assistant)
            else:
                print("Invalid choice. Please enter a number from 0 to 8.")
        except (KeyError, ValueError) as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
