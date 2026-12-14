import streamlit as st
import pandas as pd
from filters import get_filter_options, initialize_filter_state, get_filter_values, load_filtered_movies
from dashboard import render_movie_gallery

st.set_page_config(page_title="Movie Filters | TMDB", page_icon="🎛️", layout="wide")

st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#080d18,#111827 60%,#171124);color:#f8fafc}
.block-container{padding-top:1.5rem;max-width:1450px}
.filter-hero{padding:25px 28px;border-radius:18px;background:linear-gradient(110deg,#202b40,#171124);border:1px solid #354158;margin-bottom:20px}
div[data-testid="stMetric"]{background:#192235;border:1px solid #303b50;padding:15px;border-radius:14px}
</style>
""", unsafe_allow_html=True)

genres, years, languages = get_filter_options()
initialize_filter_state(years)

st.markdown('<div class="filter-hero"><div style="color:#F5C518;font-weight:800;letter-spacing:2px">DISCOVERY STUDIO</div><h1>🎛️ Find your next movie</h1><p style="color:#c4cede">Use shared filters to explore the same selection on the Dashboard and Query Explorer.</p></div>', unsafe_allow_html=True)

with st.container(border=True):
    st.subheader("Refine your selection")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.multiselect("Genres (matches any selected genre)", genres, key="filter_genres",
                       placeholder="Choose one or more genres")
    with c2:
        if languages:
            options = ["All languages"] + languages
            current = st.session_state.get("filter_language", "All languages")
            if current not in options:
                st.session_state["filter_language"] = "All languages"
            st.selectbox("Original language", options, key="filter_language")

    min_year, max_year = int(min(years)), int(max(years))
    if min_year == max_year:
        st.session_state["filter_years"] = (min_year, max_year)
        st.caption(f"Release year: {min_year}")
    else:
        current_years = st.session_state.get("filter_years", (min_year, max_year))
        current_years = (max(min_year, int(current_years[0])), min(max_year, int(current_years[1])))
        if current_years[0] > current_years[1]:
            current_years = (min_year, max_year)
        st.slider("Release year range", min_value=min_year, max_value=max_year,
                  value=current_years, key="filter_years")
    st.slider("Minimum TMDB rating", min_value=0.0, max_value=10.0, step=0.5,
              key="filter_min_rating", help="Movies with missing ratings are treated as zero.")

    if st.button("♻️ Clear all filters", use_container_width=False):
        st.session_state["filter_genres"] = []
        st.session_state["filter_years"] = (min_year, max_year)
        st.session_state["filter_min_rating"] = 0.0
        st.session_state["filter_language"] = "All languages"
        st.rerun()

filters = get_filter_values()
try:
    df = load_filtered_movies(filters)
except Exception as exc:
    st.error("Could not load filtered movies from PostgreSQL. Check the database connection and schema.")
    with st.expander("Technical details"):
        st.code(str(exc))
    st.stop()

st.divider()
st.subheader("📌 Live selection summary")
a, b, c, d = st.columns(4)
a.metric("Matching movies", f"{len(df):,}")
b.metric("Selected genres", len(filters["genres"]))
b.caption(", ".join(filters["genres"]) if filters["genres"] else "All genres")
c.metric("Year window", f"{filters['years'][0]}–{filters['years'][1]}")
d.metric("Minimum rating", f"{filters['min_rating']:.1f}/10")

st.caption("These filter settings are shared through Streamlit session state with the other pages.")
render_movie_gallery(df, limit=10)

with st.expander("Preview matching movie records"):
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download filtered movies as CSV",
                       df.to_csv(index=False).encode("utf-8"),
                       file_name="tmdb_filtered_movies.csv", mime="text/csv")
