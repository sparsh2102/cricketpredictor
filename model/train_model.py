"""
Cricket Match Winner Predictor — Model Training Script
=======================================================

USAGE
-----
  With real IPL.csv (Kaggle ball-by-ball dataset):
      python model/train_model.py --data real

  With built-in synthetic data (no download needed):
      python model/train_model.py --data synthetic

REAL DATA SETUP
---------------
  1. Download from Kaggle:
       https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020
       (search: "IPL Dataset 2008-2025 ball by ball")
  2. Place the file at:  data/IPL.csv
  3. Run:  python model/train_model.py --data real

When run with real data this script will:
  - Parse 278,205+ ball-by-ball rows
  - Compute REAL player stats (batting avg, SR, economy, wickets)
    and update the SQLite player database automatically
  - Derive match winners from innings structure
  - Build match-level feature vectors from 1,000+ real matches
  - Train XGBoost (or GradientBoosting fallback)
  - Print accuracy, CV score, and feature importances

CSV COLUMN REFERENCE (IPL.csv)
-------------------------------
  match_id      - unique match id
  year          - season (2008-2025)
  innings       - 1 or 2
  over          - over number
  batting_team  - team currently batting
  batter        - batsman name
  bowler        - bowler name
  runs_total    - total runs off ball
  runs_batter   - runs scored by batsman
  valid_ball    - 1=legal delivery, 0=wide/no-ball
  wicket_kind   - dismissal type (NaN if not out)
  toss_winner   - team that won toss
  toss_decision - 'bat' or 'field'
  match_won_by  - 'runs' or 'wickets' (winning method)
  venue         - stadium name
  city          - city name
"""

import os
import sys
import json
import sqlite3
import argparse
import warnings
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import accuracy_score, classification_report

warnings.filterwarnings("ignore")

try:
    from xgboost import XGBClassifier
    USING_XGB = True
except ImportError:
    print("⚠  XGBoost not found — using GradientBoosting (pip install xgboost for better accuracy)")
    USING_XGB = False

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR   = os.path.join(BASE_DIR, "data")
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pkl")
META_PATH  = os.path.join(BASE_DIR, "model", "model_meta.json")
DB_PATH    = os.path.join(BASE_DIR, "database", "cricket.db")
IPL_CSV    = os.path.join(DATA_DIR, "IPL.csv")

REQUIRED_COLS = {
    "match_id", "innings", "batting_team", "batter", "bowler",
    "runs_total", "runs_batter", "valid_ball", "wicket_kind",
    "toss_winner", "toss_decision", "match_won_by", "venue",
}

# Alternate column names seen in different Kaggle IPL datasets
COL_ALIASES = {
    "batsman":          "batter",
    "batting_runs":     "runs_batter",
    "total_runs":       "runs_total",
    "player_dismissed": "wicket_kind",
    "dismissal_kind":   "wicket_kind",
    "won_by":           "match_won_by",
    "result":           "match_won_by",
}


# ─────────────────────────────────────────────────────────────
# 1.  LOAD & VALIDATE CSV
# ─────────────────────────────────────────────────────────────

def load_ipl_csv():
    if not os.path.exists(IPL_CSV):
        print(f"\n❌  IPL.csv not found at: {IPL_CSV}")
        print("    → Download from Kaggle and save as  data/IPL.csv")
        return None

    print(f"📂  Loading {IPL_CSV} ...")
    df = pd.read_csv(IPL_CSV, low_memory=False)
    df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]
    df = df.rename(columns={k: v for k, v in COL_ALIASES.items() if k in df.columns})

    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        print(f"❌  Still missing columns after aliasing: {missing}")
        print(f"    Available: {sorted(df.columns.tolist())}")
        return None

    # Type coercion
    df["match_id"]    = df["match_id"].astype(str)
    df["innings"]     = pd.to_numeric(df["innings"],     errors="coerce").fillna(1).astype(int)
    df["runs_total"]  = pd.to_numeric(df["runs_total"],  errors="coerce").fillna(0).astype(int)
    df["runs_batter"] = pd.to_numeric(df["runs_batter"], errors="coerce").fillna(0).astype(int)
    df["valid_ball"]  = pd.to_numeric(df["valid_ball"],  errors="coerce").fillna(1).astype(int)

    df["toss_decision"] = (df["toss_decision"].astype(str).str.lower().str.strip()
                           .replace({"batting": "bat", "fielding": "field", "bowl": "field"}))
    df["match_won_by"]  = df["match_won_by"].astype(str).str.lower().str.strip()

    seasons = sorted(df["year"].dropna().unique()) if "year" in df.columns else []
    print(f"✅  {len(df):,} deliveries · {df['match_id'].nunique():,} matches", end="")
    if seasons:
        print(f" · {seasons[0]}–{seasons[-1]}", end="")
    print()
    return df


