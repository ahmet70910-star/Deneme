"""Data acquisition, caching, and provider name normalization for the
European football value betting system.
"""
from __future__ import annotations

import asyncio
import logging
import os
import time
import unicodedata
from datetime import datetime, timedelta
from difflib import get_close_matches
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Optional

import aiohttp
import pandas as pd
import requests
from dotenv import load_dotenv
from pandas import DataFrame
from requests import Response
from understat import Understat


LOGGER = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "data" / "cache"

_CACHED_ENV: Dict[str, str] | None = None

# Mapping between Football-Data league codes and other provider identifiers.
LEAGUE_MAPPINGS: Dict[str, Dict[str, str]] = {
    "PL": {
        "name": "Premier League",
        "football_data": "PL",
        "understat": "epl",
        "odds": "soccer_epl",
    },
    "PD": {
        "name": "La Liga",
        "football_data": "PD",
        "understat": "la_liga",
        "odds": "soccer_spain_la_liga",
    },
    "BL1": {
        "name": "Bundesliga",
        "football_data": "BL1",
        "understat": "bundesliga",
        "odds": "soccer_germany_bundesliga",
    },
    "SA": {
        "name": "Serie A",
        "football_data": "SA",
        "understat": "serie_a",
        "odds": "soccer_italy_serie_a",
    },
    "FL1": {
        "name": "Ligue 1",
        "football_data": "FL1",
        "understat": "ligue_1",
        "odds": "soccer_france_ligue_one",
    },
}

# Common aliases to normalise team names across providers.
COMMON_TEAM_ALIASES: Dict[str, str] = {
    "man city": "Manchester City",
    "manchester city": "Manchester City",
    "man utd": "Manchester United",
    "manchester united": "Manchester United",
    "tottenham hotspur": "Tottenham Hotspur",
    "spurs": "Tottenham Hotspur",
    "newcastle": "Newcastle United",
    "wolverhampton": "Wolverhampton Wanderers",
    "wolves": "Wolverhampton Wanderers",
    "west ham": "West Ham United",
    "brighton": "Brighton & Hove Albion",
    "brighton hove": "Brighton & Hove Albion",
    "leverkusen": "Bayer Leverkusen",
    "bayer 04 leverkusen": "Bayer Leverkusen",
    "borussia dortmund": "Borussia Dortmund",
    "bayern munich": "Bayern Munich",
    "fc bayern munchen": "Bayern Munich",
    "fc bayern münchen": "Bayern Munich",
    "koln": "FC Koln",
    "köln": "FC Koln",
    "1 fc koln": "FC Koln",
    "1 fc köln": "FC Koln",
    "schalke 04": "Schalke 04",
    "monchengladbach": "Borussia Monchengladbach",
    "mönchengladbach": "Borussia Monchengladbach",
    "borussia monchengladbach": "Borussia Monchengladbach",
    "borussia mönchengladbach": "Borussia Monchengladbach",
    "psg": "Paris Saint-Germain",
    "paris saint germain": "Paris Saint-Germain",
    "olympique lyon": "Lyon",
    "olympique lyonnais": "Lyon",
    "olympique marseille": "Marseille",
    "marseille": "Marseille",
    "stade rennais": "Rennes",
    "atletico madrid": "Atletico Madrid",
    "atlético madrid": "Atletico Madrid",
    "real madrid": "Real Madrid",
    "real sociedad": "Real Sociedad",
    "athletic bilbao": "Athletic Bilbao",
    "sevilla fc": "Sevilla",
    "sevilla": "Sevilla",
    "juventus": "Juventus",
    "juventus fc": "Juventus",
    "internazionale": "Inter",
    "inter milan": "Inter",
    "ac milan": "AC Milan",
    "societa sportiva lazio": "Lazio",
    "ss lazio": "Lazio",
    "napoli": "Napoli",
    "roma": "Roma",
    "udinese": "Udinese",
    "sassuolo": "Sassuolo",
    "fiorentina": "Fiorentina",
    "torino": "Torino",
    "real betis": "Real Betis",
    "girona": "Girona",
    "getafe": "Getafe",
    "granada": "Granada",
    "cadiz": "Cadiz",
    "cádiz": "Cadiz",
    "osasuna": "Osasuna",
    "valencia": "Valencia",
    "mallorca": "Mallorca",
    "villarreal": "Villarreal",
    "almeria": "Almeria",
    "almería": "Almeria",
    "celta vigo": "Celta Vigo",
    "celta de vigo": "Celta Vigo",
    "empoli": "Empoli",
    "atalanta": "Atalanta",
    "bologna": "Bologna",
    "lecce": "Lecce",
    "salernitana": "Salernitana",
    "frosinone": "Frosinone",
    "cagliari": "Cagliari",
    "monza": "Monza",
    "verona": "Hellas Verona",
    "hellas verona": "Hellas Verona",
    "brest": "Brest",
    "lille": "Lille",
    "nice": "Nice",
    "monaco": "Monaco",
    "lorient": "Lorient",
    "angers": "Angers",
    "nantes": "Nantes",
    "auxerre": "Auxerre",
    "toulouse": "Toulouse",
    "clermont": "Clermont",
}


