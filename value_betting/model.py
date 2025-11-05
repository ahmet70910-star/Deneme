"""Expected goals modelling helpers for the value betting system."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
import pandas as pd
from pandas import DataFrame

EPSILON = 1e-9


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


@dataclass
class TeamXGProfile:
    team: str
    matches: float
    xg_for_per_match: float
    xg_against_per_match: float

    @classmethod
    def from_row(cls, row: pd.Series) -> "TeamXGProfile":
        return cls(
            team=str(row.get("normalized_team") or row.get("team")),
            matches=float(row.get("matches", 1.0) or 1.0),
            xg_for_per_match=float(row.get("xg_for_per_match", row.get("xg_for", 0.0))) or 0.0,
            xg_against_per_match=float(row.get("xg_against_per_match", row.get("xg_against", 0.0))) or 0.0,
        )


def _get_team_profile(team_xg_df: DataFrame, team_name: str) -> TeamXGProfile:
    if team_xg_df.empty:
        raise ValueError("Team xG dataframe is empty")
    mask = team_xg_df.get("normalized_team") == team_name
    if mask is not None and mask.any():
        row = team_xg_df.loc[mask].iloc[0]
        return TeamXGProfile.from_row(row)
    # Fallback: case-insensitive comparison on raw team column
    matches = team_xg_df[team_xg_df["team"].str.lower() == team_name.lower()]
    if not matches.empty:
        return TeamXGProfile.from_row(matches.iloc[0])
    # Final fallback: mean profile to avoid crashing the pipeline
    avg_for = float(team_xg_df["xg_for_per_match"].mean()) if "xg_for_per_match" in team_xg_df else 1.3
    avg_against = (
        float(team_xg_df["xg_against_per_match"].mean()) if "xg_against_per_match" in team_xg_df else 1.2
    )
    return TeamXGProfile(team=team_name, matches=1.0, xg_for_per_match=avg_for, xg_against_per_match=avg_against)


def compute_base_xg(
    home_team: str,
    away_team: str,
    league: str,
    season: int,
    team_xg_df: DataFrame,
) -> Tuple[float, float]:
    """Estimate base expected goals for a fixture using season-long xG metrics."""
    home_profile = _get_team_profile(team_xg_df, home_team)
    away_profile = _get_team_profile(team_xg_df, away_team)

    base_home = float(np.mean([home_profile.xg_for_per_match, away_profile.xg_against_per_match]))
    base_away = float(np.mean([away_profile.xg_for_per_match, home_profile.xg_against_per_match]))
    return base_home, base_away


def compute_form_factor(
    recent_matches: DataFrame,
    n: int = 5,
    home_away: str | None = None,
) -> float:
    """Compute a simple form factor within the range [0.90, 1.10]."""
    if recent_matches.empty:
        return 1.0
    df = recent_matches
    if home_away in {"home", "away"}:
        df = df[df["is_home"] == (home_away == "home")]
    df = df.head(n)
    if df.empty:
        return 1.0

    result_map = {"w": 1.0, "d": 0.5, "l": 0.0}
    normalized = df["result"].str.lower().str[0].map(result_map).fillna(0.5)
    score = normalized.mean()
    factor = 0.2 * float(score) + 0.9
    return _clamp(factor, 0.9, 1.1)


def compute_defense_factor(
    opponent_recent_matches: DataFrame,
    n: int = 5,
) -> float:
    """Compare goals conceded to xG conceded to derive a defensive adjustment."""
    if opponent_recent_matches.empty:
        return 1.0
    df = opponent_recent_matches.head(n)
    goals_conceded = float(df["goals_against"].sum())
    xg_conceded = float(df["xg_against"].sum())
    if xg_conceded <= EPSILON:
        return 1.0
    ratio = goals_conceded / max(xg_conceded, EPSILON)
    return _clamp(ratio, 0.8, 1.2)


def apply_adjustments(
    base_xg_home: float,
    base_xg_away: float,
    form_home: float,
    form_away: float,
    defense_away_facing_home: float,
    defense_home_facing_away: float,
) -> Tuple[float, float]:
    """Apply home/away, form, and defensive adjustments to base xG values."""
    lambda_home = base_xg_home * 1.10 * form_home * defense_away_facing_home
    lambda_away = base_xg_away * 0.95 * form_away * defense_home_facing_away
    return max(lambda_home, EPSILON), max(lambda_away, EPSILON)
