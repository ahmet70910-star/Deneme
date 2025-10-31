from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import pandas as pd
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .utils import (
    BASE_DIR,
    CACHE_DIR,
    RAW_DIR,
    PROCESSED_DIR,
    load_config,
    map_league_code,
    read_cache_csv,
    sleep_with_jitter,
    setup_logger,
    write_cache_csv,
)

logger = setup_logger("data_collection")


# Helper to import providers lazily and safely

def _import_provider(name: str):
    try:
        import importlib

        module = importlib.import_module("soccerdata")
        provider = getattr(module, name)
        return provider
    except Exception as e:
        logger.warning("Provider %s not available: %s", name, e)
        return None


# Retry transient provider errors
retry_policy = retry(
    reraise=False,
    wait=wait_exponential(multiplier=1, min=1, max=10),
    stop=stop_after_attempt(3),
    retry=retry_if_exception_type(Exception),
)


def _cache_key(prefix: str, league: str, season: str) -> str:
    return f"{prefix}_{league}_{season}"


def _persist_raw(df: pd.DataFrame, league: str, season: str, name: str) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    p = RAW_DIR / f"{name}_{league}_{season}.csv"
    try:
        df.to_csv(p, index=False)
    except Exception:
        pass
    return p


@retry_policy
def fetch_xg_data(league: str, season: str, no_cache: bool = False) -> pd.DataFrame:
    """Fetch team-level xG per match from Understat where possible.

    Returns a DataFrame with at least columns:
    ['date', 'team', 'opponent', 'xg_for', 'xg_against', 'is_home', 'result']
    """
    cfg = load_config()
    cache_hours = None if no_cache else cfg.get("data_sources", {}).get("cache_expiry_hours", 24)
    subdir = "understat"
    key = _cache_key("understat_xg", league, season)

    cached = read_cache_csv(key, subdir=subdir, max_age_hours=cache_hours)
    if cached is not None:
        return cached

    df_out = pd.DataFrame(columns=[
        "date", "team", "opponent", "xg_for", "xg_against", "is_home", "result",
    ])

    if not cfg.get("data_sources", {}).get("use_understat", True):
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    Understat = _import_provider("Understat")
    if Understat is None:
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    try:
        us_league = map_league_code(league, "understat")
        us = Understat(
            leagues=[us_league],
            seasons=[season],
            data_dir=str(CACHE_DIR),
        )
        # Try multiple methods defensively
        df_matches = None
        for method_name in (
            "read_match_stats",  # guess
            "matches",
            "read_team_match_stats",
            "read_shots",
        ):
            if hasattr(us, method_name):
                try:
                    df_matches = getattr(us, method_name)()
                    break
                except Exception:
                    df_matches = None
                    continue
        if df_matches is None:
            write_cache_csv(key, df_out, subdir=subdir)
            return df_out

        # Normalize columns
        df = df_matches.copy()
        # Try to detect typical column names
        date_col = None
        for c in ("date", "match_date", "Date"):
            if c in df.columns:
                date_col = c
                break
        if date_col is None:
            df["date"] = pd.to_datetime("today")
            date_col = "date"
        else:
            df["date"] = pd.to_datetime(df[date_col])

        # Columns for home/away, xG
        # Attempt to assemble a long-form dataset with team/opponent per row
        long_rows: List[dict] = []
        for _, row in df.iterrows():
            home = row.get("home_team") or row.get("HomeTeam") or row.get("h_team") or row.get("team_home")
            away = row.get("away_team") or row.get("AwayTeam") or row.get("a_team") or row.get("team_away")
            if home is None or away is None:
                continue
            xg_h = row.get("xg_home") or row.get("xG_home") or row.get("home_xg") or row.get("xgh") or row.get("hxg")
            xg_a = row.get("xg_away") or row.get("xG_away") or row.get("away_xg") or row.get("xga") or row.get("axg")
            res_h = row.get("result_home") or row.get("home_result") or row.get("result")
            match_date = row["date"]

            if xg_h is None or xg_a is None:
                # Best effort: compute from shots if present
                # Otherwise default to NaN
                pass

            long_rows.append({
                "date": match_date,
                "team": home,
                "opponent": away,
                "xg_for": pd.to_numeric(xg_h, errors="coerce"),
                "xg_against": pd.to_numeric(xg_a, errors="coerce"),
                "is_home": True,
                "result": res_h,
            })
            long_rows.append({
                "date": match_date,
                "team": away,
                "opponent": home,
                "xg_for": pd.to_numeric(xg_a, errors="coerce"),
                "xg_against": pd.to_numeric(xg_h, errors="coerce"),
                "is_home": False,
                "result": None if res_h is None else ("L" if str(res_h).upper() == "W" else ("W" if str(res_h).upper() == "L" else "D")),
            })
        df_out = pd.DataFrame(long_rows)
    except Exception as e:
        logger.warning("Failed to fetch Understat xG for %s %s: %s", league, season, e)

    write_cache_csv(key, df_out, subdir=subdir)
    _persist_raw(df_out, league, season, name="xg")
    sleep_with_jitter(0.8, 0.3)
    return df_out


