"""
FIFA World Cup Dashboard
Entry-point: streamlit run app.py

An interactive multi-section dashboard exploring FIFA World Cup history
using four datasets: tournaments, teams, top scorers, and 2026 highlights.
"""

import os
import re

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_TOURNAMENTS_CSV = os.path.join(_HERE, "fifa_world_cup_tournaments.csv")
_TEAMS_CSV       = os.path.join(_HERE, "fifa_world_cup_teams_all_time.csv")
_SCORERS_CSV     = os.path.join(_HERE, "fifa_world_cup_top_scorers_all_time.csv")
_PERF_CSV        = os.path.join(_HERE, "fifa_world_cup_2026_player_performance.csv")
_POOL_CSV        = os.path.join(_HERE, "fifa_players_pool.csv")

# ---------------------------------------------------------------------------
# Data loaders (cached)
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Loading data…")
def load_tournaments() -> pd.DataFrame:
    df = pd.read_csv(_TOURNAMENTS_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    df["year"] = df["year"].astype(int)
    return df

@st.cache_data(show_spinner="Loading data…")
def load_teams() -> pd.DataFrame:
    df = pd.read_csv(_TEAMS_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    return df

@st.cache_data(show_spinner="Loading data…")
def load_scorers() -> pd.DataFrame:
    df = pd.read_csv(_SCORERS_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    df["world_cup_goals"] = pd.to_numeric(df["world_cup_goals"], errors="coerce")
    df["matches_played"]  = pd.to_numeric(df["matches_played"],  errors="coerce")
    df["goals_per_match"] = pd.to_numeric(df["goals_per_match"], errors="coerce")
    return df

@st.cache_data(show_spinner="Loading data…")
def load_performance() -> pd.DataFrame:
    df = pd.read_csv(_PERF_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    return df

@st.cache_data(show_spinner="Loading data…")
def load_pool() -> pd.DataFrame:
    df = pd.read_csv(_POOL_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    df["market_value_m"] = pd.to_numeric(df["market_value_m"], errors="coerce")
    df["rating"]         = pd.to_numeric(df["rating"],         errors="coerce")
    df["wc_goals"]       = pd.to_numeric(df["wc_goals"],       errors="coerce").fillna(0)
    # derive era_start / era_end integers for filtering
    df[["era_start", "era_end"]] = df["era"].str.extract(r"(\d{4})-(\d{4})").astype(int)
    return df

# ---------------------------------------------------------------------------
# App config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="FIFA World Cup Dashboard",
    page_icon="⚽",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Shared CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .metric-card {
        background: #f0f4ff;
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
        margin-bottom: 8px;
    }
    .metric-card h2 { margin: 0; font-size: 2rem; color: #1a3a6b; }
    .metric-card p  { margin: 4px 0 0; font-size: 0.85rem; color: #555; }
    .section-title { font-size: 1.4rem; font-weight: 700; color: #1a3a6b; margin-top: 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Load all data upfront
# ---------------------------------------------------------------------------
df_tourn = load_tournaments()
df_teams  = load_teams()
df_scor   = load_scorers()
df_perf   = load_performance()
df_pool   = load_pool()

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/en/thumb/e/e3/2026_FIFA_World_Cup.svg/220px-2026_FIFA_World_Cup.svg.png",
    use_container_width=True,
)
st.sidebar.title("⚽ FIFA World Cup")
st.sidebar.caption("All-Time Statistics Dashboard")

section = st.sidebar.radio(
    "Navigate",
    [
        "🏆 Tournament History",
        "🌍 All-Time Teams",
        "🥅 Top Scorers",
        "🌟 2026 Highlights",
        "⚔️ Player 1v1",
        "🧩 Team Builder",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Data covers all FIFA World Cups from 1930 to 2026 (including the 2026 edition in USA/Canada/Mexico)."
)

# ===========================================================================
# SECTION 1 — Tournament History
# ===========================================================================
if section == "🏆 Tournament History":
    st.title("🏆 FIFA World Cup Tournament History")
    st.caption("Every World Cup from Uruguay 1930 to USA/Canada/Mexico 2026.")

    # --- KPIs ---
    total_goals  = int(df_tourn["total_goals"].sum())
    total_matches = int(df_tourn["matches"].sum())
    total_editions = len(df_tourn)
    most_wins = df_tourn.groupby("winner").size().idxmax()
    most_wins_count = df_tourn.groupby("winner").size().max()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Editions", total_editions)
    k2.metric("Total Matches", f"{total_matches:,}")
    k3.metric("Total Goals", f"{total_goals:,}")
    k4.metric("Most Titles", f"{most_wins} ({most_wins_count})")

    st.divider()

    # --- Goals per tournament bar chart ---
    st.subheader("⚽ Goals Scored Per Tournament")
    chart_df = df_tourn.set_index("year")[["total_goals"]].rename(columns={"total_goals": "Goals"})
    st.bar_chart(chart_df)

    # --- Goals per match line chart ---
    st.subheader("📈 Average Goals Per Match Over Time")
    gpm_df = df_tourn.set_index("year")[["goals_per_match"]].rename(columns={"goals_per_match": "Goals/Match"})
    st.line_chart(gpm_df)

    # --- Teams & Matches growth ---
    st.subheader("📊 Tournament Scale Over Time (Teams & Matches)")
    scale_df = df_tourn.set_index("year")[["teams", "matches"]]
    st.line_chart(scale_df)

    st.divider()

    # --- Full table ---
    st.subheader("📋 All Tournaments")
    display_cols = ["year", "host", "winner", "runner_up", "third_place",
                    "fourth_place", "final_score", "teams", "matches",
                    "total_goals", "top_scorer", "top_scorer_goals", "goals_per_match"]
    st.dataframe(
        df_tourn[display_cols].sort_values("year", ascending=False).reset_index(drop=True),
        use_container_width=True,
        height=500,
    )

    # --- Winner filter ---
    st.subheader("🔍 Filter by Winner")
    winners = sorted(df_tourn["winner"].unique())
    sel_winner = st.selectbox("Select a champion nation", winners)
    filtered = df_tourn[df_tourn["winner"] == sel_winner][display_cols]
    st.dataframe(filtered.reset_index(drop=True), use_container_width=True)

# ===========================================================================
# SECTION 2 — All-Time Teams
# ===========================================================================
elif section == "🌍 All-Time Teams":
    st.title("🌍 FIFA World Cup All-Time Team Rankings")
    st.caption("Historical performance of every nation that has appeared at a World Cup.")

    # --- KPIs ---
    total_nations = len(df_teams)
    total_matches = int(df_teams["played"].sum())
    top_goal_team = df_teams.loc[df_teams["goals_for"].idxmax(), "team"]
    top_goal_total = int(df_teams["goals_for"].max())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Nations", total_nations)
    k2.metric("Total Matches Played", f"{total_matches:,}")
    k3.metric("Most Goals Scored", top_goal_team)
    k4.metric(f"{top_goal_team} Goals", top_goal_total)

    st.divider()

    # --- Confederation filter ---
    confs = ["All"] + sorted(df_teams["confederation"].dropna().unique().tolist())
    sel_conf = st.selectbox("Filter by Confederation", confs)
    view_df = df_teams if sel_conf == "All" else df_teams[df_teams["confederation"] == sel_conf]

    # --- Top 15 by goals bar chart ---
    st.subheader(f"⚽ Top 15 Teams by Goals Scored ({sel_conf})")
    top15 = view_df.nlargest(15, "goals_for")[["team", "goals_for"]].set_index("team")
    st.bar_chart(top15.rename(columns={"goals_for": "Goals Scored"}))

    # --- Win rate scatter proxy (bar) ---
    st.subheader(f"🏅 Top 15 Teams by Win Rate % ({sel_conf})")
    top15_wr = view_df.nlargest(15, "win_rate_pct")[["team", "win_rate_pct"]].set_index("team")
    st.bar_chart(top15_wr.rename(columns={"win_rate_pct": "Win Rate %"}))

    # --- Titles leaderboard ---
    st.subheader("🏆 World Cup Titles")
    title_df = df_teams[df_teams["titles"] > 0][["team", "titles", "runners_up", "third_place", "participations"]].sort_values("titles", ascending=False)
    st.dataframe(title_df.reset_index(drop=True), use_container_width=True)

    st.divider()

    # --- Full table ---
    st.subheader("📋 Full Team Statistics")
    cols_show = ["rank", "team", "confederation", "participations", "played",
                 "won", "drawn", "lost", "goals_for", "goals_against",
                 "goal_difference", "points", "win_rate_pct", "titles"]
    st.dataframe(
        view_df[cols_show].sort_values("rank").reset_index(drop=True),
        use_container_width=True,
        height=500,
    )

    # --- Team deep-dive ---
    st.subheader("🔍 Team Deep-Dive")
    sel_team = st.selectbox("Select a team", sorted(df_teams["team"].tolist()))
    row = df_teams[df_teams["team"] == sel_team].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Participations", int(row["participations"]))
    c2.metric("Matches Played", int(row["played"]))
    c3.metric("Titles 🏆", int(row["titles"]))
    c4.metric("Win Rate", f"{row['win_rate_pct']}%")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Won",  int(row["won"]))
    c6.metric("Drawn", int(row["drawn"]))
    c7.metric("Lost",  int(row["lost"]))
    c8.metric("Goal Diff", int(row["goal_difference"]))

    if pd.notna(row.get("notes")) and str(row["notes"]).strip():
        st.info(f"ℹ️ {row['notes']}")

# ===========================================================================
# SECTION 3 — Top Scorers
# ===========================================================================
elif section == "🥅 Top Scorers":
    st.title("🥅 FIFA World Cup All-Time Top Scorers")
    st.caption("Every player who has found the net at a World Cup, ranked by career goals.")

    # --- KPIs ---
    top_scorer = df_scor.iloc[0]
    total_scorers = len(df_scor)
    avg_gpm = df_scor["goals_per_match"].mean()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("All-Time Top Scorer", top_scorer["player"])
    k2.metric("Goals Record", int(top_scorer["world_cup_goals"]))
    k3.metric("Players in Table", total_scorers)
    k4.metric("Avg Goals/Match", f"{avg_gpm:.2f}")

    st.divider()

    # --- Bar chart top 10 ---
    st.subheader("🏅 Top 10 All-Time Scorers")
    top10 = df_scor.nlargest(10, "world_cup_goals")[["player", "world_cup_goals"]].set_index("player")
    st.bar_chart(top10.rename(columns={"world_cup_goals": "World Cup Goals"}))

    # --- Goals per match (min 5 goals) ---
    st.subheader("⚡ Best Goals-per-Match Ratio (min. 5 goals, min. 3 matches)")
    efficiency = df_scor[
        (df_scor["world_cup_goals"] >= 5) & (df_scor["matches_played"] >= 3)
    ].nlargest(10, "goals_per_match")[["player", "goals_per_match", "world_cup_goals", "matches_played"]].set_index("player")
    st.bar_chart(efficiency[["goals_per_match"]].rename(columns={"goals_per_match": "Goals/Match"}))

    st.divider()

    # --- Country filter ---
    st.subheader("🔍 Filter by Country")
    countries = ["All"] + sorted(df_scor["country"].dropna().unique().tolist())
    sel_country = st.selectbox("Select a country", countries)
    view_sc = df_scor if sel_country == "All" else df_scor[df_scor["country"] == sel_country]

    display_cols = ["rank", "player", "country", "world_cup_goals",
                    "matches_played", "goals_per_match", "tournaments_scored_in"]
    st.dataframe(
        view_sc[display_cols].sort_values("world_cup_goals", ascending=False).reset_index(drop=True),
        use_container_width=True,
        height=500,
    )

    # --- Player deep-dive: goals by tournament breakdown ---
    st.subheader("📊 Player Goals-by-Tournament Breakdown")
    sel_player = st.selectbox("Select a player", df_scor["player"].tolist())
    row = df_scor[df_scor["player"] == sel_player].iloc[0]

    raw = str(row.get("goals_by_tournament", ""))
    parsed = {}
    for entry in re.findall(r"(\d{4}):(\d+)", raw):
        parsed[entry[0]] = int(entry[1])

    if parsed:
        breakdown = pd.DataFrame.from_dict(parsed, orient="index", columns=["Goals"])
        breakdown.index.name = "Year"
        st.bar_chart(breakdown)
        st.caption(
            f"{sel_player} scored **{int(row['world_cup_goals'])} goals** in "
            f"{int(row['tournaments_scored_in'])} tournament(s)."
        )
    else:
        st.info("No tournament breakdown available for this player.")

# ===========================================================================
# SECTION 4 — 2026 Highlights
# ===========================================================================
elif section == "🌟 2026 Highlights":
    st.title("🌟 2026 FIFA World Cup — Player Highlights")
    st.caption("Notable individual performances from the 2026 World Cup in USA / Canada / Mexico.")

    # --- Tournament summary cards ---
    st.subheader("🏆 2026 Tournament at a Glance")
    t2026 = df_tourn[df_tourn["year"] == 2026].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Champion 🥇", t2026["winner"])
    c2.metric("Runner-up 🥈", t2026["runner_up"])
    c3.metric("3rd Place 🥉", t2026["third_place"])
    c4.metric("4th Place", t2026["fourth_place"])

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Teams", int(t2026["teams"]))
    c6.metric("Matches", int(t2026["matches"]))
    c7.metric("Total Goals", int(t2026["total_goals"]))
    c8.metric("Goals/Match", float(t2026["goals_per_match"]))

    st.info(f"🏟️ **Final:** {t2026['winner']} vs {t2026['runner_up']} — {t2026['final_score']}")

    st.divider()

    # --- Award winners ---
    st.subheader("🏅 Award Winners")
    awards = df_perf[df_perf["category"].isin([
        "Golden Boot", "Golden Ball", "Golden Glove", "Best Young Player", "Runner-up for Golden Boot"
    ])]

    for _, row in awards.iterrows():
        with st.container():
            col_a, col_b, col_c = st.columns([2, 1, 4])
            col_a.markdown(f"**{row['player']}** ({row['country']})")
            col_b.markdown(f"`{row['category']}`")
            note_text = str(row.get("note", ""))
            val_text  = str(row.get("value", ""))
            col_c.markdown(note_text if note_text and note_text != "nan" else val_text)

    st.divider()

    # --- Notable records ---
    st.subheader("📈 Notable Records & Performances")
    records = df_perf[~df_perf["category"].isin([
        "Golden Boot", "Golden Ball", "Golden Glove", "Best Young Player", "Runner-up for Golden Boot"
    ])]

    for _, row in records.iterrows():
        metric_val = row["value"] if pd.notna(row["value"]) else "—"
        note_text  = str(row.get("note", ""))
        label = f"{row['category']} — {row['metric']}"
        with st.expander(f"🔹 {row['player']} ({row['country']}) · {label}"):
            st.write(f"**Value:** {metric_val}")
            if note_text and note_text != "nan":
                st.caption(note_text)

    st.divider()

    # --- Goals comparison: Mbappé vs Messi ---
    st.subheader("⚽ All-Time Career Goals: Mbappé vs Messi (by Tournament)")

    def parse_goals(row_data):
        raw = str(row_data.get("goals_by_tournament", ""))
        result = {}
        for entry in re.findall(r"(\d{4}):(\d+)", raw):
            result[int(entry[0])] = int(entry[1])
        return result

    mbappe_row = df_scor[df_scor["player"] == "Kylian Mbappé"].iloc[0]
    messi_row  = df_scor[df_scor["player"] == "Lionel Messi"].iloc[0]

    mb_goals = parse_goals(mbappe_row)
    ms_goals = parse_goals(messi_row)

    all_years = sorted(set(list(mb_goals.keys()) + list(ms_goals.keys())))
    comp_df = pd.DataFrame({
        "Mbappé":  [mb_goals.get(y, 0) for y in all_years],
        "Messi":   [ms_goals.get(y, 0) for y in all_years],
    }, index=[str(y) for y in all_years])

    st.bar_chart(comp_df)
    st.caption(
        f"Mbappé: **{int(mbappe_row['world_cup_goals'])} goals** across {int(mbappe_row['tournaments_scored_in'])} tournaments · "
        f"Messi: **{int(messi_row['world_cup_goals'])} goals** across {int(messi_row['tournaments_scored_in'])} tournaments"
    )

    st.divider()

    # --- Full performance table ---
    st.subheader("📋 Full 2026 Player Performance Table")
    st.dataframe(df_perf, use_container_width=True)

# ===========================================================================
# SECTION 5 — Player 1v1 Probability
# ===========================================================================
elif section == "⚔️ Player 1v1":
    st.title("⚔️ Player 1v1 — Who Would Win?")
    st.caption(
        "Select two World Cup top scorers and see who has the higher probability "
        "of winning a head-to-head duel, based on their historical World Cup statistics."
    )

    # -----------------------------------------------------------------------
    # Build enriched player table (merge scorer stats + country team stats)
    # -----------------------------------------------------------------------
    @st.cache_data(show_spinner=False)
    def build_player_scores(scorers: pd.DataFrame, teams: pd.DataFrame) -> pd.DataFrame:
        """
        Compute a composite performance score for each player.

        Signals (all normalised 0–1 across the player pool):
          • goals_per_match        — finishing / attacking threat  (weight 0.30)
          • world_cup_goals        — career volume                 (weight 0.25)
          • matches_played         — experience under pressure     (weight 0.15)
          • tournaments_scored_in  — big-stage consistency         (weight 0.15)
          • team win_rate_pct      — strength of team behind them  (weight 0.10)
          • team goals_per_match   — quality of attacking system   (weight 0.05)
        """
        df = scorers.copy()

        # Fill missing matches_played with median (Cristiano Ronaldo row)
        df["matches_played"] = df["matches_played"].fillna(df["matches_played"].median())
        df["goals_per_match"] = df["goals_per_match"].fillna(
            df["world_cup_goals"] / df["matches_played"]
        )

        # Map each player's country to their team stats
        team_win  = teams.set_index("team")["win_rate_pct"].to_dict()
        team_gpm  = teams.set_index("team")["goals_per_match"].to_dict()

        # Country name bridge (scorer CSV uses historical country names)
        country_map = {
            "West Germany": "Germany",
            "Brazil": "Brazil",
            "France": "France",
            "Argentina": "Argentina",
            "England": "England",
            "Germany": "Germany",
            "Hungary": "Hungary",
            "Portugal": "Portugal",
            "Poland": "Poland",
            "Peru": "Peru",
        }

        def _team_win(country):
            mapped = country_map.get(country, country)
            return team_win.get(mapped, teams["win_rate_pct"].mean())

        def _team_gpm(country):
            mapped = country_map.get(country, country)
            return team_gpm.get(mapped, teams["goals_per_match"].mean())

        df["team_win_rate"] = df["country"].apply(_team_win)
        df["team_gpm"]      = df["country"].apply(_team_gpm)

        # Normalise each signal to [0, 1]
        def norm(col):
            mn, mx = df[col].min(), df[col].max()
            return (df[col] - mn) / (mx - mn) if mx > mn else pd.Series(0.5, index=df.index)

        df["n_gpm"]      = norm("goals_per_match")
        df["n_goals"]    = norm("world_cup_goals")
        df["n_matches"]  = norm("matches_played")
        df["n_tourn"]    = norm("tournaments_scored_in")
        df["n_team_wr"]  = norm("team_win_rate")
        df["n_team_gpm"] = norm("team_gpm")

        # Weighted composite score
        df["composite"] = (
            0.30 * df["n_gpm"]      +
            0.25 * df["n_goals"]    +
            0.15 * df["n_matches"]  +
            0.15 * df["n_tourn"]    +
            0.10 * df["n_team_wr"]  +
            0.05 * df["n_team_gpm"]
        )
        return df

    enriched = build_player_scores(df_scor, df_teams)
    player_list = enriched["player"].tolist()

    # -----------------------------------------------------------------------
    # Player selectors
    # -----------------------------------------------------------------------
    st.subheader("Select Two Players")
    col_p1, col_vs, col_p2 = st.columns([5, 1, 5])

    with col_p1:
        p1_name = st.selectbox("🔵 Player 1", player_list, index=0, key="duel_p1")
    with col_vs:
        st.markdown("<br><h3 style='text-align:center;color:#888'>VS</h3>", unsafe_allow_html=True)
    with col_p2:
        default_p2 = 1 if player_list[0] != player_list[1] else 0
        p2_name = st.selectbox("🔴 Player 2", player_list, index=default_p2, key="duel_p2")

    if p1_name == p2_name:
        st.warning("⚠️ Please select two different players.")
        st.stop()

    p1 = enriched[enriched["player"] == p1_name].iloc[0]
    p2 = enriched[enriched["player"] == p2_name].iloc[0]

    # -----------------------------------------------------------------------
    # Probability calculation — softmax of composite scores
    # -----------------------------------------------------------------------
    import math

    def softmax_prob(a: float, b: float):
        """Convert two raw scores into win probabilities via softmax."""
        # Scale up to amplify differences
        scale = 10.0
        ea = math.exp(scale * a)
        eb = math.exp(scale * b)
        return ea / (ea + eb), eb / (ea + eb)

    p1_prob, p2_prob = softmax_prob(float(p1["composite"]), float(p2["composite"]))

    # -----------------------------------------------------------------------
    # Result display
    # -----------------------------------------------------------------------
    st.divider()
    st.subheader("🎯 1v1 Result")

    res_l, res_m, res_r = st.columns([4, 2, 4])

    with res_l:
        st.markdown(
            f"<div style='text-align:center'>"
            f"<h2 style='color:#1a3a6b'>{p1_name}</h2>"
            f"<p style='color:#555'>{p1['country']}</p>"
            f"<h1 style='color:#2563eb;font-size:3rem'>{p1_prob:.1%}</h1>"
            f"<p>Win probability</p>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.progress(p1_prob)

    with res_m:
        st.markdown(
            "<div style='text-align:center;padding-top:40px'>"
            "<h3 style='color:#888'>⚔️</h3>"
            "</div>",
            unsafe_allow_html=True,
        )

    with res_r:
        st.markdown(
            f"<div style='text-align:center'>"
            f"<h2 style='color:#7f1d1d'>{p2_name}</h2>"
            f"<p style='color:#555'>{p2['country']}</p>"
            f"<h1 style='color:#dc2626;font-size:3rem'>{p2_prob:.1%}</h1>"
            f"<p>Win probability</p>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.progress(p2_prob)

    winner = p1_name if p1_prob >= p2_prob else p2_name
    winner_prob = max(p1_prob, p2_prob)
    st.success(f"🏆 **{winner}** wins the duel with **{winner_prob:.1%}** probability!")

    # -----------------------------------------------------------------------
    # Side-by-side stat comparison
    # -----------------------------------------------------------------------
    st.divider()
    st.subheader("📊 Head-to-Head Stats Breakdown")

    stat_labels = {
        "world_cup_goals":       "⚽ World Cup Goals",
        "matches_played":        "🎮 Matches Played",
        "goals_per_match":       "📈 Goals per Match",
        "tournaments_scored_in": "🏆 Tournaments Scored In",
        "team_win_rate":         "🌍 Country Win Rate %",
        "composite":             "🧮 Composite Score",
    }

    rows = []
    for col, label in stat_labels.items():
        v1 = round(float(p1[col]), 2)
        v2 = round(float(p2[col]), 2)
        edge = "🔵" if v1 > v2 else ("🔴" if v2 > v1 else "—")
        rows.append({"Stat": label, p1_name: v1, p2_name: v2, "Edge": edge})

    st.dataframe(
        pd.DataFrame(rows).set_index("Stat"),
        use_container_width=True,
    )

    # -----------------------------------------------------------------------
    # Visual radar-style bar comparison
    # -----------------------------------------------------------------------
    st.subheader("📉 Normalised Skill Comparison (0–1 scale)")

    norm_labels = {
        "n_gpm":      "Goals/Match",
        "n_goals":    "Career Goals",
        "n_matches":  "Experience",
        "n_tourn":    "Consistency",
        "n_team_wr":  "Team Strength",
        "n_team_gpm": "Team Attack",
    }

    radar_df = pd.DataFrame(
        {
            p1_name: [round(float(p1[k]), 3) for k in norm_labels],
            p2_name: [round(float(p2[k]), 3) for k in norm_labels],
        },
        index=list(norm_labels.values()),
    )
    st.bar_chart(radar_df)

    # -----------------------------------------------------------------------
    # Model explanation
    # -----------------------------------------------------------------------
    with st.expander("ℹ️ How is this probability calculated?"):
        st.markdown(
            """
            ### Scoring Model

            Each player receives a **composite score** built from six normalised (0–1) signals:

            | Signal | Weight | Description |
            |---|---|---|
            | Goals per match | **30 %** | Finishing threat — how often they scored per game |
            | Career WC goals | **25 %** | Total volume of goals across all tournaments |
            | Matches played | **15 %** | Experience of performing under World Cup pressure |
            | Tournaments scored in | **15 %** | Consistency across multiple editions |
            | Country win rate % | **10 %** | Quality of the team supporting the player |
            | Country goals/match | **5 %** | Attacking system behind the player |

            The two composite scores are then passed through a **softmax function** (temperature = 10)
            to convert them into a head-to-head win probability.  A higher temperature means
            larger score differences translate into more decisive probabilities.

            > ⚠️ This is a **statistical model** based purely on historical World Cup data.
            > It does not account for age, fitness, playing position, or head-to-head records
            > between the two players directly.
            """
        )

# ===========================================================================
# SECTION 6 — Team Builder
# ===========================================================================
elif section == "🧩 Team Builder":
    st.title("🧩 Best XI Team Builder")
    st.caption(
        "Filter by country, season, league and budget — then auto-build the best possible "
        "starting XI (4-3-3) from the matching player pool."
    )

    # -----------------------------------------------------------------------
    # Sidebar / filter panel
    # -----------------------------------------------------------------------
    st.subheader("⚙️ Filters")
    fc1, fc2, fc3 = st.columns(3)
    fc4, fc5 = st.columns(2)

    with fc1:
        all_countries = ["All"] + sorted(df_pool["country"].unique().tolist())
        sel_country = st.selectbox("🌍 Country", all_countries, key="tb_country")

    with fc2:
        all_leagues = ["All"] + sorted(df_pool["league"].unique().tolist())
        sel_league = st.selectbox("🏟️ League", all_leagues, key="tb_league")

    with fc3:
        all_eras = sorted(df_pool["era_start"].unique().tolist())
        min_year = int(min(all_eras))
        max_year = int(df_pool["era_end"].max())
        season_range = st.slider(
            "📅 Season Range",
            min_value=min_year, max_value=max_year,
            value=(min_year, max_year), step=4,
            key="tb_season",
        )

    with fc4:
        budget_enabled = st.checkbox("💰 Apply Budget Constraint", value=False, key="tb_budget_on")

    with fc5:
        budget_m = st.slider(
            "Budget (€M)", min_value=50, max_value=2000,
            value=500, step=50, key="tb_budget",
            disabled=not budget_enabled,
        )

    st.divider()

    # -----------------------------------------------------------------------
    # Apply filters
    # -----------------------------------------------------------------------
    filtered = df_pool.copy()

    if sel_country != "All":
        filtered = filtered[filtered["country"] == sel_country]

    if sel_league != "All":
        filtered = filtered[filtered["league"] == sel_league]

    # Era overlap: player's era overlaps with selected season range
    s_start, s_end = season_range
    filtered = filtered[
        (filtered["era_start"] <= s_end) & (filtered["era_end"] >= s_start)
    ]

    if budget_enabled:
        # Greedy budget: sort by rating desc, pick until budget exhausted
        filtered = filtered.sort_values("rating", ascending=False)
        cum_cost = filtered["market_value_m"].cumsum()
        filtered = filtered[cum_cost <= budget_m]

    # -----------------------------------------------------------------------
    # Build Best XI (4-3-3) — greedy by rating per slot
    # -----------------------------------------------------------------------
    FORMATION = {
        "GK": 1,
        "CB": 2,
        "RB": 1,
        "LB": 1,
        "CM": 3,
        "FW": 3,
    }
    # Position aliases: map broad positions to slots
    POS_ALIASES = {
        "GK": ["GK"],
        "CB": ["CB"],
        "RB": ["RB"],
        "LB": ["LB"],
        "CM": ["CM", "MF"],
        "FW": ["FW"],
    }

    def build_best_xi(pool: pd.DataFrame, formation: dict, aliases: dict):
        """
        Greedy Best XI selector.
        For each positional slot fill with the highest-rated available player
        who matches the position. Returns selected DataFrame + leftover pool.
        """
        remaining = pool.copy().sort_values("rating", ascending=False)
        selected = []
        for slot, count in formation.items():
            eligible_pos = aliases[slot]
            candidates = remaining[remaining["position"].isin(eligible_pos)]
            picks = candidates.head(count)
            selected.append(picks)
            remaining = remaining.drop(picks.index)
        return pd.concat(selected).reset_index(drop=True)

    xi = build_best_xi(filtered, FORMATION, POS_ALIASES)

    # -----------------------------------------------------------------------
    # Result summary
    # -----------------------------------------------------------------------
    if len(xi) < 11:
        missing = 11 - len(xi)
        st.warning(
            f"⚠️ Only **{len(xi)}** players found with the current filters "
            f"(need 11 for a full XI — {missing} slot(s) unfilled). "
            f"Try broadening your filters."
        )
    else:
        st.success(f"✅ Full Best XI assembled from **{len(filtered)}** eligible players!")

    total_cost   = xi["market_value_m"].sum()
    avg_rating   = xi["rating"].mean()
    total_wc_g   = int(xi["wc_goals"].sum())

    km1, km2, km3, km4 = st.columns(4)
    km1.metric("Players Selected", len(xi))
    km2.metric("Squad Avg Rating", f"{avg_rating:.1f}" if len(xi) > 0 else "—")
    km3.metric("Total Market Value", f"€{total_cost:.0f}M")
    km4.metric("Combined WC Goals", total_wc_g)

    st.divider()

    # -----------------------------------------------------------------------
    # Pitch-style visual layout (4-3-3)
    # -----------------------------------------------------------------------
    st.subheader("🟢 Starting XI — 4-3-3 Formation")

    def _player_card(row) -> str:
        return (
            f"<div style='background:#1a3a6b;color:white;border-radius:8px;"
            f"padding:8px 6px;text-align:center;margin:4px;min-width:100px'>"
            f"<div style='font-size:0.75rem;color:#90caf9'>{row['position']}</div>"
            f"<div style='font-weight:700;font-size:0.9rem'>{row['player']}</div>"
            f"<div style='font-size:0.72rem;color:#ffd54f'>{row['country']}</div>"
            f"<div style='font-size:0.72rem;color:#a5d6a7'>⭐ {int(row['rating'])} · €{int(row['market_value_m'])}M</div>"
            f"</div>"
        )

    def _get_slot(xi_df, slot, aliases):
        pos_list = aliases[slot]
        return xi_df[xi_df["position"].isin(pos_list)]

    if len(xi) >= 1:
        # Row: GK
        gk_row = _get_slot(xi, "GK", POS_ALIASES)
        gk_html = "".join(_player_card(r) for _, r in gk_row.iterrows())

        # Row: Defenders (LB, CB×2, RB)
        lb_row = _get_slot(xi, "LB", POS_ALIASES)
        cb_row = _get_slot(xi, "CB", POS_ALIASES)
        rb_row = _get_slot(xi, "RB", POS_ALIASES)
        def_html = (
            "".join(_player_card(r) for _, r in lb_row.iterrows()) +
            "".join(_player_card(r) for _, r in cb_row.iterrows()) +
            "".join(_player_card(r) for _, r in rb_row.iterrows())
        )

        # Row: Midfielders
        cm_row = _get_slot(xi, "CM", POS_ALIASES)
        cm_html = "".join(_player_card(r) for _, r in cm_row.iterrows())

        # Row: Forwards
        fw_row = _get_slot(xi, "FW", POS_ALIASES)
        fw_html = "".join(_player_card(r) for _, r in fw_row.iterrows())

        pitch_html = f"""
        <div style='background:linear-gradient(180deg,#2d6a4f,#1b4332);
                    border-radius:12px;padding:20px;'>
          <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>
            {fw_html}
          </div>
          <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>
            {cm_html}
          </div>
          <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>
            {def_html}
          </div>
          <div style='display:flex;justify-content:center;gap:8px'>
            {gk_html}
          </div>
        </div>
        """
        st.markdown(pitch_html, unsafe_allow_html=True)

    st.divider()

    # -----------------------------------------------------------------------
    # Detailed squad table
    # -----------------------------------------------------------------------
    st.subheader("📋 Selected Squad Details")

    pos_order = {"GK": 0, "LB": 1, "CB": 2, "RB": 3, "CM": 4, "MF": 5, "FW": 6}
    xi_sorted = xi.copy()
    xi_sorted["pos_order"] = xi_sorted["position"].map(pos_order).fillna(9)
    xi_sorted = xi_sorted.sort_values("pos_order").drop(columns="pos_order")

    display_cols = ["position", "player", "country", "club", "league",
                    "era", "wc_goals", "rating", "market_value_m"]
    st.dataframe(
        xi_sorted[display_cols].rename(columns={
            "position": "Pos", "player": "Player", "country": "Country",
            "club": "Club", "league": "League", "era": "Era",
            "wc_goals": "WC Goals", "rating": "Rating", "market_value_m": "Value (€M)",
        }).reset_index(drop=True),
        use_container_width=True,
    )

    # -----------------------------------------------------------------------
    # Rating bar chart
    # -----------------------------------------------------------------------
    st.subheader("⭐ Player Ratings")
    if len(xi_sorted) > 0:
        rating_chart = xi_sorted.set_index("player")[["rating"]].rename(columns={"rating": "Rating"})
        st.bar_chart(rating_chart)

    # -----------------------------------------------------------------------
    # Full eligible pool table
    # -----------------------------------------------------------------------
    with st.expander(f"📂 Full Eligible Pool ({len(filtered)} players)"):
        st.dataframe(
            filtered[display_cols].rename(columns={
                "position": "Pos", "player": "Player", "country": "Country",
                "club": "Club", "league": "League", "era": "Era",
                "wc_goals": "WC Goals", "rating": "Rating", "market_value_m": "Value (€M)",
            }).sort_values("Rating", ascending=False).reset_index(drop=True),
            use_container_width=True,
            height=400,
        )

    # -----------------------------------------------------------------------
    # Explanation
    # -----------------------------------------------------------------------
    with st.expander("ℹ️ How does the Team Builder work?"):
        st.markdown(
            """
            ### Selection Algorithm

            1. **Filters applied** — country, league, season range, and optional budget cap narrow the eligible pool.
            2. **Greedy Best XI** — the formation is **4-3-3** (GK · LB · CB · CB · RB · CM · CM · CM · FW · FW · FW).
               For each positional slot the highest-rated available player is picked.
            3. **Budget mode** — when enabled, players are sorted by rating (best first) and added
               to the squad only while the cumulative market value stays within the cap.

            ### Player Ratings
            Ratings reflect each player's peak World Cup / international ability, derived from:
            - World Cup goal-scoring record
            - Tournament awards (Golden Boot, Golden Ball, etc.)
            - Historical consensus peak ratings

            ### Market Values
            Market values (€M) are approximate **historical peak estimates** based on the player's
            career era — not current transfer market prices.
            """
        )
