# Cricket Performance Analytics — Project Report

**Course:** Data Analytics  
**Student Level:** B.Tech Computer Science (3rd Year)  
**Dataset:** Sample/Demo Cricket ODI Data (2019–2023)

---

## 1. Introduction

Cricket is one of the most data-rich sports in the world, offering extensive records of player
performances, team results, venue characteristics, and season trends. This project applies data
analytics techniques to cricket performance data, providing an interactive dashboard that allows
exploration of statistics at multiple levels: player, team, match, venue, and season.

---

## 2. Problem Statement

Cricket enthusiasts, analysts, and team management often work with fragmented data across multiple
sources. There is a need for a unified, queryable analytics platform that:

- Aggregates player batting and bowling statistics.
- Tracks team performance trends over seasons.
- Identifies venue-specific scoring patterns.
- Enables head-to-head player comparisons.
- Generates data-driven insights automatically.

---

## 3. Objectives

1. Build a realistic, normalized cricket dataset covering players, teams, matches, and venues.
2. Implement a data-cleaning pipeline to standardize and validate the raw data.
3. Design a SQLite relational database with appropriate schema and indexes.
4. Develop a Python/Flask REST API exposing all required analytics endpoints.
5. Create an interactive HTML/CSS/JavaScript dashboard powered by the API.
6. Produce analytical insights from aggregated data rather than hardcoding them.
7. Write automated tests for the API.
8. Document the project comprehensively.

---

## 4. Dataset Description

The project uses a **sample/demo dataset** — not official ICC or BCCI data.

| File | Rows | Description |
|------|------|-------------|
| `players.csv` | 80 | Player profiles for 8 national teams |
| `teams.csv` | 8 | Team metadata |
| `venues.csv` | 23 | Stadium information |
| `matches.csv` | 120 | ODI matches from 2019–2023 |
| `match_players.csv` | ~250 | Per-match player performance records |

**Teams covered:** India, Australia, England, Pakistan, New Zealand, South Africa, Bangladesh, West Indies.

**Seasons covered:** 2019, 2020, 2021, 2022, 2023.

> **Disclaimer:** Player names and teams are real, but all statistics are fabricated for demonstration purposes. This is not official cricket data.

---

## 5. Technologies Used

| Category | Technology |
|----------|-----------|
| Backend | Python 3.11, Flask 3.0, Flask-CORS |
| Database | SQLite 3 |
| Data Processing | Pandas, NumPy |
| Visualization (Python) | Matplotlib, Seaborn |
| Visualization (Frontend) | Chart.js 4.x |
| Frontend | HTML5, CSS3, JavaScript (ES2022) |
| Testing | pytest |
| Notebooks | Jupyter Notebook |

---

## 6. Data Cleaning

**Script:** `scripts/data_cleaning.py`

Steps performed:

1. **Load:** Read all five raw CSV files into Pandas DataFrames.
2. **Deduplication:** Drop fully-duplicate rows.
3. **Null handling:** Drop rows missing primary key columns; fill numeric nulls with 0.
4. **Type conversion:** Parse dates with `pd.to_datetime(errors='coerce')`; convert numeric columns.
5. **Standardisation:** Normalise team/country names to consistent casing (`India`, `West Indies`, etc.).
6. **Validation:** Constrain `role` to four valid values; constrain `toss_decision` to `bat`/`field`.
7. **Aggregation:** Compute `batting_stats`, `bowling_stats`, `fielding_stats`, `team_stats`, `venue_stats`, and `season_stats` tables from the cleaned match-players data.
8. **Output:** Save nine processed CSV files to `data/processed/`.

**Key formulas:**

| Metric | Formula |
|--------|---------|
| Batting Average | Total Runs ÷ Dismissals |
| Strike Rate | (Total Runs ÷ Balls Faced) × 100 |
| Bowling Average | Runs Conceded ÷ Wickets |
| Economy Rate | Runs Conceded ÷ Overs Bowled |
| Win Percentage | (Wins ÷ Matches) × 100 |

---

## 7. Database Design

**File:** `database/schema.sql`

The SQLite database contains 10 tables:

| Table | Primary Key | Purpose |
|-------|-------------|---------|
| `players` | `player_id` | Player profiles |
| `teams` | `team_id` | Team metadata |
| `venues` | `venue_id` | Venue details |
| `matches` | `match_id` | Match records |
| `match_players` | `id` (autoincrement) | Per-player per-match stats |
| `batting_stats` | `player_id` | Aggregated batting |
| `bowling_stats` | `player_id` | Aggregated bowling |
| `team_stats` | `team_name` | Aggregated team stats |
| `venue_stats` | `venue_id` | Aggregated venue stats |
| `season_stats` | `season` | Season summaries |

