from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
from scipy.stats import poisson, skellam

from .utils import setup_logger

logger = setup_logger("model")


def calculate_goal_probabilities(avg_goals: float, max_goals: int = 6) -> np.ndarray:
    """Poisson probability mass for 0..max_goals given average goals.

    Parameters
    - avg_goals: Expected goals (lambda)
    - max_goals: Max goals to compute pmf up to (inclusive)
    """
    lam = max(0.01, float(avg_goals))
    ks = np.arange(0, max_goals + 1)
    return poisson.pmf(ks, mu=lam)


def calculate_over_under_odds(goal_probs: np.ndarray) -> Dict[str, float]:
    """Calculate Over/Under market probabilities (0.5, 1.5, 2.5) and return probs.

    Input goal_probs represents distribution of total goals.
    Returns a mapping from market name to probability.
    """
    ks = np.arange(len(goal_probs))
    cdf = np.cumsum(goal_probs)
    # P(X <= t)
    def p_under(th: float) -> float:
        # under 2.5 means goals <= 2
        t = int(np.floor(th))
        t = min(t, len(goal_probs) - 1)
        return float(cdf[t])

    def p_over(th: float) -> float:
        return float(1.0 - p_under(th))

    markets = {
        "over_0.5": p_over(0.5),
        "under_0.5": p_under(0.5),
        "over_1.5": p_over(1.5),
        "under_1.5": p_under(1.5),
        "over_2.5": p_over(2.5),
        "under_2.5": p_under(2.5),
    }
    return markets


def convert_probability_to_odds(p: float) -> float:
    """Convert probability to decimal odds, guarding against edge cases."""
    p = float(max(min(p, 0.999999), 1e-6))
    return float(1.0 / p)


def build_poisson_model(adjusted_xg: Dict[str, float], max_goals: int = 6) -> Dict[str, np.ndarray]:
    """Build independent goal distributions for home and away given adjusted xG.

    Returns a dict with keys: 'home', 'away', 'total'
    """
    h = float(adjusted_xg.get("home_xg", 1.4))
    a = float(adjusted_xg.get("away_xg", 1.1))
    home_p = calculate_goal_probabilities(h, max_goals=max_goals)
    away_p = calculate_goal_probabilities(a, max_goals=max_goals)
    # Total goals of two independent Poissons is Poisson with lambda = sum
    total_p = calculate_goal_probabilities(h + a, max_goals=max_goals * 2)
    return {"home": home_p, "away": away_p, "total": total_p}


def calculate_match_probabilities(
    home_team: str,
    away_team: str,
    home_xg: float,
    away_xg: float,
    max_goals: int = 10,
) -> Dict[str, float]:
    """Compute key market probabilities using Poisson/Skellam approximations.

    - 1X2 via Skellam on goal difference (home_xg - away_xg)
    - Over/Under using total goals Poisson
    """
    probs: Dict[str, float] = {}
    lam_home = max(0.01, float(home_xg))
    lam_away = max(0.01, float(away_xg))

    # 1X2 via Skellam
    # P(home win) = P(D > 0), draw = P(D=0), away = P(D < 0)
    # Summation up to a reasonable range for stability
    ks = np.arange(-max_goals, max_goals + 1)
    diff_p = skellam.pmf(ks, mu1=lam_home, mu2=lam_away)
    p_draw = float(diff_p[ks == 0].sum())
    p_home = float(diff_p[ks > 0].sum())
    p_away = float(diff_p[ks < 0].sum())

    probs.update({
        "home_win": p_home,
        "draw": p_draw,
        "away_win": p_away,
    })

    # Over/Under markets on total goals
    total_p = calculate_goal_probabilities(lam_home + lam_away, max_goals=max_goals)
    probs.update(calculate_over_under_odds(total_p))
    return probs


def generate_model_odds(probabilities: Dict[str, float]) -> Dict[str, float]:
    """Convert probability mapping to decimal odds mapping."""
    return {k: convert_probability_to_odds(v) for k, v in probabilities.items()}
