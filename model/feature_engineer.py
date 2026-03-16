"""
Feature Engineering for Cricket Match Predictor
Converts selected playing 11 + venue + toss into ML model features.
"""

import sqlite3
import os
import numpy as np

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "cricket.db")


def get_db():
    return sqlite3.connect(DB_PATH)


def get_player_stats(player_names: list) -> dict:
    """Fetch stats for a list of player names from DB."""
    conn = get_db()
    cur = conn.cursor()
    placeholders = ",".join("?" * len(player_names))
    cur.execute(f"""
        SELECT name, batting_avg, strike_rate, economy, wickets_per_match, matches
        FROM players WHERE name IN ({placeholders})
    """, player_names)
    rows = cur.fetchall()
    conn.close()
    return {row[0]: {
        "batting_avg": row[1],
        "strike_rate": row[2],
        "economy":     row[3],
        "wickets_per_match": row[4],
        "matches":     row[5],
    } for row in rows}


def get_venue_stats(venue_name: str) -> dict:
    """Fetch venue stats from DB."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT avg_first_innings, bat_first_win_pct, pitch_type FROM venues WHERE name=?", (venue_name,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {"avg_first_innings": row[0], "bat_first_win_pct": row[1], "pitch_type": row[2]}
    return {"avg_first_innings": 165.0, "bat_first_win_pct": 50.0, "pitch_type": "Balanced"}


def compute_team_features(player_names: list, batting_position: str = "bat") -> dict:
    """
    Compute aggregated team features from 11 players.
    batting_position: 'bat' if team bats first, 'field' otherwise.
    """
    stats = get_player_stats(player_names)

    batting_avgs   = [s["batting_avg"]        for s in stats.values() if s["batting_avg"] > 0]
    strike_rates   = [s["strike_rate"]         for s in stats.values() if s["strike_rate"] > 0]
    economies      = [s["economy"]             for s in stats.values() if s["economy"] > 0]
    wickets        = [s["wickets_per_match"]   for s in stats.values()]
    matches        = [s["matches"]             for s in stats.values()]

    return {
        "avg_batting_avg":      np.mean(batting_avgs)   if batting_avgs   else 20.0,
        "avg_strike_rate":      np.mean(strike_rates)   if strike_rates   else 120.0,
        "top3_batting_avg":     np.mean(sorted(batting_avgs, reverse=True)[:3]) if batting_avgs else 20.0,
        "avg_economy":          np.mean(economies)      if economies      else 9.0,
        "best_economy":         min(economies)          if economies      else 7.5,
        "total_wickets_poten":  sum(wickets),
        "avg_experience":       np.mean(matches)        if matches        else 50.0,
        "bowler_count":         sum(1 for s in stats.values() if s["economy"] > 0),
    }


def build_features(team1_players: list, team2_players: list,
                   venue_name: str, toss_winner: int,
                   toss_decision: str) -> np.ndarray:
    """
    Build the full feature vector for the ML model.

    Parameters
    ----------
    team1_players : list of str
    team2_players : list of str
    venue_name    : str
    toss_winner   : int  — 1 if team1 won toss, 2 if team2
    toss_decision : str  — 'bat' or 'field'

    Returns
    -------
    np.ndarray of shape (1, 20)
    """
    t1 = compute_team_features(team1_players)
    t2 = compute_team_features(team2_players)
    venue = get_venue_stats(venue_name)

    # Toss advantage encoding
    # If toss_winner bats first on a venue that favours batting, they get advantage
    bat_first_win_pct = venue["bat_first_win_pct"] / 100.0
    toss_adv_team1 = 0.0
    if toss_winner == 1:
        if toss_decision == "bat":
            toss_adv_team1 = bat_first_win_pct - 0.5          # positive if venue favours batting
        else:
            toss_adv_team1 = (1 - bat_first_win_pct) - 0.5   # positive if venue favours fielding

    features = [
        # Team 1 batting
        t1["avg_batting_avg"],
        t1["avg_strike_rate"],
        t1["top3_batting_avg"],
        t1["avg_experience"],

        # Team 2 batting
        t2["avg_batting_avg"],
        t2["avg_strike_rate"],
        t2["top3_batting_avg"],
        t2["avg_experience"],

        # Team 1 bowling
        t1["avg_economy"],
        t1["best_economy"],
        t1["total_wickets_poten"],
        t1["bowler_count"],

        # Team 2 bowling
        t2["avg_economy"],
        t2["best_economy"],
        t2["total_wickets_poten"],
        t2["bowler_count"],

        # Venue
        venue["avg_first_innings"],
        bat_first_win_pct,

        # Relative team strength
        t1["avg_batting_avg"] - t2["avg_batting_avg"],          # batting edge
        t2["avg_economy"]     - t1["avg_economy"],              # bowling edge (lower economy = better)

        # Toss
        toss_adv_team1,
    ]

    return np.array(features).reshape(1, -1)


FEATURE_NAMES = [
    "t1_avg_batting_avg", "t1_avg_strike_rate", "t1_top3_batting_avg", "t1_avg_experience",
    "t2_avg_batting_avg", "t2_avg_strike_rate", "t2_top3_batting_avg", "t2_avg_experience",
    "t1_avg_economy",     "t1_best_economy",    "t1_total_wickets",    "t1_bowler_count",
    "t2_avg_economy",     "t2_best_economy",    "t2_total_wickets",    "t2_bowler_count",
    "venue_avg_score",    "venue_bat_first_pct",
    "batting_edge",       "bowling_edge",        "toss_advantage",
]