# ─────────────────────────────────────────────────────────────
# 2.  DERIVE MATCH WINNER FROM INNINGS STRUCTURE
# ─────────────────────────────────────────────────────────────

def derive_winner(df):
    """
    winner = innings-1 batting team  if match_won_by contains 'run'
    winner = innings-2 batting team  if match_won_by contains 'wicket'
    Falls back to existing 'winner' column if present.
    """
    if "winner" in df.columns:
        ml = (df.groupby("match_id")
                .first()[["batting_team", "toss_winner", "toss_decision",
                           "match_won_by", "venue"] +
                          (["year"] if "year" in df.columns else [])]
                .reset_index())
        ml["winner"] = df.groupby("match_id")["winner"].first().values
        ml = ml.dropna(subset=["winner"])
        print(f"    'winner' column found → {len(ml)} matches")
        return ml

    # Build team1 / team2 per match
    t1 = df[df["innings"] == 1].groupby("match_id")["batting_team"].first().rename("team1")
    t2 = df[df["innings"] == 2].groupby("match_id")["batting_team"].first().rename("team2")

    extra_cols = ["toss_winner", "toss_decision", "match_won_by", "venue"]
    if "year" in df.columns:
        extra_cols.append("year")
    ml = df.groupby("match_id").first()[extra_cols].join(t1).join(t2).reset_index()
    ml = ml.dropna(subset=["team1", "team2", "match_won_by"])

    def get_winner(row):
        mwb = str(row["match_won_by"])
        if "run"    in mwb: return row["team1"]
        if "wicket" in mwb: return row["team2"]
        return None

    ml["winner"] = ml.apply(get_winner, axis=1)
    ml = ml.dropna(subset=["winner"])

    runs_w    = ml["match_won_by"].str.contains("run",    na=False).sum()
    wicket_w  = ml["match_won_by"].str.contains("wicket", na=False).sum()
    print(f"    Winner derived — by runs: {runs_w} · by wickets: {wicket_w} · total: {len(ml)}")
    return ml


# ─────────────────────────────────────────────────────────────
# 3.  COMPUTE REAL PLAYER STATS & UPDATE DB
# ─────────────────────────────────────────────────────────────

