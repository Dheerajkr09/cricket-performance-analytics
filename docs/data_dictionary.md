# Data Dictionary — Cricket Performance Analytics

This document describes every field in the dataset and database tables.

---

## Table: `players`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `player_id` | Unique player identifier | TEXT (PK) | `P001` |
| `player_name` | Full name of the player | TEXT | `Virat Kohli` |
| `role` | Playing role | TEXT (`Batsman`, `Bowler`, `All-Rounder`, `Wicket-Keeper`) | `Batsman` |
| `country` | Country/team the player represents | TEXT | `India` |
| `date_of_birth` | Player's date of birth | TEXT (ISO date) | `1988-11-05` |

---

## Table: `teams`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `team_id` | Unique team identifier | TEXT (PK) | `T001` |
| `team_name` | Full name of the team/country | TEXT | `India` |
| `country_code` | ISO 3-letter country code | TEXT | `IND` |
| `captain` | Current captain's name | TEXT | `Rohit Sharma` |

---

## Table: `venues`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `venue_id` | Unique venue identifier | TEXT (PK) | `V001` |
| `venue_name` | Stadium/ground name | TEXT | `Wankhede Stadium` |
| `city` | City where the venue is located | TEXT | `Mumbai` |
| `country` | Country where the venue is located | TEXT | `India` |
| `capacity` | Maximum seating capacity | INTEGER | `33000` |

---

## Table: `matches`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `match_id` | Unique match identifier | TEXT (PK) | `M001` |
| `date` | Date of the match | TEXT (ISO date) | `2019-02-24` |
| `season` | Season/year | INTEGER | `2019` |
| `team1` | Name of the first team (batting first) | TEXT | `India` |
| `team2` | Name of the second team | TEXT | `Australia` |
| `venue_id` | Foreign key → `venues.venue_id` | TEXT (FK) | `V004` |
| `toss_winner` | Team that won the toss | TEXT | `India` |
| `toss_decision` | Decision after toss | TEXT (`bat` / `field`) | `bat` |
| `match_winner` | Name of the winning team | TEXT | `India` |
| `result_type` | How the match was won | TEXT (`runs` / `wickets`) | `runs` |
| `margin` | Margin of victory | INTEGER | `35` |
| `player_of_match` | Name of the player of the match | TEXT | `Rohit Sharma` |
| `team1_runs` | Team 1 runs scored | INTEGER | `312` |
| `team1_wickets` | Team 1 wickets lost | INTEGER | `5` |
| `team1_overs` | Team 1 overs faced | REAL | `50.0` |
| `team2_runs` | Team 2 runs scored | INTEGER | `277` |
| `team2_wickets` | Team 2 wickets lost | INTEGER | `8` |
| `team2_overs` | Team 2 overs faced | REAL | `50.0` |

---

## Table: `match_players`

One row per player per match.

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `id` | Auto-increment primary key | INTEGER (PK) | `1` |
| `match_id` | Foreign key → `matches.match_id` | TEXT (FK) | `M001` |
| `player_id` | Foreign key → `players.player_id` | TEXT (FK) | `P001` |
| `team` | Team the player represented in this match | TEXT | `India` |
| `runs_scored` | Runs scored by the player | INTEGER | `82` |
| `balls_faced` | Balls faced while batting | INTEGER | `95` |
| `fours` | Number of boundaries hit | INTEGER | `7` |
| `sixes` | Number of sixes hit | INTEGER | `1` |
| `wickets_taken` | Wickets taken while bowling | INTEGER | `2` |
| `runs_conceded` | Runs conceded while bowling | INTEGER | `48` |
| `overs_bowled` | Overs bowled | REAL | `10.0` |
| `catches` | Catches taken in the field | INTEGER | `1` |
| `stumpings` | Stumpings (wicket-keepers) | INTEGER | `0` |
| `run_outs` | Run outs effected | INTEGER | `0` |
| `batting_position` | Position in batting order | INTEGER | `3` |
| `did_bat` | 1 if the player batted, 0 otherwise | INTEGER (`0`/`1`) | `1` |
| `did_bowl` | 1 if the player bowled, 0 otherwise | INTEGER (`0`/`1`) | `0` |

---

## Table: `batting_stats`

Aggregated batting statistics per player (across all matches).

