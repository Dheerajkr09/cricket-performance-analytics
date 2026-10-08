"""
data_analysis.py
----------------
Performs analytical computations on the processed cricket data and
saves analysis outputs (PNG charts + a JSON insights report) to
data/processed/analysis/.

Run from the project root (after running data_cleaning.py):
    python scripts/data_analysis.py
"""

import os
import json
import sqlite3
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend – no display required
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "cricket.db")
OUT_DIR = os.path.join(BASE_DIR, "data", "processed", "analysis")
os.makedirs(OUT_DIR, exist_ok=True)

# Consistent visual style
sns.set_theme(style="whitegrid", palette="muted")
PALETTE = sns.color_palette("muted", 10)


# ── helpers ──────────────────────────────────────────────────────────────────

def conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def q(sql: str, params=()) -> pd.DataFrame:
    with conn() as c:
        return pd.read_sql_query(sql, c, params=params)


def save_fig(name: str) -> None:
    path = os.path.join(OUT_DIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {name}")


# ── analysis functions ────────────────────────────────────────────────────────

def top_run_scorers(n: int = 10) -> pd.DataFrame:
    df = q("""
        SELECT p.player_name, p.country, b.total_runs, b.batting_average, b.strike_rate,
               b.fifties, b.hundreds
        FROM batting_stats b
        JOIN players p ON p.player_id = b.player_id
        ORDER BY b.total_runs DESC
        LIMIT ?
    """, (n,))
    return df


def top_wicket_takers(n: int = 10) -> pd.DataFrame:
    df = q("""
        SELECT p.player_name, p.country, bw.total_wickets, bw.bowling_average, bw.economy_rate,
               bw.best_bowling
        FROM bowling_stats bw
        JOIN players p ON p.player_id = bw.player_id
        ORDER BY bw.total_wickets DESC
        LIMIT ?
    """, (n,))
    return df


def team_performance() -> pd.DataFrame:
    return q("SELECT * FROM team_stats ORDER BY win_percentage DESC")


def season_trends() -> pd.DataFrame:
    return q("""
        SELECT ss.season, ss.matches_played, ss.total_runs, ss.total_wickets,
               ss.champion, ss.avg_score,
               p1.player_name AS top_run_scorer,
               p2.player_name AS top_wicket_taker
        FROM season_stats ss
        LEFT JOIN players p1 ON p1.player_id = ss.top_run_scorer_id
        LEFT JOIN players p2 ON p2.player_id = ss.top_wicket_taker_id
        ORDER BY ss.season
    """)


def venue_analysis() -> pd.DataFrame:
    return q("""
        SELECT vs.venue_name, vs.city, vs.country, vs.matches_played,
               vs.avg_first_innings, vs.avg_second_innings,
               vs.highest_score, vs.lowest_score
        FROM venue_stats vs
        ORDER BY vs.matches_played DESC
    """)


def toss_win_analysis() -> dict:
    df = q("""
        SELECT toss_winner, match_winner, toss_decision
        FROM matches
        WHERE toss_winner IS NOT NULL AND match_winner IS NOT NULL
    """)
    df["toss_won_match"] = (df["toss_winner"] == df["match_winner"]).astype(int)
    toss_win_rate = df["toss_won_match"].mean() * 100
    bat_first_wins = df[df["toss_decision"] == "bat"]["toss_won_match"].mean() * 100
    field_first_wins = df[df["toss_decision"] == "field"]["toss_won_match"].mean() * 100
    return {
        "toss_win_rate": round(toss_win_rate, 1),
        "bat_first_win_rate": round(bat_first_wins, 1),
        "field_first_win_rate": round(field_first_wins, 1),
    }


def player_comparison(pid1: str, pid2: str) -> dict:
    sql = """
        SELECT p.player_id, p.player_name, p.role, p.country,
               COALESCE(b.total_runs, 0) AS total_runs,
               COALESCE(b.batting_average, 0) AS batting_average,
               COALESCE(b.strike_rate, 0) AS strike_rate,
               COALESCE(b.fifties, 0) AS fifties,
               COALESCE(b.hundreds, 0) AS hundreds,
               COALESCE(bw.total_wickets, 0) AS total_wickets,
               COALESCE(bw.bowling_average, 0) AS bowling_average,
               COALESCE(bw.economy_rate, 0) AS economy_rate
        FROM players p
        LEFT JOIN batting_stats b ON b.player_id = p.player_id
        LEFT JOIN bowling_stats bw ON bw.player_id = p.player_id
        WHERE p.player_id IN (?, ?)
    """
    df = q(sql, (pid1, pid2))
    return df.set_index("player_name").to_dict(orient="index")


# ── chart generators ──────────────────────────────────────────────────────────

def chart_top_batsmen():
    df = top_run_scorers(10)
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(df["player_name"], df["total_runs"], color=PALETTE)
    ax.set_xlabel("Total Runs")
    ax.set_title("Top 10 Run Scorers")
    ax.invert_yaxis()
    for bar, val in zip(bars, df["total_runs"]):
        ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=9)
    save_fig("top_batsmen.png")


