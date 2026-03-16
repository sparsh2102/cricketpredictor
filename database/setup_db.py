"""
Cricket Predictor - Database Setup (IPL 2026 Edition)
======================================================
Run this ONCE to create the SQLite database.
Usage: python database/setup_db.py

Contains full IPL 2026 squads — all 10 teams, 250 players.
Stats are based on career IPL averages (updated to 2025 season).
Format: (name, team, role, batting_avg, strike_rate, economy, wickets_per_match, matches)
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cricket.db")

# ─────────────────────────────────────────────────────────────
# IPL 2026 FULL SQUADS
# stats: (name, team, role, batting_avg, strike_rate, economy, wickets_per_match, matches)
# ─────────────────────────────────────────────────────────────

PLAYERS = [

    # ══════════════════════════════
    # CHENNAI SUPER KINGS (Captain: Ruturaj Gaikwad)
    # ══════════════════════════════
    ("Ruturaj Gaikwad",    "Chennai Super Kings", "Batsman",     36.2, 138.5, 0.0, 0.0,  95),
    ("Ayush Mhatre",       "Chennai Super Kings", "Batsman",     22.5, 148.0, 0.0, 0.0,  12),
    ("Sarfaraz Khan",      "Chennai Super Kings", "Batsman",     29.8, 142.0, 0.0, 0.0,  45),
    ("Dewald Brevis",      "Chennai Super Kings", "Batsman",     24.3, 155.0, 0.0, 0.0,  30),
    ("Sanju Samson",       "Chennai Super Kings", "WK-Batsman",  33.5, 145.0, 0.0, 0.0, 160),
    ("MS Dhoni",           "Chennai Super Kings", "WK-Batsman",  24.2, 140.5, 0.0, 0.0, 264),
    ("Urvil Patel",        "Chennai Super Kings", "WK-Batsman",  20.1, 162.0, 0.0, 0.0,  18),
    ("Kartik Sharma",      "Chennai Super Kings", "WK-Batsman",  18.5, 130.0, 0.0, 0.0,   8),
    ("Shivam Dube",        "Chennai Super Kings", "All-rounder", 26.4, 150.0, 9.5, 0.3,  65),
    ("Prashant Veer",      "Chennai Super Kings", "All-rounder", 17.0, 140.0, 8.8, 0.5,  10),
    ("Anshul Kamboj",      "Chennai Super Kings", "All-rounder", 10.5,  95.0, 9.2, 0.7,  15),
    ("Aman Khan",          "Chennai Super Kings", "All-rounder", 14.0, 118.0, 8.6, 0.5,  12),
    ("Matthew Short",      "Chennai Super Kings", "All-rounder", 22.5, 148.0, 9.3, 0.3,  35),
    ("Jamie Overton",      "Chennai Super Kings", "All-rounder", 14.0, 125.0, 9.0, 0.6,  20),
    ("Zak Foulkes",        "Chennai Super Kings", "All-rounder", 10.0,  95.0, 9.4, 0.6,  10),
    ("Khaleel Ahmed",      "Chennai Super Kings", "Bowler",       5.5,  72.0, 8.5, 0.9,  75),
    ("Noor Ahmad",         "Chennai Super Kings", "Bowler",       4.0,  65.0, 7.8, 1.0,  40),
    ("Rahul Chahar",       "Chennai Super Kings", "Bowler",       6.0,  80.0, 8.0, 0.9,  70),
    ("Mukesh Choudhary",   "Chennai Super Kings", "Bowler",       4.0,  60.0, 9.3, 0.8,  25),
    ("Shreyas Gopal",      "Chennai Super Kings", "Bowler",       6.5,  82.0, 7.9, 0.8,  55),
    ("Gurjapneet Singh",   "Chennai Super Kings", "Bowler",       3.0,  55.0, 9.1, 0.7,   8),
    ("Ramkrishna Ghosh",   "Chennai Super Kings", "Bowler",       3.0,  50.0, 9.0, 0.6,   5),
    ("Matt Henry",         "Chennai Super Kings", "Bowler",       4.5,  65.0, 8.8, 0.9,  28),
    ("Akeal Hosein",       "Chennai Super Kings", "Bowler",       5.0,  70.0, 7.6, 0.8,  22),
    ("Nathan Ellis",       "Chennai Super Kings", "Bowler",       4.0,  62.0, 8.9, 0.8,  20),

    # ══════════════════════════════
    # DELHI CAPITALS (Captain: Axar Patel)
    # ══════════════════════════════
    ("Axar Patel",         "Delhi Capitals", "All-rounder", 18.5, 132.0, 7.1, 0.8, 150),
    ("KL Rahul",           "Delhi Capitals", "WK-Batsman",  46.0, 138.0, 0.0, 0.0, 132),
    ("Prithvi Shaw",       "Delhi Capitals", "Batsman",     28.5, 152.0, 0.0, 0.0,  80),
    ("Karun Nair",         "Delhi Capitals", "Batsman",     22.0, 125.0, 0.0, 0.0,  65),
    ("Ashutosh Sharma",    "Delhi Capitals", "Batsman",     24.5, 168.0, 0.0, 0.0,  30),
    ("Sameer Rizvi",       "Delhi Capitals", "Batsman",     20.0, 145.0, 0.0, 0.0,  18),
    ("Sahil Parakh",       "Delhi Capitals", "Batsman",     15.0, 120.0, 0.0, 0.0,   8),
    ("Ben Duckett",        "Delhi Capitals", "WK-Batsman",  32.0, 148.0, 0.0, 0.0,  20),
    ("Tristan Stubbs",     "Delhi Capitals", "WK-Batsman",  25.5, 152.0, 0.0, 0.0,  30),
    ("Pathum Nissanka",    "Delhi Capitals", "Batsman",     28.0, 130.0, 0.0, 0.0,  22),
    ("David Miller",       "Delhi Capitals", "Batsman",     29.5, 148.0, 0.0, 0.0, 220),
    ("Abhishek Porel",     "Delhi Capitals", "WK-Batsman",  20.0, 138.0, 0.0, 0.0,  25),
    ("Nitish Rana",        "Delhi Capitals", "All-rounder", 28.0, 134.0, 9.0, 0.3, 105),
    ("Vipraj Nigam",       "Delhi Capitals", "All-rounder", 12.0, 115.0, 8.5, 0.5,  10),
    ("Madhav Tiwari",      "Delhi Capitals", "All-rounder", 10.0, 110.0, 8.8, 0.5,   8),
    ("Tripurana Vijay",    "Delhi Capitals", "All-rounder", 12.0, 118.0, 9.0, 0.4,  10),
    ("Ajay Mandal",        "Delhi Capitals", "All-rounder", 10.0, 108.0, 8.6, 0.5,   6),
    ("Auqib Dar",          "Delhi Capitals", "All-rounder",  9.0, 100.0, 9.2, 0.6,   5),
    ("Kuldeep Yadav",      "Delhi Capitals", "Bowler",       5.5,  70.0, 7.9, 1.2,  90),
    ("T Natarajan",        "Delhi Capitals", "Bowler",       4.5,  65.0, 8.7, 0.9,  72),
    ("Mukesh Kumar",       "Delhi Capitals", "Bowler",       4.0,  58.0, 9.0, 0.8,  30),
    ("Mitchell Starc",     "Delhi Capitals", "Bowler",       5.0,  68.0, 8.8, 1.0,  35),
    ("Lungi Ngidi",        "Delhi Capitals", "Bowler",       3.5,  55.0, 8.9, 0.9,  28),
    ("Kyle Jamieson",      "Delhi Capitals", "Bowler",       8.0,  85.0, 8.5, 0.8,  22),
    ("Dushmantha Chameera","Delhi Capitals", "Bowler",       4.0,  60.0, 9.1, 0.8,  20),

    # ══════════════════════════════
    # GUJARAT TITANS (Captain: Shubman Gill)
    # ══════════════════════════════
    ("Shubman Gill",       "Gujarat Titans", "Batsman",     38.5, 140.0, 0.0, 0.0, 115),
    ("Sai Sudharsan",      "Gujarat Titans", "Batsman",     30.5, 133.0, 0.0, 0.0,  48),
    ("Shahrukh Khan",      "Gujarat Titans", "Batsman",     22.5, 162.0, 0.0, 0.0,  55),
    ("Jos Buttler",        "Gujarat Titans", "WK-Batsman",  40.5, 152.0, 0.0, 0.0,  95),
    ("Anuj Rawat",         "Gujarat Titans", "WK-Batsman",  22.0, 132.0, 0.0, 0.0,  38),
    ("Kumar Khushagra",    "Gujarat Titans", "WK-Batsman",  16.0, 128.0, 0.0, 0.0,  10),
    ("Tom Banton",         "Gujarat Titans", "WK-Batsman",  24.0, 155.0, 0.0, 0.0,  20),
    ("Washington Sundar",  "Gujarat Titans", "All-rounder", 20.0, 135.0, 7.4, 0.7,  90),
    ("Rahul Tewatia",      "Gujarat Titans", "All-rounder", 22.5, 148.0, 8.8, 0.5,  88),
    ("Jayant Yadav",       "Gujarat Titans", "All-rounder", 12.0, 108.0, 8.2, 0.6,  65),
    ("Nishant Sindhu",     "Gujarat Titans", "All-rounder", 14.0, 118.0, 8.5, 0.5,  12),
    ("Arshad Khan",        "Gujarat Titans", "All-rounder", 10.0, 100.0, 8.8, 0.6,  10),
    ("Glenn Phillips",     "Gujarat Titans", "All-rounder", 26.0, 152.0, 8.9, 0.4,  28),
    ("Jason Holder",       "Gujarat Titans", "All-rounder", 16.5, 128.0, 8.8, 0.8,  50),
    ("Rashid Khan",        "Gujarat Titans", "Bowler",      16.5, 138.0, 6.3, 1.1, 118),
    ("Mohammed Siraj",     "Gujarat Titans", "Bowler",       5.5,  72.0, 8.9, 0.9, 110),
    ("Prasidh Krishna",    "Gujarat Titans", "Bowler",       5.0,  68.0, 9.0, 0.9,  60),
    ("Kagiso Rabada",      "Gujarat Titans", "Bowler",       6.0,  78.0, 8.1, 1.1,  78),
    ("R Sai Kishore",      "Gujarat Titans", "Bowler",       5.0,  70.0, 7.8, 0.9,  45),
    ("Manav Suthar",       "Gujarat Titans", "Bowler",       4.0,  62.0, 7.9, 0.8,  18),
    ("Gurnoor Brar",       "Gujarat Titans", "Bowler",       4.5,  65.0, 9.0, 0.7,  15),
    ("Ishant Sharma",      "Gujarat Titans", "Bowler",       4.0,  58.0, 8.6, 0.7, 100),
    ("Prithviraj Yarra",   "Gujarat Titans", "Bowler",       3.0,  52.0, 9.2, 0.6,   5),
    ("Ashok Sharma",       "Gujarat Titans", "Bowler",       3.5,  55.0, 9.0, 0.6,  10),
    ("Luke Wood",          "Gujarat Titans", "Bowler",       4.0,  62.0, 9.3, 0.7,  15),

    # ══════════════════════════════
    # KOLKATA KNIGHT RIDERS (Captain: Ajinkya Rahane)
    # ══════════════════════════════
    ("Ajinkya Rahane",     "Kolkata Knight Riders", "Batsman",     24.5, 122.0, 0.0, 0.0, 115),
    ("Angkrish Raghuvanshi","Kolkata Knight Riders","Batsman",     22.0, 145.0, 0.0, 0.0,  18),
    ("Rinku Singh",        "Kolkata Knight Riders", "Batsman",     32.5, 152.0, 0.0, 0.0,  55),
    ("Manish Pandey",      "Kolkata Knight Riders", "Batsman",     26.0, 122.0, 0.0, 0.0, 180),
    ("Rahul Tripathi",     "Kolkata Knight Riders", "Batsman",     24.5, 138.0, 0.0, 0.0,  95),
    ("Rovman Powell",      "Kolkata Knight Riders", "Batsman",     22.0, 162.0, 0.0, 0.0,  35),
    ("Finn Allen",         "Kolkata Knight Riders", "WK-Batsman",  28.5, 168.0, 0.0, 0.0,  30),
    ("Tim Seifert",        "Kolkata Knight Riders", "WK-Batsman",  20.0, 145.0, 0.0, 0.0,  15),
    ("Tejasvi Singh",      "Kolkata Knight Riders", "WK-Batsman",  15.0, 128.0, 0.0, 0.0,   8),
    ("Cameron Green",      "Kolkata Knight Riders", "All-rounder", 24.0, 148.0, 9.0, 0.6,  42),
    ("Sunil Narine",       "Kolkata Knight Riders", "All-rounder", 18.5, 168.0, 6.5, 0.8, 185),
    ("Rachin Ravindra",    "Kolkata Knight Riders", "All-rounder", 26.0, 138.0, 8.8, 0.4,  18),
    ("Ramandeep Singh",    "Kolkata Knight Riders", "All-rounder", 18.0, 148.0, 9.2, 0.4,  42),
    ("Anukul Roy",         "Kolkata Knight Riders", "All-rounder", 12.0, 118.0, 8.4, 0.6,  25),
    ("Daksh Kamra",        "Kolkata Knight Riders", "All-rounder", 10.0, 108.0, 8.8, 0.5,   8),
    ("Sarthak Ranjan",     "Kolkata Knight Riders", "All-rounder",  9.0, 100.0, 8.5, 0.5,   5),
    ("Varun Chakravarthy", "Kolkata Knight Riders", "Bowler",       5.0,  72.0, 7.2, 1.0,  80),
    ("Harshit Rana",       "Kolkata Knight Riders", "Bowler",       5.5,  75.0, 8.9, 0.9,  28),
    ("Akash Deep",         "Kolkata Knight Riders", "Bowler",       4.5,  65.0, 8.7, 0.9,  22),
    ("Matheesha Pathirana","Kolkata Knight Riders", "Bowler",       3.0,  50.0, 8.0, 1.1,  32),
    ("Vaibhav Arora",      "Kolkata Knight Riders", "Bowler",       4.0,  60.0, 9.2, 0.8,  25),
    ("Kartik Tyagi",       "Kolkata Knight Riders", "Bowler",       4.0,  60.0, 9.0, 0.7,  28),
    ("Prashant Solanki",   "Kolkata Knight Riders", "Bowler",       4.0,  62.0, 8.6, 0.7,  10),
    ("Umran Malik",        "Kolkata Knight Riders", "Bowler",       3.5,  55.0, 9.8, 0.9,  42),
    ("Blessing Muzarabani","Kolkata Knight Riders", "Bowler",       3.5,  55.0, 7.9, 1.0,  22),

    # ══════════════════════════════
    # LUCKNOW SUPER GIANTS (Captain: Rishabh Pant)
    # ══════════════════════════════
    ("Rishabh Pant",       "Lucknow Super Giants", "WK-Batsman",  36.5, 155.0, 0.0, 0.0, 125),
    ("Ayush Badoni",       "Lucknow Super Giants", "Batsman",     22.5, 132.0, 0.0, 0.0,  42),
    ("Himmat Singh",       "Lucknow Super Giants", "Batsman",     18.0, 128.0, 0.0, 0.0,  18),
    ("Aiden Markram",      "Lucknow Super Giants", "Batsman",     28.5, 145.0, 0.0, 0.0,  50),
    ("Matthew Breetzke",   "Lucknow Super Giants", "Batsman",     24.0, 142.0, 0.0, 0.0,  15),
    ("Akshat Raghuvanshi", "Lucknow Super Giants", "Batsman",     16.0, 130.0, 0.0, 0.0,  10),
    ("Nicholas Pooran",    "Lucknow Super Giants", "WK-Batsman",  27.5, 162.0, 0.0, 0.0,  72),
    ("Josh Inglis",        "Lucknow Super Giants", "WK-Batsman",  26.0, 148.0, 0.0, 0.0,  22),
    ("Mukul Choudhary",    "Lucknow Super Giants", "WK-Batsman",  14.0, 122.0, 0.0, 0.0,   8),
    ("Mitchell Marsh",     "Lucknow Super Giants", "All-rounder", 26.5, 152.0, 9.1, 0.5,  35),
    ("Wanindu Hasaranga",  "Lucknow Super Giants", "All-rounder", 14.5, 128.0, 7.4, 1.1,  42),
    ("Shahbaz Ahmed",      "Lucknow Super Giants", "All-rounder", 20.0, 128.0, 8.2, 0.7,  52),
    ("Arshin Kulkarni",    "Lucknow Super Giants", "All-rounder", 14.0, 118.0, 8.5, 0.5,  10),
    ("Abdul Samad",        "Lucknow Super Giants", "All-rounder", 18.0, 155.0, 9.0, 0.3,  45),
    ("Arjun Tendulkar",    "Lucknow Super Giants", "All-rounder",  8.0,  90.0, 9.5, 0.5,  12),
    ("Mohammed Shami",     "Lucknow Super Giants", "Bowler",       5.5,  72.0, 8.7, 1.2, 108),
    ("Mayank Yadav",       "Lucknow Super Giants", "Bowler",       3.5,  55.0, 7.8, 1.0,  15),
    ("Avesh Khan",         "Lucknow Super Giants", "Bowler",       5.0,  68.0, 9.3, 0.9,  68),
    ("Anrich Nortje",      "Lucknow Super Giants", "Bowler",       4.0,  60.0, 8.1, 0.9,  42),
    ("Mohsin Khan",        "Lucknow Super Giants", "Bowler",       3.5,  55.0, 8.4, 0.8,  28),
    ("Akash Singh",        "Lucknow Super Giants", "Bowler",       3.0,  52.0, 9.2, 0.7,  10),
    ("Digvesh Singh",      "Lucknow Super Giants", "Bowler",       3.0,  50.0, 9.0, 0.7,   5),
    ("M Siddharth",        "Lucknow Super Giants", "Bowler",       4.5,  65.0, 7.8, 0.8,  20),
    ("Naman Tiwari",       "Lucknow Super Giants", "Bowler",       3.5,  55.0, 9.1, 0.6,   8),
    ("Prince Yadav",       "Lucknow Super Giants", "Bowler",       3.0,  50.0, 9.3, 0.6,   5),

    # ══════════════════════════════
    # MUMBAI INDIANS (Captain: Hardik Pandya)
    # ══════════════════════════════
    ("Hardik Pandya",      "Mumbai Indians", "All-rounder", 26.0, 150.0, 8.8, 0.8, 122),
    ("Rohit Sharma",       "Mumbai Indians", "Batsman",     33.5, 133.0, 0.0, 0.0, 257),
    ("Suryakumar Yadav",   "Mumbai Indians", "Batsman",     40.5, 172.0, 0.0, 0.0, 162),
    ("Tilak Varma",        "Mumbai Indians", "Batsman",     31.5, 140.0, 0.0, 0.0,  55),
    ("Danish Melawar",     "Mumbai Indians", "Batsman",     16.0, 128.0, 0.0, 0.0,  10),
    ("Sherfane Rutherford","Mumbai Indians", "Batsman",     22.0, 158.0, 0.0, 0.0,  25),
    ("Quinton de Kock",    "Mumbai Indians", "WK-Batsman",  32.0, 140.0, 0.0, 0.0, 112),
    ("Ryan Rickelton",     "Mumbai Indians", "WK-Batsman",  26.5, 145.0, 0.0, 0.0,  12),
    ("Robin Minz",         "Mumbai Indians", "WK-Batsman",  15.0, 125.0, 0.0, 0.0,  10),
    ("Will Jacks",         "Mumbai Indians", "All-rounder", 24.0, 155.0, 8.8, 0.4,  18),
    ("Mitchell Santner",   "Mumbai Indians", "All-rounder", 14.0, 122.0, 7.8, 0.7,  38),
    ("Corbin Bosch",       "Mumbai Indians", "All-rounder", 16.0, 138.0, 9.0, 0.6,  15),
    ("Naman Dhir",         "Mumbai Indians", "All-rounder", 18.5, 148.0, 9.2, 0.4,  22),
    ("Raj Bawa",           "Mumbai Indians", "All-rounder", 14.0, 128.0, 9.0, 0.5,  15),
    ("Atharva Ankolekar",  "Mumbai Indians", "All-rounder", 12.0, 115.0, 8.5, 0.5,  18),
    ("Mayank Rawat",       "Mumbai Indians", "All-rounder", 10.0, 108.0, 9.0, 0.4,   8),
    ("Jasprit Bumrah",     "Mumbai Indians", "Bowler",       4.5,  62.0, 6.6, 1.2, 148),
    ("Trent Boult",        "Mumbai Indians", "Bowler",       4.5,  62.0, 8.2, 1.0,  95),
    ("Deepak Chahar",      "Mumbai Indians", "Bowler",       9.0,  88.0, 8.1, 0.9,  88),
    ("Shardul Thakur",     "Mumbai Indians", "Bowler",      14.0, 118.0, 9.4, 0.8,  82),
    ("Allah Ghazanfar",    "Mumbai Indians", "Bowler",       4.5,  65.0, 7.6, 0.9,  15),
    ("Ashwani Kumar",      "Mumbai Indians", "Bowler",       3.5,  55.0, 9.3, 0.7,  10),
    ("Mayank Markande",    "Mumbai Indians", "Bowler",       4.0,  62.0, 8.1, 0.8,  30),
    ("Mohammad Izhar",     "Mumbai Indians", "Bowler",       3.0,  50.0, 9.1, 0.6,   5),
    ("Raghu Sharma",       "Mumbai Indians", "Bowler",       3.0,  50.0, 9.0, 0.6,   5),

    # ══════════════════════════════
    # PUNJAB KINGS (Captain: Shreyas Iyer)
    # ══════════════════════════════
    ("Shreyas Iyer",       "Punjab Kings", "Batsman",     32.5, 132.0, 0.0, 0.0, 125),
    ("Priyansh Arya",      "Punjab Kings", "Batsman",     28.5, 175.0, 0.0, 0.0,  20),
    ("Nehal Wadhera",      "Punjab Kings", "Batsman",     23.0, 132.0, 0.0, 0.0,  28),
    ("Shashank Singh",     "Punjab Kings", "Batsman",     26.5, 158.0, 0.0, 0.0,  32),
    ("Musheer Khan",       "Punjab Kings", "Batsman",     20.0, 130.0, 0.0, 0.0,  10),
    ("Harnoor Pannu",      "Punjab Kings", "Batsman",     16.0, 128.0, 0.0, 0.0,   8),
    ("Pyla Avinash",       "Punjab Kings", "Batsman",     14.0, 122.0, 0.0, 0.0,   5),
    ("Mitchell Owen",      "Punjab Kings", "Batsman",     22.0, 162.0, 0.0, 0.0,  10),
    ("Prabsimran Singh",   "Punjab Kings", "WK-Batsman",  24.5, 152.0, 0.0, 0.0,  40),
    ("Vishnu Vinod",       "Punjab Kings", "WK-Batsman",  18.0, 130.0, 0.0, 0.0,  20),
    ("Marcus Stoinis",     "Punjab Kings", "All-rounder", 24.0, 140.0, 9.2, 0.5,  82),
    ("Marco Jansen",       "Punjab Kings", "All-rounder", 14.5, 124.0, 8.9, 0.8,  38),
    ("Cooper Connolly",    "Punjab Kings", "All-rounder", 18.0, 135.0, 9.0, 0.5,  12),
    ("Azmatullah Omarzai", "Punjab Kings", "All-rounder", 20.5, 148.0, 8.8, 0.7,  25),
    ("Harpreet Brar",      "Punjab Kings", "All-rounder", 12.5, 112.0, 8.3, 0.6,  55),
    ("Suryansh Shedge",    "Punjab Kings", "All-rounder", 15.0, 138.0, 9.0, 0.4,  10),
    ("Arshdeep Singh",     "Punjab Kings", "Bowler",       5.5,  74.0, 8.6, 1.0,  75),
    ("Yuzvendra Chahal",   "Punjab Kings", "Bowler",       5.5,  74.0, 7.5, 1.3, 165),
    ("Lockie Ferguson",    "Punjab Kings", "Bowler",       4.0,  60.0, 8.8, 0.9,  35),
    ("Xavier Bartlett",    "Punjab Kings", "Bowler",       4.0,  60.0, 9.2, 0.8,  12),
    ("Ben Dwarshuis",      "Punjab Kings", "Bowler",       4.0,  60.0, 9.0, 0.7,  10),
    ("Vyshak Vijaykumar",  "Punjab Kings", "Bowler",       4.0,  62.0, 9.1, 0.8,  22),
    ("Yash Thakur",        "Punjab Kings", "Bowler",       4.0,  60.0, 9.3, 0.7,  18),
    ("Pravin Dubey",       "Punjab Kings", "Bowler",       4.5,  68.0, 7.8, 0.9,  15),
    ("Vishal Nishad",      "Punjab Kings", "Bowler",       3.0,  50.0, 9.2, 0.6,   5),

    # ══════════════════════════════
    # RAJASTHAN ROYALS (Captain: Riyan Parag)
    # ══════════════════════════════
    ("Riyan Parag",        "Rajasthan Royals", "All-rounder", 28.5, 148.0, 8.9, 0.5,  65),
    ("Yashasvi Jaiswal",   "Rajasthan Royals", "Batsman",     34.5, 165.0, 0.0, 0.0,  55),
    ("Vaibhav Suryavanshi","Rajasthan Royals", "Batsman",     22.0, 170.0, 0.0, 0.0,   8),
    ("Shubham Dubey",      "Rajasthan Royals", "Batsman",     20.0, 135.0, 0.0, 0.0,  18),
    ("Aman Rao",           "Rajasthan Royals", "Batsman",     15.0, 122.0, 0.0, 0.0,   8),
    ("Shimron Hetmyer",    "Rajasthan Royals", "Batsman",     27.5, 158.0, 0.0, 0.0,  68),
    ("Dhruv Jurel",        "Rajasthan Royals", "WK-Batsman",  24.0, 138.0, 0.0, 0.0,  30),
    ("Ravi Singh",         "Rajasthan Royals", "WK-Batsman",  14.0, 120.0, 0.0, 0.0,   8),
    ("Lhuan-dre Pretorius","Rajasthan Royals", "WK-Batsman",  20.0, 142.0, 0.0, 0.0,  10),
    ("Ravindra Jadeja",    "Rajasthan Royals", "All-rounder", 28.5, 128.0, 7.5, 0.9, 245),
    ("Sam Curran",         "Rajasthan Royals", "All-rounder", 18.0, 138.0, 8.6, 0.8,  68),
    ("Donovan Ferreira",   "Rajasthan Royals", "All-rounder", 20.0, 148.0, 9.2, 0.4,  15),
    ("Ravi Bishnoi",       "Rajasthan Royals", "Bowler",       5.0,  72.0, 7.7, 1.1,  62),
    ("Jofra Archer",       "Rajasthan Royals", "Bowler",       5.5,  75.0, 7.8, 1.0,  35),
    ("Adam Milne",         "Rajasthan Royals", "Bowler",       4.0,  60.0, 9.2, 0.8,  20),
    ("Kuldeep Sen",        "Rajasthan Royals", "Bowler",       4.5,  65.0, 9.3, 0.8,  22),
    ("Sushant Mishra",     "Rajasthan Royals", "Bowler",       4.0,  62.0, 8.8, 0.7,  10),
    ("Yash Raj Punja",     "Rajasthan Royals", "Bowler",       3.5,  55.0, 9.0, 0.6,   8),
    ("Vignesh Puthur",     "Rajasthan Royals", "Bowler",       3.5,  55.0, 8.8, 0.7,  10),
    ("Brijesh Sharma",     "Rajasthan Royals", "Bowler",       3.0,  50.0, 9.1, 0.6,   5),
    ("Yudhvir Singh Charak","Rajasthan Royals","Bowler",       4.0,  62.0, 8.5, 0.7,  15),
    ("Kwena Maphaka",      "Rajasthan Royals", "Bowler",       3.5,  55.0, 9.2, 0.8,  10),
    ("Nandre Burger",      "Rajasthan Royals", "Bowler",       3.5,  55.0, 9.0, 0.8,  15),
    ("Tushar Deshpande",   "Rajasthan Royals", "Bowler",       3.5,  58.0, 9.4, 0.8,  32),
    ("Sandeep Sharma",     "Rajasthan Royals", "Bowler",       5.0,  68.0, 8.2, 0.8,  92),

    # ══════════════════════════════
    # ROYAL CHALLENGERS BENGALURU (Captain: Rajat Patidar) — Defending Champions
    # ══════════════════════════════
    ("Rajat Patidar",      "Royal Challengers Bengaluru", "Batsman",     30.5, 142.0, 0.0, 0.0,  65),
    ("Virat Kohli",        "Royal Challengers Bengaluru", "Batsman",     39.5, 133.0, 0.0, 0.0, 252),
    ("Phil Salt",          "Royal Challengers Bengaluru", "WK-Batsman",  32.5, 158.0, 0.0, 0.0,  25),
    ("Devdutt Padikkal",   "Royal Challengers Bengaluru", "Batsman",     27.0, 130.0, 0.0, 0.0,  68),
    ("Jitesh Sharma",      "Royal Challengers Bengaluru", "WK-Batsman",  24.5, 162.0, 0.0, 0.0,  48),
    ("Jordan Cox",         "Royal Challengers Bengaluru", "WK-Batsman",  22.0, 148.0, 0.0, 0.0,  10),
    ("Satvik Deswal",      "Royal Challengers Bengaluru", "WK-Batsman",  14.0, 120.0, 0.0, 0.0,   5),
    ("Tim David",          "Royal Challengers Bengaluru", "All-rounder", 28.5, 170.0, 0.0, 0.0,  50),
    ("Krunal Pandya",      "Royal Challengers Bengaluru", "All-rounder", 18.0, 125.0, 7.8, 0.7,  92),
    ("Venkatesh Iyer",     "Royal Challengers Bengaluru", "All-rounder", 24.5, 138.0, 9.0, 0.5,  62),
    ("Romario Shepherd",   "Royal Challengers Bengaluru", "All-rounder", 20.0, 155.0, 9.1, 0.6,  22),
    ("Jacob Bethell",      "Royal Challengers Bengaluru", "All-rounder", 22.0, 145.0, 8.8, 0.4,  12),
    ("Swapnil Singh",      "Royal Challengers Bengaluru", "All-rounder", 12.0, 112.0, 8.5, 0.5,  18),
    ("Mangesh Yadav",      "Royal Challengers Bengaluru", "All-rounder", 10.0, 100.0, 8.2, 0.6,  10),
    ("Vicky Ostwal",       "Royal Challengers Bengaluru", "All-rounder", 10.0, 105.0, 7.8, 0.8,  20),
    ("Vihaan Malhotra",    "Royal Challengers Bengaluru", "All-rounder",  9.0,  98.0, 8.8, 0.5,   5),
    ("Kanishk Chouhan",    "Royal Challengers Bengaluru", "All-rounder",  8.0,  95.0, 9.0, 0.5,   5),
    ("Josh Hazlewood",     "Royal Challengers Bengaluru", "Bowler",       4.5,  65.0, 7.8, 1.0,  40),
    ("Bhuvneshwar Kumar",  "Royal Challengers Bengaluru", "Bowler",       9.0,  92.0, 7.8, 0.9, 185),
    ("Yash Dayal",         "Royal Challengers Bengaluru", "Bowler",       4.5,  65.0, 9.2, 0.8,  28),
    ("Rasikh Dar",         "Royal Challengers Bengaluru", "Bowler",       4.0,  60.0, 9.0, 0.7,  18),
    ("Nuwan Thushara",     "Royal Challengers Bengaluru", "Bowler",       4.0,  60.0, 8.8, 0.8,  18),
    ("Suyash Sharma",      "Royal Challengers Bengaluru", "Bowler",       4.0,  62.0, 8.0, 0.9,  15),
    ("Abhinandan Singh",   "Royal Challengers Bengaluru", "Bowler",       3.0,  50.0, 9.2, 0.6,   5),
    ("Jacob Duffy",        "Royal Challengers Bengaluru", "Bowler",       4.0,  62.0, 8.9, 0.8,  10),

    # ══════════════════════════════
    # SUNRISERS HYDERABAD (Captain: Pat Cummins)
    # ══════════════════════════════
    ("Pat Cummins",        "Sunrisers Hyderabad", "All-rounder", 18.0, 140.0, 8.7, 1.0,  52),
    ("Travis Head",        "Sunrisers Hyderabad", "Batsman",     38.5, 172.0, 0.0, 0.0,  30),
    ("Abhishek Sharma",    "Sunrisers Hyderabad", "All-rounder", 25.5, 162.0, 8.7, 0.5,  45),
    ("Ishan Kishan",       "Sunrisers Hyderabad", "WK-Batsman",  29.5, 138.0, 0.0, 0.0, 115),
    ("Heinrich Klaasen",   "Sunrisers Hyderabad", "WK-Batsman",  36.0, 162.0, 0.0, 0.0,  42),
    ("Nitish Kumar Reddy", "Sunrisers Hyderabad", "All-rounder", 22.5, 145.0, 9.2, 0.5,  25),
    ("Liam Livingstone",   "Sunrisers Hyderabad", "All-rounder", 30.0, 168.0, 8.2, 0.5,  62),
    ("Kamindu Mendis",     "Sunrisers Hyderabad", "All-rounder", 22.0, 132.0, 8.0, 0.5,  15),
    ("Aniket Verma",       "Sunrisers Hyderabad", "Batsman",     18.0, 138.0, 0.0, 0.0,  10),
    ("R Smaran",           "Sunrisers Hyderabad", "Batsman",     16.0, 128.0, 0.0, 0.0,   8),
    ("Salil Arora",        "Sunrisers Hyderabad", "WK-Batsman",  15.0, 122.0, 0.0, 0.0,  10),
    ("Shivang Kumar",      "Sunrisers Hyderabad", "All-rounder", 12.0, 115.0, 8.8, 0.5,   5),
    ("Krains Fuletra",     "Sunrisers Hyderabad", "All-rounder", 10.0, 105.0, 9.0, 0.5,   5),
    ("Jack Edwards",       "Sunrisers Hyderabad", "All-rounder", 16.0, 130.0, 8.9, 0.6,  15),
    ("Harsh Dubey",        "Sunrisers Hyderabad", "All-rounder", 10.0, 105.0, 8.2, 0.7,  12),
    ("Harshal Patel",      "Sunrisers Hyderabad", "Bowler",       7.0,  82.0, 8.9, 1.1,  85),
    ("Brydon Carse",       "Sunrisers Hyderabad", "Bowler",       5.0,  70.0, 9.0, 0.8,  15),
    ("Jaydev Unadkat",     "Sunrisers Hyderabad", "Bowler",       6.0,  78.0, 8.5, 0.8, 110),
    ("Zeeshan Ansari",     "Sunrisers Hyderabad", "Bowler",       4.0,  62.0, 7.9, 0.8,  12),
    ("Eshan Malinga",      "Sunrisers Hyderabad", "Bowler",       4.0,  60.0, 8.8, 0.8,  10),
    ("Shivam Mavi",        "Sunrisers Hyderabad", "Bowler",       5.5,  75.0, 9.2, 0.8,  45),
    ("Sakib Hussain",      "Sunrisers Hyderabad", "Bowler",       3.5,  55.0, 9.1, 0.6,   5),
    ("Onkar Tarmale",      "Sunrisers Hyderabad", "Bowler",       3.5,  55.0, 9.0, 0.6,   5),
    ("Amit Kumar",         "Sunrisers Hyderabad", "Bowler",       3.0,  50.0, 9.2, 0.6,   5),
    ("Praful Hinge",       "Sunrisers Hyderabad", "Bowler",       3.0,  50.0, 9.1, 0.6,   5),
]

# ─────────────────────────────────────────────
# IPL 2026 VENUES
# ─────────────────────────────────────────────
VENUES = [
    ("Wankhede Stadium",                    "Mumbai",     175.4, 52.3, "Flat batting track",         33108),
    ("M Chinnaswamy Stadium",               "Bengaluru",  185.1, 48.7, "Small ground, high scoring", 38000),
    ("MA Chidambaram Stadium",              "Chennai",    162.3, 57.6, "Spin-friendly",              50000),
    ("Eden Gardens",                        "Kolkata",    168.2, 54.1, "Batting friendly",           68000),
    ("Arun Jaitley Stadium",                "Delhi",      169.8, 51.4, "Balanced pitch",             41842),
    ("Rajiv Gandhi Intl Cricket Stadium",   "Hyderabad",  172.5, 49.8, "Batting track",              55000),
    ("Sawai Mansingh Stadium",              "Jaipur",     165.7, 55.2, "Spin-assist",                30000),
    ("Punjab Cricket Association Stadium",  "Mohali",     171.3, 52.8, "Batting surface",            26950),
    ("Narendra Modi Stadium",               "Ahmedabad",  174.8, 51.6, "Large ground, flat",        132000),
    ("BRSABV Ekana Cricket Stadium",        "Lucknow",    167.5, 53.9, "Balanced",                   50000),
    ("DY Patil Stadium",                    "Navi Mumbai",179.2, 50.1, "Flat batting",               55000),
    ("Brabourne Stadium",                   "Mumbai",     176.5, 51.8, "Batting friendly",           20000),
    ("Maharashtra Cricket Association Stadium","Pune",    178.3, 49.2, "Batting pitch",              37406),
    ("Holkar Cricket Stadium",              "Indore",     183.4, 47.6, "High scoring",               30000),
    ("JSCA International Stadium",          "Ranchi",     161.2, 55.4, "Bowling-friendly",           39000),
    ("Barsapara Cricket Stadium",           "Guwahati",   164.3, 54.0, "Balanced",                   40000),
]


def setup():
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            team TEXT NOT NULL,
            role TEXT NOT NULL,
            batting_avg REAL DEFAULT 0,
            strike_rate REAL DEFAULT 100,
            economy REAL DEFAULT 0,
            wickets_per_match REAL DEFAULT 0,
            matches INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS venues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            avg_first_innings REAL DEFAULT 165,
            bat_first_win_pct REAL DEFAULT 50,
            pitch_type TEXT DEFAULT 'Balanced',
            capacity INTEGER DEFAULT 40000
        )
    """)

    cur.execute("DELETE FROM players")
    cur.execute("DELETE FROM venues")

    cur.executemany("""
        INSERT INTO players (name, team, role, batting_avg, strike_rate, economy, wickets_per_match, matches)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, PLAYERS)

    cur.executemany("""
        INSERT INTO venues (name, city, avg_first_innings, bat_first_win_pct, pitch_type, capacity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, VENUES)

    conn.commit()

    # Print summary
    teams = {}
    for p in PLAYERS:
        teams[p[1]] = teams.get(p[1], 0) + 1

    print(f"\n✅  IPL 2026 database created at:\n    {DB_PATH}\n")
    print(f"   {'─'*40}")
    print(f"   {'Team':<38} Players")
    print(f"   {'─'*40}")
    for team, count in sorted(teams.items()):
        print(f"   {team:<38} {count}")
    print(f"   {'─'*40}")
    print(f"   {'TOTAL':<38} {len(PLAYERS)}")
    print(f"\n   Venues loaded: {len(VENUES)}")
    conn.close()


if __name__ == "__main__":
    setup()
