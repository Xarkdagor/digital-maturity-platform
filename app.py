"""Digital Maturity Assessment Platform - home page.

Run with:  streamlit run app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

from core.db import ensure_db, responses_df
from core.framework import LEVELS, level_description, level_for
from core.scoring import organisation_score, overall_scores

st.set_page_config(page_title="Digital Maturity Platform", page_icon=":bar_chart:", layout="wide")
ensure_db()


def home():
    st.title("Digital Maturity Assessment Platform")
    st.caption("Measure digital maturity across People, Process and Technology, then plan what to fix first.")

    responses = responses_df()
    if responses.empty:
        st.warning("No assessments yet. Submit one on the Assessment page.")
        return
    org = organisation_score(responses)
    level = level_for(org)

    c1, c2 = st.columns(2)
    c3, c4 = st.columns(2)
    c1.metric("Organisation score (1-5)", f"{org:.2f}")
    c2.metric("Maturity level", level, help=level_description(level))
    c3.metric("Departments assessed", responses["department"].nunique())
    c4.metric("Surveys submitted", responses["assessment_id"].nunique())

    st.subheader("Departments ranked by overall maturity")
    ranked = overall_scores(responses).sort_values("score", ascending=False)
    ranked["level"] = ranked["score"].map(level_for)
    ranked.columns = ["Department", "Score", "Level"]
    st.dataframe(
        ranked, hide_index=True, width="stretch",
        column_config={"Score": st.column_config.ProgressColumn(
            "Score", min_value=1, max_value=5, format="%.2f")},
    )

    st.subheader("How it works")
    st.markdown(
    """
1. **Assessment** - a department answers 48 questions, each scored 1 (not true) to 5 (fully true).
2. **Dashboard** - scores roll up into a heatmap and radar charts by department and dimension.
3. **Roadmap** - the engine compares each score with your target level and ranks the actions
   to close the gaps, with a change-management step and an ROI estimate for each.
"""
    )

    with st.expander("Maturity levels"):
        for lower, name, desc in LEVELS:
            st.markdown(f"**{name}** (from {lower:.1f}) - {desc}")

    st.info("The demo data is simulated. Submit your own survey on the Assessment page to add to it.")


st.navigation([
    st.Page(home, title="Home", default=True),
    st.Page("views/1_Assessment.py", title="Assessment"),
    st.Page("views/2_Dashboard.py", title="Dashboard"),
    st.Page("views/3_Roadmap.py", title="Roadmap"),
]).run()