def chart_top_bowlers():
    df = top_wicket_takers(10)
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(df["player_name"], df["total_wickets"], color=PALETTE)
    ax.set_xlabel("Total Wickets")
    ax.set_title("Top 10 Wicket Takers")
    ax.invert_yaxis()
    for bar, val in zip(bars, df["total_wickets"]):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=9)
    save_fig("top_bowlers.png")


def chart_team_wins():
    df = team_performance()
    fig, ax = plt.subplots(figsize=(10, 5))
    x = range(len(df))
    ax.bar(x, df["wins"], label="Wins", color=PALETTE[0])
    ax.bar(x, df["losses"], bottom=df["wins"], label="Losses", color=PALETTE[3])
    ax.set_xticks(list(x))
    ax.set_xticklabels(df["team_name"], rotation=30, ha="right")
    ax.set_ylabel("Matches")
    ax.set_title("Team Win / Loss Breakdown")
    ax.legend()
    save_fig("team_wins.png")


def chart_win_percentage():
    df = team_performance()
    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(
        df["win_percentage"],
        labels=df["team_name"],
        autopct="%1.1f%%",
        startangle=140,
        colors=sns.color_palette("muted", len(df)),
    )
    ax.set_title("Win Percentage by Team")
    save_fig("win_percentage_pie.png")


def chart_season_trends():
    df = season_trends()
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    axes[0].plot(df["season"], df["matches_played"], marker="o", color=PALETTE[0])
    axes[0].set_title("Matches per Season")
    axes[0].set_xlabel("Season")
    axes[0].set_ylabel("Matches")

    axes[1].plot(df["season"], df["total_runs"], marker="o", color=PALETTE[1])
    axes[1].set_title("Total Runs per Season")
    axes[1].set_xlabel("Season")
    axes[1].set_ylabel("Runs")

    axes[2].plot(df["season"], df["total_wickets"], marker="o", color=PALETTE[2])
    axes[2].set_title("Total Wickets per Season")
    axes[2].set_xlabel("Season")
    axes[2].set_ylabel("Wickets")

    save_fig("season_trends.png")