def compute_and_save_player_stats(df):
    print("\n📊  Computing real player stats ...")

    valid = df[df["valid_ball"] == 1]

    # Batting
    bat = (valid.groupby("batter")
               .agg(total_runs=("runs_batter", "sum"),
                    balls_faced=("valid_ball",  "count"),
                    matches    =("match_id",    "nunique"))
               .reset_index())
    bat["batting_avg"] = (bat["total_runs"] / bat["matches"]).round(2)
    bat["strike_rate"] = (bat["total_runs"] / bat["balls_faced"] * 100).round(2)

    # Bowling
    bowl = (valid.groupby("bowler")
               .agg(balls_bowled  =("valid_ball",   "count"),
                    runs_conceded =("runs_total",    "sum"),
                    wickets       =("wicket_kind",   lambda x: x.notna().sum()),
                    bowl_matches  =("match_id",      "nunique"))
               .reset_index()
               .rename(columns={"bowler": "batter"}))
    bowl["economy"]           = (bowl["runs_conceded"] / bowl["balls_bowled"] * 6).round(2)
    bowl["wickets_per_match"] = (bowl["wickets"] / bowl["bowl_matches"]).round(2)

    merged = pd.merge(bat, bowl[["batter","economy","wickets_per_match","balls_bowled"]],
                      on="batter", how="outer")
    merged["batting_avg"]       = merged["batting_avg"].fillna(0)
    merged["strike_rate"]       = merged["strike_rate"].fillna(100)
    merged["economy"]           = merged["economy"].fillna(0)
    merged["wickets_per_match"] = merged["wickets_per_match"].fillna(0)
    merged["matches"]           = merged["matches"].fillna(1)

    # Most recent team
    last_team = (df.sort_values("match_id")
                   .groupby("batter")["batting_team"].last()
                   .reset_index().rename(columns={"batting_team": "team"}))
    merged = pd.merge(merged, last_team, on="batter", how="left")
    merged["team"] = merged["team"].fillna("Unknown")

    # Role inference
    def role(row):
        has_bat  = (row.get("balls_faced",  0) or 0) > 50
        has_bowl = (row.get("balls_bowled", 0) or 0) > 50
        if has_bat and has_bowl: return "All-rounder"
        if has_bowl:             return "Bowler"
        return "Batsman"
    merged["role"] = merged.apply(role, axis=1)

    # Write to DB
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, team TEXT NOT NULL, role TEXT NOT NULL,
            batting_avg REAL DEFAULT 0, strike_rate REAL DEFAULT 100,
            economy REAL DEFAULT 0, wickets_per_match REAL DEFAULT 0,
            matches INTEGER DEFAULT 0
        )""")

    updated = inserted = 0
    for _, row in merged.iterrows():
        cur.execute("SELECT id FROM players WHERE name=?", (str(row["batter"]),))
        if cur.fetchone():
            cur.execute("""
                UPDATE players SET batting_avg=?,strike_rate=?,economy=?,
                    wickets_per_match=?,matches=?,team=?,role=? WHERE name=?
            """, (float(row["batting_avg"]), float(row["strike_rate"]),
                  float(row["economy"]), float(row["wickets_per_match"]),
                  int(row["matches"]), str(row["team"]), str(row["role"]),
                  str(row["batter"])))
            updated += 1
        else:
            cur.execute("""
                INSERT INTO players (name,team,role,batting_avg,strike_rate,economy,wickets_per_match,matches)
                VALUES (?,?,?,?,?,?,?,?)
            """, (str(row["batter"]), str(row["team"]), str(row["role"]),
                  float(row["batting_avg"]), float(row["strike_rate"]),
                  float(row["economy"]), float(row["wickets_per_match"]),
                  int(row["matches"])))
            inserted += 1

    conn.commit()
    conn.close()
    print(f"    DB: {updated} updated · {inserted} inserted  ({updated+inserted} total players)")


def update_venue_stats(df):
    print("🏟   Updating venue stats ...")

    t1 = df[df["innings"]==1].groupby("match_id")["batting_team"].first().rename("team1")
    meta = df.groupby("match_id").first()[["venue","match_won_by"]].join(t1).reset_index()
    meta["bat_first_won"] = meta["match_won_by"].str.contains("run", na=False).astype(int)

    inn1_avg = (df[df["innings"]==1]
                  .groupby(["match_id","venue"])["runs_total"].sum()
                  .reset_index()
                  .groupby("venue")["runs_total"].mean()
                  .round(1))

    vs = meta.groupby("venue").agg(
            matches       =("match_id",      "count"),
            bat_first_wins=("bat_first_won",  "sum")).reset_index()
    vs["bat_first_win_pct"] = (vs["bat_first_wins"]/vs["matches"]*100).round(1)
    vs = vs.join(inn1_avg.rename("avg_first_innings"), on="venue")

    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS venues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, city TEXT NOT NULL,
            avg_first_innings REAL DEFAULT 165,
            bat_first_win_pct REAL DEFAULT 50,
            pitch_type TEXT DEFAULT 'Balanced',
            capacity INTEGER DEFAULT 40000
        )""")

    for _, row in vs.iterrows():
        avg  = float(row["avg_first_innings"]) if pd.notna(row["avg_first_innings"]) else 165.0
        pct  = float(row["bat_first_win_pct"])
        name = str(row["venue"])
        pitch = ("Batting-friendly" if pct >= 56
                 else "Bowling-friendly" if pct <= 44
                 else "Balanced")

        cur.execute("SELECT id FROM venues WHERE name=?", (name,))
        if cur.fetchone():
            cur.execute("UPDATE venues SET avg_first_innings=?,bat_first_win_pct=?,pitch_type=? WHERE name=?",
                        (avg, pct, pitch, name))
        else:
            city_s = df[df["venue"]==name]["city"].dropna()
            city   = str(city_s.iloc[0]) if len(city_s) > 0 else "Unknown"
            cur.execute("INSERT INTO venues (name,city,avg_first_innings,bat_first_win_pct,pitch_type) VALUES (?,?,?,?,?)",
                        (name, city, avg, pct, pitch))

    conn.commit()
    conn.close()
    print(f"    {len(vs)} venues updated")


