import re
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import text
from db_connection import get_db_engine
from filters import get_filter_values, movie_filter_sql

st.set_page_config(page_title="Query Explorer | TMDB", page_icon="💻", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#080d18,#111827 60%,#171124);color:#f8fafc}
.block-container{padding-top:1.5rem;max-width:1500px}
.query-hero{padding:22px 26px;border-radius:18px;background:linear-gradient(110deg,#202b40,#171124);border:1px solid #354158}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="query-hero"><div style="color:#F5C518;font-weight:800;letter-spacing:2px">SQL INTELLIGENCE LAB</div><h1>💻 Query Explorer</h1><p style="color:#c4cede">Run read-only analysis, inspect results, and export data safely.</p></div>', unsafe_allow_html=True)
st.write("")

SAVED = {
    "Top 10 movies by rating (minimum 100 votes)": """
SELECT movie_id, title, release_date, vote_average, vote_count, popularity
FROM public.movies
WHERE COALESCE(vote_count, 0) >= 100
ORDER BY vote_average DESC, vote_count DESC
LIMIT 10
""",
    "Top 10 movies by revenue (positive values only)": """
SELECT movie_id, title, release_date, budget, revenue, vote_average
FROM public.movies
WHERE COALESCE(revenue, 0) > 0
ORDER BY revenue DESC
LIMIT 10
""",
    "Movie counts by release year": """
SELECT EXTRACT(YEAR FROM release_date::date)::int AS release_year,
       COUNT(*) AS movie_count,
       ROUND(AVG(vote_average)::numeric, 2) AS average_rating
FROM public.movies
WHERE release_date IS NOT NULL
GROUP BY release_year
ORDER BY release_year
""",
    "Genre counts": """
SELECT g.genre_name, COUNT(DISTINCT mg.movie_id) AS movie_count
FROM public.genres g
JOIN public.movie_genres mg ON mg.genre_id = g.genre_id
GROUP BY g.genre_name
ORDER BY movie_count DESC
LIMIT 20
""",
    "Highest rated genres": """
SELECT g.genre_name,
       COUNT(DISTINCT m.movie_id) AS movie_count,
       ROUND(AVG(m.vote_average)::numeric, 2) AS average_rating
FROM public.genres g
JOIN public.movie_genres mg ON mg.genre_id = g.genre_id
JOIN public.movies m ON m.movie_id = mg.movie_id
WHERE COALESCE(m.vote_average, 0) > 0
GROUP BY g.genre_name
HAVING COUNT(DISTINCT m.movie_id) >= 5
ORDER BY average_rating DESC, movie_count DESC
LIMIT 20
""",
    "Cast members by movie (top 20)": """
SELECT m.title, COUNT(DISTINCT c.person_id) AS cast_member_count
FROM public.movies m
JOIN public.cast c ON c.movie_id = m.movie_id
GROUP BY m.movie_id, m.title
ORDER BY cast_member_count DESC
LIMIT 20
"""
}

st.subheader("1. Choose a saved analysis")
choice = st.selectbox("Saved queries", list(SAVED.keys()))
if "query_editor" not in st.session_state:
    st.session_state["query_editor"] = SAVED[choice]
if st.button("Load selected query"):
    st.session_state["query_editor"] = SAVED[choice]

st.caption("Saved examples query your database directly. The custom editor accepts one read-only SELECT/WITH statement.")
sql = st.text_area("SQL editor", key="query_editor", height=240)

def validate_read_only(query):
    q = query.strip()
    if not q:
        return False, "Enter a query first."
    # Permit one trailing semicolon, reject multiple statements.
    q_clean = q[:-1] if q.endswith(";") else q
    if ";" in q_clean:
        return False, "Only one SQL statement is allowed."
    if not re.match(r"(?is)^(SELECT|WITH)\b", q_clean):
        return False, "Only SELECT or WITH queries are allowed."
    blocked = r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|COPY|CALL|DO|VACUUM|ANALYZE|REFRESH|SET|RESET|EXECUTE|PREPARE|DEALLOCATE)\b"
    if re.search(blocked, q_clean, flags=re.IGNORECASE):
        return False, "This query contains a blocked operation. Use read-only SELECT statements only."
    return True, q_clean

run_col, filter_col = st.columns([1, 2])
with run_col:
    run_query = st.button("▶ Run query", type="primary", use_container_width=True)
with filter_col:
    st.caption("Tip: use LIMIT to keep large results responsive. Avoid SELECT * on very large tables.")

if run_query:
    valid, result = validate_read_only(sql)
    if not valid:
        st.error(result)
    else:
        try:
            with st.spinner("Executing read-only query..."):
                with get_db_engine().connect() as conn:
                    # Read-only transaction provides an additional database-level safeguard.
                    conn.execute(text("SET TRANSACTION READ ONLY"))
                    df = pd.read_sql_query(text(result), conn)
            st.session_state["query_result_df"] = df
            st.session_state["query_result_sql"] = result
            st.session_state["query_result_error"] = None
        except Exception as exc:
            st.session_state["query_result_error"] = str(exc)
            st.session_state.pop("query_result_df", None)

if st.session_state.get("query_result_error"):
    st.error("Query failed. Check table names, columns, SQL syntax, and database permissions.")
    with st.expander("Technical details"):
        st.code(st.session_state["query_result_error"])

df = st.session_state.get("query_result_df")
if isinstance(df, pd.DataFrame):
    st.divider()
    st.subheader("2. Results")
    a, b = st.columns(2)
    a.metric("Rows returned", f"{len(df):,}")
    b.metric("Columns", f"{len(df.columns):,}")
    st.dataframe(df, use_container_width=True, hide_index=True, height=400)
    st.download_button("⬇️ Download results as CSV",
                       df.to_csv(index=False).encode("utf-8"),
                       file_name="tmdb_query_results.csv", mime="text/csv")

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if len(df) > 0 and len(df.columns) >= 2:
        st.subheader("3. Quick visualization")
        vc1, vc2, vc3 = st.columns(3)
        with vc1:
            x_col = st.selectbox("X axis", list(df.columns), index=0, key="query_x")
        with vc2:
            y_options = numeric_cols or list(df.columns)
            y_col = st.selectbox("Y axis", y_options, key="query_y")
        with vc3:
            chart_type = st.selectbox("Chart type", ["Bar", "Line", "Scatter"], key="query_chart_type")
        try:
            if chart_type == "Bar":
                fig = px.bar(df.head(100), x=x_col, y=y_col, template="plotly_dark", title=f"{y_col} by {x_col}")
            elif chart_type == "Line":
                fig = px.line(df.head(500), x=x_col, y=y_col, markers=True, template="plotly_dark", title=f"{y_col} by {x_col}")
            else:
                if len(numeric_cols) >= 2:
                    if x_col not in numeric_cols:
                        x_col = numeric_cols[0]
                    if y_col not in numeric_cols:
                        y_col = numeric_cols[1]
                fig = px.scatter(df.head(2000), x=x_col, y=y_col, template="plotly_dark", title=f"{y_col} vs {x_col}")
            st.plotly_chart(fig, use_container_width=True)
        except Exception as exc:
            st.info(f"Could not build this chart for the selected columns: {exc}")

st.divider()
st.subheader("4. Shared filter context")
active = get_filter_values()
st.write(
    f"Years **{active['years'][0]}–{active['years'][1]}** · "
    f"Rating **≥ {active['min_rating']:.1f}** · "
    f"Language **{active['language']}** · "
    f"Genres **{', '.join(active['genres']) if active['genres'] else 'All'}**"
)
st.caption("Saved queries are independent SQL analyses. The shared filter summary is displayed for context; the editor does not silently rewrite your SQL.")