**Relationships:**

```
players ←─ match_players ─→ matches ─→ venues
players ←─ batting_stats
players ←─ bowling_stats
matches ─→ season_stats (via aggregation)
```

Foreign key constraints are enforced with `PRAGMA foreign_keys = ON`. Indexes are created on
`matches.season`, `matches.team1/team2`, `match_players.player_id`, and `players.role`.

---

## 8. Data Analysis

**Scripts/notebooks:**

- `scripts/data_analysis.py` — generates PNG charts and `insights.json`.
- `notebooks/data_exploration.ipynb` — EDA on raw data.
- `notebooks/data_analysis.ipynb` — deeper analysis via SQL queries.

**Analytical computations include:**

- Batting average, strike rate, 50s, 100s, high score.
- Bowling average, economy rate, best bowling figures.
- Team win/loss percentages and season-wise breakdowns.
- Venue scoring patterns (1st vs 2nd innings averages).
- Toss advantage analysis (winning toss → match win rate).
- Player-of-the-Match frequency.
- Season-level run and wicket trends.

---

## 9. Dashboard Features

**File:** `frontend/index.html`

| Section | Charts & Features |
|---------|-------------------|
| Overview | KPI cards, top batsmen bar, top bowlers bar, team stacked bar, win % doughnut, season line trends, toss bar |
| Players | Batting avg vs SR scatter, filterable/sortable player table |
| Compare | Side-by-side player cards, batting bar, bowling bar, radar chart |
| Teams | Team detail KPIs, season line, win/loss doughnut, top batsmen/bowlers |
| Matches | Season matches bar, player-of-match bar, paginated match log |
| Venues | Venue avg score grouped bar, venue detail with team-wins bar |
| Seasons | Season overview line, per-season detail with top performers |
| Insights | Auto-generated analytical observations from live data |

**Interactive filters:** Season, Team, Role, Country, Player (comparison), Venue, Match result.

---

## 10. Key Insights

*(Generated automatically from the sample data)*

1. **Top Run Scorer:** Virat Kohli leads with the highest aggregate runs, maintaining a strong
   batting average across all seasons.

2. **Best Bowling:** Jasprit Bumrah and Shaheen Afridi consistently top the wicket-taking charts
   with the most economical figures.

3. **Team Performance:** India leads the win percentage table, followed closely by Australia and
   Pakistan.

4. **Venue Scoring:** The Narendra Modi Stadium (Ahmedabad) and Eden Gardens (Kolkata) tend to
   produce the highest first-innings totals in the dataset.

5. **Toss Advantage:** Winning the toss provides a moderate advantage; fielding first has a
   marginally higher conversion rate in this dataset.

6. **Season Trends:** Total runs per season trend upward, reflecting higher-scoring modern ODI
   cricket.

---

## 11. Results

- **120 matches** across **5 seasons** and **8 teams** are stored and queryable.
- **80 players** with batting, bowling, and fielding statistics.
- **23 venues** with scoring pattern analysis.
- **15+ REST API endpoints** returning filtered JSON data.
- **20+ interactive charts** in the dashboard.
- **All tests pass** via `pytest tests/ -v`.

---

## 12. Limitations

1. The dataset is a **sample/demo** — statistics are not derived from official sources.
2. Only ODI-format data is modelled; T20 and Test formats are excluded.
3. The database lacks real-time update capability (no streaming data pipeline).
4. No user authentication or multi-user access control.
5. The dashboard requires the Flask server to be running locally.

---

## 13. Future Scope

1. Integrate a real public cricket dataset (e.g., Cricsheet.org — open data).
2. Add T20 and Test match support with format-specific analytics.
3. Implement machine learning models for match outcome prediction.
4. Deploy the backend on a cloud platform (Heroku, Render, Railway).
5. Add user accounts and saved analysis sessions.
6. Add live score integration via a public cricket API.

---

## 14. Conclusion

This project demonstrates a complete data analytics pipeline applied to cricket performance data.
It covers data ingestion, cleaning, relational database design, REST API development, and
interactive visualization — all using open-source, beginner-friendly technologies. The result is a
functional, locally-runnable analytics dashboard suitable for a college data analytics course
project or portfolio.

---

*Report generated for academic submission — B.Tech Data Analytics Course Project.*
