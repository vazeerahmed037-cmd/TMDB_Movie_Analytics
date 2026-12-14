import streamlit as st
import plotly.express as px
import pandas as pd

def render_metric_cards(df):
    """Displays top-level summary metrics for the filtered movies."""
    if df.empty:
        st.warning("No data available for metrics.")
        return

    total_movies = len(df)
    avg_rating = df["vote_average"].mean()
    total_revenue = df["revenue"].sum()
    avg_budget = df["budget"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Filtered Movies", f"{total_movies:,}")
    col2.metric("Avg Rating", f"{avg_rating:.2f} / 10")
    col3.metric("Total Revenue", f"${total_revenue:,.0f}" if total_revenue > 0 else "N/A")
    col4.metric("Avg Budget", f"${avg_budget:,.0f}" if avg_budget > 0 else "N/A")

def render_visual_dashboard(df, genre_df=None):
    """Renders interactive Plotly charts (Dashboard) for the filtered dataset."""
    if df.empty:
        return

    st.markdown("### 📊 Interactive Analytics Dashboard")
    
    col1, col2 = st.columns(2)

    with col1:
        # 1. Rating Distribution Chart
        fig_ratings = px.histogram(
            df, 
            x="vote_average", 
            nbins=20, 
            title="Movie Rating Distribution",
            labels={"vote_average": "Vote Average", "count": "Number of Movies"},
            color_discrete_sequence=["#FF4B4B"]
        )
        fig_ratings.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=300)
        st.plotly_chart(fig_ratings, use_container_width=True)

    with col2:
        # 2. Budget vs Revenue Scatter Plot
        if "budget" in df.columns and "revenue" in df.columns:
            fig_scatter = px.scatter(
                df[df["budget"] > 0], 
                x="budget", 
                y="revenue", 
                hover_name="title",
                title="Budget vs. Revenue Correlation",
                labels={"budget": "Budget ($)", "revenue": "Revenue ($)"},
                color="vote_average",
                color_continuous_scale="Viridis"
            )
            fig_scatter.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=300)
            st.plotly_chart(fig_scatter, use_container_width=True)

    # 3. Top Popular Movies Bar Chart
    if "popularity" in df.columns:
        top_popular = df.sort_values(by="popularity", ascending=False).head(10)
        fig_bar = px.bar(
            top_popular, 
            x="popularity", 
            y="title", 
            orientation="h",
            title="Top 10 Most Popular Movies in Current Selection",
            labels={"popularity": "Popularity Score", "title": "Movie Title"},
            color="popularity",
            color_continuous_scale="Reds"
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=20, r=20, t=40, b=20), height=350)
        st.plotly_chart(fig_bar, use_container_width=True)

def render_dynamic_insights(df):
    """Generates automated key insights based on the active dataset."""
    if df.empty:
        return

    st.markdown("### 💡 Key Data Insights")

    # Find highest rated and highest revenue movies
    best_rated = df.loc[df["vote_average"].idxmax()] if not df.empty else None
    highest_rev = df.loc[df["revenue"].idxmax()] if "revenue" in df and df["revenue"].max() > 0 else None

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        if best_rated is not None:
            st.info(
                f"⭐ **Highest Rated Selection:** **{best_rated['title']}** leads with an impressive rating of **{best_rated['vote_average']} / 10**."
            )

    with insight_col2:
        if highest_rev is not None and highest_rev["revenue"] > 0:
        
            st.success(
                f"💰 **Box Office Leader:** **{highest_rev['title']}** generated the highest revenue in this filter group at **${highest_rev['revenue']:,.0f}**."
            )