class TeamNameMapper:
    """Normalise team names using aliases and fuzzy matching."""

    def __init__(self, aliases: Optional[Dict[str, str]] = None) -> None:
        self._aliases: Dict[str, str] = {}
        self._canonical_lookup: Dict[str, str] = {}
        if aliases:
            for raw, canonical in aliases.items():
                self.register_alias(raw, canonical)

    @staticmethod
    def _strip_accents(value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value)
        return "".join(ch for ch in normalized if not unicodedata.combining(ch))

    @classmethod
    def _normalise_key(cls, value: str) -> str:
        base = cls._strip_accents(value.lower().strip())
        translators = str.maketrans({"-": " ", ".": " ", "'": " "})
        base = base.translate(translators)
        base = " ".join(part for part in base.split() if part not in {"fc", "cf", "ac", "bk", "ss", "club", "cd"})
        return base

    def register_alias(self, alias: str, canonical: str) -> None:
        key = self._normalise_key(alias)
        self._aliases[key] = canonical
        self._canonical_lookup[self._normalise_key(canonical)] = canonical

    def register_known(self, name: str) -> None:
        key = self._normalise_key(name)
        if key not in self._canonical_lookup:
            self._canonical_lookup[key] = name

    def normalise(self, name: str) -> str:
        if not name:
            return name
        key = self._normalise_key(name)
        if key in self._aliases:
            return self._aliases[key]
        if key in self._canonical_lookup:
            return self._canonical_lookup[key]

        candidates = list({*self._canonical_lookup.keys(), *self._aliases.keys()})
        matches = get_close_matches(key, candidates, n=1, cutoff=0.85)
        if matches:
            match_key = matches[0]
            if match_key in self._aliases:
                canonical = self._aliases[match_key]
            else:
                canonical = self._canonical_lookup[match_key]
            self._canonical_lookup[key] = canonical
            return canonical

        canonical = " ".join(token.capitalize() for token in key.split())
        if not canonical:
            canonical = name
        self._canonical_lookup[key] = canonical
        return canonical


def map_teams_across_providers() -> TeamNameMapper:
    """Return a mapper instance with pre-seeded team aliases."""
    mapper = TeamNameMapper(COMMON_TEAM_ALIASES)
    return mapper


def load_env() -> Dict[str, str]:
    """Load required environment variables and cache them for reuse."""
    global _CACHED_ENV
    if _CACHED_ENV is not None:
        return _CACHED_ENV

    load_dotenv()
    required = ["FOOTBALL_DATA_API_KEY", "ODDS_API_KEY"]
    env = {key: os.getenv(key, "").strip() for key in required}
    missing = [key for key, value in env.items() if not value]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )
    _CACHED_ENV = env
    return env


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _request_with_backoff(
    method: str,
    url: str,
    **kwargs: Any,
) -> Response:
    max_attempts = kwargs.pop("max_attempts", 5)
    backoff_factor = kwargs.pop("backoff_factor", 1.5)
    attempt = 0
    while True:
        attempt += 1
        response = requests.request(method, url, timeout=30, **kwargs)
        status = response.status_code
        if status == 200:
            return response
        if status in {429} or status >= 500:
            if attempt >= max_attempts:
                response.raise_for_status()
            sleep_for = backoff_factor ** attempt
            LOGGER.warning(
                "Request to %s failed with status %s. Retrying in %.1fs (attempt %s/%s)",
                url,
                status,
                sleep_for,
                attempt,
                max_attempts,
            )
            time.sleep(sleep_for)
            continue
        response.raise_for_status()