@retry_policy
def fetch_team_stats(league: str, season: str, no_cache: bool = False) -> pd.DataFrame:
    """Fetch team-level match results/schedule from Fbref.

    Returns a DataFrame with at least ['date', 'home_team', 'away_team', 'score'] where possible.
    """
    cfg = load_config()
    cache_hours = None if no_cache else cfg.get("data_sources", {}).get("cache_expiry_hours", 24)
    subdir = "fbref"
    key = _cache_key("fbref_schedule", league, season)

    cached = read_cache_csv(key, subdir=subdir, max_age_hours=cache_hours)
    if cached is not None:
        return cached

    df_out = pd.DataFrame(columns=["date", "home_team", "away_team", "score"])

    if not cfg.get("data_sources", {}).get("use_fbref", True):
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    Fbref = _import_provider("Fbref")
    if Fbref is None:
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    try:
        fb_league = map_league_code(league, "fbref")
        fb = Fbref(leagues=[fb_league], seasons=[season], data_dir=str(CACHE_DIR))
        df_sched = None
        for method_name in ("read_schedule", "schedule", "read_fixtures"):
            if hasattr(fb, method_name):
                try:
                    df_sched = getattr(fb, method_name)()
                    break
                except Exception:
                    df_sched = None
                    continue
        if df_sched is None:
            write_cache_csv(key, df_out, subdir=subdir)
            return df_out
        df = df_sched.copy()
        # Normalize basic columns
        cols = {c.lower(): c for c in df.columns}
        home_col = next((c for c in df.columns if c.lower() in ("home_team", "home", "hometeam")), None)
        away_col = next((c for c in df.columns if c.lower() in ("away_team", "away", "awayteam")), None)
        date_col = next((c for c in df.columns if c.lower() in ("date", "match_date")), None)
        if date_col is not None:
            df["date"] = pd.to_datetime(df[date_col])
        else:
            df["date"] = pd.to_datetime("today")
        if home_col is None:
            df["home_team"] = None
        else:
            df["home_team"] = df[home_col]
        if away_col is None:
            df["away_team"] = None
        else:
            df["away_team"] = df[away_col]
        if "score" not in df.columns:
            df["score"] = None
        df_out = df[["date", "home_team", "away_team", "score"]].copy()
    except Exception as e:
        logger.warning("Failed to fetch Fbref schedule for %s %s: %s", league, season, e)

    write_cache_csv(key, df_out, subdir=subdir)
    _persist_raw(df_out, league, season, name="team_stats")
    sleep_with_jitter(0.8, 0.3)
    return df_out


