"""Season-related API routes."""
from flask import Blueprint, jsonify, request, abort
from backend.utils.db import query, query_one

seasons_bp = Blueprint("seasons", __name__)


@seasons_bp.get("/seasons")
def list_seasons():
    rows = query(
        """
        SELECT ss.season, ss.matches_played, ss.total_runs, ss.total_wickets,
               ss.champion, ss.avg_score,
               p1.player_name AS top_run_scorer,
               p2.player_name AS top_wicket_taker
        FROM season_stats ss
        LEFT JOIN players p1 ON p1.player_id = ss.top_run_scorer_id
        LEFT JOIN players p2 ON p2.player_id = ss.top_wicket_taker_id
        ORDER BY ss.season
        """
    )
    return jsonify(rows)


@seasons_bp.get("/seasons/<int:season>")
def get_season(season: int):
    row = query_one(
        """
        SELECT ss.season, ss.matches_played, ss.total_runs, ss.total_wickets,
               ss.champion, ss.avg_score,
               p1.player_name AS top_run_scorer,
               p2.player_name AS top_wicket_taker
        FROM season_stats ss
        LEFT JOIN players p1 ON p1.player_id = ss.top_run_scorer_id
        LEFT JOIN players p2 ON p2.player_id = ss.top_wicket_taker_id
        WHERE ss.season = ?
        """,
        (season,),
    )
    if not row:
        abort(404)

    # Teams that played in this season
    teams = query(
        """
        SELECT team_name, wins, losses, matches_played
        FROM (
            SELECT match_winner AS team_name,
                   COUNT(*) AS wins,
                   0 AS losses,
                   COUNT(*) AS matches_played
            FROM matches
            WHERE season = ? AND match_winner IS NOT NULL
            GROUP BY match_winner
        )
        ORDER BY wins DESC
        """,
        (season,),
    )

    # Top batsmen this season
    top_bat = query(
        """
        SELECT p.player_name, p.country, SUM(mp.runs_scored) AS runs,
               COUNT(*) AS innings,
               ROUND(SUM(mp.runs_scored)*100.0/NULLIF(SUM(mp.balls_faced),0),2) AS strike_rate
        FROM match_players mp
        JOIN matches m ON m.match_id = mp.match_id
        JOIN players p ON p.player_id = mp.player_id
        WHERE m.season = ? AND mp.did_bat = 1
        GROUP BY mp.player_id
        ORDER BY runs DESC
        LIMIT 5
        """,
        (season,),
    )

    # Top bowlers this season
    top_bowl = query(
        """
        SELECT p.player_name, p.country, SUM(mp.wickets_taken) AS wickets,
               ROUND(SUM(mp.runs_conceded)*1.0/NULLIF(SUM(mp.overs_bowled),0),2) AS economy
        FROM match_players mp
        JOIN matches m ON m.match_id = mp.match_id
        JOIN players p ON p.player_id = mp.player_id
        WHERE m.season = ? AND mp.did_bowl = 1
        GROUP BY mp.player_id
        ORDER BY wickets DESC
        LIMIT 5
        """,
        (season,),
    )

    return jsonify({
        **row,
        "teams": teams,
        "top_batsmen": top_bat,
        "top_bowlers": top_bowl,
    })


@seasons_bp.get("/season-analysis")
def season_analysis():
    return jsonify(query(
        """
        SELECT ss.season, ss.matches_played, ss.total_runs, ss.total_wickets,
               ss.champion, ss.avg_score,
               p1.player_name AS top_run_scorer,
               p2.player_name AS top_wicket_taker
        FROM season_stats ss
        LEFT JOIN players p1 ON p1.player_id = ss.top_run_scorer_id
        LEFT JOIN players p2 ON p2.player_id = ss.top_wicket_taker_id
        ORDER BY ss.season
        """
    ))
