"""GET /api/summary  —  dashboard KPI cards."""
from flask import Blueprint, jsonify
from backend.utils.db import query_one, query

summary_bp = Blueprint("summary", __name__)


@summary_bp.get("/summary")
def summary():
    total_matches  = query_one("SELECT COUNT(*) AS n FROM matches")["n"]
    total_players  = query_one("SELECT COUNT(*) AS n FROM players")["n"]
    total_teams    = query_one("SELECT COUNT(*) AS n FROM teams")["n"]
    total_runs     = query_one("SELECT COALESCE(SUM(total_runs),0) AS n FROM batting_stats")["n"]
    total_wickets  = query_one("SELECT COALESCE(SUM(total_wickets),0) AS n FROM bowling_stats")["n"]
    seasons        = query_one("SELECT COUNT(DISTINCT season) AS n FROM matches")["n"]

    return jsonify({
        "total_matches":  total_matches,
        "total_players":  total_players,
        "total_teams":    total_teams,
        "total_runs":     total_runs,
        "total_wickets":  total_wickets,
        "seasons":        seasons,
    })
