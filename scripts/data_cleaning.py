"""
data_cleaning.py
----------------
Reads raw CSV files from data/raw/, cleans them, and writes processed
versions to data/processed/.

Run from the project root:
    python scripts/data_cleaning.py
"""

import os
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

os.makedirs(PROCESSED_DIR, exist_ok=True)


# ── helpers ──────────────────────────────────────────────────────────────────

def read_raw(filename: str) -> pd.DataFrame:
    path = os.path.join(RAW_DIR, filename)
    df = pd.read_csv(path)
    log.info("Loaded %s  (%d rows, %d cols)", filename, *df.shape)
    return df


def save_processed(df: pd.DataFrame, filename: str) -> None:
    path = os.path.join(PROCESSED_DIR, filename)
    df.to_csv(path, index=False)
    log.info("Saved   %s  (%d rows)", filename, len(df))


def drop_full_duplicates(df: pd.DataFrame, label: str) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed:
        log.warning("%s: dropped %d fully-duplicate row(s)", label, removed)
    return df


def strip_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all object columns."""
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()
    return df


def standardise_team_names(series: pd.Series) -> pd.Series:
    """Normalise common inconsistencies in team/country names."""
    mapping = {
        "ind": "India",
        "aus": "Australia",
        "eng": "England",
        "pak": "Pakistan",
        "nz": "New Zealand",
        "new zealand": "New Zealand",
        "sa": "South Africa",
        "south africa": "South Africa",
        "wi": "West Indies",
        "west indies": "West Indies",
        "ban": "Bangladesh",
    }
    return series.str.strip().apply(
        lambda v: mapping.get(str(v).lower(), v) if pd.notna(v) else v
    )


# ── per-file cleaning ─────────────────────────────────────────────────────────

def clean_players(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_string_columns(df)
    df = drop_full_duplicates(df, "players")

    # Remove rows missing player_id or player_name
    df = df.dropna(subset=["player_id", "player_name"])

    # Standardise role values
    valid_roles = {"Batsman", "Bowler", "All-Rounder", "Wicket-Keeper"}
    before = len(df)
    df = df[df["role"].isin(valid_roles)]
    removed = before - len(df)
    if removed:
        log.warning("players: removed %d row(s) with invalid role", removed)

    # Standardise country names
    df["country"] = standardise_team_names(df["country"])

    # Parse date_of_birth; coerce errors to NaT
    df["date_of_birth"] = pd.to_datetime(df["date_of_birth"], errors="coerce")
    bad_dob = df["date_of_birth"].isna().sum()
    if bad_dob:
        log.warning("players: %d row(s) have unparseable date_of_birth", bad_dob)

    return df.reset_index(drop=True)


def clean_teams(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_string_columns(df)
    df = drop_full_duplicates(df, "teams")
    df = df.dropna(subset=["team_id", "team_name"])
    df["team_name"] = standardise_team_names(df["team_name"])
    return df.reset_index(drop=True)


def clean_venues(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_string_columns(df)
    df = drop_full_duplicates(df, "venues")
    df = df.dropna(subset=["venue_id", "venue_name"])

    # Capacity must be a positive integer
    df["capacity"] = pd.to_numeric(df["capacity"], errors="coerce").fillna(0).astype(int)

    return df.reset_index(drop=True)


def clean_matches(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_string_columns(df)
    df = drop_full_duplicates(df, "matches")
    df = df.dropna(subset=["match_id", "date", "team1", "team2"])

    # Parse date
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    bad_dates = df["date"].isna().sum()
    if bad_dates:
        log.warning("matches: %d row(s) have unparseable dates – dropping", bad_dates)
        df = df.dropna(subset=["date"])

    # Season as integer
    df["season"] = pd.to_numeric(df["season"], errors="coerce").fillna(0).astype(int)

    # Standardise team names
    for col in ["team1", "team2", "toss_winner", "match_winner"]:
        df[col] = standardise_team_names(df[col])

    # Toss decision: only 'bat' or 'field'
    df["toss_decision"] = df["toss_decision"].str.lower().str.strip()
    df.loc[~df["toss_decision"].isin(["bat", "field"]), "toss_decision"] = np.nan

    # Result type: only 'runs' or 'wickets'
    df["result_type"] = df["result_type"].str.lower().str.strip()
    df.loc[~df["result_type"].isin(["runs", "wickets"]), "result_type"] = np.nan

    # Numeric columns
    for col in ["team1_runs", "team1_wickets", "team2_runs", "team2_wickets", "margin"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    for col in ["team1_overs", "team2_overs"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(50.0)

    return df.reset_index(drop=True)


def clean_match_players(df: pd.DataFrame) -> pd.DataFrame:
    df = strip_string_columns(df)
    df = drop_full_duplicates(df, "match_players")
    df = df.dropna(subset=["match_id", "player_id", "team"])

    df["team"] = standardise_team_names(df["team"])

    # Integer columns – must be non-negative
    int_cols = [
        "runs_scored", "balls_faced", "fours", "sixes",
        "wickets_taken", "runs_conceded",
        "catches", "stumpings", "run_outs",
        "batting_position", "did_bat", "did_bowl",
    ]
    for col in int_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
        df.loc[df[col] < 0, col] = 0

    # Float column
    df["overs_bowled"] = pd.to_numeric(df["overs_bowled"], errors="coerce").fillna(0.0)

    # Runs conceded must be 0 when player didn't bowl
    df.loc[df["did_bowl"] == 0, "runs_conceded"] = 0
    df.loc[df["did_bowl"] == 0, "overs_bowled"] = 0.0

    # Flag: did_bat / did_bowl must be 0 or 1
    for col in ["did_bat", "did_bowl"]:
        df.loc[~df[col].isin([0, 1]), col] = 0

    return df.reset_index(drop=True)


# ── derived aggregate tables ──────────────────────────────────────────────────

def compute_batting_stats(match_players: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-player batting statistics from match_players."""
    bat = match_players[match_players["did_bat"] == 1].copy()

    agg = bat.groupby("player_id").agg(
        innings=("runs_scored", "count"),
        total_runs=("runs_scored", "sum"),
        total_balls=("balls_faced", "sum"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
    ).reset_index()

    # Not outs: simplified as innings where balls_faced > 0 but consider any
    # innings where runs_scored == 0 and balls_faced > 0 as dismissed;
    # here we use a simplified model: all innings counted as dismissals
    # (for a demo dataset this is acceptable).
    agg["not_outs"] = 0  # simplified
    dismissals = agg["innings"] - agg["not_outs"]

    agg["batting_average"] = np.where(
        dismissals > 0,
        (agg["total_runs"] / dismissals).round(2),
        agg["total_runs"].astype(float),
    )
    agg["strike_rate"] = np.where(
        agg["total_balls"] > 0,
        ((agg["total_runs"] / agg["total_balls"]) * 100).round(2),
        0.0,
    )

    # Fifties and hundreds
    def count_scores(group, low, high=None):
        if high is None:
            return (group["runs_scored"] >= low).sum()
        return ((group["runs_scored"] >= low) & (group["runs_scored"] < high)).sum()

    fifties = bat.groupby("player_id").apply(
        lambda g: count_scores(g, 50, 100)
    ).reset_index(name="fifties")
    hundreds = bat.groupby("player_id").apply(
        lambda g: count_scores(g, 100)
    ).reset_index(name="hundreds")
    high_score = bat.groupby("player_id")["runs_scored"].max().reset_index(name="high_score")

    agg = agg.merge(fifties, on="player_id", how="left")
    agg = agg.merge(hundreds, on="player_id", how="left")
    agg = agg.merge(high_score, on="player_id", how="left")
    agg[["fifties", "hundreds"]] = agg[["fifties", "hundreds"]].fillna(0).astype(int)

    return agg


def compute_bowling_stats(match_players: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-player bowling statistics from match_players."""
    bowl = match_players[match_players["did_bowl"] == 1].copy()

    agg = bowl.groupby("player_id").agg(
        innings_bowled=("wickets_taken", "count"),
        total_wickets=("wickets_taken", "sum"),
        total_runs_conceded=("runs_conceded", "sum"),
        total_overs=("overs_bowled", "sum"),
    ).reset_index()

    agg["bowling_average"] = np.where(
        agg["total_wickets"] > 0,
        (agg["total_runs_conceded"] / agg["total_wickets"]).round(2),
        np.nan,
    )
    agg["economy_rate"] = np.where(
        agg["total_overs"] > 0,
        (agg["total_runs_conceded"] / agg["total_overs"]).round(2),
        np.nan,
    )

    # Best bowling: highest wickets in a single innings (with fewest runs)
    best = (
        bowl.sort_values(["wickets_taken", "runs_conceded"], ascending=[False, True])
        .groupby("player_id")
        .first()
        .reset_index()[["player_id", "wickets_taken", "runs_conceded"]]
        .rename(columns={"wickets_taken": "best_wickets", "runs_conceded": "best_runs"})
    )
    best["best_bowling"] = best["best_wickets"].astype(str) + "/" + best["best_runs"].astype(str)
    agg = agg.merge(best[["player_id", "best_bowling"]], on="player_id", how="left")

    return agg


def compute_fielding_stats(match_players: pd.DataFrame) -> pd.DataFrame:
    agg = match_players.groupby("player_id").agg(
        catches=("catches", "sum"),
        stumpings=("stumpings", "sum"),
        run_outs=("run_outs", "sum"),
    ).reset_index()
    return agg


def compute_matches_played(match_players: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:
    """Total matches each player appeared in."""
    mp = match_players.groupby("player_id")["match_id"].nunique().reset_index(name="matches_played")
    return mp


# ── team stats ────────────────────────────────────────────────────────────────

def compute_team_stats(matches: pd.DataFrame) -> pd.DataFrame:
    """Build team statistics from the matches table."""
    records = []
    teams = pd.concat([matches["team1"], matches["team2"]]).unique()
    for team in sorted(teams):
        team_matches = matches[(matches["team1"] == team) | (matches["team2"] == team)]
        played = len(team_matches)
        wins = (team_matches["match_winner"] == team).sum()
        losses = played - wins
        runs_scored = (
            team_matches.loc[team_matches["team1"] == team, "team1_runs"].sum()
            + team_matches.loc[team_matches["team2"] == team, "team2_runs"].sum()
        )
        wickets_taken = (
            team_matches.loc[team_matches["team1"] == team, "team2_wickets"].sum()
            + team_matches.loc[team_matches["team2"] == team, "team1_wickets"].sum()
        )
        win_pct = round((wins / played * 100), 2) if played > 0 else 0.0
        records.append({
            "team_name": team,
            "matches_played": int(played),
            "wins": int(wins),
            "losses": int(losses),
            "win_percentage": win_pct,
            "runs_scored": int(runs_scored),
            "wickets_taken": int(wickets_taken),
        })
    return pd.DataFrame(records)


def compute_venue_stats(matches: pd.DataFrame, venues: pd.DataFrame) -> pd.DataFrame:
    """Build venue statistics from matches."""
    records = []
    for _, venue_row in venues.iterrows():
        vid = venue_row["venue_id"]
        vm = matches[matches["venue_id"] == vid]
        if vm.empty:
            continue
        all_scores = pd.concat([vm["team1_runs"], vm["team2_runs"]])
        records.append({
            "venue_id": vid,
            "venue_name": venue_row["venue_name"],
            "city": venue_row["city"],
            "country": venue_row["country"],
            "matches_played": len(vm),
            "avg_first_innings": round(vm["team1_runs"].mean(), 1),
            "avg_second_innings": round(vm["team2_runs"].mean(), 1),
            "highest_score": int(all_scores.max()),
            "lowest_score": int(all_scores.min()),
        })
    return pd.DataFrame(records)


def compute_season_stats(matches: pd.DataFrame, match_players: pd.DataFrame) -> pd.DataFrame:
    """Build season-level statistics."""
    records = []
    for season in sorted(matches["season"].unique()):
        sm = matches[matches["season"] == season]
        smp = match_players[match_players["match_id"].isin(sm["match_id"])]

        num_matches = len(sm)
        total_runs = int(smp["runs_scored"].sum())
        total_wickets = int(smp["wickets_taken"].sum())

        # Champion: most wins in that season
        team_wins = (
            sm["match_winner"].value_counts()
        )
        champion = team_wins.idxmax() if not team_wins.empty else "N/A"

        # Top run scorer
        bat_agg = smp.groupby("player_id")["runs_scored"].sum()
        top_bat_id = bat_agg.idxmax() if not bat_agg.empty else None

        # Top wicket taker
        wkt_agg = smp.groupby("player_id")["wickets_taken"].sum()
        top_wkt_id = wkt_agg.idxmax() if not wkt_agg.empty else None

        records.append({
            "season": int(season),
            "matches_played": num_matches,
            "total_runs": total_runs,
            "total_wickets": total_wickets,
            "champion": champion,
            "top_run_scorer_id": top_bat_id,
            "top_wicket_taker_id": top_wkt_id,
            "avg_score": round(
                (sm["team1_runs"].mean() + sm["team2_runs"].mean()) / 2, 1
            ),
        })
    return pd.DataFrame(records)


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    log.info("=== Starting data cleaning pipeline ===")

    # 1. Load raw data
    players = read_raw("players.csv")
    teams = read_raw("teams.csv")
    venues = read_raw("venues.csv")
    matches = read_raw("matches.csv")
    match_players = read_raw("match_players.csv")

    # 2. Clean each table
    players = clean_players(players)
    teams = clean_teams(teams)
    venues = clean_venues(venues)
    matches = clean_matches(matches)
    match_players = clean_match_players(match_players)

    # 3. Compute derived/aggregate tables
    batting_stats = compute_batting_stats(match_players)
    bowling_stats = compute_bowling_stats(match_players)
    fielding_stats = compute_fielding_stats(match_players)
    matches_played = compute_matches_played(match_players, matches)

    # Merge all player stats
    player_stats = (
        players
        .merge(matches_played, on="player_id", how="left")
        .merge(batting_stats, on="player_id", how="left")
        .merge(bowling_stats, on="player_id", how="left")
        .merge(fielding_stats, on="player_id", how="left")
    )
    player_stats["matches_played"] = player_stats["matches_played"].fillna(0).astype(int)
    for col in ["total_runs", "total_balls", "fours", "sixes", "fifties", "hundreds",
                "total_wickets", "innings_bowled", "catches", "stumpings", "run_outs"]:
        if col in player_stats.columns:
            player_stats[col] = player_stats[col].fillna(0)

    team_stats = compute_team_stats(matches)
    venue_stats = compute_venue_stats(matches, venues)
    season_stats = compute_season_stats(matches, match_players)

    # 4. Save processed data
    save_processed(players, "players_clean.csv")
    save_processed(teams, "teams_clean.csv")
    save_processed(venues, "venues_clean.csv")
    save_processed(matches, "matches_clean.csv")
    save_processed(match_players, "match_players_clean.csv")
    save_processed(player_stats, "player_stats.csv")
    save_processed(team_stats, "team_stats.csv")
    save_processed(venue_stats, "venue_stats.csv")
    save_processed(season_stats, "season_stats.csv")

    log.info("=== Data cleaning pipeline complete ===")


if __name__ == "__main__":
    main()