def cached_get(
    cache_key: str,
    fetch_fn: Callable[[], DataFrame],
    *,
    ttl: Optional[timedelta] = timedelta(hours=6),
) -> DataFrame:
    """Return cached data if available, otherwise execute ``fetch_fn``.

    Parameters
    ----------
    cache_key: str
        Unique key for the cached dataset. Will be converted to a CSV filename.
    fetch_fn: Callable[[], DataFrame]
        Callable returning the fresh ``DataFrame`` when cache is stale or missing.
    ttl: Optional[timedelta]
        Time-to-live window. If the cache file is newer than the TTL window it is
        returned without performing a new fetch.
    """
    cache_path = CACHE_DIR / Path(cache_key)
    if cache_path.suffix.lower() != ".csv":
        cache_file = cache_path.with_suffix(".csv")
    else:
        cache_file = cache_path
    _ensure_parent(cache_file)

    now = datetime.utcnow()
    if cache_file.exists() and ttl is not None:
        modified = datetime.utcfromtimestamp(cache_file.stat().st_mtime)
        if now - modified <= ttl:
            try:
                return pd.read_csv(cache_file)
            except Exception as exc:  # pragma: no cover - defensive branch
                LOGGER.warning("Failed to read cache %s: %s", cache_file, exc)

    try:
        fresh_df = fetch_fn()
    except Exception as exc:
        if cache_file.exists():
            LOGGER.warning(
                "Using cached data for %s due to fetch failure: %s",
                cache_key,
                exc,
            )
            return pd.read_csv(cache_file)
        raise

    if not isinstance(fresh_df, pd.DataFrame):
        fresh_df = pd.DataFrame(fresh_df)

    fresh_df.to_csv(cache_file, index=False)
    return fresh_df


def _run_async(coro: Any) -> Any:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    else:  # pragma: no cover - defensive, unlikely in CLI context
        return loop.create_task(coro)


def get_fixtures(league: str, season: int) -> DataFrame:
    """Fetch fixtures for a league-season from Football-Data.org with caching."""
    env = load_env()
    mapping = LEAGUE_MAPPINGS.get(league, {"football_data": league})
    league_code = mapping.get("football_data", league)
    url = f"https://api.football-data.org/v4/competitions/{league_code}/matches"
    headers = {"X-Auth-Token": env["FOOTBALL_DATA_API_KEY"]}
    params = {"season": season}

    def _fetch() -> DataFrame:
        response = _request_with_backoff("GET", url, headers=headers, params=params)
        payload = response.json()
        matches = payload.get("matches", [])
        records = []
        for match in matches:
            score = match.get("score", {})
            full_time = score.get("fullTime", {})
            records.append(
                {
                    "match_id": match.get("id"),
                    "utc_date": match.get("utcDate"),
                    "status": match.get("status"),
                    "matchday": match.get("matchday"),
                    "stage": match.get("stage"),
                    "home_team": match.get("homeTeam", {}).get("name"),
                    "away_team": match.get("awayTeam", {}).get("name"),
                    "home_team_id": match.get("homeTeam", {}).get("id"),
                    "away_team_id": match.get("awayTeam", {}).get("id"),
                    "score_home": full_time.get("home"),
                    "score_away": full_time.get("away"),
                    "last_updated": match.get("lastUpdated"),
                }
            )
        return pd.DataFrame(records)

    cache_key = f"football_data/{league_code}_{season}"
    return cached_get(cache_key, _fetch, ttl=timedelta(hours=3))


async def _fetch_understat_team_xg_async(league_slug: str, season: int) -> DataFrame:
    async with aiohttp.ClientSession() as session:
        understat = Understat(session)
        teams = await understat.get_league_teams(league_slug, season)
    records = []
    for team in teams:
        games = team.get("games", 1) or 1
        xg = float(team.get("xG", 0.0))
        xga = float(team.get("xGA", 0.0))
        records.append(
            {
                "team": team.get("title"),
                "matches": games,
                "xg_for": xg,
                "xg_against": xga,
                "xg_for_per_match": xg / games,
                "xg_against_per_match": xga / games,
            }
        )
    return pd.DataFrame(records)


def get_understat_team_xg(league: str, season: int) -> DataFrame:
    """Return team-level xG metrics for a league-season."""
    mapping = LEAGUE_MAPPINGS.get(league)
    if not mapping:
        raise ValueError(f"Unsupported league code for Understat: {league}")
    league_slug = mapping["understat"]

    cache_key = f"understat/{league_slug}_{season}_team_xg"

    def _fetch() -> DataFrame:
        return _run_async(_fetch_understat_team_xg_async(league_slug, season))

    return cached_get(cache_key, _fetch, ttl=timedelta(hours=12))


async def _fetch_understat_team_results_async(team: str, season: int) -> Iterable[Dict[str, Any]]:
    async with aiohttp.ClientSession() as session:
        understat = Understat(session)
        return await understat.get_team_results(team, season)


