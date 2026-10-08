"""
tests/test_api.py
-----------------
Basic pytest tests for the Cricket Performance Analytics API.

Run from the project root:
    pytest tests/ -v

The tests spin up the Flask test client — no running server needed.
They do require the database to exist (run data_cleaning.py and
load_database.py first).
"""

import os
import sys
import pytest

# Allow imports from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app


@pytest.fixture(scope="module")
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# ── /api/summary ─────────────────────────────────────────────────────────────

class TestSummary:
    def test_returns_200(self, client):
        res = client.get("/api/summary")
        assert res.status_code == 200

    def test_has_all_kpi_keys(self, client):
        data = client.get("/api/summary").get_json()
        expected = {"total_matches", "total_players", "total_teams",
                    "total_runs", "total_wickets", "seasons"}
        assert expected <= set(data.keys())

    def test_values_are_positive(self, client):
        data = client.get("/api/summary").get_json()
        for key, val in data.items():
            assert isinstance(val, (int, float)), f"{key} should be numeric"
            assert val >= 0, f"{key} should be non-negative"


# ── /api/players ─────────────────────────────────────────────────────────────

class TestPlayers:
    def test_returns_list(self, client):
        data = client.get("/api/players").get_json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_player_has_required_fields(self, client):
        data = client.get("/api/players").get_json()
        player = data[0]
        for field in ("player_id", "player_name", "role", "country"):
            assert field in player

    def test_search_filter(self, client):
        data = client.get("/api/players?search=Virat").get_json()
        assert isinstance(data, list)
        for p in data:
            assert "Virat" in p["player_name"]

    def test_role_filter(self, client):
        data = client.get("/api/players?role=Bowler").get_json()
        assert isinstance(data, list)
        for p in data:
            assert p["role"] == "Bowler"

    def test_country_filter(self, client):
        data = client.get("/api/players?country=India").get_json()
        assert isinstance(data, list)
        for p in data:
            assert p["country"] == "India"

    def test_get_single_player(self, client):
        res = client.get("/api/players/P001")
        assert res.status_code == 200
        data = res.get_json()
        assert data["player_id"] == "P001"

    def test_player_not_found(self, client):
        res = client.get("/api/players/INVALID_ID")
        assert res.status_code == 404


# ── /api/top-batsmen ─────────────────────────────────────────────────────────

class TestTopBatsmen:
    def test_returns_list(self, client):
        data = client.get("/api/top-batsmen").get_json()
        assert isinstance(data, list)

    def test_default_limit_is_10(self, client):
        data = client.get("/api/top-batsmen").get_json()
        assert len(data) <= 10

    def test_custom_limit(self, client):
        data = client.get("/api/top-batsmen?limit=5").get_json()
        assert len(data) <= 5

    def test_sorted_by_runs(self, client):
        data = client.get("/api/top-batsmen").get_json()
        runs = [p.get("total_runs", 0) for p in data]
        assert runs == sorted(runs, reverse=True)

    def test_season_filter(self, client):
        data = client.get("/api/top-batsmen?season=2019").get_json()
        assert isinstance(data, list)


# ── /api/top-bowlers ─────────────────────────────────────────────────────────

class TestTopBowlers:
    def test_returns_list(self, client):
        data = client.get("/api/top-bowlers").get_json()
        assert isinstance(data, list)

    def test_sorted_by_wickets(self, client):
        data = client.get("/api/top-bowlers").get_json()
        wickets = [p.get("total_wickets", 0) for p in data]
        assert wickets == sorted(wickets, reverse=True)


# ── /api/teams ───────────────────────────────────────────────────────────────

