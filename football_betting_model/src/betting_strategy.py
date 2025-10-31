from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .utils import load_config, setup_logger

logger = setup_logger("betting_strategy")

BETTING_THRESHOLDS: Dict[str, float] = load_config().get(
    "thresholds",
    {
        "alpha_threshold": 0.15,
        "min_probability": 0.40,
        "min_bookmaker_odds": 1.50,
        "max_stake_percentage": 0.10,
        "kelly_fraction": 0.25,
    },
)


def calculate_expected_value(probability: float, decimal_odds: float) -> float:
    """Expected value per unit stake for a bet.

    EV = p * (odds - 1) - (1 - p)
    """
    p = float(probability)
    o = float(decimal_odds)
    return p * (o - 1.0) - (1.0 - p)


def find_value_bets(
    model_probs: Dict[str, float],
    bookmaker_odds: Dict[str, float],
    thresholds: Optional[Dict[str, float]] = None,
) -> List[Dict]:
    """Identify value bets comparing model probabilities with bookmaker odds.

    Returns list of dicts with fields: market, prob, model_odd, bookmaker_odd, alpha, ev
    alpha = p_model - (1/odds)
    """
    thr = thresholds or BETTING_THRESHOLDS
    out: List[Dict] = []
    for market, p_model in model_probs.items():
        o_book = bookmaker_odds.get(market)
        if o_book is None or o_book <= 0:
            continue
        implied = 1.0 / o_book
        alpha = p_model - implied
        ev = calculate_expected_value(p_model, o_book)
        if (
            alpha >= float(thr.get("alpha_threshold", 0.15))
            and p_model >= float(thr.get("min_probability", 0.0))
            and o_book >= float(thr.get("min_bookmaker_odds", 1.0))
        ):
            out.append(
                {
                    "market": market,
                    "prob": p_model,
                    "model_odd": (1.0 / max(1e-6, p_model)),
                    "bookmaker_odd": o_book,
                    "alpha": alpha,
                    "ev": ev,
                }
            )
    return out


def kelly_criterion(
    probability: float,
    odds: float,
    bankroll: float,
    fraction: float = 0.25,
    max_stake_cap: Optional[float] = None,
) -> float:
    """Compute fractional Kelly stake, capped at 10% bankroll or provided cap.

    Returns stake amount (not fraction).
    """
    p = float(probability)
    b = float(odds) - 1.0
    if b <= 0:
        return 0.0
    f_star = (b * p - (1.0 - p)) / b
    f_star = max(0.0, f_star)
    stake_fraction = f_star * float(fraction)
    cap = max_stake_cap if max_stake_cap is not None else float(BETTING_THRESHOLDS.get("max_stake_percentage", 0.10))
    stake_fraction = min(stake_fraction, cap)
    return float(bankroll) * stake_fraction


def calculate_stake_kelly(value_bet: Dict, bankroll: float, thresholds: Optional[Dict[str, float]] = None) -> float:
    thr = thresholds or BETTING_THRESHOLDS
    return kelly_criterion(
        probability=float(value_bet.get("prob", 0.0)),
        odds=float(value_bet.get("bookmaker_odd", 0.0)),
        bankroll=bankroll,
        fraction=float(thr.get("kelly_fraction", 0.25)),
        max_stake_cap=float(thr.get("max_stake_percentage", 0.10)),
    )


def rank_bets_by_value(value_bets: Iterable[Dict]) -> List[Dict]:
    """Rank bets by alpha then EV descending."""
    return sorted(list(value_bets), key=lambda x: (x.get("alpha", 0.0), x.get("ev", 0.0)), reverse=True)


def filter_bets_by_thresholds(bets: Iterable[Dict], thresholds: Optional[Dict[str, float]] = None) -> List[Dict]:
    thr = thresholds or BETTING_THRESHOLDS
    out: List[Dict] = []
    for b in bets:
        if (
            b.get("prob", 0.0) >= float(thr.get("min_probability", 0.0))
            and b.get("bookmaker_odd", 0.0) >= float(thr.get("min_bookmaker_odds", 1.0))
            and b.get("alpha", 0.0) >= float(thr.get("alpha_threshold", 0.15))
        ):
            out.append(b)
    return out


def identify_value_bets(
    fixtures_df, model_probs_map: Dict[str, Dict[str, float]], odds_map: Dict[str, Dict[str, float]], bankroll: float
) -> List[Dict]:
    """Vectorized helper to evaluate value bets fixture-by-fixture."""
    bets: List[Dict] = []
    for _, row in fixtures_df.iterrows():
        fixture_id = row.get("fixture_id")
        if fixture_id is None:
            # Construct a simple id if not present
            fixture_id = f"{row.get('league')}_{row.get('season')}_{row.get('date')}_{row.get('home_team')}_vs_{row.get('away_team')}"
        probs = model_probs_map.get(fixture_id, {})
        odds = odds_map.get(fixture_id, {})
        values = find_value_bets(probs, odds, thresholds=BETTING_THRESHOLDS)
        for v in values:
            v["fixture_id"] = fixture_id
            v["stake"] = calculate_stake_kelly(v, bankroll, thresholds=BETTING_THRESHOLDS)
            bets.append(v)
    return rank_bets_by_value(bets)
