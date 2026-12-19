# AI Personalized Learning Assistant (Task AI-LT-002)

Free Online AI & Data Science Internship project for **Data Alcott Systems** (`AI-LT-002`).

- **Student:** Sabeshwaran M A
- **Student Code:** `DAS017639`
- **Task Link:** https://www.freeinternships.in/ai-data-science-internship/online-ai-data-science-internship-personalized-learning-assistant-ai-lt-002.php

## Features Implemented

- **Student Profiling (ML):** Uses `StandardScaler` and `KMeans` (`scikit-learn`) to segment learners by score, engagement, completed modules, pace, and skill level.
- **Learning Style Detection:** Combines declared preferences with behavioral performance signals to classify learners as `Visual`, `Auditory`, `Kinesthetic`, or `Reading/Writing`.
- **Adaptive Learning Path Generation:** Orders modules with prerequisite validation (topological sorting) and dynamically adjusts target difficulty based on performance.
- **Content Recommendation Engine:** Ranks uncompleted modules using a transparent weighted match score (learning style alignment, prerequisite readiness, and difficulty fit).
- **Progress Tracking & Real-Time Adaptation:** Logs completions, updates engagement and streaks, and auto-promotes skill levels on strong performance.
- **Gamification & Cohort Analytics:** Computes XP, levels, badges, cohort KPIs, K-Means segment summaries, and a top-5 leaderboard.
- **Report Generation:** Produces structured Markdown reports exported to `reports/report_<STUDENT_ID>.md`.

## Project Structure

```text
AI Personalized Learning Assistant/
├── data/
│   ├── learning_content.json   # 12 curated learning modules with prerequisites
│   └── students.json           # 20 sample student records
├── src/
│   ├── __init__.py
│   ├── assistant.py            # Main PersonalizedLearningAssistant facade
│   ├── data_manager.py         # JSON load, save, and schema validation
│   ├── profiler.py             # K-Means clustering & style detection
│   ├── recommender.py          # Adaptive path & content recommender
│   └── tracker.py              # Progress, gamification, analytics & reports
├── tests/
│   └── test_assistant.py       # Unit tests
├── main.py                     # Interactive CLI & showcase demo
├── requirements.txt
└── README.md
```

## Setup & Usage

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the interactive CLI:

```bash
python3 main.py
```

Run the automated showcase demo:

```bash
python3 main.py --demo
```

Run unit tests:

```bash
python3 -m unittest discover -s tests
```

## Submission Checklist

- [x] Complete personalized learning assistant in Python
- [x] Learning content JSON catalog implemented (12 modules)
- [x] Student profiling with K-Means implemented
- [x] Learning style detection working
- [x] Adaptive learning path generation implemented
- [x] Content recommendation engine working
- [x] Progress tracking & gamification implemented
- [x] Cohort analytics & report generation working
- [x] README.md with setup guide & task link
- [ ] Public GitHub repository with commit history
- [ ] Screenshots (5+) captured from running features
- [ ] Project report (1–2 pages)
- [ ] YouTube demo video uploaded
- [ ] Blog post submitted on `https://www.freeinternships.in/blog/` (Category: `Task Submit`, Title: `AI Personalized Learning Assistant - DAS017639`)