# ─────────────────────────────────────────────────────────────
# 4.  BUILD MATCH-LEVEL TRAINING FEATURES
# ─────────────────────────────────────────────────────────────

def build_training_features(df, match_level):
    """
    12 features per match (see column list at top of file).
    label: 1 = team1 (innings-1 batting team) wins, 0 = team2 wins.
    """
    print("\n🔧  Building match-level features ...")

    # Per-team batting average score (last 3 seasons for recency)
    if "year" in df.columns:
        recent_years = sorted(df["year"].dropna().unique())[-3:]
        rdf = df[df["year"].isin(recent_years)]
    else:
        rdf = df

    team_bat = (rdf[rdf["valid_ball"]==1]
                  .groupby("batting_team")
                  .agg(runs=("runs_batter","sum"), balls=("valid_ball","count"),
                       matches=("match_id","nunique"))
                  .assign(avg_score=lambda x: (x["runs"]/x["matches"]).round(1),
                          run_rate =lambda x: (x["runs"]/x["balls"]*6).round(2))
                  .to_dict("index"))

    # Venue bat-first win %
    t1_teams = df[df["innings"]==1].groupby("match_id")["batting_team"].first().rename("team1")
    vmeta = df.groupby("match_id").first()[["venue","match_won_by"]].join(t1_teams).reset_index()
    vmeta["bat_first_won"] = vmeta["match_won_by"].str.contains("run", na=False).astype(int)
    venue_bat_pct = vmeta.groupby("venue")["bat_first_won"].mean().to_dict()

    venue_avg_score = (df[df["innings"]==1]
                         .groupby(["match_id","venue"])["runs_total"].sum()
                         .reset_index()
                         .groupby("venue")["runs_total"].mean()
                         .to_dict())

    # Head-to-head table
    h2h = {}
    for _, row in match_level.sort_values("match_id").iterrows():
        t1, t2, w = str(row.get("team1","")), str(row.get("team2","")), str(row.get("winner",""))
        k = tuple(sorted([t1, t2]))
        if k not in h2h:
            h2h[k] = {"primary": t1, "primary_wins": 0, "total": 0}
        h2h[k]["total"] += 1
        if w == h2h[k]["primary"]:
            h2h[k]["primary_wins"] += 1

    X_rows, y_rows = [], []
    for _, row in match_level.iterrows():
        t1 = str(row.get("team1", ""))
        t2 = str(row.get("team2", ""))
        w  = str(row.get("winner", ""))
        if not t1 or not t2 or not w or w == "nan":
            continue

        s1 = team_bat.get(t1, {"avg_score": 155, "run_rate": 7.5})
        s2 = team_bat.get(t2, {"avg_score": 155, "run_rate": 7.5})
        venue = str(row.get("venue", ""))
        bat_pct = venue_bat_pct.get(venue, 0.50)
        avg_sc  = venue_avg_score.get(venue, 165)

        toss_is_t1 = 1.0 if str(row.get("toss_winner","")) == t1 else 0.0
        toss_bat   = 1.0 if "bat" in str(row.get("toss_decision","")) else 0.0

        k = tuple(sorted([t1, t2]))
        hd = h2h.get(k, {"primary": t1, "primary_wins": 0, "total": 1})
        h2h_frac = hd["primary_wins"] / max(hd["total"], 1)
        if hd["primary"] != t1:
            h2h_frac = 1 - h2h_frac

        year = float(row["year"]) if "year" in row and pd.notna(row.get("year")) else 2020.0

        feats = [
            float(s1["avg_score"]),                             # 0 team1 avg score
            float(s2["avg_score"]),                             # 1 team2 avg score
            float(s1["run_rate"]),                              # 2 team1 run rate
            float(s2["run_rate"]),                              # 3 team2 run rate
            float(bat_pct),                                     # 4 venue bat-first win%
            float(avg_sc),                                      # 5 venue avg 1st innings
            toss_is_t1,                                         # 6 toss winner = team1?
            toss_bat,                                           # 7 toss decision = bat?
            float(h2h_frac),                                    # 8 h2h win fraction
            float(s1["avg_score"]) - float(s2["avg_score"]),   # 9 score differential
            (year - 2008) / 17.0,                               # 10 season recency
            float(s1["run_rate"]) - float(s2["run_rate"]),      # 11 run-rate differential
        ]
        X_rows.append(feats)
        y_rows.append(1 if w == t1 else 0)

    X = np.array(X_rows, dtype=np.float32)
    y = np.array(y_rows, dtype=np.int32)
    t1w = int(y.sum())
    print(f"    {len(X)} training matches · team1 wins: {t1w} · team2 wins: {len(y)-t1w}")
    return X, y


