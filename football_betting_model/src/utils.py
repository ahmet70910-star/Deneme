from __future__ import annotations

import json
import logging
import os
import random
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

import pandas as pd
import yaml

# Paths
SRC_DIR = Path(__file__).resolve().parent
BASE_DIR = SRC_DIR.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
CACHE_DIR = DATA_DIR / "cache"
CONFIG_DIR = BASE_DIR / "config"
DEFAULT_CONFIG_PATH = CONFIG_DIR / "config.yaml"


def load_config(path: Union[str, Path] = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    """Load YAML configuration.

    Parameters
    - path: Path to YAML config.

    Returns
    - Loaded configuration dictionary.
    """
    cfg_path = Path(path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config file not found at {cfg_path}")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    # Attach runtime area for passing ephemeral data between modules if needed
    cfg.setdefault("_runtime", {})
    return cfg


def safe_mkdirs(paths: Iterable[Union[str, Path]]) -> None:
    """Create directories if they do not exist.

    Parameters
    - paths: Iterable of directory paths.
    """
    for p in paths:
        Path(p).mkdir(parents=True, exist_ok=True)


def _sanitize_filename(name: str) -> str:
    name = name.strip().replace(" ", "_")
    name = re.sub(r"[^A-Za-z0-9_.\-]", "", name)
    return name


def cache_path(name: str, subdir: str = "", ext: str = "json") -> Path:
    """Construct a path in the cache directory for a given name.

    Example: cache_path("understat_EPL_2024-25_matches", ext="csv")
    """
    fname = _sanitize_filename(name)
    d = CACHE_DIR / subdir if subdir else CACHE_DIR
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{fname}.{ext}"


def is_cache_fresh(path: Union[str, Path], max_age_hours: Optional[int]) -> bool:
    if max_age_hours is None:
        return True
    p = Path(path)
    if not p.exists():
        return False
    mtime = datetime.fromtimestamp(p.stat().st_mtime)
    return datetime.now() - mtime < timedelta(hours=max_age_hours)


def write_cache_json(name: str, data: Dict[str, Any], subdir: str = "") -> Path:
    p = cache_path(name, subdir=subdir, ext="json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return p


def read_cache_json(
    name: str,
    subdir: str = "",
    max_age_hours: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    p = cache_path(name, subdir=subdir, ext="json")
    if not p.exists() or not is_cache_fresh(p, max_age_hours):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def write_cache_csv(name: str, df: pd.DataFrame, subdir: str = "") -> Path:
    p = cache_path(name, subdir=subdir, ext="csv")
    df.to_csv(p, index=False)
    return p


def read_cache_csv(
    name: str,
    subdir: str = "",
    max_age_hours: Optional[int] = None,
) -> Optional[pd.DataFrame]:
    p = cache_path(name, subdir=subdir, ext="csv")
    if not p.exists() or not is_cache_fresh(p, max_age_hours):
        return None
    return pd.read_csv(p)


def sleep_with_jitter(base_seconds: float = 1.0, jitter: float = 0.3) -> None:
    """Sleep for base_seconds +/- jitter to be polite with providers."""
    j = random.uniform(-jitter, jitter)
    time.sleep(max(0.0, base_seconds + j))


def setup_logger(name: str) -> logging.Logger:
    """Create and configure a logger with a consistent format."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        fmt = (
            "%(asctime)s | %(levelname)s | %(name)s | "
            "%(message)s"
        )
        handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(handler)
        logger.propagate = False
    return logger


# League code mapping for different providers
_LEAGUE_MAP_UNDERSTAT = {
    "ENG-Premier League": "EPL",
    "ESP-La Liga": "LaLiga",
    "GER-Bundesliga": "Bundesliga",
    "FRA-Ligue 1": "Ligue 1",
    "ITA-Serie A": "Serie A",
    "NED-Eredivisie": "Eredivisie",
}

# For Fbref and FootballData wrappers within soccerdata, the canonical codes are
# typically the ENG-/ESP- prefixed names already.
_LEAGUE_MAP_FBREF = {
    "ENG-Premier League": "ENG-Premier League",
    "ESP-La Liga": "ESP-La Liga",
    "GER-Bundesliga": "GER-Bundesliga",
    "FRA-Ligue 1": "FRA-Ligue 1",
    "ITA-Serie A": "ITA-Serie A",
    "NED-Eredivisie": "NED-Eredivisie",
}

_LEAGUE_MAP_FOOTBALLDATA = _LEAGUE_MAP_FBREF.copy()


def map_league_code(league: str, provider: str) -> str:
    """Map canonical league names from config to provider-specific codes."""
    provider_key = provider.lower()
    if provider_key == "understat":
        return _LEAGUE_MAP_UNDERSTAT.get(league, league)
    if provider_key in ("fbref", "footballdata", "footballdata"):
        return _LEAGUE_MAP_FBREF.get(league, league)
    return league


@dataclass
class Fixture:
    fixture_id: str
    date: datetime
    league: str
    season: str
    home_team: str
    away_team: str

    @classmethod
    def from_row(cls, row: pd.Series, league: str, season: str) -> "Fixture":
        date_val = row.get("date") or row.get("match_date") or row.get("Date")
        if isinstance(date_val, str):
            try:
                date = pd.to_datetime(date_val)
            except Exception:
                date = datetime.now()
        elif isinstance(date_val, pd.Timestamp):
            date = date_val.to_pydatetime()
        elif isinstance(date_val, datetime):
            date = date_val
        else:
            date = datetime.now()
        home = row.get("home_team") or row.get("HomeTeam") or row.get("home") or row.get("team_home")
        away = row.get("away_team") or row.get("AwayTeam") or row.get("away") or row.get("team_away")
        fixture_id = f"{league}_{season}_{date.strftime('%Y%m%d')}_{_sanitize_filename(str(home))}_vs_{_sanitize_filename(str(away))}"
        return cls(
            fixture_id=fixture_id,
            date=date,
            league=league,
            season=season,
            home_team=str(home),
            away_team=str(away),
        )
