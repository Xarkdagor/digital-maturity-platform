"""SQLite access layer: schema creation, seeding, reading and saving assessments."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pandas as pd

from .framework import all_questions

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("MATURITY_DB", ROOT / "maturity.db"))
SCHEMA_PATH = ROOT / "db" / "schema.sql"
DEFAULT_ORG = "Demo Organisation (India)"


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path or DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path: Path | str | None = None, reset: bool = False) -> None:
    """Create tables and load the question bank. With reset=True the file is recreated."""
    target = Path(path or DB_PATH)
    if reset and target.exists():
        target.unlink()
    with connect(target) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        question_id_map(conn)
        conn.execute("INSERT OR IGNORE INTO organisations (name) VALUES (?)", (DEFAULT_ORG,))


def question_id_map(conn: sqlite3.Connection) -> dict[int, int]:
    """Map framework question numbers to database ids, adding questions that are new.

    Framework numbers are positions, so they shift when the framework is edited. Stored
    questions are matched by dimension, sub-area and text instead and are never rewritten,
    so every saved answer stays attached to the wording it was given for.
    """
    stored = {
        (r["dimension"], r["subarea"], r["text"]): r["id"]
        for r in conn.execute("SELECT id, dimension, subarea, text FROM questions")
    }
    mapping = {}
    for number, *key in all_questions():
        key = tuple(key)
        if key not in stored:
            stored[key] = conn.execute(
                "INSERT INTO questions (dimension, subarea, text) VALUES (?,?,?)", key
            ).lastrowid
        mapping[number] = stored[key]
    return mapping


def ensure_db(path: Path | str | None = None) -> None:
    """Make sure the database exists and holds data; seed simulated data if it is empty."""
    target = Path(path or DB_PATH)
    init_db(target)
    with connect(target) as conn:
        count = conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0]
    if count == 0:
        from data.simulate import seed
        seed(target)


def _org_id(conn: sqlite3.Connection, org: str = DEFAULT_ORG) -> int:
    conn.execute("INSERT OR IGNORE INTO organisations (name) VALUES (?)", (org,))
    return conn.execute("SELECT id FROM organisations WHERE name=?", (org,)).fetchone()[0]


def get_or_create_department(conn: sqlite3.Connection, name: str, org: str = DEFAULT_ORG) -> int:
    """Return the department id. Names match regardless of case and extra spaces."""
    org_id = _org_id(conn, org)
    name = " ".join(name.split())
    rows = conn.execute(
        "SELECT id, name FROM departments WHERE organisation_id=?", (org_id,)
    ).fetchall()
    for row in rows:
        if " ".join(row["name"].split()).casefold() == name.casefold():
            return row["id"]
    return conn.execute(
        "INSERT INTO departments (organisation_id, name) VALUES (?,?)", (org_id, name)
    ).lastrowid


def save_assessment(
    department: str, respondent: str, answers: dict[int, int], path: Path | str | None = None
) -> int:
    """Store one completed survey. `answers` maps framework question number -> score (1-5)."""
    expected = {q[0] for q in all_questions()}
    if set(answers) != expected:
        raise ValueError("Every question must be answered exactly once.")
    if any(not 1 <= int(v) <= 5 for v in answers.values()):
        raise ValueError("Scores must be between 1 and 5.")
    department = department.strip()
    if not department:
        raise ValueError("Department name is required.")
    with connect(path) as conn:
        dept_id = get_or_create_department(conn, department)
        cur = conn.execute(
            "INSERT INTO assessments (department_id, respondent) VALUES (?,?)",
            (dept_id, respondent.strip() or "Anonymous"),
        )
        aid = cur.lastrowid
        ids = question_id_map(conn)
        conn.executemany(
            "INSERT INTO responses (assessment_id, question_id, score) VALUES (?,?,?)",
            [(aid, ids[qid], int(score)) for qid, score in answers.items()],
        )
    return aid


def responses_df(path: Path | str | None = None) -> pd.DataFrame:
    """One row per answer: department, dimension, subarea, question_id, score, assessment_id.

    Answers for sub-areas no longer in the framework are kept in the database but left out.
    """
    query = """
        SELECT d.name AS department, q.dimension, q.subarea, q.id AS question_id,
               r.score, r.assessment_id
        FROM responses r
        JOIN assessments a ON a.id = r.assessment_id
        JOIN departments d ON d.id = a.department_id
        JOIN questions q   ON q.id = r.question_id
    """
    with connect(path) as conn:
        df = pd.read_sql_query(query, conn)
    current = {(dim, sub) for _, dim, sub, _ in all_questions()}
    keep = [pair in current for pair in zip(df["dimension"], df["subarea"])]
    return df[pd.Series(keep, index=df.index, dtype=bool)].reset_index(drop=True)


def department_names(path: Path | str | None = None) -> list[str]:
    with connect(path) as conn:
        rows = conn.execute("SELECT name FROM departments ORDER BY name").fetchall()
    return [r[0] for r in rows]
