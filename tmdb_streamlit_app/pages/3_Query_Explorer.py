import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text
from db_connection import get_engine
from filters import get_filter_values, load_filtered_movies, get_movie_genres

st.set_page_config(page_title="Query Explorer | TMDB", page_icon="🔎", layout="wide")
st.title("🔎 Query Explorer")
st.caption("Saved queries run against your PostgreSQL database and use the same movie filters.")

SAVED_QUERIES = {
    "Top rated movies": """
        SELECT movie_id, title, release_year, vote_average, vote_count, revenue
        FROM filtered_movies
        ORDER BY vote_average DESC NULLS LAST, vote_count DESC NULLS LAST
        LIMIT 20
    """,
    "Highest revenue movies": """
        SELECT movie_id, title, release_year, budget, revenue, vote_average
        FROM filtered_movies
        ORDER BY revenue DESC NULLS LAST
        LIMIT 20
    """,
    "Movies by release year": """
        SELECT release_year, COUNT(*) AS movie_count,
               ROUND(AVG(vote_average)::numeric, 2) AS average_rating,
               SUM(revenue) AS total_revenue
        FROM filtered_movies
        WHERE release_year IS NOT NULL
        GROUP BY release_year
        ORDER BY release_year
    """,
    "Language summary": """
        SELECT original_language, COUNT(*) AS movie_count,
               ROUND(AVG(vote_average)::numeric, 2) AS average_rating
        FROM filtered_movies
        GROUP BY original_language
        ORDER BY movie_count DESC
        LIMIT 20
    """,
    "Genre summary": "__GENRE_SUMMARY__",
}

choice = st.selectbox("Choose a saved query", list(SAVED_QUERIES.keys()))
if st.button("Run query", type="primary"):
    st.session_state["query_explorer_last_query"] = choice

choice = st.session_state.get("query_explorer_last_query", choice)
try:
    filters = get_filter_values()
    movies = load_filtered_movies(filters)
    if movies.empty:
        st.warning("No movies match the current filters.")
        st.stop()

    query = SAVED_QUERIES[choice]
    if query == "__GENRE_SUMMARY__":
        genre_rows = get_movie_genres(movies["movie_id"].astype(int).tolist())
        result = genre_rows.merge(movies[["movie_id", "vote_average", "revenue"]], on="movie_id", how="left")
        result = result.groupby("genre_name", as_index=False).agg(
            movie_count=("movie_id", "nunique"),
            average_rating=("vote_average", "mean"),
            total_revenue=("revenue", "sum"),
        ).sort_values("movie_count", ascending=False)
        result = result.rename(columns={"genre_name": "genre"})
    else:
        result = movies.copy()
        result["release_year"] = pd.to_numeric(result["release_year"], errors="coerce")
        with get_engine().connect() as conn:
            conn.execute(text("DROP TABLE IF EXISTS pg_temp.filtered_movies"))
            conn.execute(text("""
                CREATE TEMP TABLE filtered_movies (
                    movie_id BIGINT, title TEXT, release_year INTEGER, release_date DATE,
                    vote_average DOUBLE PRECISION, vote_count BIGINT, popularity DOUBLE PRECISION,
                    budget DOUBLE PRECISION, revenue DOUBLE PRECISION, original_language TEXT
                ) ON COMMIT PRESERVE ROWS
            """))
            conn.execute(text("""
                INSERT INTO filtered_movies
                (movie_id, title, release_year, release_date, vote_average, vote_count,
                 popularity, budget, revenue, original_language)
                VALUES (:movie_id, :title, :release_year, :release_date, :vote_average,
                        :vote_count, :popularity, :budget, :revenue, :original_language)
            """), result.where(pd.notna(result), None).to_dict("records"))
            # Keep the temp table and query in the same transaction/connection.
            result = pd.read_sql_query(text(query), conn)

    st.subheader("Results")
    st.dataframe(result, use_container_width=True, hide_index=True)
    if not result.empty:
        numeric_cols = result.select_dtypes(include="number").columns.tolist()
        text_cols = result.select_dtypes(exclude="number").columns.tolist()
        if numeric_cols:
            x_col = text_cols[0] if text_cols else result.columns[0]
            y_col = numeric_cols[0]
            if x_col != y_col:
                chart_df = result.head(30)
                fig = px.bar(chart_df, x=x_col, y=y_col, title=f"{y_col.replace('_', ' ').title()} by {x_col.replace('_', ' ').title()}")
                st.plotly_chart(fig, use_container_width=True)

        st.subheader("💡 Query Insight")
        if "title" in result.columns and "revenue" in result.columns:
            valid = result.dropna(subset=["revenue"])
            if not valid.empty:
                row = valid.sort_values("revenue", ascending=False).iloc[0]
                st.info(f"**{row['title']}** has the highest revenue among the displayed results.")
            else:
                st.info(f"The query returned {len(result):,} rows; revenue is missing for these results.")
        elif "movie_count" in result.columns and not result.empty:
            row = result.iloc[0]
            label = row.get("genre", row.get("original_language", row.get("release_year", "Top category")))
            st.info(f"The leading result is **{label}** with **{int(row['movie_count']):,} movies**.")
        elif "vote_average" in result.columns:
            avg = pd.to_numeric(result["vote_average"], errors="coerce").mean()
            st.info(f"The displayed results contain {len(result):,} rows, with an average rating of {avg:.2f}/10.")
        else:
            st.info(f"The query returned {len(result):,} rows under the current filter selection.")
except Exception as exc:
    st.error("The selected query could not be completed. Verify the database connection and schema.")
    st.exception(exc)