# ─────────────────────────────────────────────────────────────
# 5.  SYNTHETIC FALLBACK
# ─────────────────────────────────────────────────────────────

def get_db_team_strengths():
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("""
        SELECT team, AVG(batting_avg) as bat, AVG(strike_rate) as sr,
               AVG(CASE WHEN economy>0 THEN economy ELSE NULL END) as eco,
               AVG(wickets_per_match) as wpm, AVG(matches) as exp
        FROM players GROUP BY team
    """)
    rows = cur.fetchall()
    conn.close()
    out = {}
    for team, bat, sr, eco, wpm, exp in rows:
        bat = bat or 20; sr = sr or 120; eco = eco or 9; wpm = wpm or 0; exp = exp or 50
        bat_score  = bat * 0.5 + sr * 0.05
        bowl_score = 100 - eco * 5 + wpm * 10
        overall    = bat_score * 0.45 + bowl_score * 0.45 + exp / 20 * 0.1
        out[team]  = {"avg_score": bat * 4, "run_rate": sr / 20, "overall": overall}
    return out


def generate_synthetic_data(n=8000):
    print(f"🔧  Generating {n} synthetic matches ...")
    strengths = get_db_team_strengths()
    teams = list(strengths.keys()) or [
        "Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bangalore",
        "Kolkata Knight Riders", "Delhi Capitals", "Rajasthan Royals",
        "Sunrisers Hyderabad", "Punjab Kings", "Gujarat Titans", "Lucknow Super Giants",
    ]
    if not strengths:
        strengths = {t: {"avg_score": 155, "run_rate": 7.7, "overall": 50} for t in teams}

    np.random.seed(42)
    X, y = [], []
    for _ in range(n):
        t1, t2 = np.random.choice(teams, 2, replace=False)
        s1, s2  = strengths[t1]["overall"], strengths[t2]["overall"]
        base_prob = s1 / (s1 + s2)
        toss_t1  = np.random.choice([0.0, 1.0])
        toss_bat = np.random.choice([0.0, 1.0])
        bat_pct  = np.random.uniform(0.44, 0.56)
        h2h_frac = np.random.uniform(0.3, 0.7)
        year_n   = np.random.uniform(0, 1)
        toss_boost = (bat_pct - 0.5) * toss_t1 * 0.1
        win_prob = float(np.clip(base_prob + toss_boost + np.random.normal(0, 0.06), 0.05, 0.95))

        feats = [
            strengths[t1]["avg_score"], strengths[t2]["avg_score"],
            strengths[t1]["run_rate"],  strengths[t2]["run_rate"],
            bat_pct, 165 + float(np.random.normal(0, 15)),
            toss_t1, toss_bat, h2h_frac,
            strengths[t1]["avg_score"] - strengths[t2]["avg_score"],
            year_n,
            strengths[t1]["run_rate"] - strengths[t2]["run_rate"],
        ]
        X.append(feats)
        y.append(int(np.random.random() < win_prob))

    return np.array(X, dtype=np.float32), np.array(y, dtype=np.int32)


