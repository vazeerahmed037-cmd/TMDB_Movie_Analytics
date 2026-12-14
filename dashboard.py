import pandas as pd
import plotly.express as px
import streamlit as st
from filters import get_movie_genres, get_filtered_actor_count, count_genres_represented

CHART_TEMPLATE = "plotly_dark"

def _money(value):
    if pd.isna(value) or value <= 0:
        return "N/A"
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    return f"${value:,.0f}"

def render_metric_cards(df):
    if df.empty:
        st.warning("No movies match the current filters.")
        return
    valid_rating = df["vote_average"].dropna()
    revenue = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    budget = pd.to_numeric(df["budget"], errors="coerce").fillna(0)
    known_revenue = revenue[revenue > 0]
    known_budget = budget[budget > 0]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🎬 Movies", f"{len(df):,}")
    c2.metric("⭐ Avg rating", f"{valid_rating.mean():.2f}/10" if not valid_rating.empty else "N/A")
    c3.metric("💰 Known revenue", _money(known_revenue.sum()))
    c4.metric("🎞️ Avg known budget", _money(known_budget.mean()) if not known_budget.empty else "N/A")
    c5.metric("🔥 Avg popularity", f"{df['popularity'].mean():.1f}" if df["popularity"].notna().any() else "N/A")

def render_visual_dashboard(df, genre_df=None):
    if df.empty:
        st.info("Adjust the filters to explore more movies.")
        return
    st.subheader("📈 Performance overview")
    left, right = st.columns(2)

    with left:
        ratings = df.dropna(subset=["vote_average"])
        fig = px.histogram(
            ratings, x="vote_average", nbins=20,
            title="Rating distribution",
            labels={"vote_average": "TMDB rating", "count": "Movie count"},
            color_discrete_sequence=["#F5C518"], template=CHART_TEMPLATE
        )
        fig.update_layout(height=350, margin=dict(l=15, r=15, t=55, b=15))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        money = df[(df["budget"] > 0) & (df["revenue"] > 0)].copy()
        if not money.empty:
            fig = px.scatter(
                money, x="budget", y="revenue", size="popularity",
                color="vote_average", hover_name="title",
                title="Budget vs revenue (known values)",
                labels={"budget": "Budget ($)", "revenue": "Revenue ($)", "vote_average": "Rating"},
                color_continuous_scale="Plasma", template=CHART_TEMPLATE
            )
            fig.update_layout(height=350, margin=dict(l=15, r=15, t=55, b=15))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No movies in this selection have both a positive budget and revenue.")

    left, right = st.columns(2)
    with left:
        if "popularity" in df and df["popularity"].notna().any():
            top = df.nlargest(10, "popularity").sort_values("popularity")
            fig = px.bar(
                top, x="popularity", y="title", orientation="h",
                title="Top 10 by popularity", color="popularity",
                color_continuous_scale="Sunset", template=CHART_TEMPLATE
            )
            fig.update_layout(height=430, yaxis_title="", margin=dict(l=15, r=15, t=55, b=15))
            st.plotly_chart(fig, use_container_width=True)

    with right:
        year_df = df.dropna(subset=["release_year"]).groupby("release_year", as_index=False).agg(
            movie_count=("movie_id", "count"),
            avg_rating=("vote_average", "mean")
        )
        if not year_df.empty:
            fig = px.line(
                year_df, x="release_year", y="movie_count", markers=True,
                title="Movies released by year", labels={"release_year": "Release year", "movie_count": "Movies"},
                template=CHART_TEMPLATE
            )
            fig.update_traces(line_color="#F5C518", marker_size=6)
            fig.update_layout(height=430, margin=dict(l=15, r=15, t=55, b=15))
            st.plotly_chart(fig, use_container_width=True)

    if genre_df is None:
        genre_df = get_movie_genres(df["movie_id"].dropna().astype(int).tolist())
    if not genre_df.empty:
        st.subheader("🎭 Genre landscape")
        genre_counts = genre_df.groupby("genre_name", as_index=False).agg(movie_count=("movie_id", "nunique"))
        genre_counts = genre_counts.nlargest(12, "movie_count")
        fig = px.bar(
            genre_counts.sort_values("movie_count"), x="movie_count", y="genre_name",
            orientation="h", title="Most represented genres in the current selection",
            labels={"movie_count": "Movies", "genre_name": "Genre"},
            color="movie_count", color_continuous_scale="Viridis", template=CHART_TEMPLATE
        )
        fig.update_layout(height=420, yaxis_title="", margin=dict(l=15, r=15, t=55, b=15))
        st.plotly_chart(fig, use_container_width=True)

def render_dynamic_insights(df):
    if df.empty:
        return
    st.subheader("💡 Insights from your selection")
    c1, c2, c3 = st.columns(3)

    ratings = df.dropna(subset=["vote_average"])
    with c1:
        if not ratings.empty:
            best = ratings.loc[ratings["vote_average"].idxmax()]
            st.info(f"⭐ **Highest rating:** {best['title']} — {best['vote_average']:.1f}/10")
        else:
            st.info("No rating data is available for this selection.")

    with c2:
        known = df[pd.to_numeric(df["revenue"], errors="coerce").fillna(0) > 0]
        if not known.empty:
            leader = known.loc[known["revenue"].idxmax()]
            st.success(f"💰 **Revenue leader:** {leader['title']} — {_money(leader['revenue'])}")
        else:
            st.info("No positive revenue values are available in this selection.")

    with c3:
        rated = df["vote_average"].dropna()
        if len(rated) >= 2:
            st.metric("Rating spread", f"{rated.max() - rated.min():.1f} points",
                      help="Difference between highest and lowest rating in the selection.")
        else:
            st.info("More rating data is needed to calculate rating spread.")

    money = df[(df["budget"] > 0) & (df["revenue"] > 0)]
    if len(money) >= 2:
        median_roi = (money["revenue"] / money["budget"]).median()
        st.caption(f"📌 Median revenue-to-budget ratio among movies with known positive values: **{median_roi:.2f}×**. This is a ratio, not profit; production and marketing costs may be missing.")

def render_movie_gallery(df, limit=10):
    if df.empty:
        return
    st.subheader("🎞️ Movie spotlight")
    sort_col = st.selectbox(
        "Sort movie cards by",
        ["popularity", "vote_average", "revenue", "release_year"],
        key="gallery_sort"
    )
    valid = df.copy()
    valid[sort_col] = pd.to_numeric(valid[sort_col], errors="coerce")
    valid = valid.sort_values(sort_col, ascending=False, na_position="last").head(limit)

    # Poster paths are not present in the supplied schema, so use attractive data cards.
    cols = st.columns(5)
    for i, (_, row) in enumerate(valid.iterrows()):
        with cols[i % 5]:
            rating = row.get("vote_average")
            year = row.get("release_year")
            st.markdown(
                f"""<div style="background:linear-gradient(145deg,#202b40,#111827);
                border:1px solid #354158;border-radius:14px;padding:14px;min-height:160px">
                <div style="font-size:12px;color:#F5C518">🎬 MOVIE SPOTLIGHT</div>
                <div style="font-size:16px;font-weight:750;margin-top:12px;min-height:44px">{str(row.get('title','Untitled'))[:65]}</div>
                <div style="color:#aab5c8;font-size:12px;margin-top:10px">📅 {int(year) if pd.notna(year) else 'Year N/A'}</div>
                <div style="color:#aab5c8;font-size:12px">⭐ {f'{rating:.1f}/10' if pd.notna(rating) else 'Rating N/A'}</div>
                </div>""",
                unsafe_allow_html=True
            )
