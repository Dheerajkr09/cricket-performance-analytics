"""
app.py  —  Cricket Performance Analytics API
--------------------------------------------
Start the server:
    python backend/app.py

Open http://localhost:5000 in your browser to view the dashboard.
The frontend is served by Flask — no index.html in the URL.
"""

import os
import sys

# Allow imports from the project root when running directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

from backend.routes.summary import summary_bp
from backend.routes.players import players_bp
from backend.routes.teams import teams_bp
from backend.routes.matches import matches_bp
from backend.routes.venues import venues_bp
from backend.routes.seasons import seasons_bp
from backend.routes.analytics import analytics_bp
from backend.routes.filters import filters_bp

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)

# Register API blueprints
app.register_blueprint(summary_bp,   url_prefix="/api")
app.register_blueprint(players_bp,   url_prefix="/api")
app.register_blueprint(teams_bp,     url_prefix="/api")
app.register_blueprint(matches_bp,   url_prefix="/api")
app.register_blueprint(venues_bp,    url_prefix="/api")
app.register_blueprint(seasons_bp,   url_prefix="/api")
app.register_blueprint(analytics_bp, url_prefix="/api")
app.register_blueprint(filters_bp,   url_prefix="/api")


# Serve the dashboard at http://localhost:5000
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.errorhandler(404)
def not_found(e):
    return {"error": "Resource not found"}, 404


@app.errorhandler(400)
def bad_request(e):
    return {"error": str(e)}, 400


@app.errorhandler(500)
def server_error(e):
    return {"error": "Internal server error"}, 500


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
