-- ============================================================
-- Cricket Performance Analytics — SQLite Database Schema
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- players
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS players (
    player_id       TEXT PRIMARY KEY,
    player_name     TEXT NOT NULL,
    role            TEXT NOT NULL CHECK (role IN ('Batsman','Bowler','All-Rounder','Wicket-Keeper')),
    country         TEXT NOT NULL,
    date_of_birth   TEXT
);

-- ------------------------------------------------------------
-- teams
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS teams (
    team_id         TEXT PRIMARY KEY,
    team_name       TEXT NOT NULL UNIQUE,
    country_code    TEXT NOT NULL,
    captain         TEXT
);

-- ------------------------------------------------------------
-- venues
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS venues (
    venue_id        TEXT PRIMARY KEY,
    venue_name      TEXT NOT NULL,
    city            TEXT NOT NULL,
    country         TEXT NOT NULL,
    capacity        INTEGER DEFAULT 0
);

-- ------------------------------------------------------------
-- matches
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS matches (
    match_id        TEXT PRIMARY KEY,
    date            TEXT NOT NULL,
    season          INTEGER NOT NULL,
    team1           TEXT NOT NULL,
    team2           TEXT NOT NULL,
    venue_id        TEXT NOT NULL REFERENCES venues(venue_id),
    toss_winner     TEXT,
    toss_decision   TEXT CHECK (toss_decision IN ('bat','field')),
    match_winner    TEXT,
    result_type     TEXT CHECK (result_type IN ('runs','wickets')),
    margin          INTEGER DEFAULT 0,
    player_of_match TEXT,
    team1_runs      INTEGER DEFAULT 0,
    team1_wickets   INTEGER DEFAULT 0,
    team1_overs     REAL    DEFAULT 50.0,
    team2_runs      INTEGER DEFAULT 0,
    team2_wickets   INTEGER DEFAULT 0,
    team2_overs     REAL    DEFAULT 50.0
);

-- ------------------------------------------------------------
-- match_players  (one row per player per match)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS match_players (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id        TEXT NOT NULL REFERENCES matches(match_id),
    player_id       TEXT NOT NULL REFERENCES players(player_id),
    team            TEXT NOT NULL,
    runs_scored     INTEGER DEFAULT 0,
    balls_faced     INTEGER DEFAULT 0,
    fours           INTEGER DEFAULT 0,
    sixes           INTEGER DEFAULT 0,
    wickets_taken   INTEGER DEFAULT 0,
    runs_conceded   INTEGER DEFAULT 0,
    overs_bowled    REAL    DEFAULT 0.0,
    catches         INTEGER DEFAULT 0,
    stumpings       INTEGER DEFAULT 0,
    run_outs        INTEGER DEFAULT 0,
    batting_position INTEGER DEFAULT 0,
    did_bat         INTEGER DEFAULT 0 CHECK (did_bat IN (0,1)),
    did_bowl        INTEGER DEFAULT 0 CHECK (did_bowl IN (0,1)),
    UNIQUE(match_id, player_id)
);

-- ------------------------------------------------------------
-- batting_stats  (aggregated per player across all matches)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS batting_stats (
    player_id       TEXT PRIMARY KEY REFERENCES players(player_id),
    innings         INTEGER DEFAULT 0,
    total_runs      INTEGER DEFAULT 0,
    total_balls     INTEGER DEFAULT 0,
    fours           INTEGER DEFAULT 0,
    sixes           INTEGER DEFAULT 0,
    fifties         INTEGER DEFAULT 0,
    hundreds        INTEGER DEFAULT 0,
    high_score      INTEGER DEFAULT 0,
    not_outs        INTEGER DEFAULT 0,
    batting_average REAL    DEFAULT 0.0,
    strike_rate     REAL    DEFAULT 0.0
);

-- ------------------------------------------------------------
-- bowling_stats  (aggregated per player across all matches)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bowling_stats (
    player_id           TEXT PRIMARY KEY REFERENCES players(player_id),
    innings_bowled      INTEGER DEFAULT 0,
    total_wickets       INTEGER DEFAULT 0,
    total_runs_conceded INTEGER DEFAULT 0,
    total_overs         REAL    DEFAULT 0.0,
    bowling_average     REAL,
    economy_rate        REAL,
    best_bowling        TEXT
);

-- ------------------------------------------------------------
-- team_stats  (aggregated per team)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS team_stats (
    team_name       TEXT PRIMARY KEY,
    matches_played  INTEGER DEFAULT 0,
    wins            INTEGER DEFAULT 0,
    losses          INTEGER DEFAULT 0,
    win_percentage  REAL    DEFAULT 0.0,
    runs_scored     INTEGER DEFAULT 0,
    wickets_taken   INTEGER DEFAULT 0
);

-- ------------------------------------------------------------
-- venue_stats  (aggregated per venue)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS venue_stats (
    venue_id            TEXT PRIMARY KEY REFERENCES venues(venue_id),
    venue_name          TEXT,
    city                TEXT,
    country             TEXT,
    matches_played      INTEGER DEFAULT 0,
    avg_first_innings   REAL    DEFAULT 0.0,
    avg_second_innings  REAL    DEFAULT 0.0,
    highest_score       INTEGER DEFAULT 0,
    lowest_score        INTEGER DEFAULT 0
);

-- ------------------------------------------------------------
-- season_stats  (aggregated per season)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS season_stats (
    season              INTEGER PRIMARY KEY,
    matches_played      INTEGER DEFAULT 0,
    total_runs          INTEGER DEFAULT 0,
    total_wickets       INTEGER DEFAULT 0,
    champion            TEXT,
    top_run_scorer_id   TEXT REFERENCES players(player_id),
    top_wicket_taker_id TEXT REFERENCES players(player_id),
    avg_score           REAL    DEFAULT 0.0
);

-- ------------------------------------------------------------
-- Indexes for common query patterns
-- ------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_matches_season   ON matches(season);
CREATE INDEX IF NOT EXISTS idx_matches_team1    ON matches(team1);
CREATE INDEX IF NOT EXISTS idx_matches_team2    ON matches(team2);
CREATE INDEX IF NOT EXISTS idx_matches_venue    ON matches(venue_id);
CREATE INDEX IF NOT EXISTS idx_mp_match         ON match_players(match_id);
CREATE INDEX IF NOT EXISTS idx_mp_player        ON match_players(player_id);
CREATE INDEX IF NOT EXISTS idx_players_country  ON players(country);
CREATE INDEX IF NOT EXISTS idx_players_role     ON players(role);
