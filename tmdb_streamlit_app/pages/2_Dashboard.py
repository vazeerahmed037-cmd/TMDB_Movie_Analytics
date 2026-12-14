import streamlit as st
import pandas as pd
import plotly.express as px
from filters import get_filter_values, load_filtered_movies, get_movie_genres, get_filtered_actor_count, count_genres_represented

st.set_page_config(page_title="Dashboard | TMDB", page_icon="📊", layout="wide")
st.title("📊 TMDB Dashboard")
st.caption("All metrics and charts reflect the selections saved on the Filters page.")

try:
    filters = get_filter_values()
    movies = load_filtered_movies(filters)
    if movies.empty:
        st.warning("No movies match these filters. Open Filters and broaden your selection.")
        st.stop()

    ids = movies["movie_id"].dropna().astype(int).tolist()
    actor_count = get_filtered_actor_count(ids)
    genre_count = count_genres_represented(ids)
    avg_rating = pd.to_numeric(movies["vote_average"], errors="coerce").mean()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total movies", f"{len(movies):,}")
    k2.metric("Genres represented", f"{genre_count:,}")
    k3.metric("Unique actors", f"{actor_count:,}")
    k4.metric("Average rating", f"{avg_rating:.2f}/10" if pd.notna(avg_rating) else "N/A")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Top 10 Movies by Revenue")
        top = movies.dropna(subset=["revenue"]).nlargest(10, "revenue").copy()
        if top.empty:
            st.info("No revenue values are available for this selection.")
        else:
            top["revenue_millions"] = top["revenue"] / 1_000_000
            fig = px.bar(top.sort_values("revenue_millions"), x="revenue_millions", y="title",
                         orientation="h", labels={"revenue_millions": "Revenue (USD millions)", "title": "Movie"},
                         hover_data=["release_year", "vote_average"])
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Genre Distribution")
        genres_df = get_movie_genres(ids)
        if genres_df.empty:
            st.info("No genre mappings were found for this selection.")
        else:
            counts = genres_df["genre_name"].value_counts().rename_axis("genre").reset_index(name="movie_count")
            fig = px.pie(counts, names="genre", values="movie_count", hole=0.48)
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Budget vs Revenue")
    scatter = movies.copy()
    scatter["budget"] = pd.to_numeric(scatter["budget"], errors="coerce")
    scatter["revenue"] = pd.to_numeric(scatter["revenue"], errors="coerce")
    scatter = scatter[(scatter["budget"] > 0) & (scatter["revenue"] > 0)]
    if scatter.empty:
        st.info("No positive budget/revenue pairs are available for this selection.")
    else:
        fig = px.scatter(scatter, x="budget", y="revenue", hover_name="title",
                         color="vote_average", size="popularity",
                         hover_data=["release_year", "original_language"],
                         labels={"budget": "Budget (USD)", "revenue": "Revenue (USD)", "vote_average": "Rating"})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("💡 Selection Insight")
    genres_df = get_movie_genres(ids)
    revenue_by_genre = genres_df.merge(movies[["movie_id", "revenue"]], on="movie_id", how="left")
    revenue_by_genre["revenue"] = pd.to_numeric(revenue_by_genre["revenue"], errors="coerce")
    revenue_by_genre = revenue_by_genre.dropna(subset=["revenue"])
    if not revenue_by_genre.empty:
        revenue_sum = revenue_by_genre.groupby("genre_name")["revenue"].sum().sort_values(ascending=False)
        best_genre = revenue_sum.index[0]
        st.success(
            f"Your current selection contains **{len(movies):,} movies** with an average rating of "
            f"**{avg_rating:.2f}/10**. **{best_genre}** has the highest combined revenue in this selection."
        )
    else:
        st.info(f"Your current selection contains {len(movies):,} movies. Revenue-based genre insight is unavailable.")
except Exception as exc:
    st.error("Dashboard could not load. Check the database connection and table/column names.")
    st.exception(exc)
