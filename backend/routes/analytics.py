"""Analytics routes — insights, toss analysis, pot-of-match stats."""
from flask import Blueprint, jsonify, request
from backend.utils.db import query, query_one

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.get("/insights")
def insights():
    rows = []

    # Top run scorer overall
    top_bat = query_one(
        """
        SELECT p.player_name, p.country, b.total_runs, b.batting_average
        FROM batting_stats b JOIN players p ON p.player_id = b.player_id
        ORDER BY b.total_runs DESC LIMIT 1
        """
    )
    if top_bat:
        rows.append({
            "category": "batting",
            "insight": (
                f"{top_bat['player_name']} ({top_bat['country']}) is the highest run scorer "
                f"with {top_bat['total_runs']} runs at an average of {top_bat['batting_average']}."
            ),
        })

    # Top wicket taker
    top_bowl = query_one(
        """
        SELECT p.player_name, p.country, bw.total_wickets, bw.bowling_average
        FROM bowling_stats bw JOIN players p ON p.player_id = bw.player_id
        ORDER BY bw.total_wickets DESC LIMIT 1
        """
    )
    if top_bowl:
        rows.append({
            "category": "bowling",
            "insight": (
                f"{top_bowl['player_name']} ({top_bowl['country']}) leads wicket takers "
                f"with {top_bowl['total_wickets']} wickets "
                f"at an average of {top_bowl['bowling_average']}."
            ),
        })

    # Best team
    best_team = query_one(
        "SELECT team_name, win_percentage, wins, losses FROM team_stats "
        "ORDER BY win_percentage DESC LIMIT 1"
    )
    if best_team:
        rows.append({
            "category": "team",
            "insight": (
                f"{best_team['team_name']} has the best win percentage at "
                f"{best_team['win_percentage']}% "
                f"({best_team['wins']}W / {best_team['losses']}L)."
            ),
        })

    # Best scoring venue
    best_venue = query_one(
        "SELECT venue_name, city, avg_first_innings FROM venue_stats "
        "ORDER BY avg_first_innings DESC LIMIT 1"
    )
    if best_venue:
        rows.append({
            "category": "venue",
            "insight": (
                f"{best_venue['venue_name']} ({best_venue['city']}) has the highest "
                f"average first innings score of {best_venue['avg_first_innings']} runs."
            ),
        })

    # Best season
    best_season = query_one(
        "SELECT season, total_runs, matches_played FROM season_stats "
        "ORDER BY total_runs DESC LIMIT 1"
    )
    if best_season:
        rows.append({
            "category": "season",
            "insight": (
                f"Season {best_season['season']} had the highest total runs: "
                f"{best_season['total_runs']} runs across {best_season['matches_played']} matches."
            ),
        })

    # Toss analysis
    toss_data = query_one(
        """
        SELECT
            ROUND(100.0 * SUM(CASE WHEN toss_winner = match_winner THEN 1 ELSE 0 END)
                  / COUNT(*), 1) AS toss_win_rate,
            ROUND(100.0 * SUM(CASE WHEN toss_decision='bat' AND toss_winner=match_winner THEN 1 ELSE 0 END)
                  / NULLIF(SUM(CASE WHEN toss_decision='bat' THEN 1 ELSE 0 END),0), 1) AS bat_first_win,
            ROUND(100.0 * SUM(CASE WHEN toss_decision='field' AND toss_winner=match_winner THEN 1 ELSE 0 END)
                  / NULLIF(SUM(CASE WHEN toss_decision='field' THEN 1 ELSE 0 END),0), 1) AS field_first_win
        FROM matches
        WHERE toss_winner IS NOT NULL AND match_winner IS NOT NULL
        """
    )
    if toss_data:
        rows.append({
            "category": "match",
            "insight": (
                f"Winning the toss converts to a match win {toss_data['toss_win_rate']}% of the time. "
                f"Batting first wins {toss_data['bat_first_win']}%; "
                f"fielding first wins {toss_data['field_first_win']}%."
            ),
        })

    return jsonify(rows)


@analytics_bp.get("/toss-analysis")
def toss_analysis():
    data = query_one(
        """
        SELECT
            COUNT(*) AS total_matches,
            SUM(CASE WHEN toss_winner = match_winner THEN 1 ELSE 0 END) AS toss_winner_won,
            SUM(CASE WHEN toss_decision='bat' THEN 1 ELSE 0 END) AS chose_bat,
            SUM(CASE WHEN toss_decision='field' THEN 1 ELSE 0 END) AS chose_field,
            ROUND(100.0 * SUM(CASE WHEN toss_winner=match_winner THEN 1 ELSE 0 END)/COUNT(*),1) AS toss_win_pct,
            ROUND(100.0 * SUM(CASE WHEN toss_decision='bat' AND toss_winner=match_winner THEN 1 ELSE 0 END)
                  / NULLIF(SUM(CASE WHEN toss_decision='bat' THEN 1 ELSE 0 END),0),1) AS bat_first_win_pct,
            ROUND(100.0 * SUM(CASE WHEN toss_decision='field' AND toss_winner=match_winner THEN 1 ELSE 0 END)
                  / NULLIF(SUM(CASE WHEN toss_decision='field' THEN 1 ELSE 0 END),0),1) AS field_first_win_pct
        FROM matches
        WHERE toss_winner IS NOT NULL AND match_winner IS NOT NULL
        """
    )
    return jsonify(data)


@analytics_bp.get("/player-of-match-stats")
def pom_stats():
    limit = min(int(request.args.get("limit", 10)), 50)
    rows = query(
        """
        SELECT player_of_match AS player_name, COUNT(*) AS awards
        FROM matches
        WHERE player_of_match IS NOT NULL
        GROUP BY player_of_match
        ORDER BY awards DESC
        LIMIT ?
        """,
        (limit,),
    )
    return jsonify(rows)
