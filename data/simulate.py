"""Generate simulated survey responses for demo departments.

Each department has a deliberately different profile (mean score per dimension) so the
heatmap and radar charts show clear strengths and weaknesses. Run with:

    python -m data.simulate            # adds data to maturity.db if it is empty
    python -m data.simulate --reset    # rebuild the database from scratch
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from core.db import DB_PATH, connect, get_or_create_department, init_db, question_id_map
from core.framework import all_questions

# department -> mean score for (People, Process, Technology)
PROFILES = {
    "IT": (3.6, 3.3, 4.4),
    "Finance": (3.9, 3.0, 1.9),
    "HR": (2.2, 2.0, 2.4),
    "Operations": (3.0, 3.4, 3.1),
    "Sales": (3.4, 3.0, 3.6),
    "Marketing": (3.7, 3.2, 3.5),
    "Customer Support": (2.8, 3.5, 2.6),
    "Procurement": (2.4, 2.2, 1.8),
}
RESPONDENTS_PER_DEPT = 3
SUBAREA_SPREAD = 0.45   # how far sub-areas drift from the dimension mean
RESPONDENT_NOISE = 0.7  # disagreement between respondents


def _clip(value: float) -> int:
    return max(1, min(5, round(value)))


def seed(path: Path | str | None = None, rng_seed: int = 42) -> int:
    """Insert simulated assessments. Returns the number of assessments created."""
    rng = random.Random(rng_seed)
    dim_index = {"People": 0, "Process": 1, "Technology": 2}
    questions = list(all_questions())
    created = 0
    with connect(path) as conn:
        ids = question_id_map(conn)
        for dept, means in PROFILES.items():
            dept_id = get_or_create_department(conn, dept)
            subarea_shift = {}
            for _, dim, sub, _ in questions:
                subarea_shift.setdefault((dim, sub), rng.gauss(0, SUBAREA_SPREAD))
            for n in range(1, RESPONDENTS_PER_DEPT + 1):
                cur = conn.execute(
                    "INSERT INTO assessments (department_id, respondent) VALUES (?,?)",
                    (dept_id, f"{dept} respondent {n}"),
                )
                rows = []
                for qid, dim, sub, _ in questions:
                    mean = means[dim_index[dim]] + subarea_shift[(dim, sub)]
                    rows.append((cur.lastrowid, ids[qid], _clip(rng.gauss(mean, RESPONDENT_NOISE))))
                conn.executemany(
                    "INSERT INTO responses (assessment_id, question_id, score) VALUES (?,?,?)", rows
                )
                created += 1
    return created


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="recreate the database first")
    args = parser.parse_args()
    init_db(DB_PATH, reset=args.reset)
    with connect(DB_PATH) as c:
        existing = c.execute("SELECT COUNT(*) FROM assessments").fetchone()[0]
    if existing and not args.reset:
        print(f"{existing} assessments already in {DB_PATH}; use --reset to rebuild.")
    else:
        print(f"Created {seed(DB_PATH)} assessments in {DB_PATH}")
