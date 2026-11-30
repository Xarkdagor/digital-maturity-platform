"""Plotly charts: department x dimension heatmap and radar comparison.

Colours follow a validated palette: a one-hue blue ramp for magnitude (heatmap) and the first
three categorical slots for radar series (the set that stays distinguishable for colour-blind
readers). Text always uses neutral ink, never series colours.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

INK = "#191919"
INK_SECONDARY = "#666666"
GRID = "#e3e3e3"
SURFACE = "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894"]  # blue, orange, aqua (categorical slots 1-3)
MAX_RADAR_SERIES = len(SERIES)

# Sequential blue ramp, light -> dark (steps 100..700), mapped to scores 1..5.
BLUE_RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
COLORSCALE = [(i / (len(BLUE_RAMP) - 1), c) for i, c in enumerate(BLUE_RAMP)]


def _layout(fig: go.Figure, title: str, height: int, top: int = 60) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0, y=1, yref="container", yanchor="top", pad=dict(t=12), font=dict(size=16, color=INK)),
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, height=height,
        font=dict(color=INK_SECONDARY, size=13),
        margin=dict(l=10, r=10, t=top, b=10),
    )
    return fig


def heatmap(matrix: pd.DataFrame, title: str = "Maturity by department and dimension") -> go.Figure:
    """matrix: department rows x dimension columns, values 1-5."""
    text_colors = [
        [INK if v < 3.3 else "#ffffff" for v in row] for row in matrix.to_numpy()
    ]
    annotations = []
    for i, dept in enumerate(matrix.index):
        for j, dim in enumerate(matrix.columns):
            v = matrix.iloc[i, j]
            annotations.append(
                dict(x=dim, y=dept, text=f"{v:.1f}", showarrow=False,
                     font=dict(color=text_colors[i][j], size=14))
            )
    fig = go.Figure(
        go.Heatmap(
            z=matrix.to_numpy(), x=list(matrix.columns), y=list(matrix.index),
            zmin=1, zmax=5, colorscale=COLORSCALE, xgap=2, ygap=2,
            colorbar=dict(title=dict(text="Score", font=dict(color=INK_SECONDARY)),
                          tickvals=[1, 2, 3, 4, 5], outlinewidth=0, thickness=14),
            hovertemplate="%{y} - %{x}<br>Score %{z:.2f}<extra></extra>",
        )
    )
    fig.update_layout(annotations=annotations)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=INK, size=13))
    fig.update_xaxes(side="top", showgrid=False, tickfont=dict(color=INK, size=13))
    return _layout(fig, title, height=160 + 52 * len(matrix), top=100)


def radar(
    scores: dict[str, pd.Series], target: float | None = None, title: str = "Maturity profile"
) -> go.Figure:
    """scores: {department name: Series indexed by axis label}. At most three departments."""
    if len(scores) > MAX_RADAR_SERIES:
        raise ValueError(f"Radar supports at most {MAX_RADAR_SERIES} departments.")
    fig = go.Figure()
    axes = None
    for (name, series), colour in zip(scores.items(), SERIES):
        axes = list(series.index)
        theta = axes + [axes[0]]
        r = list(series.values) + [series.values[0]]
        fig.add_trace(
            go.Scatterpolar(
                r=r, theta=theta, name=name, mode="lines+markers",
                line=dict(color=colour, width=2),
                marker=dict(size=8, color=colour, line=dict(color=SURFACE, width=2)),
                fill="toself" if len(scores) == 1 else None,
                fillcolor="rgba(37,125,224,0.12)" if len(scores) == 1 else None,
                hovertemplate="%{theta}<br>" + name + ": %{r:.2f}<extra></extra>",
            )
        )
    if target is not None and axes:
        fig.add_trace(
            go.Scatterpolar(
                r=[target] * (len(axes) + 1), theta=axes + [axes[0]], name=f"Target ({target:.1f})",
                mode="lines", line=dict(color=INK_SECONDARY, width=2, dash="dash"),
                hovertemplate="Target %{r:.1f}<extra></extra>",
            )
        )
    fig.update_layout(
        polar=dict(
            bgcolor=SURFACE,
            radialaxis=dict(range=[1, 5], tickvals=[1, 2, 3, 4, 5], gridcolor=GRID,
                            linecolor=GRID, tickfont=dict(color=INK_SECONDARY, size=11)),
            angularaxis=dict(gridcolor=GRID, linecolor=GRID, tickfont=dict(color=INK, size=12)),
        ),
        legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", font=dict(color=INK)),
    )
    _layout(fig, title, height=520)
    return fig.update_layout(margin=dict(l=130, r=130))  # room for long axis labels
