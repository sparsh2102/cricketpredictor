# 🏏 IPL Match Winner Predictor

A machine-learning web app that predicts IPL match outcomes.  
Select Playing 11 for both teams, choose a venue, set the toss — and get win probabilities with charts.

---

## ⚡ Quick Start (5 steps)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create the player + venue database
python database/setup_db.py

# 3. Train the ML model (synthetic IPL data — works without Kaggle)
python model/train_model.py --data synthetic

# 4. Run the web app
python app.py

# 5. Open in browser
http://127.0.0.1:5000
```

---

## 🔬 Use Real Kaggle IPL Data (better accuracy)

1. Download from: https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020
2. Place `matches.csv` inside the `data/` folder
3. Retrain:
   ```bash
   python model/train_model.py --data real
   ```

---

## 📁 Project Structure

```
cricket-predictor/
├── app.py                     ← Flask app (run this)
├── requirements.txt
├── model/
│   ├── train_model.py         ← ML training script
│   ├── feature_engineer.py    ← Feature building logic
│   ├── model.pkl              ← Saved model (auto-created)
│   └── model_meta.json        ← Accuracy metrics (auto-created)
├── database/
│   ├── setup_db.py            ← Creates cricket.db
│   └── cricket.db             ← SQLite database (auto-created)
├── data/
│   └── matches.csv            ← (Optional) Kaggle IPL dataset
└── templates/
    ├── index.html             ← Main UI
    └── player.html            ← Player profile page
```

---

## 🤖 ML Model Details

| Feature | Value |
|---|---|
| Algorithm | XGBoost (falls back to GradientBoosting) |
| Training data | 8,000 synthetic IPL matches (or real Kaggle data) |
| Key features | Team batting avg, strike rate, bowling economy, toss advantage, venue stats |
| Expected accuracy | ~68–75% (synthetic) / ~72–80% (real data) |

---

## 🏟 Venues Included (16)

Wankhede, Chinnaswamy, Chepauk, Eden Gardens, Kotla, Uppal,
Sawai Mansingh, Mohali, Narendra Modi, Ekana, DY Patil,
Brabourne, MCA Pune, Holkar, JSCA Ranchi, Barsapara

---

## 👥 Players Included (110+)

All 10 IPL teams · Real 2023 season stats  
Mumbai Indians, CSK, RCB, KKR, DC, RR, SRH, PBKS, GT, LSG
