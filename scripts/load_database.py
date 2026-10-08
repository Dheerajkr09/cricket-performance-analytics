"""
load_database.py
----------------
Creates the SQLite database from schema.sql and populates it from
processed CSV files produced by data_cleaning.py.

Run from the project root (after running data_cleaning.py):
    python scripts/load_database.py
"""

import os
import sqlite3
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")
DB_PATH = os.path.join(BASE_DIR, "database", "cricket.db")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    with open(SCHEMA_PATH, "r") as f:
        sql = f.read()
    conn.executescript(sql)
    conn.commit()
    log.info("Schema applied.")


def load_csv(filename: str) -> pd.DataFrame:
    path = os.path.join(PROCESSED_DIR, filename)
    df = pd.read_csv(path)
    log.info("Loaded %s  (%d rows)", filename, len(df))
    return df


def insert_players(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    rows = df[["player_id", "player_name", "role", "country", "date_of_birth"]].copy()
    rows["date_of_birth"] = rows["date_of_birth"].astype(str).replace("NaT", None)
    rows.to_sql("players", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d players.", len(rows))


def insert_teams(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    rows = df[["team_id", "team_name", "country_code", "captain"]].copy()
    rows.to_sql("teams", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d teams.", len(rows))


def insert_venues(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    rows = df[["venue_id", "venue_name", "city", "country", "capacity"]].copy()
    rows.to_sql("venues", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d venues.", len(rows))


def insert_matches(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    cols = [
        "match_id", "date", "season", "team1", "team2", "venue_id",
        "toss_winner", "toss_decision", "match_winner", "result_type", "margin",
        "player_of_match", "team1_runs", "team1_wickets", "team1_overs",
        "team2_runs", "team2_wickets", "team2_overs",
    ]
    rows = df[cols].copy()
    rows["date"] = rows["date"].astype(str)
    rows.to_sql("matches", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d matches.", len(rows))


def insert_match_players(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    cols = [
        "match_id", "player_id", "team",
        "runs_scored", "balls_faced", "fours", "sixes",
        "wickets_taken", "runs_conceded", "overs_bowled",
        "catches", "stumpings", "run_outs",
        "batting_position", "did_bat", "did_bowl",
    ]
    rows = df[cols].copy()
    rows.to_sql("match_players", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d match_player rows.", len(rows))


def insert_batting_stats(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    """Pull batting stats from player_stats.csv and insert."""
    cols_in = [
        "player_id", "innings", "total_runs", "total_balls", "fours", "sixes",
        "fifties", "hundreds", "high_score", "not_outs", "batting_average", "strike_rate",
    ]
    available = [c for c in cols_in if c in df.columns]
    rows = df[available].dropna(subset=["total_runs"]).copy()
    # Fill missing numeric cols with 0
    for c in cols_in:
        if c not in rows.columns:
            rows[c] = 0
    rows = rows[cols_in]
    rows.to_sql("batting_stats", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d batting_stats rows.", len(rows))


def insert_bowling_stats(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    cols_in = [
        "player_id", "innings_bowled", "total_wickets",
        "total_runs_conceded", "total_overs", "bowling_average", "economy_rate", "best_bowling",
    ]
    available = [c for c in cols_in if c in df.columns]
    rows = df[available].dropna(subset=["total_wickets"]).copy()
    for c in cols_in:
        if c not in rows.columns:
            rows[c] = None
    rows = rows[cols_in]
    rows["total_wickets"] = rows["total_wickets"].fillna(0).astype(int)
    rows.to_sql("bowling_stats", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d bowling_stats rows.", len(rows))


def insert_team_stats(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    df.to_sql("team_stats", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d team_stats rows.", len(df))


def insert_venue_stats(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    df.to_sql("venue_stats", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d venue_stats rows.", len(df))


def insert_season_stats(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    df.to_sql("season_stats", conn, if_exists="append", index=False, method="multi")
    log.info("Inserted %d season_stats rows.", len(df))


def main():
    # Ensure processed data exists
    required = [
        "players_clean.csv", "teams_clean.csv", "venues_clean.csv",
        "matches_clean.csv", "match_players_clean.csv",
        "player_stats.csv", "team_stats.csv", "venue_stats.csv", "season_stats.csv",
    ]
    for f in required:
        if not os.path.exists(os.path.join(PROCESSED_DIR, f)):
            raise FileNotFoundError(
                f"Processed file not found: {f}\n"
                "Run 'python scripts/data_cleaning.py' first."
            )

    # Remove stale database
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        log.info("Removed existing database.")

    conn = get_connection()
    try:
        create_schema(conn)

        players = load_csv("players_clean.csv")
        teams = load_csv("teams_clean.csv")
        venues = load_csv("venues_clean.csv")
        matches = load_csv("matches_clean.csv")
        match_players = load_csv("match_players_clean.csv")
        player_stats = load_csv("player_stats.csv")
        team_stats = load_csv("team_stats.csv")
        venue_stats = load_csv("venue_stats.csv")
        season_stats = load_csv("season_stats.csv")

        insert_players(conn, players)
        insert_teams(conn, teams)
        insert_venues(conn, venues)
        insert_matches(conn, matches)
        insert_match_players(conn, match_players)
        insert_batting_stats(conn, player_stats)
        insert_bowling_stats(conn, player_stats)
        insert_team_stats(conn, team_stats)
        insert_venue_stats(conn, venue_stats)
        insert_season_stats(conn, season_stats)

        conn.commit()
        log.info("=== Database build complete: %s ===", DB_PATH)
    except Exception as exc:
        conn.rollback()
        log.error("Database load failed: %s", exc)
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