def get_recent_matches(
    team: str,
    league: str,
    season: int,
    n: int = 5,
    home_away: Optional[str] = None,
) -> DataFrame:
    """Fetch the most recent league matches for a team from Understat."""
    mapping = LEAGUE_MAPPINGS.get(league)
    if not mapping:
        raise ValueError(f"Unsupported league code: {league}")
    league_slug = mapping["understat"]

    cache_key = f"understat/{league_slug}_{season}_recent_{team}_{home_away or 'all'}"

    def _fetch() -> DataFrame:
        results = _run_async(_fetch_understat_team_results_async(team, season))
        records = []
        for item in results:
            # Understat provides xG values per team perspective
            is_home = item.get("h_team") == team
            records.append(
                {
                    "datetime": item.get("datetime"),
                    "home_team": item.get("h_team"),
                    "away_team": item.get("a_team"),
                    "is_home": is_home,
                    "xg_for": float(item.get("xG", 0.0)),
                    "xg_against": float(item.get("xGA", 0.0)),
                    "goals_for": int(item.get("scored", 0)),
                    "goals_against": int(item.get("conceded", 0)),
                    "result": item.get("result"),
                }
            )
        df = pd.DataFrame(records)
        if df.empty:
            return df
        df = df.sort_values("datetime", ascending=False)
        return df

    df = cached_get(cache_key, _fetch, ttl=timedelta(hours=6))
    if df.empty:
        return df

    # Normalise data types after loading from cache
    df["datetime"] = pd.to_datetime(df["datetime"], utc=True, errors="coerce")
    truthy = {True: True, False: False, "True": True, "False": False, "true": True, "false": False, 1: True, 0: False}
    df["is_home"] = df["is_home"].map(lambda value: truthy.get(value, bool(value)))
    numeric_cols = ["xg_for", "xg_against", "goals_for", "goals_against"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_values("datetime", ascending=False)

    if home_away in {"home", "away"}:
        df = df[df["is_home"] == (home_away == "home")]
    return df.head(n).reset_index(drop=True)


def _aggregate_best_odds(df: DataFrame) -> DataFrame:
    if df.empty:
        return df
    # Sort by best price per outcome and choose first entry to retain bookmaker info
    df_sorted = df.sort_values("price", ascending=False)
    best = df_sorted.groupby(["home_team", "away_team", "commence_time", "outcome"], as_index=False).first()
    odds_pivot = best.pivot(
        index=["home_team", "away_team", "commence_time"],
        columns="outcome",
        values="price",
    )
    odds_pivot = odds_pivot.rename(columns={"home": "book_home", "draw": "book_draw", "away": "book_away"})

    bookmaker_pivot = best.pivot(
        index=["home_team", "away_team", "commence_time"],
        columns="outcome",
        values="bookmaker",
    )
    bookmaker_pivot = bookmaker_pivot.rename(
        columns={"home": "book_home_source", "draw": "book_draw_source", "away": "book_away_source"}
    )

    combined = odds_pivot.join(bookmaker_pivot)
    combined = combined.reset_index()
    expected_columns = [
        "book_home",
        "book_draw",
        "book_away",
        "book_home_source",
        "book_draw_source",
        "book_away_source",
    ]
    for column in expected_columns:
        if column not in combined.columns:
            combined[column] = pd.NA
    return combined


def get_odds(league: str) -> DataFrame:
    """Fetch 1X2 odds for the league from The Odds API."""
    env = load_env()
    mapping = LEAGUE_MAPPINGS.get(league)
    if not mapping:
        raise ValueError(f"Unsupported league code for odds: {league}")
    sport_key = mapping["odds"]
    api_key = env["ODDS_API_KEY"]
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        "apiKey": api_key,
        "regions": "eu",
        "markets": "h2h",
        "oddsFormat": "decimal",
        "dateFormat": "iso",
    }

    cache_key = f"odds/{sport_key}_{datetime.utcnow().strftime('%Y%m%d')}"

    def _fetch() -> DataFrame:
        response = _request_with_backoff("GET", url, params=params)
        events = response.json()
        rows = []
        for event in events:
            commence_time = event.get("commence_time")
            home_team = event.get("home_team")
            away_team = event.get("away_team")
            bookmakers = event.get("bookmakers", [])
            for bookmaker in bookmakers:
                book_name = bookmaker.get("title")
                markets = bookmaker.get("markets", [])
                for market in markets:
                    if market.get("key") != "h2h":
                        continue
                    for outcome in market.get("outcomes", []):
                        outcome_name = outcome.get("name")
                        price = outcome.get("price")
                        if price is None:
                            continue
                        if outcome_name == home_team:
                            key = "home"
                        elif outcome_name == away_team:
                            key = "away"
                        else:
                            key = "draw"
                        rows.append(
                            {
                                "home_team": home_team,
                                "away_team": away_team,
                                "commence_time": commence_time,
                                "bookmaker": book_name,
                                "outcome": key,
                                "price": float(price),
                            }
                        )
        df = pd.DataFrame(rows)
        if df.empty:
            return df
        return _aggregate_best_odds(df)

    return cached_get(cache_key, _fetch, ttl=timedelta(hours=2))
