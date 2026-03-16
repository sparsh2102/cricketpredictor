"""
Cricket Match Winner Predictor — Flask Application
====================================================
Run: python app.py
Then open: http://127.0.0.1:5000
"""

import os
import json
import sqlite3
import numpy as np
import joblib
from flask import Flask, render_template, request, jsonify

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DB_PATH    = os.path.join(BASE_DIR, "database", "cricket.db")
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pkl")
META_PATH  = os.path.join(BASE_DIR, "model", "model_meta.json")

app = Flask(__name__)

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


def get_team_strength_from_players(player_names: list) -> dict:
    """Aggregate stats for a given list of player names."""
    conn = get_db()
    cur = conn.cursor()
    placeholders = ",".join("?" * len(player_names))
    cur.execute(f"""
        SELECT name, batting_avg, strike_rate, economy, wickets_per_match, matches, role
        FROM players WHERE name IN ({placeholders})
    """, player_names)
    rows = cur.fetchall()
    conn.close()

    stats = {row["name"]: dict(row) for row in rows}

    batting_avgs = [s["batting_avg"] for s in stats.values() if s["batting_avg"] > 0]
    strike_rates = [s["strike_rate"] for s in stats.values() if s["strike_rate"] > 0]
    economies    = [s["economy"]     for s in stats.values() if s["economy"] > 0]
    wpm          = [s["wickets_per_match"] for s in stats.values()]
    matches      = [s["matches"]     for s in stats.values()]

    avg_bat = float(np.mean(batting_avgs)) if batting_avgs else 20.0
    avg_sr  = float(np.mean(strike_rates)) if strike_rates else 120.0
    avg_eco = float(np.mean(economies))    if economies    else 9.0
    avg_wpm = float(np.mean(wpm))
    avg_exp = float(np.mean(matches))      if matches      else 50.0

    batting_score = avg_bat * 0.5 + avg_sr * 0.05
    bowling_score = 100 - avg_eco * 5 + avg_wpm * 10
    overall       = batting_score * 0.45 + bowling_score * 0.45 + avg_exp / 20 * 0.1

    return {
        "batting":  round(batting_score, 2),
        "bowling":  round(bowling_score, 2),
        "overall":  round(overall, 2),
        "avg_bat":  round(avg_bat, 2),
        "avg_sr":   round(avg_sr, 2),
        "avg_eco":  round(avg_eco, 2),
        "avg_wpm":  round(avg_wpm, 2),
        "avg_exp":  round(avg_exp, 1),
        "player_stats": {
            name: {
                "batting_avg":       round(s["batting_avg"], 1),
                "strike_rate":       round(s["strike_rate"], 1),
                "economy":           round(s["economy"], 2),
                "wickets_per_match": round(s["wickets_per_match"], 2),
                "matches":           s["matches"],
                "role":              s["role"],
            } for name, s in stats.items()
        }
    }


def build_feature_vector(s1: dict, s2: dict, venue: dict,
                          toss_winner: int, toss_decision: str) -> np.ndarray:
    """Build the 12-feature vector expected by the model."""
    v_adv    = (venue["bat_first_win_pct"] / 100.0) - 0.5
    td_enc   = 1 if toss_decision == "bat" else 0

    if toss_winner == 1:
        toss_boost = v_adv if td_enc == 1 else -v_adv
    else:
        toss_boost = -v_adv if td_enc == 1 else v_adv

    v_norm = v_adv + 0.5

    feats = [
        s1["overall"],
        s2["overall"],
        s1["batting"],
        s1["bowling"],
        s2["batting"],
        s2["bowling"],
        float(toss_winner == 1),   # 1 if team1 won toss
        float(td_enc),
        v_norm,
        s1["overall"] - s2["overall"],
        s1["batting"] - s2["batting"],
        s2["bowling"] - s1["bowling"],
    ]
    return np.array(feats).reshape(1, -1)


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    conn = get_db()

    teams   = conn.execute("SELECT DISTINCT team FROM players ORDER BY team").fetchall()
    venues  = conn.execute("SELECT * FROM venues ORDER BY name").fetchall()
    players = conn.execute("SELECT * FROM players ORDER BY team, role, name").fetchall()

    model_meta = {}
    if os.path.exists(META_PATH):
        with open(META_PATH) as f:
            model_meta = json.load(f)

    model_ready = os.path.exists(MODEL_PATH)
    conn.close()

    return render_template("index.html",
        teams=[dict(t) for t in teams],
        venues=[dict(v) for v in venues],
        players=[dict(p) for p in players],
        model_ready=model_ready,
        model_meta=model_meta,
    )


