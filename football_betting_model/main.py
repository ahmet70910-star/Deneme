from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

from src import data_collection as dc
from src import feature_engineering as fe
from src import model as mdl
from src.betting_strategy import BETTING_THRESHOLDS, find_value_bets, calculate_stake_kelly
from src.utils import (
    BASE_DIR,
    PROCESSED_DIR,
    Fixture,
    load_config,
    safe_mkdirs,
    setup_logger,
)

logger = setup_logger("main")


def _prepare_fixture_id_df(df: pd.DataFrame, league: str, season: str) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        fx = Fixture.from_row(r, league=league, season=season)
        rows.append({
            "fixture_id": fx.fixture_id,
            "date": fx.date,
            "league": fx.league,
            "season": fx.season,
            "home_team": fx.home_team,
            "away_team": fx.away_team,
        })
    return pd.DataFrame(rows)


def _best_odds_for_fixture(odds_df: pd.DataFrame, home: str, away: str) -> Dict[str, float]:
    """Extract best available odds for main markets for a single fixture.

    Heuristic column search for O/U 2.5; falls back to NaN if not found.
    """
    if odds_df is None or odds_df.empty:
        return {}
    # Try to match by team names if columns exist
    cols = {c.lower(): c for c in odds_df.columns}
    home_col = cols.get("home_team") or cols.get("hometeam") or "home_team"
    away_col = cols.get("away_team") or cols.get("awayteam") or "away_team"
    try:
        mask = (odds_df[home_col].astype(str) == str(home)) & (odds_df[away_col].astype(str) == str(away))
        sub = odds_df[mask]
        if sub.empty:
            # try reverse column names
            mask = (odds_df.get("HomeTeam", odds_df.get(home_col)).astype(str) == str(home)) & (
                odds_df.get("AwayTeam", odds_df.get(away_col)).astype(str) == str(away)
            )
            sub = odds_df[mask]
    except Exception:
        sub = odds_df

    if sub.empty:
        return {}

    # Best odds by taking max across bookmaker columns for relevant markets
    # Common Football-Data.co.uk naming often includes 'BbAv>2.5' or specific bookie columns.
    out: Dict[str, float] = {}
    def _max_col(patterns: List[str]) -> float:
        candidates = [c for c in sub.columns if any(pat in str(c).lower() for pat in patterns)]
        if not candidates:
            return float("nan")
        try:
            return float(pd.to_numeric(sub[candidates].max(axis=1), errors="coerce").max())
        except Exception:
            return float("nan")

    out["over_2.5"] = _max_col([">2.5", "over 2.5", "o2.5", "over2.5"])  # type: ignore
    out["under_2.5"] = _max_col(["<2.5", "under 2.5", "u2.5", "under2.5"])  # type: ignore

    # Moneyline (1X2) odds if present
    out["home_win"] = _max_col(["home", "1x2 h", "h odds"])  # heuristic
    out["draw"] = _max_col(["draw", "1x2 d"])  # heuristic
    out["away_win"] = _max_col(["away", "1x2 a", "a odds"])  # heuristic
    return {k: v for k, v in out.items() if pd.notnull(v)}


