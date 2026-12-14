
import streamlit as st
from db_connection import get_db_engine
from sqlalchemy import text

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10131f 0%, #1c2235 100%);
    color: #F5F5F5;
}
.hero {
    padding: 30px;
    border-radius: 18px;
    background: linear-gradient(120deg, #202a44, #3b1f48);
    border: 1px solid rgba(255,255,255,0.12);
    margin-bottom: 24px;
}
.hero p {
    color: #D6D9E6;
    font-size: 17px;
}
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.10);
    padding: 16px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🎬 TMDB Movie Analytics Hub</h1>
    <p>Explore movie performance, ratings, genres, revenue,
    release trends and cast data using PostgreSQL.</p>
</div>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def get_database_summary():
    engine = get_db_engine()
    with engine.connect() as conn:
        movies = conn.execute(
            text("SELECT COUNT(*) FROM public.movies")
        ).scalar() or 0

        genres = conn.execute(
            text("SELECT COUNT(*) FROM public.genres")
        ).scalar() or 0

        cast_members = conn.execute(
            text("SELECT COUNT(DISTINCT person_id) FROM public.cast")
        ).scalar() or 0

        rating = conn.execute(
            text("""
                SELECT ROUND(AVG(vote_average)::numeric, 2)
                FROM public.movies
                WHERE vote_average IS NOT NULL
            """)
        ).scalar()

    return movies, genres, cast_members, rating

st.subheader("📌 Database at a Glance")

try:
    movies, genres, cast_members, rating = get_database_summary()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Movies", f"{movies:,}")
    c2.metric("Genres", f"{genres:,}")
    c3.metric("Cast Members", f"{cast_members:,}")
    c4.metric("Average Rating", f"{float(rating):.2f}" if rating is not None else "N/A")
    st.success("PostgreSQL connection successful.")
except Exception as exc:
    st.error("Could not retrieve the database summary.")
    with st.expander("Technical details"):
        st.code(str(exc))

st.divider()
st.subheader("🚀 Explore the Analytics Hub")

c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        st.subheader("🔎 Filters")
        st.write("Filter movies by genre, year, language and rating.")
        if st.button("Open Filters", use_container_width=True):
            st.switch_page("pages/1_Filters.py")

with c2:
    with st.container(border=True):
        st.subheader("📊 Dashboard")
        st.write("Explore movie ratings, revenue and trends.")
        if st.button("Open Dashboard", use_container_width=True):
            st.switch_page("pages/2_Dashboard.py")

with c3:
    with st.container(border=True):
        st.subheader("🧮 Query Explorer")
        st.write("Explore SQL query results and visualizations.")
        if st.button("Open Query Explorer", use_container_width=True):
            st.switch_page("pages/3_Query_Explorer.py")

st.divider()
st.caption("TMDB Movie Analytics Hub | Python • Streamlit • PostgreSQL")
