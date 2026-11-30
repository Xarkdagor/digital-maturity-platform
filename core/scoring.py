"""Turn raw 1-5 answers into sub-area, dimension and overall scores."""
from __future__ import annotations

import pandas as pd

from .framework import DIMENSIONS


def subarea_scores(responses: pd.DataFrame) -> pd.DataFrame:
    """Mean score per department x dimension x sub-area (all respondents averaged)."""
    return (
        responses.groupby(["department", "dimension", "subarea"], as_index=False)["score"].mean()
    )


def dimension_scores(responses: pd.DataFrame) -> pd.DataFrame:
    """Mean of the sub-area scores per department x dimension (sub-areas weigh equally)."""
    sub = subarea_scores(responses)
    return sub.groupby(["department", "dimension"], as_index=False)["score"].mean()


def overall_scores(responses: pd.DataFrame) -> pd.DataFrame:
    """Mean of the dimension scores per department (dimensions weigh equally)."""
    dim = dimension_scores(responses)
    return dim.groupby("department", as_index=False)["score"].mean()


def heatmap_matrix(responses: pd.DataFrame) -> pd.DataFrame:
    """Department rows x dimension columns, ordered by overall score (best first)."""
    dim = dimension_scores(responses)
    matrix = dim.pivot(index="department", columns="dimension", values="score")
    matrix = matrix.reindex(columns=[d for d in DIMENSIONS if d in matrix.columns])
    return matrix.loc[matrix.mean(axis=1).sort_values(ascending=False).index]


def organisation_score(responses: pd.DataFrame) -> float:
    """Organisation-wide score: mean of department overall scores."""
    return float(overall_scores(responses)["score"].mean())
