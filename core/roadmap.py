"""Rule-based roadmap recommendation engine and simple ROI model.

Rules
-----
1. gap = target score - current sub-area score; only gaps above MIN_GAP get an action.
2. Each sub-area maps to one initiative (see framework.INITIATIVES).
3. priority = gap x impact / effort  (bigger gap, higher impact, lower effort first).
4. Horizon from effort: <=2 Quick Win, 3 Medium, >=4 Long-term.
5. The people-side action comes from the ADKAR stage implied by the current score.

ROI assumptions (all visible and adjustable in the app)
------------------------------------------------------
* hours_saved is per department per week at full closure of the gap;
  the share realised is min(gap / 2, 1).
* benefit/year = hours_saved x realised share x working weeks x hourly cost (INR).
* cost is the one-off cost of the initiative for that department, in INR.
"""
from __future__ import annotations

import pandas as pd

from .framework import ADKAR_STAGES, INITIATIVES, adkar_stage

MIN_GAP = 0.05
HORIZON_ORDER = ["Quick Win", "Medium", "Long-term"]


def horizon_for(effort: int) -> str:
    if effort <= 2:
        return "Quick Win"
    return "Medium" if effort == 3 else "Long-term"


def build_roadmap(subarea_df: pd.DataFrame, target: float) -> pd.DataFrame:
    """Return one recommended action per sub-area that is below `target`, ranked per department."""
    rows = []
    for rec in subarea_df.itertuples(index=False):
        gap = target - rec.score
        if gap <= MIN_GAP:
            continue
        init = INITIATIVES[rec.subarea]
        rows.append(
            {
                "department": rec.department,
                "dimension": rec.dimension,
                "subarea": rec.subarea,
                "score": round(rec.score, 2),
                "gap": round(gap, 2),
                "initiative": init["title"],
                "effort": init["effort"],
                "impact": init["impact"],
                "priority": round(gap * init["impact"] / init["effort"], 2),
                "horizon": horizon_for(init["effort"]),
                "adkar_stage": adkar_stage(rec.score),
                "change_action": init["change_action"],
                "hours_saved": init["hours_saved"],
                "cost": init["cost"],
            }
        )
    columns = [
        "department", "dimension", "subarea", "score", "gap", "initiative", "effort", "impact",
        "priority", "horizon", "adkar_stage", "change_action", "hours_saved", "cost",
    ]
    out = pd.DataFrame(rows, columns=columns)
    if out.empty:
        return out
    out = out.sort_values(["department", "priority"], ascending=[True, False])
    out["rank"] = out.groupby("department").cumcount() + 1
    return out.reset_index(drop=True)


def add_roi(roadmap: pd.DataFrame, hourly_rate: float, weeks: int = 46) -> pd.DataFrame:
    """Add annual benefit, payback and net first-year value columns."""
    out = roadmap.copy()
    if out.empty:
        for col in ("annual_benefit", "payback_months", "net_year1", "net_3yr"):
            out[col] = []
        return out
    realised = (out["gap"] / 2).clip(upper=1)
    out["annual_benefit"] = (out["hours_saved"] * realised * weeks * hourly_rate).round(0)
    out["payback_months"] = (out["cost"] / (out["annual_benefit"] / 12)).round(1)
    out["net_year1"] = out["annual_benefit"] - out["cost"]
    out["net_3yr"] = out["annual_benefit"] * 3 - out["cost"]
    return out


def roi_summary(roadmap_roi: pd.DataFrame) -> pd.DataFrame:
    """Per-department totals: cost, annual benefit, net year-1 value, blended payback."""
    if roadmap_roi.empty:
        return pd.DataFrame(
            columns=["department", "actions", "cost", "annual_benefit", "net_year1", "net_3yr", "payback_months"]
        )
    g = roadmap_roi.groupby("department").agg(
        actions=("initiative", "count"), cost=("cost", "sum"),
        annual_benefit=("annual_benefit", "sum"), net_year1=("net_year1", "sum"),
        net_3yr=("net_3yr", "sum"),
    ).reset_index()
    g["payback_months"] = (g["cost"] / (g["annual_benefit"] / 12)).round(1)
    return g


ADKAR_HELP = {name: text for _, name, text in ADKAR_STAGES}
