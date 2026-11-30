"""Roadmap page: ranked recommendations, change-management steps and ROI estimate."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from core.db import ensure_db, responses_df
from core.format import inr, inr_short
from core.roadmap import ADKAR_HELP, HORIZON_ORDER, add_roi, build_roadmap, roi_summary
from core.scoring import subarea_scores

ensure_db()
st.title("Roadmap recommendations")
responses = responses_df()
if responses.empty:
    st.warning("No assessments yet. Submit one on the Assessment page.")
    st.stop()

st.write(
    "Each sub-area below your target gets a recommended initiative. Actions are ranked by "
    "**gap x impact / effort** and tagged Quick Win, Medium or Long-term by effort."
)

depts = sorted(responses["department"].unique())
c1, c2, c3 = st.columns(3)
dept = c1.selectbox("Department", ["All departments"] + depts)
target = c2.slider("Target score", 2.0, 5.0, 3.5, 0.1)
rate = c3.number_input("Average staff cost per hour (\u20b9)", min_value=100, max_value=5000, value=500, step=50)

roadmap = add_roi(build_roadmap(subarea_scores(responses), target), hourly_rate=rate)
view = roadmap if dept == "All departments" else roadmap[roadmap.department == dept]

if view.empty:
    st.success("No gaps: every sub-area meets the target. Raise the target to see more actions.")
    st.stop()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Actions", len(view))
m2.metric("One-off cost", inr_short(view["cost"].sum()))
m3.metric("Annual benefit", inr_short(view["annual_benefit"].sum()))
m4.metric("Net over 3 years", inr_short(view["net_3yr"].sum()))

st.subheader("Actions by horizon")
for horizon in HORIZON_ORDER:
    part = view[view.horizon == horizon].sort_values("priority", ascending=False)
    if part.empty:
        continue
    with st.expander(f"{horizon} ({len(part)})", expanded=horizon == "Quick Win"):
        shown = part[["department", "subarea", "initiative", "score", "gap", "priority",
                      "adkar_stage", "change_action"]].rename(columns={
            "department": "Department", "subarea": "Sub-area", "initiative": "Initiative",
            "score": "Score", "gap": "Gap", "priority": "Priority",
            "adkar_stage": "ADKAR stage", "change_action": "Change-management action"})
        st.dataframe(shown, hide_index=True, width="stretch")

st.subheader("Business impact")
summary = roi_summary(view)
for col in ("cost", "annual_benefit", "net_year1", "net_3yr"):
    summary[col] = summary[col].map(inr)
summary = summary.rename(columns={
    "department": "Department", "actions": "Actions", "cost": "Cost",
    "annual_benefit": "Annual benefit", "net_year1": "Net year 1",
    "net_3yr": "Net 3 years", "payback_months": "Payback (months)"})
st.dataframe(summary, hide_index=True, width="stretch")

with st.expander("Assumptions and ADKAR stages"):
    st.markdown(
        f"""
- Hours saved are per department per week at full closure of the gap; the share realised is `min(gap / 2, 1)`.
- Annual benefit = hours saved x share realised x 46 working weeks x {inr(rate)} per hour.
- Cost is the one-off estimate per department and initiative, in Indian rupees. All figures are illustrative and simulated.
- ADKAR stage comes from the current score: below 2.0 Awareness, below 3.0 Desire,
  below 4.0 Knowledge and Ability, otherwise Reinforcement.
"""
    )
    for name, text in ADKAR_HELP.items():
        st.markdown(f"**{name}** - {text}")

st.download_button("Download roadmap (CSV)", view.to_csv(index=False).encode(), "roadmap.csv", "text/csv")