# ─────────────────────────────────────────────────────────────
# 6.  TRAIN, EVALUATE, SAVE
# ─────────────────────────────────────────────────────────────

def build_model():
    if USING_XGB:
        return XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.05,
                             subsample=0.8, colsample_bytree=0.8,
                             eval_metric="logloss", random_state=42)
    return GradientBoostingClassifier(n_estimators=300, max_depth=4,
                                      learning_rate=0.08, subsample=0.8, random_state=42)


def train(mode="real"):
    print(f"\n{'='*55}")
    print(f"  IPL Match Predictor — Training  [{mode.upper()}]")
    print(f"{'='*55}\n")

    if mode == "real":
        df = load_ipl_csv()
        if df is None:
            print("⚠  Falling back to synthetic mode ...\n")
            return train("synthetic")

        compute_and_save_player_stats(df)
        update_venue_stats(df)

        match_level = derive_winner(df)
        X, y = build_training_features(df, match_level)

        if len(X) < 100:
            print("⚠  Too few samples — falling back to synthetic")
            return train("synthetic")
    else:
        X, y = generate_synthetic_data()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"\n📊  Train: {len(X_train)} · Test: {len(X_test)}")

    model_name = "XGBoost" if USING_XGB else "GradientBoosting"
    print(f"🤖  Training {model_name} ...")
    model = build_model()
    model.fit(X_train, y_train)

    y_pred    = model.predict(X_test)
    acc       = accuracy_score(y_test, y_pred)
    cv        = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")

    print(f"\n📈  Results")
    print(f"    Test accuracy : {acc:.4f}  ({acc*100:.1f}%)")
    print(f"    CV mean       : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
    print(f"\n{classification_report(y_test, y_pred, target_names=['Team2 wins','Team1 wins'])}")

    feat_names = [
        "T1 avg score", "T2 avg score", "T1 run rate", "T2 run rate",
        "Venue bat-first%", "Venue avg score", "Toss=T1", "Toss=bat",
        "H2H fraction", "Score diff", "Year", "RR diff",
    ]
    if hasattr(model, "feature_importances_"):
        print("\n🎯  Feature importances")
        for name, imp in sorted(zip(feat_names, model.feature_importances_),
                                key=lambda x: x[1], reverse=True):
            print(f"    {name:<22}  {'█'*int(imp*60)}  {imp:.4f}")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    meta = {"model_type": model_name, "mode": mode,
            "accuracy": round(float(acc), 4),
            "cv_mean":  round(float(cv_scores.mean()), 4),
            "cv_std":   round(float(cv_scores.std()),  4),
            "train_samples": int(len(X_train)),
            "test_samples":  int(len(X_test)),
            "feature_count": int(X.shape[1])}
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"\n✅  Model saved → {MODEL_PATH}")
    print(f"✅  Meta saved  → {META_PATH}")
    print(f"\n    Final accuracy: {acc*100:.1f}%")
    return model


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", choices=["real","synthetic"], default="real",
                        help="'real' = data/IPL.csv  |  'synthetic' = generated data")
    args = parser.parse_args()
    train(mode=args.data)
