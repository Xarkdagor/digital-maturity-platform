"""Assessment page: survey form that saves to the database and shows instant scores."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from core.db import department_names, ensure_db, responses_df, save_assessment
from core.framework import FRAMEWORK, all_questions, level_for
from core.scoring import dimension_scores, subarea_scores

ensure_db()
st.title("Assessment")
st.write(
    "Answer each statement from **1 (not true at all)** to **5 (fully true)**. "
    "Answer for the department as it is today, not as you would like it to be."
)

NEW = "+ Add a new department"
existing = department_names()
choice = st.selectbox("Department", existing + [NEW], key="dept_choice")
new_name = st.text_input("New department name", key="new_dept") if choice == NEW else ""
respondent = st.text_input("Your name (optional)", key="respondent")

questions = list(all_questions())
with st.form("assessment"):
    for dim, subs in FRAMEWORK.items():
        st.subheader(dim)
        for sub in subs:
            with st.expander(sub, expanded=False):
                for qid, qdim, qsub, text in questions:
                    if qdim == dim and qsub == sub:
                        st.radio(text, [1, 2, 3, 4, 5], index=None, horizontal=True, key=f"q{qid}")
    submitted = st.form_submit_button("Submit assessment", type="primary")

if submitted:
    department = new_name if choice == NEW else choice
    answers = {qid: st.session_state.get(f"q{qid}") for qid, *_ in questions}
    missing = [qid for qid, v in answers.items() if v is None]
    if not department.strip():
        st.error("Please enter a department name.")
    elif missing:
        st.error(f"{len(missing)} question(s) are still unanswered. Open each section and answer all questions.")
    else:
        save_assessment(department, respondent, answers)
        st.success(f"Saved. Thank you - {department.strip()} has been updated.")
        df = pd.DataFrame(
            [{"department": department.strip(), "dimension": d, "subarea": s,
              "question_id": q, "score": answers[q], "assessment_id": 0}
             for q, d, s, _ in questions]
        )
        dims = dimension_scores(df)
        cols = st.columns(len(dims))
        for col, row in zip(cols, dims.itertuples()):
            col.metric(row.dimension, f"{row.score:.2f}", level_for(row.score))
        st.dataframe(
            subarea_scores(df)[["dimension", "subarea", "score"]].round(2),
            hide_index=True, width="stretch",
        )
        st.caption("Open the Dashboard and Roadmap pages to see how this department compares.")
