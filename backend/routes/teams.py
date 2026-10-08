"""Team-related API routes."""
from flask import Blueprint, jsonify, request, abort
from backend.utils.db import query, query_one

teams_bp = Blueprint("teams", __name__)


@teams_bp.get("/teams")
def list_teams():
    return jsonify(query(
        "SELECT * FROM team_stats ORDER BY win_percentage DESC"
    ))


@teams_bp.get("/teams/<team_name>")
def get_team(team_name: str):
    team = query_one(
        "SELECT * FROM team_stats WHERE team_name = ?", (team_name,)
    )
    if not team:
        abort(404)

    # Season-by-season performance
    seasons = query(
        """
        SELECT m.season,
               COUNT(*) AS matches,
               SUM(CASE WHEN m.match_winner = ? THEN 1 ELSE 0 END) AS wins,
               SUM(CASE WHEN m.match_winner != ? AND m.match_winner IS NOT NULL THEN 1 ELSE 0 END) AS losses
        FROM matches m
        WHERE m.team1 = ? OR m.team2 = ?
        GROUP BY m.season
        ORDER BY m.season
        """,
        (team_name, team_name, team_name, team_name),
    )

    # Best players (by runs scored for this team)
    best_bat = query(
        """
        SELECT p.player_name, p.role, SUM(mp.runs_scored) AS runs,
               ROUND(SUM(mp.runs_scored)*100.0/NULLIF(SUM(mp.balls_faced),0),2) AS sr
        FROM match_players mp
        JOIN players p ON p.player_id = mp.player_id
        WHERE mp.team = ? AND mp.did_bat = 1
        GROUP BY p.player_id
        ORDER BY runs DESC
        LIMIT 5
        """,
        (team_name,),
    )

    best_bowl = query(
        """
        SELECT p.player_name, p.role, SUM(mp.wickets_taken) AS wickets,
               ROUND(SUM(mp.runs_conceded)*1.0/NULLIF(SUM(mp.overs_bowled),0),2) AS economy
        FROM match_players mp
        JOIN players p ON p.player_id = mp.player_id
        WHERE mp.team = ? AND mp.did_bowl = 1
        GROUP BY p.player_id
        ORDER BY wickets DESC
        LIMIT 5
        """,
        (team_name,),
    )

    return jsonify({
        **team,
        "season_performance": seasons,
        "top_batsmen": best_bat,
        "top_bowlers": best_bowl,
    })


@teams_bp.get("/team-performance")
def team_performance():
    season = request.args.get("season")
    if season:
        try:
            season_int = int(season)
        except ValueError:
            abort(400, description="season must be an integer")
        rows = query(
            """
            SELECT match_winner AS team_name,
                   COUNT(*) AS wins
            FROM matches
            WHERE season = ? AND match_winner IS NOT NULL
            GROUP BY match_winner
            ORDER BY wins DESC
            """,
            (season_int,),
        )
        return jsonify(rows)
    return jsonify(query("SELECT * FROM team_stats ORDER BY win_percentage DESC"))
