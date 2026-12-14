import streamlit as st
from filters import initialize_filter_state, get_filter_options, get_filter_values, load_filtered_movies

st.set_page_config(page_title="Filters | TMDB", page_icon="🎛️", layout="wide")
initialize_filter_state()
st.title("🎛️ Movie Filters")
st.caption("Selections here persist across the Dashboard and Query Explorer pages.")

try:
    genres, years, languages = get_filter_options()
    if not years:
        st.warning("No release-year values were found in public.movies.")
        year_min, year_max = 1900, 2026
    else:
        year_min, year_max = min(years), max(years)

    st.multiselect("Genre", options=genres, key="filter_genres",
                   help="Choose one or more genres. No selection means all genres.")
    st.slider("Release-year range", min_value=int(year_min), max_value=int(year_max),
              value=(int(year_min), int(year_max)), key="filter_years")
    st.slider("Minimum rating", min_value=0.0, max_value=10.0, value=0.0,
              step=0.5, key="filter_min_rating")
    st.selectbox("Original language", options=["All languages"] + languages,
                 key="filter_language")

    filters = get_filter_values()
    movies = load_filtered_movies(filters)
    a, b = st.columns([1, 3])
    a.metric("Matching movies", f"{len(movies):,}")
    b.caption("The count updates when you change the filters. Open Dashboard or Query Explorer to use this selection.")

    with st.expander("Preview matching movies"):
        st.dataframe(movies.head(100), use_container_width=True, hide_index=True)

except Exception as exc:
    st.error("Could not load filter options or movie data.")
    st.exception(exc)