@app.route("/api/players")
def api_players():
    team = request.args.get("team", "")
    conn = get_db()
    if team:
        rows = conn.execute(
            "SELECT * FROM players WHERE team=? ORDER BY role, name", (team,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM players ORDER BY team, name").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json()

    team1_name    = data.get("team1_name", "Team 1")
    team2_name    = data.get("team2_name", "Team 2")
    team1_players = data.get("team1_players", [])
    team2_players = data.get("team2_players", [])
    venue_name    = data.get("venue", "")
    toss_winner   = int(data.get("toss_winner", 1))    # 1 or 2
    toss_decision = data.get("toss_decision", "bat")   # 'bat' or 'field'

    # Validate
    if len(team1_players) != 11 or len(team2_players) != 11:
        return jsonify({"error": "Each team must have exactly 11 players."}), 400

    # Fetch stats
    conn = get_db()
    venue_row = conn.execute("SELECT * FROM venues WHERE name=?", (venue_name,)).fetchone()
    conn.close()

    venue = dict(venue_row) if venue_row else {
        "name": venue_name, "avg_first_innings": 165, "bat_first_win_pct": 50.0,
        "pitch_type": "Balanced", "city": "Unknown",
    }

    s1 = get_team_strength_from_players(team1_players)
    s2 = get_team_strength_from_players(team2_players)

    model = load_model()

    if model:
        X = build_feature_vector(s1, s2, venue, toss_winner, toss_decision)
        proba = model.predict_proba(X)[0]
        team1_win_pct = round(float(proba[1]) * 100, 1)
        team2_win_pct = round(100 - team1_win_pct, 1)
    else:
        # Fallback: heuristic when model not trained yet
        strength_ratio = s1["overall"] / max(s1["overall"] + s2["overall"], 1)
        team1_win_pct  = round(strength_ratio * 100, 1)
        team2_win_pct  = round(100 - team1_win_pct, 1)

    # Key players (top 3 by batting avg each team)
    def top_players(players_dict, n=3):
        ranked = sorted(
            players_dict.items(),
            key=lambda x: x[1]["batting_avg"], reverse=True
        )
        return [{"name": k, **v} for k, v in ranked[:n]]

    toss_team_name = team1_name if toss_winner == 1 else team2_name

    return jsonify({
        "team1_name":      team1_name,
        "team2_name":      team2_name,
        "team1_win_pct":   team1_win_pct,
        "team2_win_pct":   team2_win_pct,
        "team1_strength":  s1,
        "team2_strength":  s2,
        "venue":           venue,
        "toss_team":       toss_team_name,
        "toss_decision":   toss_decision,
        "top_batsmen_t1":  top_players(s1["player_stats"]),
        "top_batsmen_t2":  top_players(s2["player_stats"]),
        "model_used":      model is not None,
        "predicted_winner": team1_name if team1_win_pct > team2_win_pct else team2_name,
    })


@app.route("/player/<name>")
def player_profile(name):
    conn = get_db()
    player = conn.execute("SELECT * FROM players WHERE name=?", (name,)).fetchone()
    conn.close()
    if not player:
        return "Player not found", 404
    return render_template("player.html", player=dict(player))


def startup():
    """Auto-setup DB and model on first run (needed for Railway)."""
    if not os.path.exists(DB_PATH):
        print("⚙  Database not found — running setup...")
        import subprocess
        subprocess.run(["python", os.path.join(BASE_DIR, "database", "setup_db.py")])

    if not os.path.exists(MODEL_PATH):
        print("⚙  Model not found — training now...")
        from model.train_model import train
        train(mode="synthetic")

# Run startup when app loads (works on Railway + locally)
startup()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
