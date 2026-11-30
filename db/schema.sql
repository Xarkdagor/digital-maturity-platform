PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS organisations (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS departments (
    id              INTEGER PRIMARY KEY,
    organisation_id INTEGER NOT NULL REFERENCES organisations(id),
    name            TEXT NOT NULL,
    UNIQUE (organisation_id, name)
);

CREATE TABLE IF NOT EXISTS questions (
    id        INTEGER PRIMARY KEY,
    dimension TEXT NOT NULL,
    subarea   TEXT NOT NULL,
    text      TEXT NOT NULL
);

-- One row per completed survey (a respondent answering for a department).
CREATE TABLE IF NOT EXISTS assessments (
    id            INTEGER PRIMARY KEY,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    respondent    TEXT NOT NULL DEFAULT 'Anonymous',
    submitted_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS responses (
    assessment_id INTEGER NOT NULL REFERENCES assessments(id) ON DELETE CASCADE,
    question_id   INTEGER NOT NULL REFERENCES questions(id),
    score         INTEGER NOT NULL CHECK (score BETWEEN 1 AND 5),
    PRIMARY KEY (assessment_id, question_id)
);

-- Convenience view for SQL and BI tools. The app itself computes scores in core/scoring.py.
CREATE VIEW IF NOT EXISTS v_subarea_scores AS
SELECT d.name AS department, q.dimension, q.subarea, AVG(r.score) AS score
FROM responses r
JOIN assessments a ON a.id = r.assessment_id
JOIN departments d ON d.id = a.department_id
JOIN questions q   ON q.id = r.question_id
GROUP BY d.name, q.dimension, q.subarea;
