from __future__ import annotations

from typing import Dict, Optional

import numpy as np
import pandas as pd

from .utils import setup_logger

logger = setup_logger("feature_engineering")


def _last_n_sorted(df: pd.DataFrame, team_col: str, team: str, n: int) -> pd.DataFrame:
    dff = df[df[team_col] == team].copy()
    if "date" in dff.columns:
        dff = dff.sort_values("date", ascending=False)
    return dff.head(n)


def calculate_team_xg(team: str, matches_df: pd.DataFrame, last_n_matches: int = 6) -> float:
    """Compute average xG for a team over last N matches.

    Parameters
    - team: Team name
    - matches_df: DataFrame with columns ['team', 'xg_for', 'date']
    - last_n_matches: Number of recent matches to consider

    Returns
    - Average xG (float). Defaults to league/global mean if insufficient data.
    """
    if matches_df is None or matches_df.empty:
        return 1.25
    cols = set(matches_df.columns.str.lower())
    if "team" not in matches_df.columns:
        return 1.25
    dff = _last_n_sorted(matches_df, "team", team, last_n_matches)
    if dff.empty:
        # fall back to overall mean across dataframe
        val = pd.to_numeric(matches_df.get("xg_for"), errors="coerce").dropna().mean()
        return float(val) if pd.notnull(val) else 1.25
    val = pd.to_numeric(dff.get("xg_for"), errors="coerce").dropna().mean()
    if pd.isnull(val):
        val = pd.to_numeric(matches_df.get("xg_for"), errors="coerce").dropna().mean()
    return float(val) if pd.notnull(val) else 1.25


def calculate_form_factor(team: str, results_df: pd.DataFrame, last_n_matches: int = 5) -> float:
    """Calculate a simple form factor in [0, 1] based on last N results.

    Expects a column 'result' with values like 'W', 'D', 'L' for the team rows.
    If missing, returns 1.0 as neutral.
    """
    if results_df is None or results_df.empty or "result" not in results_df.columns:
        return 1.0
    dff = _last_n_sorted(results_df, "team", team, last_n_matches)
    if dff.empty:
        return 1.0
    pts_map = {"W": 3, "D": 1, "L": 0}
    pts = dff["result"].astype(str).str.upper().map(pts_map).fillna(1).sum()
    max_pts = 3 * max(1, len(dff))
    return float(pts) / float(max_pts) if max_pts > 0 else 1.0


def calculate_defense_factor(opponent: str, matches_df: pd.DataFrame, last_n_matches: int = 6) -> float:
    """Estimate opponent defense factor based on xG conceded in last N.

    Returns a factor around 1.0 where <1 implies strong defense (concedes low xG),
    >1 implies weak defense. Computed as opponent_avg_conceded / league_avg_conceded,
    clipped to [0.6, 1.4].
    """
    if matches_df is None or matches_df.empty:
        return 1.0
    if "team" not in matches_df.columns or "xg_against" not in matches_df.columns:
        return 1.0
    opp_recent = _last_n_sorted(matches_df, "team", opponent, last_n_matches)
    opp_conc = pd.to_numeric(opp_recent.get("xg_against"), errors="coerce").dropna()
    if opp_conc.empty:
        return 1.0
    league_conc = pd.to_numeric(matches_df.get("xg_against"), errors="coerce").dropna()
    if league_conc.empty:
        return 1.0
    opp_avg = opp_conc.mean()
    league_avg = league_conc.mean()
    if league_avg <= 0:
        return 1.0
    factor = float(opp_avg / league_avg)
    return float(np.clip(factor, 0.6, 1.4))


def apply_adjustments(base_xg: float, team: str, opponent: str, is_home: bool, config: Dict) -> float:
    """Apply home/away, form and defense adjustments to base xG.

    Reads optional runtime factors prepared upstream in config['_runtime']['factors']
    where each key is a tuple (team, opponent) mapping to {'form': float, 'defense': float}.
    If factors are missing, defaults to neutral (1.0).
    """
    adj = float(base_xg)
    adj_cfg = (config or {}).get("adjustments", {})
    if is_home:
        adj *= float(adj_cfg.get("home_advantage", 1.10))
    else:
        adj *= float(adj_cfg.get("away_disadvantage", 0.95))

    form_w = float(adj_cfg.get("form_weight", 0.15))
    def_w = float(adj_cfg.get("defense_weight", 0.20))

    # Fetch optional precomputed factors from runtime config
    rt = (config or {}).get("_runtime", {})
    factors = rt.get("factors", {}) if isinstance(rt, dict) else {}
    key = (str(team), str(opponent), bool(is_home))
    fvals = factors.get(key, {}) if isinstance(factors, dict) else {}
    form_factor = float(fvals.get("form", 1.0))
    defense_factor = float(fvals.get("defense", 1.0))

    # Integrate factors multiplicatively around 1.0 baseline using weights
    adj *= max(0.01, 1.0 + form_w * (form_factor - 1.0))
    adj *= max(0.01, 1.0 + def_w * (defense_factor - 1.0))
    return float(max(adj, 0.01))