@retry_policy
def fetch_upcoming_fixtures(leagues: Iterable[str], season: str, no_cache: bool = False) -> pd.DataFrame:
    """Fetch upcoming fixtures across leagues for a given season.

    Attempts providers in order: FootballData, Fbref. Falls back to empty DataFrame.
    """
    cfg = load_config()
    cache_hours = None if no_cache else cfg.get("data_sources", {}).get("cache_expiry_hours", 24)
    subdir = "fixtures"
    key = _cache_key("fixtures", "-".join(sorted(leagues)), season)

    cached = read_cache_csv(key, subdir=subdir, max_age_hours=cache_hours)
    if cached is not None:
        return cached

    df_all: List[pd.DataFrame] = []

    # Try FootballData first (has fixtures + odds historically)
    if cfg.get("data_sources", {}).get("use_football_data", True):
        FootballData = _import_provider("FootballData")
        if FootballData is not None:
            for league in leagues:
                try:
                    fd_league = map_league_code(league, "footballdata")
                    fd = FootballData(leagues=[fd_league], seasons=[season], data_dir=str(CACHE_DIR))
                    df_fix = None
                    for method_name in ("read_fixtures", "fixtures", "read_schedule"):
                        if hasattr(fd, method_name):
                            try:
                                df_fix = getattr(fd, method_name)()
                                break
                            except Exception:
                                df_fix = None
                                continue
                    if df_fix is not None and not df_fix.empty:
                        df = df_fix.copy()
                        # Standardize columns
                        date_col = next((c for c in df.columns if c.lower() in ("date", "match_date")), None)
                        if date_col is not None:
                            df["date"] = pd.to_datetime(df[date_col])
                        else:
                            df["date"] = pd.to_datetime("today")
                        home_col = next((c for c in df.columns if c.lower() in ("home_team", "home", "hometeam")), None)
                        away_col = next((c for c in df.columns if c.lower() in ("away_team", "away", "awayteam")), None)
                        df.rename(columns={home_col: "home_team", away_col: "away_team"}, inplace=True)
                        df["league"] = league
                        df["season"] = season
                        df_all.append(df[["date", "league", "season", "home_team", "away_team"]])
                except Exception as e:
                    logger.info("FootballData fixtures not available for %s %s: %s", league, season, e)
                sleep_with_jitter(0.5, 0.2)

    # Fallback: Fbref schedule filtered to future dates
    if not df_all and cfg.get("data_sources", {}).get("use_fbref", True):
        for league in leagues:
            df_sched = fetch_team_stats(league, season, no_cache=no_cache)
            if not df_sched.empty:
                df = df_sched.copy()
                df["league"] = league
                df["season"] = season
                try:
                    now = pd.Timestamp(datetime.now()).tz_localize(None)
                    df_future = df[df["date"] >= now]
                except Exception:
                    df_future = df
                df_all.append(df_future[["date", "league", "season", "home_team", "away_team"]])

    if df_all:
        fixtures = pd.concat(df_all, ignore_index=True).dropna(subset=["home_team", "away_team"])  # type: ignore
        fixtures.sort_values("date", inplace=True)
    else:
        fixtures = pd.DataFrame(columns=["date", "league", "season", "home_team", "away_team"])  # empty

    write_cache_csv(key, fixtures, subdir=subdir)
    _persist_raw(fixtures, "multi", season, name="fixtures")
    return fixtures


@retry_policy
def fetch_bookmaker_odds(league: str, season: str, no_cache: bool = False) -> pd.DataFrame:
    """Fetch bookmaker odds (best available) from FootballData provider.

    Returns a DataFrame with at least columns identifying fixtures and odds for markets
    of interest (e.g., over_2.5, under_2.5). If not available, returns empty DataFrame.
    """
    cfg = load_config()
    cache_hours = None if no_cache else cfg.get("data_sources", {}).get("cache_expiry_hours", 24)
    subdir = "odds"
    key = _cache_key("odds", league, season)

    cached = read_cache_csv(key, subdir=subdir, max_age_hours=cache_hours)
    if cached is not None:
        return cached

    df_out = pd.DataFrame()

    if not cfg.get("data_sources", {}).get("use_football_data", True):
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    FootballData = _import_provider("FootballData")
    if FootballData is None:
        write_cache_csv(key, df_out, subdir=subdir)
        return df_out

    try:
        fd_league = map_league_code(league, "footballdata")
        fd = FootballData(leagues=[fd_league], seasons=[season], data_dir=str(CACHE_DIR))
        df_odds = None
        for method_name in ("read_odds", "odds"):
            if hasattr(fd, method_name):
                try:
                    df_odds = getattr(fd, method_name)()
                    break
                except Exception:
                    df_odds = None
                    continue
        if df_odds is not None and not df_odds.empty:
            df_out = df_odds.copy()
    except Exception as e:
        logger.info("FootballData odds not available for %s %s: %s", league, season, e)

    write_cache_csv(key, df_out, subdir=subdir)
    _persist_raw(df_out, league, season, name="odds")
    sleep_with_jitter(0.8, 0.3)
    return df_out


def update_data_cache(leagues: Iterable[str], seasons: Iterable[str], no_cache: bool = False) -> None:
    """Update cache for the specified leagues and seasons."""
    for league in leagues:
        for season in seasons:
            try:
                logger.info("Updating cached data for %s %s", league, season)
                fetch_xg_data(league, season, no_cache=no_cache)
                fetch_team_stats(league, season, no_cache=no_cache)
                fetch_bookmaker_odds(league, season, no_cache=no_cache)
            except Exception as e:
                logger.warning("Failed updating cache for %s %s: %s", league, season, e)
            sleep_with_jitter(0.5, 0.2)
