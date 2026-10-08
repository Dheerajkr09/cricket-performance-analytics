"""Match-related API routes."""
from flask import Blueprint, jsonify, request
from backend.utils.db import query, query_one

matches_bp = Blueprint("matches", __name__)


@matches_bp.get("/matches")
def list_matches():
    season  = request.args.get("season")
    team    = request.args.get("team")
    venue   = request.args.get("venue")
    result  = request.args.get("result")    # 'runs' or 'wickets'
    page    = max(int(request.args.get("page", 1)), 1)
    per_page = min(int(request.args.get("per_page", 20)), 100)
    offset  = (page - 1) * per_page

    sql = """
        SELECT m.match_id, m.date, m.season, m.team1, m.team2,
               v.venue_name, v.city,
               m.toss_winner, m.toss_decision,
               m.match_winner, m.result_type, m.margin,
               m.player_of_match,
               m.team1_runs, m.team1_wickets, m.team1_overs,
               m.team2_runs, m.team2_wickets, m.team2_overs
        FROM matches m
        JOIN venues v ON v.venue_id = m.venue_id
        WHERE 1=1
    """
    params: list = []

    if season:
        sql += " AND m.season = ?"
        params.append(int(season))
    if team:
        sql += " AND (m.team1 = ? OR m.team2 = ?)"
        params += [team, team]
    if venue:
        sql += " AND m.venue_id = ?"
        params.append(venue)
    if result:
        sql += " AND m.result_type = ?"
        params.append(result.lower())

    # Total count
    count_sql = f"SELECT COUNT(*) AS n FROM ({sql})"
    total = query_one(count_sql, tuple(params))["n"]

    sql += " ORDER BY m.date DESC LIMIT ? OFFSET ?"
    params += [per_page, offset]

    return jsonify({
        "total": total,
        "page": page,
        "per_page": per_page,
        "matches": query(sql, tuple(params)),
    })


@matches_bp.get("/matches/<match_id>")
def get_match(match_id: str):
    match = query_one(
        """
        SELECT m.*, v.venue_name, v.city, v.country
        FROM matches m
        JOIN venues v ON v.venue_id = m.venue_id
        WHERE m.match_id = ?
        """,
        (match_id,),
    )
    if not match:
        from flask import abort
        abort(404)

    players = query(
        """
        SELECT p.player_name, p.role, mp.team,
               mp.runs_scored, mp.balls_faced, mp.fours, mp.sixes,
               mp.wickets_taken, mp.runs_conceded, mp.overs_bowled,
               mp.catches, mp.stumpings, mp.batting_position,
               mp.did_bat, mp.did_bowl
        FROM match_players mp
        JOIN players p ON p.player_id = mp.player_id
        WHERE mp.match_id = ?
        ORDER BY mp.team, mp.batting_position
        """,
        (match_id,),
    )
    return jsonify({**match, "players": players})
