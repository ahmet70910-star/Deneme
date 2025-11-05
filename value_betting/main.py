"""Command-line entry point for the football value betting pipeline."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape

if __package__ in {None, ""}:
    import sys

    PACKAGE_DIR = Path(__file__).resolve().parent
    sys.path.append(str(PACKAGE_DIR.parent))
    import value_betting.data_fetch as data_fetch
    from value_betting.analyze import analyse_fixture
    from value_betting.model import (
        apply_adjustments,
        compute_base_xg,
        compute_defense_factor,
        compute_form_factor,
    )
else:
    from . import data_fetch
    from .analyze import analyse_fixture
    from .model import (
        apply_adjustments,
        compute_base_xg,
        compute_defense_factor,
        compute_form_factor,
    )

LOGGER = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_CSV = BASE_DIR / "value_bets.csv"
OUTPUT_HTML = BASE_DIR / "value_bets.html"
TEMPLATE_NAME = "value_bets.html"

WINDOW_DAYS = 7


def current_season(reference: datetime) -> int:
    """Return the Understat/Football-Data numeric season key for the reference date."""
    if reference.month >= 7:
        return reference.year
    return reference.year - 1


def prepare_environment() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    data_fetch.load_env()


def _collect_recent_matches(
    team_name: str,
    understat_name: str,
    league_code: str,
    season: int,
    cache: Dict[Tuple[str, str], pd.DataFrame],
) -> pd.DataFrame:
    key = (league_code, understat_name)
    if key not in cache:
        try:
            cache[key] = data_fetch.get_recent_matches(understat_name, league_code, season, n=10)
        except Exception as exc:  # pragma: no cover - defensive due to external API
            LOGGER.warning("Failed to fetch recent matches for %s (%s): %s", team_name, understat_name, exc)
            cache[key] = pd.DataFrame()
    return cache[key]


def _prepare_odds_lookup(odds_df: pd.DataFrame, mapper: data_fetch.TeamNameMapper) -> pd.DataFrame:
    if odds_df.empty:
        return odds_df
    odds = odds_df.copy()
    odds["home_norm"] = odds["home_team"].apply(mapper.normalise)
    odds["away_norm"] = odds["away_team"].apply(mapper.normalise)
    odds["commence_dt"] = pd.to_datetime(odds.get("commence_time"), utc=True, errors="coerce")
    return odds


def main() -> None:
    prepare_environment()

    mapper = data_fetch.map_teams_across_providers()
    leagues = data_fetch.LEAGUE_MAPPINGS
    today = datetime.utcnow()
    season = current_season(today)
    window_start = today - timedelta(days=WINDOW_DAYS)
    window_end = today + timedelta(days=WINDOW_DAYS)

    all_rows: List[Dict[str, object]] = []
    recent_cache: Dict[Tuple[str, str], pd.DataFrame] = {}

    for league_code, meta in leagues.items():
        LOGGER.info("Processing %s", meta["name"])
        fixtures = data_fetch.get_fixtures(league_code, season)
        if fixtures.empty:
            LOGGER.warning("No fixtures returned for %s", league_code)
            continue
        fixtures["match_dt"] = pd.to_datetime(fixtures["utc_date"], utc=True, errors="coerce")
        fixtures = fixtures.dropna(subset=["match_dt"])
        fixtures = fixtures[(fixtures["match_dt"] >= window_start) & (fixtures["match_dt"] <= window_end)]
        if fixtures.empty:
            LOGGER.info("No fixtures in time window for %s", meta["name"])
            continue

        team_xg = data_fetch.get_understat_team_xg(league_code, season)
        if team_xg.empty:
            LOGGER.warning("No Understat team xG data for %s", league_code)
            continue
        team_xg["normalized_team"] = team_xg["team"].apply(mapper.normalise)
        for team_name in team_xg["normalized_team"].unique():
            mapper.register_known(team_name)

        canonical_to_understat = dict(zip(team_xg["normalized_team"], team_xg["team"]))

        fixtures["home"] = fixtures["home_team"].apply(mapper.normalise)
        fixtures["away"] = fixtures["away_team"].apply(mapper.normalise)

        odds_df = data_fetch.get_odds(league_code)
        odds_lookup = _prepare_odds_lookup(odds_df, mapper) if odds_df is not None else pd.DataFrame()

        for _, fixture in fixtures.iterrows():
            home = fixture["home"]
            away = fixture["away"]

            try:
                base_home, base_away = compute_base_xg(home, away, league_code, season, team_xg)
            except Exception as exc:
                LOGGER.warning("Failed to compute base xG for %s vs %s: %s", home, away, exc)
                continue

            understat_home = canonical_to_understat.get(home, home)
            understat_away = canonical_to_understat.get(away, away)

            home_recent = _collect_recent_matches(home, understat_home, league_code, season, recent_cache)
            away_recent = _collect_recent_matches(away, understat_away, league_code, season, recent_cache)

            form_home = compute_form_factor(home_recent, n=5)
            form_away = compute_form_factor(away_recent, n=5)
            defense_away = compute_defense_factor(away_recent, n=5)
            defense_home = compute_defense_factor(home_recent, n=5)

            lambda_home, lambda_away = apply_adjustments(
                base_home,
                base_away,
                form_home,
                form_away,
                defense_away,
                defense_home,
            )

            bookmaker_odds: Dict[str, float | None] = {"home": None, "draw": None, "away": None}
            bookmaker_meta: Dict[str, str | None] = {"book_home_source": None, "book_draw_source": None, "book_away_source": None}
            if isinstance(odds_lookup, pd.DataFrame) and not odds_lookup.empty:
                subset = odds_lookup[(odds_lookup["home_norm"] == home) & (odds_lookup["away_norm"] == away)]
                if not subset.empty:
                    subset = subset.copy()
                    if "commence_dt" in subset and not subset["commence_dt"].isna().all():
                        subset["_time_distance"] = subset["commence_dt"].sub(fixture["match_dt"]).abs()
                        subset = subset.sort_values("_time_distance")
                    odds_row = subset.iloc[0]
                    for outcome_key, book_key in [("home", "book_home"), ("draw", "book_draw"), ("away", "book_away")]:
                        price = odds_row.get(book_key)
                        bookmaker_odds[outcome_key] = None if pd.isna(price) else float(price)
                    for outcome_key, source_key in [
                        ("book_home_source", "book_home_source"),
                        ("book_draw_source", "book_draw_source"),
                        ("book_away_source", "book_away_source"),
                    ]:
                        value = odds_row.get(source_key)
                        bookmaker_meta[outcome_key] = None if pd.isna(value) else str(value)

            analysis = analyse_fixture(lambda_home, lambda_away, bookmaker_odds)
            row = {
                "league": meta["name"],
                "league_code": league_code,
                "match_dt": fixture["match_dt"].astimezone(),
                "home": home,
                "away": away,
                "status": fixture.get("status"),
                "lambda_home": analysis.lambda_home,
                "lambda_away": analysis.lambda_away,
                "p_home": analysis.probabilities.get("home"),
                "p_draw": analysis.probabilities.get("draw"),
                "p_away": analysis.probabilities.get("away"),
                "fair_home": analysis.fair_odds.get("home"),
                "fair_draw": analysis.fair_odds.get("draw"),
                "fair_away": analysis.fair_odds.get("away"),
                "book_home": analysis.bookmaker_odds.get("home"),
                "book_draw": analysis.bookmaker_odds.get("draw"),
                "book_away": analysis.bookmaker_odds.get("away"),
                "edge_home": analysis.edges.get("home"),
                "edge_draw": analysis.edges.get("draw"),
                "edge_away": analysis.edges.get("away"),
                "best_selection": analysis.best_outcome,
                "best_edge": analysis.best_edge,
                "kelly_stake": analysis.kelly_stake,
                "book_home_source": bookmaker_meta.get("book_home_source"),
                "book_draw_source": bookmaker_meta.get("book_draw_source"),
                "book_away_source": bookmaker_meta.get("book_away_source"),
            }
            all_rows.append(row)

    if not all_rows:
        LOGGER.warning("No fixtures analysed within the specified window.")
        return

    df = pd.DataFrame(all_rows)
    df.sort_values(["match_dt", "league"], inplace=True)
    df["match_dt"] = df["match_dt"].dt.tz_localize(None)

    df.to_csv(OUTPUT_CSV, index=False)
    LOGGER.info("Saved CSV output to %s", OUTPUT_CSV)

    context_rows = df.to_dict(orient="records")
    for row in context_rows:
        for key, value in list(row.items()):
            if isinstance(value, (float, np.floating)) and np.isnan(value):
                row[key] = None
        row["best_selection_label"] = {
            None: "None",
            "home": "Home",
            "draw": "Draw",
            "away": "Away",
        }[row.get("best_selection")]

    average_edge = float(np.nanmean([r.get("best_edge") for r in context_rows if r.get("best_edge") is not None])) if any(
        r.get("best_edge") is not None for r in context_rows
    ) else None
    positive_edges = [edge for edge in df[["edge_home", "edge_draw", "edge_away"]].values.flatten() if not pd.isna(edge) and edge > 0]
    positive_average = float(np.mean(positive_edges)) if positive_edges else None

    env = Environment(
        loader=FileSystemLoader(str(BASE_DIR / "templates")),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template(TEMPLATE_NAME)
    rendered = template.render(
        generated_at=datetime.utcnow(),
        average_edge=average_edge,
        positive_average=positive_average,
        rows=context_rows,
        window_days=WINDOW_DAYS,
    )

    OUTPUT_HTML.write_text(rendered, encoding="utf-8")
    LOGGER.info("Rendered HTML report to %s", OUTPUT_HTML)


if __name__ == "__main__":
    main()