def run_weekly_analysis(leagues: List[str], current_gameweek: int) -> Path:
    cfg = load_config()
    seasons = cfg.get("seasons", ["2024-25"])  # e.g., ['2024-25']
    season = seasons[0]
    bankroll = float(cfg.get("bankroll", {}).get("initial", 1000.0))
    no_cache = os.environ.get("NO_CACHE", "0") == "1"

    safe_mkdirs([PROCESSED_DIR])

    # Update data caches
    dc.update_data_cache(leagues, seasons, no_cache=no_cache)

    # Pull fixtures
    fixtures = dc.fetch_upcoming_fixtures(leagues, season=season, no_cache=no_cache)
    if fixtures is None or fixtures.empty:
        logger.warning("No fixtures found; creating empty predictions file.")
        out_path = PROCESSED_DIR / f"predictions_gameweek_{current_gameweek}.csv"
        pd.DataFrame(
            columns=[
                "fixture_id","date","league","home_team","away_team","home_xg","away_xg",
                "recommended_bet","market","model_odd","bookmaker_odd","alpha","stake","bookmaker_name",
            ]
        ).to_csv(out_path, index=False)
        return out_path

    fixtures_all = []
    for lg in leagues:
        ff = fixtures[fixtures["league"] == lg].copy() if "league" in fixtures.columns else fixtures.copy()
        if ff.empty:
            continue
        fixtures_all.append(_prepare_fixture_id_df(ff, league=lg, season=season))
    fixtures_df = pd.concat(fixtures_all, ignore_index=True) if fixtures_all else _prepare_fixture_id_df(fixtures, league=leagues[0], season=season)

    # Preload data per league
    xg_cache: Dict[str, pd.DataFrame] = {}
    odds_cache: Dict[str, pd.DataFrame] = {}
    for lg in leagues:
        xg_cache[lg] = dc.fetch_xg_data(lg, season=season, no_cache=no_cache)
        odds_cache[lg] = dc.fetch_bookmaker_odds(lg, season=season, no_cache=no_cache)

    predictions: List[Dict] = []

    # Compute predictions fixture-by-fixture
    for _, row in fixtures_df.iterrows():
        league = row["league"]
        home = row["home_team"]
        away = row["away_team"]
        date = row["date"]
        fixture_id = row["fixture_id"]
        xg_df = xg_cache.get(league, pd.DataFrame())

        # Base xG from recent matches
        home_base = fe.calculate_team_xg(home, xg_df, last_n_matches=6)
        away_base = fe.calculate_team_xg(away, xg_df, last_n_matches=6)

        # Factors
        home_form = fe.calculate_form_factor(home, xg_df, last_n_matches=5)
        away_form = fe.calculate_form_factor(away, xg_df, last_n_matches=5)
        home_def = fe.calculate_defense_factor(away, xg_df, last_n_matches=6)
        away_def = fe.calculate_defense_factor(home, xg_df, last_n_matches=6)

        # Set runtime factors for apply_adjustments
        cfg.setdefault("_runtime", {}).setdefault("factors", {})
        cfg["_runtime"]["factors"][ (home, away, True) ] = {"form": home_form, "defense": home_def}
        cfg["_runtime"]["factors"][ (away, home, False) ] = {"form": away_form, "defense": away_def}

        # Apply adjustments
        home_adj = fe.apply_adjustments(home_base, team=home, opponent=away, is_home=True, config=cfg)
        away_adj = fe.apply_adjustments(away_base, team=away, opponent=home, is_home=False, config=cfg)

        # Model probabilities and odds
        probs = mdl.calculate_match_probabilities(home, away, home_adj, away_adj)
        model_odds = mdl.generate_model_odds(probs)

        # Restrict to O/U 2.5 markets for minimal pipeline
        model_probs_ou = {k: v for k, v in probs.items() if k in ("over_2.5", "under_2.5")}
        model_odds_ou = {k: model_odds[k] for k in model_probs_ou.keys()}

        # Bookmaker odds
        odds_df = odds_cache.get(league, pd.DataFrame())
        book_odds = _best_odds_for_fixture(odds_df, home, away)
        book_odds_ou = {k: v for k, v in book_odds.items() if k in model_probs_ou}

        # Value bets selection
        value_bets = find_value_bets(model_probs_ou, book_odds_ou, thresholds=BETTING_THRESHOLDS)
        if not value_bets:
            # Create a neutral prediction without bet recommendation
            predictions.append({
                "fixture_id": fixture_id,
                "date": date,
                "league": league,
                "home_team": home,
                "away_team": away,
                "home_xg": round(home_adj, 3),
                "away_xg": round(away_adj, 3),
                "recommended_bet": "",
                "market": "",
                "model_odd": np.nan,
                "bookmaker_odd": np.nan,
                "alpha": np.nan,
                "stake": 0.0,
                "bookmaker_name": "",
            })
        else:
            # Take best value bet (highest alpha)
            best = sorted(value_bets, key=lambda x: x.get("alpha", 0.0), reverse=True)[0]
            stake = calculate_stake_kelly(best, bankroll=bankroll, thresholds=BETTING_THRESHOLDS)
            predictions.append({
                "fixture_id": fixture_id,
                "date": date,
                "league": league,
                "home_team": home,
                "away_team": away,
                "home_xg": round(home_adj, 3),
                "away_xg": round(away_adj, 3),
                "recommended_bet": f"Back {'Over 2.5' if best['market']=='over_2.5' else 'Under 2.5'}",
                "market": best["market"],
                "model_odd": round(model_odds_ou.get(best["market"], float('nan')), 3),
                "bookmaker_odd": round(best.get("bookmaker_odd", float('nan')), 3),
                "alpha": round(best.get("alpha", float('nan')), 3),
                "stake": round(stake, 2),
                "bookmaker_name": "BestAvailable",
            })

    pred_df = pd.DataFrame(predictions)
    out_path = PROCESSED_DIR / f"predictions_gameweek_{current_gameweek}.csv"
    pred_df.to_csv(out_path, index=False)
    logger.info("Saved predictions to %s", out_path)
    return out_path


if __name__ == "__main__":
    cfg = load_config()
    leagues = cfg.get("leagues", [])
    gameweek_env = os.environ.get("GAMEWEEK")
    try:
        current_gw = int(gameweek_env) if gameweek_env is not None else 1
    except Exception:
        current_gw = 1
    run_weekly_analysis(leagues, current_gw)
