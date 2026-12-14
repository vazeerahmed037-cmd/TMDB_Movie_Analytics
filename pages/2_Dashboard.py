import streamlit as st
from filters import get_filter_values, load_filtered_movies, get_movie_genres
from dashboard import render_metric_cards, render_visual_dashboard, render_dynamic_insights, render_movie_gallery

st.set_page_config(page_title="Dashboard | TMDB", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#080d18,#111827 60%,#171124);color:#f8fafc}
.block-container{padding-top:1.5rem;max-width:1500px}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#192235,#111827);border:1px solid #303b50;padding:14px;border-radius:14px}
</style>
""", unsafe_allow_html=True)

st.title("📊 Movie Intelligence Dashboard")
st.caption("Interactive analysis driven by the shared Filters page.")

filters = get_filter_values()
with st.spinner("Loading movie analytics..."):
    try:
        df = load_filtered_movies(filters)
        genre_df = get_movie_genres(df["movie_id"].dropna().astype(int).tolist()) if not df.empty else None
    except Exception as exc:
        st.error("Unable to load dashboard data. Verify the PostgreSQL connection and schema.")
        with st.expander("Technical details"):
            st.code(str(exc))
        st.stop()

with st.container(border=True):
    st.markdown("**Active selection**")
    st.write(
        f"Years: **{filters['years'][0]}–{filters['years'][1]}** · "
        f"Minimum rating: **{filters['min_rating']:.1f}** · "
        f"Language: **{filters['language']}** · "
        f"Genres: **{', '.join(filters['genres']) if filters['genres'] else 'All'}**"
    )
    if st.button("🎛️ Open Filters", use_container_width=False):
        st.switch_page("pages/1_Filters.py")

if df.empty:
    st.warning("No movies match these filters. Open Filters and widen the selection.")
    st.stop()

render_metric_cards(df)
st.divider()
tab1, tab2, tab3 = st.tabs(["📈 Performance", "💡 Insights", "🎞️ Movie spotlight"])
with tab1:
    render_visual_dashboard(df, genre_df)
with tab2:
    render_dynamic_insights(df)
    st.subheader("🧪 Data quality notes")
    known_budget = int((df["budget"].fillna(0) > 0).sum())
    known_revenue = int((df["revenue"].fillna(0) > 0).sum())
    q1, q2, q3 = st.columns(3)
    q1.metric("Movies with known budget", f"{known_budget:,}")
    q2.metric("Movies with known revenue", f"{known_revenue:,}")
    q3.metric("Missing/zero rating", f"{int((df['vote_average'].fillna(0) <= 0).sum()):,}")
    st.caption("TMDB zero budget/revenue values are treated as unknown for these data-quality counts, not as confirmed real-world zeroes.")
with tab3:
    render_movie_gallery(df, limit=15)

with st.expander("View current dataset"):
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Export dashboard data",
                       df.to_csv(index=False).encode("utf-8"),
                       file_name="tmdb_dashboard_selection.csv", mime="text/csv")
