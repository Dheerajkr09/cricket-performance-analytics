"""Venue-related API routes."""
from flask import Blueprint, jsonify, request, abort
from backend.utils.db import query, query_one

venues_bp = Blueprint("venues", __name__)


@venues_bp.get("/venues")
def list_venues():
    return jsonify(query(
        "SELECT * FROM venue_stats ORDER BY matches_played DESC"
    ))


@venues_bp.get("/venues/<venue_id>")
def get_venue(venue_id: str):
    venue = query_one(
        "SELECT * FROM venue_stats WHERE venue_id = ?", (venue_id,)
    )
    if not venue:
        abort(404)

    # Team wins at this venue
    team_wins = query(
        """
        SELECT match_winner AS team, COUNT(*) AS wins
        FROM matches
        WHERE venue_id = ? AND match_winner IS NOT NULL
        GROUP BY match_winner
        ORDER BY wins DESC
        LIMIT 5
        """,
        (venue_id,),
    )

    # Recent matches at this venue
    recent = query(
        """
        SELECT m.match_id, m.date, m.season, m.team1, m.team2,
               m.match_winner, m.result_type, m.margin
        FROM matches m
        WHERE m.venue_id = ?
        ORDER BY m.date DESC
        LIMIT 10
        """,
        (venue_id,),
    )

    return jsonify({
        **venue,
        "team_wins": team_wins,
        "recent_matches": recent,
    })


@venues_bp.get("/venue-analysis")
def venue_analysis():
    return jsonify(query(
        """
        SELECT vs.*, v.capacity
        FROM venue_stats vs
        JOIN venues v ON v.venue_id = vs.venue_id
        ORDER BY vs.matches_played DESC
        """
    ))
