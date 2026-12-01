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
_SQUADS_CSV      = os.path.join(_HERE, "fifa_world_cup_2026_squads.csv")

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

@st.cache_data(show_spinner="Loading data…")
def load_squads() -> pd.DataFrame:
    df = pd.read_csv(_SQUADS_CSV)
    df.columns = df.columns.str.strip().str.lstrip("\ufeff")
    # Normalise position to short codes used by Team Builder
    pos_map = {
        "Goalkeeper": "GK",
        "Defender":   "CB",   # all defenders default to CB; LB/RB handled by count logic
        "Midfielder": "MF",
        "Forward":    "FW",
    }
    df["pos_short"] = df["position"].map(pos_map).fillna("MF")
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
df_tourn  = load_tournaments()
df_teams  = load_teams()
df_scor   = load_scorers()
df_perf   = load_performance()
df_pool   = load_pool()
df_squads = load_squads()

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
        "🗂️ 2026 Squads",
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
# SECTION 6 — 2026 Squads Explorer
# ===========================================================================
elif section == "🗂️ 2026 Squads":
    st.title("🗂️ 2026 FIFA World Cup — Full Squad Explorer")
    st.caption(f"Browse all {len(df_squads):,} players from the 48 nations at the 2026 World Cup.")

    # --- KPIs ---
    total_teams  = df_squads["team"].nunique()
    total_confs  = df_squads["confederation"].nunique()
    gk_count     = (df_squads["position"] == "Goalkeeper").sum()
    fw_count     = (df_squads["position"] == "Forward").sum()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Players", f"{len(df_squads):,}")
    k2.metric("Nations", total_teams)
    k3.metric("Goalkeepers", gk_count)
    k4.metric("Forwards", fw_count)

    st.divider()

    # --- Players per confederation bar chart ---
    st.subheader("🌐 Players by Confederation")
    conf_counts = df_squads.groupby("confederation").size().reset_index(name="Players").set_index("confederation")
    st.bar_chart(conf_counts)

    # --- Players per position donut proxy (bar) ---
    st.subheader("📊 Players by Position")
    pos_counts = df_squads.groupby("position").size().reset_index(name="Count").set_index("position")
    st.bar_chart(pos_counts)

    st.divider()

    # --- Filters ---
    st.subheader("🔍 Browse Squads")
    sf1, sf2, sf3 = st.columns(3)

    with sf1:
        conf_opts = ["All"] + sorted(df_squads["confederation"].unique().tolist())
        sel_conf_sq = st.selectbox("Confederation", conf_opts, key="sq_conf")

    conf_filtered = df_squads if sel_conf_sq == "All" else df_squads[df_squads["confederation"] == sel_conf_sq]

    with sf2:
        team_opts = ["All"] + sorted(conf_filtered["team"].unique().tolist())
        sel_team_sq = st.selectbox("Team", team_opts, key="sq_team")

    team_filtered = conf_filtered if sel_team_sq == "All" else conf_filtered[conf_filtered["team"] == sel_team_sq]

    with sf3:
        pos_opts = ["All"] + sorted(df_squads["position"].unique().tolist())
        sel_pos_sq = st.selectbox("Position", pos_opts, key="sq_pos")

    pos_filtered = team_filtered if sel_pos_sq == "All" else team_filtered[team_filtered["position"] == sel_pos_sq]

    st.caption(f"Showing **{len(pos_filtered)}** players")
    st.dataframe(
        pos_filtered[["team", "confederation", "position", "player"]]
        .sort_values(["team", "position", "player"])
        .reset_index(drop=True),
        use_container_width=True,
        height=500,
    )

    # --- Squad size per team ---
    if sel_team_sq == "All":
        st.divider()
        st.subheader("📋 Squad Size by Team")
        squad_sizes = (
            df_squads.groupby(["team", "confederation"])
            .size()
            .reset_index(name="Players")
            .sort_values("Players", ascending=False)
        )
        st.dataframe(squad_sizes.reset_index(drop=True), use_container_width=True, height=400)
    else:
        # Show selected team's squad broken down by position
        st.divider()
        st.subheader(f"📋 {sel_team_sq} Full Squad")
        for pos in ["Goalkeeper", "Defender", "Midfielder", "Forward"]:
            group = pos_filtered[pos_filtered["position"] == pos] if sel_pos_sq == "All" else pos_filtered
            group = team_filtered[team_filtered["position"] == pos]
            if not group.empty:
                st.markdown(f"**{pos}s ({len(group)})**")
                cols = st.columns(min(len(group), 4))
                for i, (_, row) in enumerate(group.iterrows()):
                    cols[i % 4].markdown(
                        f"<div style='background:#f0f4ff;border-radius:6px;padding:6px 10px;"
                        f"margin:2px;font-size:0.85rem'>⚽ {row['player']}</div>",
                        unsafe_allow_html=True,
                    )