def chart_venue_avg_score():
    df = venue_analysis().head(8)
    fig, ax = plt.subplots(figsize=(12, 5))
    x = range(len(df))
    width = 0.35
    ax.bar([i - width / 2 for i in x], df["avg_first_innings"],
           width, label="1st Innings Avg", color=PALETTE[0])
    ax.bar([i + width / 2 for i in x], df["avg_second_innings"],
           width, label="2nd Innings Avg", color=PALETTE[1])
    ax.set_xticks(list(x))
    ax.set_xticklabels(df["venue_name"], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("Average Score")
    ax.set_title("Average Innings Score by Venue (Top 8 by matches)")
    ax.legend()
    save_fig("venue_avg_score.png")


def chart_batting_average_vs_strike_rate():
    df = q("""
        SELECT p.player_name, b.batting_average, b.strike_rate, p.role
        FROM batting_stats b
        JOIN players p ON p.player_id = b.player_id
        WHERE b.innings >= 3
    """)
    fig, ax = plt.subplots(figsize=(10, 7))
    for role, group in df.groupby("role"):
        ax.scatter(group["batting_average"], group["strike_rate"],
                   label=role, s=60, alpha=0.8)
    ax.set_xlabel("Batting Average")
    ax.set_ylabel("Strike Rate")
    ax.set_title("Batting Average vs Strike Rate")
    ax.legend()
    save_fig("avg_vs_sr_scatter.png")


def chart_toss_analysis():
    toss_data = toss_win_analysis()
    categories = ["Toss Winner\nWon Match", "Bat First\nWin %", "Field First\nWin %"]
    values = [
        toss_data["toss_win_rate"],
        toss_data["bat_first_win_rate"],
        toss_data["field_first_win_rate"],
    ]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(categories, values, color=PALETTE[:3])
    ax.set_ylim(0, 100)
    ax.set_ylabel("Win %")
    ax.set_title("Toss & Match Result Analysis")
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{val}%", ha="center", va="bottom", fontsize=11)
    save_fig("toss_analysis.png")


# ── insights generation ───────────────────────────────────────────────────────

def generate_insights() -> list:
    insights = []

    # Top run scorer
    top_bat = top_run_scorers(1)
    if not top_bat.empty:
        insights.append({
            "category": "batting",
            "insight": f"{top_bat.iloc[0]['player_name']} ({top_bat.iloc[0]['country']}) "
                       f"is the highest run scorer with {int(top_bat.iloc[0]['total_runs'])} runs "
                       f"at an average of {top_bat.iloc[0]['batting_average']}.",
        })

    # Top wicket taker
    top_bowl = top_wicket_takers(1)
    if not top_bowl.empty:
        insights.append({
            "category": "bowling",
            "insight": f"{top_bowl.iloc[0]['player_name']} ({top_bowl.iloc[0]['country']}) "
                       f"is the highest wicket taker with {int(top_bowl.iloc[0]['total_wickets'])} wickets "
                       f"at an average of {top_bowl.iloc[0]['bowling_average']}.",
        })

    # Best win percentage team
    teams = team_performance()
    if not teams.empty:
        best = teams.iloc[0]
        insights.append({
            "category": "team",
            "insight": f"{best['team_name']} has the best win percentage at "
                       f"{best['win_percentage']}% ({int(best['wins'])}W / {int(best['losses'])}L).",
        })

    # Highest scoring venue
    venues = venue_analysis()
    if not venues.empty:
        best_v = venues.sort_values("avg_first_innings", ascending=False).iloc[0]
        insights.append({
            "category": "venue",
            "insight": f"{best_v['venue_name']} ({best_v['city']}) has the highest average first "
                       f"innings score of {best_v['avg_first_innings']} runs.",
        })

    # Best season by total runs
    seasons = season_trends()
    if not seasons.empty:
        best_s = seasons.loc[seasons["total_runs"].idxmax()]
        insights.append({
            "category": "season",
            "insight": f"Season {int(best_s['season'])} had the highest total runs with "
                       f"{int(best_s['total_runs'])} runs across {int(best_s['matches_played'])} matches.",
        })

    # Toss advantage
    toss = toss_win_analysis()
    insights.append({
        "category": "match",
        "insight": f"Winning the toss converts to a match win {toss['toss_win_rate']}% of the time. "
                   f"Teams batting first win {toss['bat_first_win_rate']}% of matches; "
                   f"fielding first {toss['field_first_win_rate']}%.",
    })

    return insights


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}.\n"
            "Run 'python scripts/data_cleaning.py' then 'python scripts/load_database.py' first."
        )

    print("Generating charts...")
    chart_top_batsmen()
    chart_top_bowlers()
    chart_team_wins()
    chart_win_percentage()
    chart_season_trends()
    chart_venue_avg_score()
    chart_batting_average_vs_strike_rate()
    chart_toss_analysis()

    print("\nGenerating insights...")
    insights = generate_insights()
    insights_path = os.path.join(OUT_DIR, "insights.json")
    with open(insights_path, "w") as f:
        json.dump(insights, f, indent=2)
    print(f"  Saved: insights.json")

    print("\nKey insights:")
    for item in insights:
        print(f"  [{item['category'].upper()}] {item['insight']}")

    print(f"\nAll analysis outputs saved to: {OUT_DIR}")


if __name__ == "__main__":
    main()