| Field | Description | Type | Formula/Notes |
|-------|-------------|------|---------------|
| `player_id` | Foreign key → `players.player_id` | TEXT (PK/FK) | — |
| `innings` | Total innings batted | INTEGER | Count of `did_bat = 1` rows |
| `total_runs` | Career total runs | INTEGER | SUM(runs_scored) |
| `total_balls` | Total balls faced | INTEGER | SUM(balls_faced) |
| `fours` | Total boundaries | INTEGER | SUM(fours) |
| `sixes` | Total sixes | INTEGER | SUM(sixes) |
| `fifties` | Number of 50+ scores (excluding 100s) | INTEGER | Count of 50 ≤ runs < 100 |
| `hundreds` | Number of 100+ scores | INTEGER | Count of runs ≥ 100 |
| `high_score` | Highest individual score | INTEGER | MAX(runs_scored) |
| `not_outs` | Times not dismissed (simplified as 0) | INTEGER | — |
| `batting_average` | Runs per dismissal | REAL | total_runs ÷ dismissals |
| `strike_rate` | Runs per 100 balls | REAL | (total_runs / total_balls) × 100 |

---

## Table: `bowling_stats`

Aggregated bowling statistics per player (across all matches).

| Field | Description | Type | Formula/Notes |
|-------|-------------|------|---------------|
| `player_id` | Foreign key → `players.player_id` | TEXT (PK/FK) | — |
| `innings_bowled` | Innings in which the player bowled | INTEGER | Count of `did_bowl = 1` rows |
| `total_wickets` | Career total wickets | INTEGER | SUM(wickets_taken) |
| `total_runs_conceded` | Total runs given away | INTEGER | SUM(runs_conceded) |
| `total_overs` | Total overs bowled | REAL | SUM(overs_bowled) |
| `bowling_average` | Runs conceded per wicket | REAL | total_runs_conceded ÷ total_wickets |
| `economy_rate` | Runs conceded per over | REAL | total_runs_conceded ÷ total_overs |
| `best_bowling` | Best figures in a single innings | TEXT | Format: `W/R` e.g. `4/28` |

---

## Table: `team_stats`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `team_name` | Team name (PK) | TEXT | `India` |
| `matches_played` | Total matches played | INTEGER | `48` |
| `wins` | Total wins | INTEGER | `30` |
| `losses` | Total losses | INTEGER | `18` |
| `win_percentage` | Win % | REAL | `62.5` |
| `runs_scored` | Total runs scored across all matches | INTEGER | `14200` |
| `wickets_taken` | Total wickets taken across all matches | INTEGER | `380` |

---

## Table: `venue_stats`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `venue_id` | Foreign key → `venues.venue_id` | TEXT (PK/FK) | `V001` |
| `venue_name` | Venue name | TEXT | `Wankhede Stadium` |
| `city` | City | TEXT | `Mumbai` |
| `country` | Country | TEXT | `India` |
| `matches_played` | Total matches at this venue | INTEGER | `8` |
| `avg_first_innings` | Average 1st innings score | REAL | `276.4` |
| `avg_second_innings` | Average 2nd innings score | REAL | `258.1` |
| `highest_score` | Highest individual innings total | INTEGER | `387` |
| `lowest_score` | Lowest individual innings total | INTEGER | `134` |

---

## Table: `season_stats`

| Field | Description | Type | Example |
|-------|-------------|------|---------|
| `season` | Season year (PK) | INTEGER | `2021` |
| `matches_played` | Matches in this season | INTEGER | `28` |
| `total_runs` | All runs scored in season | INTEGER | `6842` |
| `total_wickets` | All wickets taken in season | INTEGER | `214` |
| `champion` | Team with most wins | TEXT | `India` |
| `top_run_scorer_id` | FK → `players.player_id` | TEXT (FK) | `P001` |
| `top_wicket_taker_id` | FK → `players.player_id` | TEXT (FK) | `P004` |
| `avg_score` | Average innings score this season | REAL | `265.2` |

---

## Raw CSV files

| File | Corresponds to | Notes |
|------|---------------|-------|
| `data/raw/players.csv` | `players` table | 80 players, 8 teams |
| `data/raw/teams.csv` | `teams` table | 8 national teams |
| `data/raw/venues.csv` | `venues` table | 23 international venues |
| `data/raw/matches.csv` | `matches` table | 120 ODI matches |
| `data/raw/match_players.csv` | `match_players` table | Per-match player stats |

Processed / derived files are stored in `data/processed/` and are generated by running  
`python scripts/data_cleaning.py`.
