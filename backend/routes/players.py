"""Player-related API routes."""
from flask import Blueprint, jsonify, request, abort
from backend.utils.db import query, query_one

players_bp = Blueprint("players", __name__)


@players_bp.get("/players")
def list_players():
    country = request.args.get("country")
    role    = request.args.get("role")
    search  = request.args.get("search", "").strip()

    sql = """
        SELECT p.player_id, p.player_name, p.role, p.country,
               COALESCE(mp.matches_played, 0) AS matches_played,
               COALESCE(b.total_runs, 0) AS total_runs,
               COALESCE(b.batting_average, 0) AS batting_average,
               COALESCE(b.strike_rate, 0) AS strike_rate,
               COALESCE(b.fifties, 0) AS fifties,
               COALESCE(b.hundreds, 0) AS hundreds,
               COALESCE(bw.total_wickets, 0) AS total_wickets,
               COALESCE(bw.bowling_average, 0) AS bowling_average,
               COALESCE(bw.economy_rate, 0) AS economy_rate,
               COALESCE(bw.best_bowling, '-') AS best_bowling,
               COALESCE(f.catches, 0) AS catches
        FROM players p
        LEFT JOIN (
            SELECT player_id, COUNT(DISTINCT match_id) AS matches_played
            FROM match_players GROUP BY player_id
        ) mp ON mp.player_id = p.player_id
        LEFT JOIN batting_stats b  ON b.player_id  = p.player_id
        LEFT JOIN bowling_stats bw ON bw.player_id = p.player_id
        LEFT JOIN (
            SELECT player_id, SUM(catches) AS catches
            FROM match_players GROUP BY player_id
        ) f ON f.player_id = p.player_id
        WHERE 1=1
    """
    params: list = []

    if country:
        sql += " AND p.country = ?"
        params.append(country)
    if role:
        sql += " AND p.role = ?"
        params.append(role)
    if search:
        sql += " AND p.player_name LIKE ?"
        params.append(f"%{search}%")

    sql += " ORDER BY COALESCE(b.total_runs, 0) DESC"
    return jsonify(query(sql, tuple(params)))


@players_bp.get("/players/<player_id>")
def get_player(player_id: str):
    player = query_one(
        """
        SELECT p.player_id, p.player_name, p.role, p.country, p.date_of_birth,
               COALESCE(mp.matches_played, 0) AS matches_played,
               COALESCE(b.total_runs, 0) AS total_runs,
               COALESCE(b.innings, 0) AS innings,
               COALESCE(b.batting_average, 0) AS batting_average,
               COALESCE(b.strike_rate, 0) AS strike_rate,
               COALESCE(b.fifties, 0) AS fifties,
               COALESCE(b.hundreds, 0) AS hundreds,
               COALESCE(b.high_score, 0) AS high_score,
               COALESCE(bw.total_wickets, 0) AS total_wickets,
               COALESCE(bw.innings_bowled, 0) AS innings_bowled,
               COALESCE(bw.bowling_average, 0) AS bowling_average,
               COALESCE(bw.economy_rate, 0) AS economy_rate,
               COALESCE(bw.best_bowling, '-') AS best_bowling,
               COALESCE(f.catches, 0) AS catches,
               COALESCE(f.stumpings, 0) AS stumpings
        FROM players p
        LEFT JOIN (
            SELECT player_id, COUNT(DISTINCT match_id) AS matches_played
            FROM match_players GROUP BY player_id
        ) mp ON mp.player_id = p.player_id
        LEFT JOIN batting_stats b  ON b.player_id  = p.player_id
        LEFT JOIN bowling_stats bw ON bw.player_id = p.player_id
        LEFT JOIN (
            SELECT player_id, SUM(catches) AS catches, SUM(stumpings) AS stumpings
            FROM match_players GROUP BY player_id
        ) f ON f.player_id = p.player_id
        WHERE p.player_id = ?
        """,
        (player_id,),
    )
    if not player:
        abort(404)
    return jsonify(player)


