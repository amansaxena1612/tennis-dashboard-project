import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

st.set_page_config(page_title="Tennis Dashboard", layout="wide")

engine = create_engine("mysql+pymysql://tennis_user:tennis123@localhost:3306/tennis")

query = """
SELECT
    c.competitor_id,
    c.name,
    c.country,
    c.country_code,
    c.abbreviation,
    r.player_rank,
    r.movement,
    r.points,
    r.competitions_played
FROM competitor_rankings r
JOIN competitors c
    ON r.competitor_id = c.competitor_id
"""

df = pd.read_sql(query, engine)

st.title("🎾 Tennis Dashboard")

# Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Players", int(df["competitor_id"].nunique()))
col2.metric("Countries", int(df["country"].nunique()))
col3.metric("Highest Points", int(df["points"].max()))

st.markdown("## Filters")

col1, col2, col3, col4 = st.columns(4)

search_name = col1.text_input("Search Competitor")
country = col2.selectbox("Select Country", ["All"] + sorted(df["country"].dropna().unique().tolist()))
rank_range = col3.slider("Rank Range", 1, 500, (1, 50))
points_threshold = col4.number_input("Minimum Points", min_value=0, value=0, step=100)

filtered = df.copy()

if search_name:
    filtered = filtered[filtered["name"].str.contains(search_name, case=False, na=False)]

if country != "All":
    filtered = filtered[filtered["country"] == country]

filtered = filtered[
    (filtered["player_rank"] >= rank_range[0]) &
    (filtered["player_rank"] <= rank_range[1]) &
    (filtered["points"] >= points_threshold)
]

st.markdown("## Filtered Competitors")
st.dataframe(
    filtered.sort_values("player_rank")[
        ["name", "country", "player_rank", "movement", "points", "competitions_played"]
    ],
    use_container_width=True
)

st.markdown("## Competitor Details Viewer")
selected_name = st.selectbox(
    "Select Competitor for Details",
    ["Select"] + sorted(df["name"].dropna().unique().tolist())
)

if selected_name != "Select":
    details = df[df["name"] == selected_name].iloc[0]

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Rank", int(details["player_rank"]))
    d2.metric("Movement", int(details["movement"]))
    d3.metric("Points", int(details["points"]))
    d4.metric("Competitions Played", int(details["competitions_played"]))

    st.write("**Country:**", details["country"])
    st.write("**Country Code:**", details["country_code"])
    st.write("**Abbreviation:**", details["abbreviation"])

st.markdown("## Country-Wise Analysis")
country_summary = (
    df.groupby("country", as_index=False)
      .agg(
          total_competitors=("competitor_id", "nunique"),
          average_points=("points", "mean")
      )
      .sort_values("total_competitors", ascending=False)
)

country_summary["average_points"] = country_summary["average_points"].round(2)

st.dataframe(country_summary, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("## Top Ranked Competitors")
    top_ranked = df.sort_values("player_rank").head(10)
    st.dataframe(
        top_ranked[["name", "country", "player_rank", "points"]],
        use_container_width=True
    )

with col2:
    st.markdown("## Highest Points Leaderboard")
    top_points = df.sort_values("points", ascending=False).head(10)
    st.dataframe(
        top_points[["name", "country", "points", "player_rank"]],
        use_container_width=True
    )