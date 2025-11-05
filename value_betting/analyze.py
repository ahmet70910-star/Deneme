"""Probability and value detection utilities for the value betting system."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import pandas as pd

EPSILON = 1e-9
MAX_GOALS = 6
OUTCOMES = ("home", "draw", "away")


def _poisson_pmf(lmbda: float) -> np.ndarray:
    goals = np.arange(0, MAX_GOALS + 1)
    factorials = np.array([math.factorial(k) for k in goals], dtype=float)
    probs = np.exp(-lmbda) * np.power(lmbda, goals) / factorials
    tail = max(0.0, 1.0 - probs.sum())
    probs[-1] += tail
    probs /= probs.sum()
    return probs


def poisson_score_matrix(lambda_home: float, lambda_away: float) -> np.ndarray:
    home_pmf = _poisson_pmf(lambda_home)
    away_pmf = _poisson_pmf(lambda_away)
    matrix = np.outer(home_pmf, away_pmf)
    matrix /= matrix.sum()
    return matrix


def outcome_probabilities(score_matrix: np.ndarray) -> Dict[str, float]:
    home_win = np.tril(score_matrix, -1).sum()
    draw = np.trace(score_matrix)
    away_win = np.triu(score_matrix, 1).sum()
    total = home_win + draw + away_win
    if total <= 0:
        return {"home": 0.0, "draw": 0.0, "away": 0.0}
    return {"home": home_win / total, "draw": draw / total, "away": away_win / total}


def fair_odds(probabilities: Dict[str, float]) -> Dict[str, float]:
    return {
        outcome: 1.0 / max(prob, EPSILON)
        for outcome, prob in probabilities.items()
    }


def value_edges(fair: Dict[str, float], bookmaker: Dict[str, float]) -> Dict[str, float | None]:
    edges: Dict[str, float | None] = {}
    for outcome in OUTCOMES:
        book_price = bookmaker.get(outcome)
        fair_price = fair.get(outcome)
        if (
            book_price is None
            or fair_price is None
            or pd.isna(book_price)
            or pd.isna(fair_price)
            or book_price <= 0
            or fair_price <= 0
        ):
            edges[outcome] = None
            continue
        edges[outcome] = (float(book_price) - float(fair_price)) / float(fair_price)
    return edges


def quarter_kelly(probability: float, book_price: float) -> float:
    if book_price is None or probability is None or book_price <= 1 or probability <= 0:
        return 0.0
    numerator = (book_price - 1) * probability - (1 - probability)
    denominator = max(book_price - 1, EPSILON)
    full_fraction = numerator / denominator
    stake = max(0.0, full_fraction) * 0.25
    return float(min(stake, 1.0))


@dataclass
class FixtureAnalysis:
    lambda_home: float
    lambda_away: float
    probabilities: Dict[str, float]
    fair_odds: Dict[str, float]
    bookmaker_odds: Dict[str, float | None]
    edges: Dict[str, float | None]
    best_outcome: str | None
    best_edge: float | None
    kelly_stake: float

    def to_dict(self) -> Dict[str, float | str | None]:
        payload: Dict[str, float | str | None] = {
            "lambda_home": self.lambda_home,
            "lambda_away": self.lambda_away,
            "p_home": self.probabilities.get("home"),
            "p_draw": self.probabilities.get("draw"),
            "p_away": self.probabilities.get("away"),
            "fair_home": self.fair_odds.get("home"),
            "fair_draw": self.fair_odds.get("draw"),
            "fair_away": self.fair_odds.get("away"),
            "book_home": self.bookmaker_odds.get("home"),
            "book_draw": self.bookmaker_odds.get("draw"),
            "book_away": self.bookmaker_odds.get("away"),
            "edge_home": self.edges.get("home"),
            "edge_draw": self.edges.get("draw"),
            "edge_away": self.edges.get("away"),
            "best_selection": self.best_outcome,
            "best_edge": self.best_edge,
            "kelly_stake": self.kelly_stake,
        }
        return payload


def analyse_fixture(lambda_home: float, lambda_away: float, bookmaker_odds: Dict[str, float | None]) -> FixtureAnalysis:
    matrix = poisson_score_matrix(lambda_home, lambda_away)
    probabilities = outcome_probabilities(matrix)
    fair = fair_odds(probabilities)
    edges = value_edges(fair, bookmaker_odds)

    available_edges = {k: v for k, v in edges.items() if v is not None}
    if available_edges:
        best_outcome = max(available_edges, key=lambda outcome: available_edges[outcome])
        best_edge = available_edges[best_outcome]
    else:
        best_outcome = None
        best_edge = None

    if best_outcome and bookmaker_odds.get(best_outcome) is not None:
        best_probability = probabilities.get(best_outcome, 0.0)
        best_price = bookmaker_odds.get(best_outcome)
        kelly = quarter_kelly(best_probability, float(best_price))
    else:
        kelly = 0.0

    return FixtureAnalysis(
        lambda_home=lambda_home,
        lambda_away=lambda_away,
        probabilities=probabilities,
        fair_odds=fair,
        bookmaker_odds=bookmaker_odds,
        edges=edges,
        best_outcome=best_outcome,
        best_edge=best_edge,
        kelly_stake=kelly,
    )