elif section == "🧩 Team Builder":
    st.title("🧩 Best XI Team Builder")
    st.caption(
        "Build the best possible starting XI (4-3-3) from either the **2026 World Cup squads** "
        "(1,246 real players) or the **all-time legends pool**. Filter by country, confederation, "
        "league, season and optional budget."
    )

    # -----------------------------------------------------------------------
    # Data source toggle
    # -----------------------------------------------------------------------
    src = st.radio(
        "📂 Player Pool",
        ["🌍 2026 World Cup Squads (Real players)", "🏅 All-Time Legends Pool"],
        horizontal=True,
        key="tb_source",
    )
    use_squads = src.startswith("🌍")

    st.divider()

    # -----------------------------------------------------------------------
    # Build unified working pool depending on source
    # -----------------------------------------------------------------------
    if use_squads:
        # From squads CSV: assign a uniform rating based on position group
        # so the greedy selector still works (best available per slot)
        # Rating proxy: GK=80, Defender=78, Midfielder=79, Forward=81
        # Boost known award-winning players from df_perf
        award_players = df_perf["player"].str.strip().tolist()
        sq = df_squads.copy()
        base_rating = {"Goalkeeper": 80, "Defender": 78, "Midfielder": 79, "Forward": 81}
        sq["rating"] = sq["position"].map(base_rating).fillna(79)
        # Give award winners a +8 boost so they appear in best XI
        sq["rating"] = sq.apply(
            lambda r: r["rating"] + 8 if r["player"] in award_players else r["rating"],
            axis=1,
        )
        # Join WC goals from df_scor where names match
        scorer_map = df_scor.set_index("player")["world_cup_goals"].to_dict()
        sq["wc_goals"] = sq["player"].map(scorer_map).fillna(0)
        # Synthetic market values based on rating
        sq["market_value_m"] = (sq["rating"] - 70) * 5
        sq["club"]    = "—"
        sq["league"]  = sq["confederation"]
        sq["era"]     = "2026"
        sq["era_start"] = 2026
        sq["era_end"]   = 2026
        # Rename position column to short code for the formation selector
        sq["position"] = sq["pos_short"]
        working_pool = sq
    else:
        working_pool = df_pool.copy()

    # -----------------------------------------------------------------------
    # Filters
    # -----------------------------------------------------------------------
    st.subheader("⚙️ Filters")
    fc1, fc2, fc3 = st.columns(3)

    with fc1:
        country_col = "team" if use_squads else "country"
        all_countries = ["All"] + sorted(working_pool[country_col].unique().tolist())
        sel_country = st.selectbox("🌍 Country / Team", all_countries, key="tb_country")

    with fc2:
        if use_squads:
            conf_opts = ["All"] + sorted(working_pool["confederation"].unique().tolist())
            sel_conf = st.selectbox("🗺️ Confederation", conf_opts, key="tb_conf")
        else:
            all_leagues = ["All"] + sorted(working_pool["league"].unique().tolist())
            sel_league  = st.selectbox("🏟️ League", all_leagues, key="tb_league")

    with fc3:
        if not use_squads:
            all_eras = sorted(working_pool["era_start"].unique().tolist())
            min_year = int(min(all_eras))
            max_year = int(working_pool["era_end"].max())
            season_range = st.slider(
                "📅 Season Range", min_value=min_year, max_value=max_year,
                value=(min_year, max_year), step=4, key="tb_season",
            )

    fc4, fc5 = st.columns(2)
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
    filtered = working_pool.copy()

    if use_squads:
        if sel_country != "All":
            filtered = filtered[filtered["team"] == sel_country]
        if sel_conf != "All":
            filtered = filtered[filtered["confederation"] == sel_conf]
    else:
        if sel_country != "All":
            filtered = filtered[filtered["country"] == sel_country]
        if sel_league != "All":
            filtered = filtered[filtered["league"] == sel_league]
        s_start, s_end = season_range
        filtered = filtered[
            (filtered["era_start"] <= s_end) & (filtered["era_end"] >= s_start)
        ]

    if budget_enabled:
        filtered = filtered.sort_values("rating", ascending=False)
        cum_cost  = filtered["market_value_m"].cumsum()
        filtered  = filtered[cum_cost <= budget_m]

    # -----------------------------------------------------------------------
    # Build Best XI (4-3-3) — greedy by rating per slot
    # -----------------------------------------------------------------------
    # For 2026 squads all defenders are stored as "CB".
    # With 48 teams × ~8 defenders we always have enough to fill CB/RB/LB.
    FORMATION = {"GK": 1, "CB": 2, "RB": 1, "LB": 1, "CM": 3, "FW": 3}
    POS_ALIASES = {
        "GK": ["GK"],
        "CB": ["CB"],
        "RB": ["RB", "CB"],   # fall back to CB if no dedicated RB
        "LB": ["LB", "CB"],   # fall back to CB if no dedicated LB
        "CM": ["CM", "MF"],
        "FW": ["FW"],
    }

    def build_best_xi(pool: pd.DataFrame, formation: dict, aliases: dict):
        remaining = pool.copy().sort_values("rating", ascending=False)
        selected  = []
        for slot, count in formation.items():
            ep    = aliases[slot]
            picks = remaining[remaining["position"].isin(ep)].head(count)
            selected.append(picks)
            remaining = remaining.drop(picks.index)
        if selected:
            return pd.concat(selected).reset_index(drop=True)
        return pd.DataFrame()

    xi = build_best_xi(filtered, FORMATION, POS_ALIASES)

    # -----------------------------------------------------------------------
    # Result summary
    # -----------------------------------------------------------------------
    if len(xi) < 11:
        missing = 11 - len(xi)
        st.warning(
            f"⚠️ Only **{len(xi)}** players found with the current filters "
            f"(need 11 — {missing} slot(s) unfilled). Try broadening filters."
        )
    else:
        st.success(f"✅ Full Best XI assembled from **{len(filtered)}** eligible players!")

    total_cost = xi["market_value_m"].sum() if len(xi) > 0 else 0
    avg_rating = xi["rating"].mean()        if len(xi) > 0 else 0
    total_wc_g = int(xi["wc_goals"].sum())  if len(xi) > 0 else 0
    source_lbl = "2026 Squads" if use_squads else "Legends Pool"

    km1, km2, km3, km4 = st.columns(4)
    km1.metric("Players Selected", len(xi))
    km2.metric("Avg Rating", f"{avg_rating:.1f}" if avg_rating else "—")
    km3.metric("Est. Squad Value", f"€{total_cost:.0f}M")
    km4.metric("Combined WC Goals", total_wc_g)

    st.divider()

    # -----------------------------------------------------------------------
    # Pitch-style visual layout (4-3-3)
    # -----------------------------------------------------------------------
    st.subheader("🟢 Starting XI — 4-3-3 Formation")

    def _player_card(row) -> str:
        # Show team name for squads, country for legends
        sub = row.get("team", row.get("country", ""))
        rating_val = int(row["rating"]) if pd.notna(row.get("rating")) else "—"
        val_m      = int(row["market_value_m"]) if pd.notna(row.get("market_value_m")) else "—"
        return (
            f"<div style='background:#1a3a6b;color:white;border-radius:8px;"
            f"padding:8px 6px;text-align:center;margin:4px;min-width:110px'>"
            f"<div style='font-size:0.72rem;color:#90caf9'>{row['position']}</div>"
            f"<div style='font-weight:700;font-size:0.88rem'>{row['player']}</div>"
            f"<div style='font-size:0.70rem;color:#ffd54f'>{sub}</div>"
            f"<div style='font-size:0.70rem;color:#a5d6a7'>⭐ {rating_val} · €{val_m}M</div>"
            f"</div>"
        )

    def _get_slot(xi_df, slot, aliases):
        return xi_df[xi_df["position"].isin(aliases[slot])]

    if len(xi) >= 1:
        gk_row  = _get_slot(xi, "GK", POS_ALIASES)
        lb_row  = xi[xi["position"] == "LB"]
        cb_row  = xi[xi["position"] == "CB"]
        rb_row  = xi[xi["position"] == "RB"]
        # For squads mode defenders all show as CB; split them positionally
        if use_squads and len(lb_row) == 0 and len(cb_row) >= 4:
            lb_row = cb_row.iloc[[0]]
            rb_row = cb_row.iloc[[3]]
            cb_row = cb_row.iloc[1:3]

        cm_row  = _get_slot(xi, "CM", POS_ALIASES)
        fw_row  = _get_slot(xi, "FW", POS_ALIASES)

        gk_html  = "".join(_player_card(r) for _, r in gk_row.iterrows())
        def_html = (
            "".join(_player_card(r) for _, r in lb_row.iterrows()) +
            "".join(_player_card(r) for _, r in cb_row.iterrows()) +
            "".join(_player_card(r) for _, r in rb_row.iterrows())
        )
        cm_html  = "".join(_player_card(r) for _, r in cm_row.iterrows())
        fw_html  = "".join(_player_card(r) for _, r in fw_row.iterrows())

        st.markdown(
            f"""
            <div style='background:linear-gradient(180deg,#2d6a4f,#1b4332);
                        border-radius:12px;padding:20px;'>
              <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>{fw_html}</div>
              <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>{cm_html}</div>
              <div style='display:flex;justify-content:center;gap:8px;margin-bottom:16px'>{def_html}</div>
              <div style='display:flex;justify-content:center;gap:8px'>{gk_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    # -----------------------------------------------------------------------
    # Detailed squad table
    # -----------------------------------------------------------------------
    st.subheader("📋 Selected Squad Details")

    pos_order = {"GK": 0, "LB": 1, "CB": 2, "RB": 3, "CM": 4, "MF": 5, "FW": 6}
    xi_sorted = xi.copy() if len(xi) > 0 else pd.DataFrame()

    if len(xi_sorted) > 0:
        xi_sorted["pos_order"] = xi_sorted["position"].map(pos_order).fillna(9)
        xi_sorted = xi_sorted.sort_values("pos_order").drop(columns="pos_order")

        if use_squads:
            disp = xi_sorted[["position", "player", "team", "confederation",
                               "wc_goals", "rating", "market_value_m"]].rename(columns={
                "position": "Pos", "player": "Player", "team": "Country",
                "confederation": "Conf", "wc_goals": "WC Goals",
                "rating": "Rating", "market_value_m": "Est. Value (€M)",
            })
        else:
            disp = xi_sorted[["position", "player", "country", "club", "league",
                               "era", "wc_goals", "rating", "market_value_m"]].rename(columns={
                "position": "Pos", "player": "Player", "country": "Country",
                "club": "Club", "league": "League", "era": "Era",
                "wc_goals": "WC Goals", "rating": "Rating", "market_value_m": "Value (€M)",
            })

        st.dataframe(disp.reset_index(drop=True), use_container_width=True)

        st.subheader("⭐ Player Ratings")
        st.bar_chart(xi_sorted.set_index("player")[["rating"]].rename(columns={"rating": "Rating"}))

    # -----------------------------------------------------------------------
    # Full eligible pool expander
    # -----------------------------------------------------------------------
    with st.expander(f"📂 Full Eligible Pool ({len(filtered)} players)"):
        if use_squads:
            pool_disp = filtered[["player", "team", "confederation", "position",
                                   "wc_goals", "rating", "market_value_m"]].rename(columns={
                "player": "Player", "team": "Country", "confederation": "Conf",
                "position": "Pos", "wc_goals": "WC Goals",
                "rating": "Rating", "market_value_m": "Est. Value (€M)",
            })
        else:
            pool_disp = filtered[["player", "country", "club", "league",
                                   "era", "wc_goals", "rating", "market_value_m"]].rename(columns={
                "player": "Player", "country": "Country",
                "club": "Club", "league": "League", "era": "Era",
                "wc_goals": "WC Goals", "rating": "Rating", "market_value_m": "Value (€M)",
            })
        st.dataframe(
            pool_disp.sort_values("Rating", ascending=False).reset_index(drop=True),
            use_container_width=True, height=400,
        )

    # -----------------------------------------------------------------------
    # Explanation
    # -----------------------------------------------------------------------
    with st.expander("ℹ️ How does the Team Builder work?"):
        st.markdown(
            """
            ### Selection Algorithm

            1. **Choose your pool** — pick between the real 2026 World Cup squads (1,246 players across 48 nations)
               or the hand-curated all-time legends pool (82 historical greats).
            2. **Apply filters** — country/team, confederation or league, season range (legends only), and an optional budget cap.
            3. **Greedy Best XI** — formation **4-3-3** (GK · LB · CB · CB · RB · CM · CM · CM · FW · FW · FW).
               Highest-rated available player fills each slot in turn.
            4. **Budget mode** — sorts by rating desc and includes players while cumulative cost ≤ cap.

            ### Ratings in 2026 Squads mode
            | Position | Base rating | Notes |
            |---|---|---|
            | Goalkeeper | 80 | +8 for award winners (Golden Glove etc.) |
            | Defender | 78 | +8 for award winners |
            | Midfielder | 79 | +8 for award winners |
            | Forward | 81 | +8 for award winners (Golden Boot etc.) |

            ### Market Values
            In squads mode, values are estimated as `(rating − 70) × 5 €M`.
            In legends mode, values are approximate historical peak estimates.
            """
        )