class TestTeams:
    def test_returns_list(self, client):
        data = client.get("/api/teams").get_json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_team_has_required_fields(self, client):
        data = client.get("/api/teams").get_json()
        for field in ("team_name", "matches_played", "wins", "losses", "win_percentage"):
            assert field in data[0]

    def test_get_single_team(self, client):
        res = client.get("/api/teams/India")
        assert res.status_code == 200
        data = res.get_json()
        assert data["team_name"] == "India"

    def test_team_not_found(self, client):
        res = client.get("/api/teams/NoSuchTeam")
        assert res.status_code == 404


# ── /api/matches ─────────────────────────────────────────────────────────────

class TestMatches:
    def test_returns_paginated(self, client):
        data = client.get("/api/matches").get_json()
        assert "matches" in data
        assert "total" in data
        assert isinstance(data["matches"], list)

    def test_season_filter(self, client):
        data = client.get("/api/matches?season=2019").get_json()
        for m in data["matches"]:
            assert m["season"] == 2019

    def test_result_filter_runs(self, client):
        data = client.get("/api/matches?result=runs").get_json()
        for m in data["matches"]:
            assert m["result_type"] == "runs"

    def test_pagination(self, client):
        p1 = client.get("/api/matches?page=1&per_page=5").get_json()
        p2 = client.get("/api/matches?page=2&per_page=5").get_json()
        ids1 = {m["match_id"] for m in p1["matches"]}
        ids2 = {m["match_id"] for m in p2["matches"]}
        assert ids1.isdisjoint(ids2), "Pages should not overlap"


# ── /api/venues ──────────────────────────────────────────────────────────────

class TestVenues:
    def test_returns_list(self, client):
        data = client.get("/api/venues").get_json()
        assert isinstance(data, list)

    def test_venue_detail(self, client):
        venues = client.get("/api/venues").get_json()
        if venues:
            vid = venues[0]["venue_id"]
            res = client.get(f"/api/venues/{vid}")
            assert res.status_code == 200

    def test_venue_not_found(self, client):
        res = client.get("/api/venues/V999")
        assert res.status_code == 404


# ── /api/seasons ─────────────────────────────────────────────────────────────

class TestSeasons:
    def test_returns_list(self, client):
        data = client.get("/api/seasons").get_json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_season_has_fields(self, client):
        data = client.get("/api/seasons").get_json()
        for field in ("season", "matches_played", "total_runs", "champion"):
            assert field in data[0]

    def test_get_single_season(self, client):
        res = client.get("/api/seasons/2019")
        assert res.status_code == 200
        data = res.get_json()
        assert data["season"] == 2019

    def test_season_not_found(self, client):
        res = client.get("/api/seasons/1800")
        assert res.status_code == 404


# ── /api/filters ─────────────────────────────────────────────────────────────

class TestFilters:
    def test_returns_all_keys(self, client):
        data = client.get("/api/filters").get_json()
        for key in ("seasons", "teams", "roles", "venues", "countries", "players"):
            assert key in data

    def test_seasons_are_integers(self, client):
        data = client.get("/api/filters").get_json()
        for s in data["seasons"]:
            assert isinstance(s, int)


# ── /api/insights ─────────────────────────────────────────────────────────────

class TestInsights:
    def test_returns_list(self, client):
        data = client.get("/api/insights").get_json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_each_has_category_and_insight(self, client):
        data = client.get("/api/insights").get_json()
        for item in data:
            assert "category" in item
            assert "insight"  in item
            assert len(item["insight"]) > 10


# ── /api/player-comparison ────────────────────────────────────────────────────

class TestPlayerComparison:
    def test_valid_comparison(self, client):
        res = client.get("/api/player-comparison?player1=P001&player2=P002")
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)
        assert len(data) == 2

    def test_missing_params(self, client):
        res = client.get("/api/player-comparison?player1=P001")
        assert res.status_code == 400


# ── /api/toss-analysis ───────────────────────────────────────────────────────

class TestTossAnalysis:
    def test_returns_data(self, client):
        data = client.get("/api/toss-analysis").get_json()
        assert "toss_win_pct" in data
        assert 0 <= data["toss_win_pct"] <= 100
