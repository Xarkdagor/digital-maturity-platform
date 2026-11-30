# Digital Maturity Assessment Platform

A web app that measures an organisation's **digital maturity across People, Process and Technology**,
shows where each department is strong or weak, and recommends a ranked roadmap with
change-management steps and an ROI estimate.

Built for the Digital Transformation-I final project (topic 7: Change Management Digital Maturity
Assessment Platform) for the **Indian context**. Uses Python, Streamlit, SQLite and Plotly.
Demo data is **simulated**.

| Heatmap | Radar comparison |
|---|---|
| ![heatmap](docs/heatmap.png) | ![radar](docs/radar.png) |

## Quick start

```bash
pip install -r requirements.txt
streamlit run app.py          # creates maturity.db and loads simulated data on first run
pytest                        # 17 tests: scoring, roadmap rules, ROI, database, every page
```

Optional: `python -m data.simulate --reset` rebuilds the database with fresh simulated data.

## Indian context

- **Questions** reflect Indian business reality: UPI payments and regional-language service, GST e-invoicing and
  e-way bills, API links to GST, banking and e-KYC services, connectivity outside metro cities, and hosting data in India.
- **Compliance** is part of the framework: the Digital Personal Data Protection (DPDP) Act, 2023 under Governance,
  and CERT-In incident-reporting directions (6-hour reporting) under Cybersecurity.
- **Initiatives** point to Indian options: India-region (MeitY-empanelled) cloud, NASSCOM FutureSkills Prime
  courses, and change communication in English and regional languages.
- **Money** is in rupees with lakh/crore formatting. Default staff cost is Rs 500 per hour (adjustable).
- Alignment with **Digital India** is a leadership question, not a claim that the tool is an official government assessment.

## What it does

| Page | Purpose |
|---|---|
| Home | Organisation score, maturity level and department ranking |
| Assessment | 48-question survey (1-5). Saves to SQLite and shows instant scores |
| Dashboard | Department x dimension heatmap, radar comparison (up to 3 departments, with target line), scores table |
| Roadmap | Ranked actions per department, ADKAR change step, cost / benefit / payback, CSV download |

## How scoring works

- 3 dimensions x 4 sub-areas x 4 questions = 48 questions, each scored 1-5.
- Sub-area score = mean of answers (all respondents). Dimension score = mean of its sub-areas.
  Department score = mean of its dimensions.
- Levels: Initial (1.0), Developing (2.0), Defined (3.0), Managed (4.0), Optimised (4.5).

## Roadmap engine rules (`core/roadmap.py`)

1. `gap = target - sub-area score`; only gaps above 0.05 produce an action.
2. Each sub-area maps to one initiative (`core/framework.py`).
3. `priority = gap x impact / effort`; ranked per department.
4. Horizon from effort: <=2 Quick Win, 3 Medium, >=4 Long-term.
5. The ADKAR stage (Awareness, Desire, Knowledge and Ability, Reinforcement) comes from the current score
   and selects the change-management action.
6. ROI: `annual benefit = hours saved x min(gap/2, 1) x 46 weeks x hourly cost`. Hours saved and costs (in rupees) are
   illustrative assumptions per initiative, stated in the app. Only staff time saved is counted; revenue and risk
   benefits are excluded, so the benefit is conservative. Change them in `core/framework.py`.

## Architecture

```
Streamlit pages (app.py, views/)  ->  core/scoring.py, core/roadmap.py, core/charts.py
                                      core/framework.py  (questions, levels, initiatives)
                                      core/db.py  ->  SQLite (db/schema.sql)  <-  data/simulate.py
```

```
app.py                Home page and navigation
views/                Assessment, Dashboard, Roadmap
core/framework.py     Dimensions, questions, levels, initiatives (edit here to change the model)
core/db.py            SQLite access and validation
core/scoring.py       Roll-up of answers into scores
core/roadmap.py       Recommendation rules and ROI model
core/charts.py        Heatmap and radar (Plotly)
data/simulate.py      Simulated department profiles
db/schema.sql         Tables and the v_subarea_scores view
tests/                pytest suite (core logic and Streamlit page tests)
```

Database tables: `organisations`, `departments`, `questions`, `assessments`, `responses`.
Scores are never stored: `core/scoring.py` computes them from the answers with pandas, so they cannot drift.
The `v_subarea_scores` view offers sub-area averages to SQL and BI tools; the app does not use it.

Questions are matched by dimension, sub-area and text. Editing a question's wording in `core/framework.py` adds
it as a new question; earlier answers keep their original wording and still count towards that sub-area. Answers
for a renamed or removed sub-area stay in the database but are left out of scores.

## Design choices

- **SQLite** keeps the project runnable on any laptop with no setup. Swapping to Firebase or Postgres
  only touches `core/db.py`.
- **Rule-based roadmap** instead of ML: every recommendation is explainable and traceable to a gap.
- **Framework as data**: questions and initiatives live in one file, so the model can be adapted to another
  organisation without touching code.

## Limitations and future work

- Simulated data; no authentication. Add login and per-organisation separation for real use.
- One initiative per sub-area; costs and hours saved are assumptions, not benchmarks.
- Future: weighted dimensions, re-assessment trends over time, PDF export, Power BI connection.

Reference: github.com/IBM/digital-maturity-model. Check current DPDP Act rules and CERT-In directions before relying on the compliance questions. ADKAR is Prosci's change-management model.
