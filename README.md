# ⚽ FIFA World Cup Dashboard

> An open-source interactive Streamlit dashboard exploring the complete history of the FIFA World Cup — from Uruguay 1930 to USA / Canada / Mexico 2026.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![Data](https://img.shields.io/badge/Data-1930--2026-gold)

---

## 🖥️ Live Sections

| Section | What you get |
|---|---|
| **🏆 Tournament History** | Goals, matches & teams per edition; average goals/match trend; winner filter |
| **🌍 All-Time Teams** | 84 nations ranked by goals, win rate & titles; confederation filter; per-team deep-dive |
| **🥅 Top Scorers** | All-time leaderboard; goals-per-match efficiency; country filter; per-player goals-by-tournament chart |
| **🌟 2026 Highlights** | Award winners; notable records; Mbappé vs Messi career goals comparison |

---

## 🚀 Quick Start

### 1 — Clone the repository

```bash
git clone https://github.com/<your-username>/fifa-world-cup-dashboard.git
cd fifa-world-cup-dashboard
```

### 2 — Create a virtual environment (recommended)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### 4 — Run the app

```bash
streamlit run app.py
```

The dashboard opens automatically at **http://localhost:8501**.

---

## 📁 Project Structure

```
fifa-world-cup-dashboard/
├── app.py                                      # Main Streamlit application
├── requirements.txt                            # Python dependencies
├── LICENSE                                     # MIT License
├── .gitignore
├── fifa_world_cup_tournaments.csv              # 23 World Cup editions (1930–2026)
├── fifa_world_cup_teams_all_time.csv           # 84 participating nations
├── fifa_world_cup_top_scorers_all_time.csv     # All-time top scorers
└── fifa_world_cup_2026_player_performance.csv  # 2026 individual highlights
```

---

## 📊 Data

| File | Rows | Description |
|---|---|---|
| `fifa_world_cup_tournaments.csv` | 23 | One row per World Cup edition: host, winner, goals, top scorer |
| `fifa_world_cup_teams_all_time.csv` | 84 | Wins, losses, goals, titles, confederation for every nation |
| `fifa_world_cup_top_scorers_all_time.csv` | 17 | Career World Cup goals, matches, goals/match per player |
| `fifa_world_cup_2026_player_performance.csv` | 11 | Award winners and notable records from 2026 |

---

## 🛠️ Tech Stack

- **[Streamlit](https://streamlit.io/)** — interactive web UI with zero front-end code
- **[pandas](https://pandas.pydata.org/)** — data loading, filtering and aggregation
- **Python 3.9+**

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

Please open an issue first for major changes so we can discuss the approach.

---

## 📄 License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE) for details.

---

*Made with ❤️ and Streamlit*

# fifa-world-cup-dashboard
