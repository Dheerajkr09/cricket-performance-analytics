"""GET /api/filters  — returns all distinct filter values for the UI."""
from flask import Blueprint, jsonify
from backend.utils.db import query

filters_bp = Blueprint("filters", __name__)


@filters_bp.get("/filters")
def get_filters():
    seasons = [r["season"] for r in query(
        "SELECT DISTINCT season FROM matches ORDER BY season"
    )]
    teams = [r["team_name"] for r in query(
        "SELECT DISTINCT team_name FROM team_stats ORDER BY team_name"
    )]
    roles = [r["role"] for r in query(
        "SELECT DISTINCT role FROM players ORDER BY role"
    )]
    venues = query(
        "SELECT venue_id, venue_name, city FROM venues ORDER BY venue_name"
    )
    countries = [r["country"] for r in query(
        "SELECT DISTINCT country FROM players ORDER BY country"
    )]
    players = query(
        "SELECT player_id, player_name, country, role FROM players ORDER BY player_name"
    )

    return jsonify({
        "seasons": seasons,
        "teams": teams,
        "roles": roles,
        "venues": venues,
        "countries": countries,
        "players": players,
    })
