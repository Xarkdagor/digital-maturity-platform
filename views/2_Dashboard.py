"""Dashboard page: heatmap, radar comparison and score tables."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from core.charts import MAX_RADAR_SERIES, heatmap, radar
from core.db import ensure_db, responses_df
from core.framework import level_for
from core.scoring import (dimension_scores, heatmap_matrix, organisation_score,
                          overall_scores, subarea_scores)

ensure_db()
st.title("Dashboard")
responses = responses_df()
if responses.empty:
    st.warning("No assessments yet. Submit one on the Assessment page.")
    st.stop()

org = organisation_score(responses)
c1, c2 = st.columns(2)
c1.metric("Organisation score (1-5)", f"{org:.2f}")
c2.metric("Maturity level", level_for(org))

tab_heat, tab_radar, tab_table = st.tabs(["Heatmap", "Radar comparison", "Scores table"])

with tab_heat:
    matrix = heatmap_matrix(responses)
    st.plotly_chart(heatmap(matrix), width="stretch")
    weakest = matrix.stack().idxmin()
    strongest = matrix.stack().idxmax()
    st.caption(
        f"Strongest cell: {strongest[0]} / {strongest[1]} ({matrix.loc[strongest]:.1f}). "
        f"Weakest cell: {weakest[0]} / {weakest[1]} ({matrix.loc[weakest]:.1f})."
    )

with tab_radar:
    depts = sorted(responses["department"].unique())
    default = ["Finance"] if "Finance" in depts else depts[:1]
    picked = st.multiselect(
        f"Departments (up to {MAX_RADAR_SERIES})", depts, default=default,
        max_selections=MAX_RADAR_SERIES,
    )
    left, right = st.columns(2)
    level_of_detail = left.radio("Detail", ["Sub-areas (12 axes)", "Dimensions (3 axes)"], horizontal=True)
    target = right.slider("Target score", 2.0, 5.0, 3.5, 0.1)
    if not picked:
        st.info("Pick at least one department.")
    else:
        if level_of_detail.startswith("Sub"):
            table = subarea_scores(responses)
            table["axis"] = table["subarea"]
            order = (table[["dimension", "subarea"]].drop_duplicates()
                     .sort_values("dimension", kind="stable")["subarea"].tolist())
            series = {d: table[table.department == d].set_index("axis")["score"].reindex(order)
                      for d in picked}
        else:
            table = dimension_scores(responses)
            series = {d: table[table.department == d].set_index("dimension")["score"] for d in picked}
        st.plotly_chart(radar(series, target=target), width="stretch")

with tab_table:
    overall = overall_scores(responses).set_index("department")["score"].rename("Overall")
    wide = heatmap_matrix(responses).join(overall).sort_values("Overall", ascending=False).round(2)
    wide["Level"] = wide["Overall"].map(level_for)
    st.dataframe(wide, width="stretch")
    st.download_button("Download scores (CSV)", wide.to_csv().encode(), "maturity_scores.csv", "text/csv")