@players_bp.get("/player-comparison")
def player_comparison():
    p1 = request.args.get("player1")
    p2 = request.args.get("player2")
    if not p1 or not p2:
        abort(400, description="Both player1 and player2 query params are required.")

    sql = """
        SELECT p.player_id, p.player_name, p.role, p.country,
               COALESCE(mp.matches_played, 0) AS matches_played,
               COALESCE(b.total_runs, 0) AS total_runs,
               COALESCE(b.batting_average, 0) AS batting_average,
               COALESCE(b.strike_rate, 0) AS strike_rate,
               COALESCE(b.fifties, 0) AS fifties,
               COALESCE(b.hundreds, 0) AS hundreds,
               COALESCE(b.high_score, 0) AS high_score,
               COALESCE(bw.total_wickets, 0) AS total_wickets,
               COALESCE(bw.bowling_average, 0) AS bowling_average,
               COALESCE(bw.economy_rate, 0) AS economy_rate,
               COALESCE(bw.best_bowling, '-') AS best_bowling
        FROM players p
        LEFT JOIN (
            SELECT player_id, COUNT(DISTINCT match_id) AS matches_played
            FROM match_players GROUP BY player_id
        ) mp ON mp.player_id = p.player_id
        LEFT JOIN batting_stats b  ON b.player_id  = p.player_id
        LEFT JOIN bowling_stats bw ON bw.player_id = p.player_id
        WHERE p.player_id IN (?, ?)
    """
    rows = query(sql, (p1, p2))
    if len(rows) == 0:
        abort(404)
    return jsonify(rows)


@players_bp.get("/top-batsmen")
def top_batsmen():
    limit = min(int(request.args.get("limit", 10)), 50)
    season = request.args.get("season")
    team   = request.args.get("team")

    if season or team:
        # Filter through match_players for season/team specific aggregation
        filters = []
        params: list = []
        if season:
            filters.append("m.season = ?")
            params.append(int(season))
        if team:
            filters.append("mp.team = ?")
            params.append(team)
        where = "WHERE " + " AND ".join(filters) if filters else ""

        sql = f"""
            SELECT p.player_id, p.player_name, p.country,
                   SUM(mp.runs_scored) AS total_runs,
                   COUNT(mp.match_id) AS innings,
                   ROUND(AVG(mp.runs_scored), 2) AS batting_average,
                   ROUND(SUM(mp.runs_scored)*100.0 / NULLIF(SUM(mp.balls_faced),0), 2) AS strike_rate
            FROM match_players mp
            JOIN players p ON p.player_id = mp.player_id
            JOIN matches m ON m.match_id = mp.match_id
            {where}
            AND mp.did_bat = 1
            GROUP BY p.player_id
            ORDER BY total_runs DESC
            LIMIT ?
        """
        params.append(limit)
        return jsonify(query(sql, tuple(params)))

    sql = """
        SELECT p.player_id, p.player_name, p.country,
               b.total_runs, b.innings, b.batting_average, b.strike_rate,
               b.fifties, b.hundreds, b.high_score
        FROM batting_stats b
        JOIN players p ON p.player_id = b.player_id
        ORDER BY b.total_runs DESC
        LIMIT ?
    """
    return jsonify(query(sql, (limit,)))


@players_bp.get("/top-bowlers")
def top_bowlers():
    limit = min(int(request.args.get("limit", 10)), 50)
    season = request.args.get("season")
    team   = request.args.get("team")

    if season or team:
        filters = []
        params: list = []
        if season:
            filters.append("m.season = ?")
            params.append(int(season))
        if team:
            filters.append("mp.team = ?")
            params.append(team)
        where = "WHERE " + " AND ".join(filters) if filters else ""

        sql = f"""
            SELECT p.player_id, p.player_name, p.country,
                   SUM(mp.wickets_taken) AS total_wickets,
                   ROUND(SUM(mp.runs_conceded)*1.0/NULLIF(SUM(mp.wickets_taken),0), 2) AS bowling_average,
                   ROUND(SUM(mp.runs_conceded)*1.0/NULLIF(SUM(mp.overs_bowled),0), 2) AS economy_rate
            FROM match_players mp
            JOIN players p ON p.player_id = mp.player_id
            JOIN matches m ON m.match_id = mp.match_id
            {where}
            AND mp.did_bowl = 1
            GROUP BY p.player_id
            ORDER BY total_wickets DESC
            LIMIT ?
        """
        params.append(limit)
        return jsonify(query(sql, tuple(params)))

    sql = """
        SELECT p.player_id, p.player_name, p.country,
               bw.total_wickets, bw.bowling_average, bw.economy_rate, bw.best_bowling
        FROM bowling_stats bw
        JOIN players p ON p.player_id = bw.player_id
        ORDER BY bw.total_wickets DESC
        LIMIT ?
    """
    return jsonify(query(sql, (limit,)))
