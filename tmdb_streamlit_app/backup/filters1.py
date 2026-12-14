import sys
from pathlib import Path

# Force Python to recognize the root directory
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.append(str(root_dir))

import streamlit as st
from filters1 import get_filter_values, load_filtered_movies, get_filter_options
from dashboard_helpers import render_metric_cards, render_visual_dashboard, render_dynamic_insights

import streamlit as st
# Import from your new filters1 file
from filters1 import get_filter_values, load_filtered_movies, get_filter_options
# Import from your new dashboard helpers
from dashboard_helpers import render_metric_cards, render_visual_dashboard, render_dynamic_insights

st.set_page_config(page_title="Movie Filters & Dashboard", layout="wide")

# 1. Optional Banner Image
st.image(
    "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?q=80&w=1200&auto=format&fit=crop", 
    use_container_width=True, 
    caption="TMDB Movie Analytics Platform"
)

st.title("🎬 Movie Explorer & Analytics Dashboard")

# 2. Sidebar Filters (Ensure your widgets are wired up to session_state)
st.sidebar.header("Filter Options")
genres, years, languages = get_filter_options()

# Example Sidebar widgets bound to your session state keys
st.sidebar.multiselect("Genres", options=genres, key="filter_genres")

if years and len(years) >= 2:
    st.sidebar.slider(
        "Release Year Range", 
        min_value=int(years[0]), 
        max_value=int(years[-1]), 
        key="filter_years"
    )

st.sidebar.number_input("Minimum Rating", min_value=0.0, max_value=10.0, step=0.5, key="filter_min_rating")

lang_options = ["All languages"] + languages
st.sidebar.selectbox("Language", options=lang_options, key="filter_language")

# 3. Get Filter Values and Load Filtered Movies
filters = get_filter_values()
df_movies = load_filtered_movies(filters)

st.markdown("---")

# 4. Render Metric Summary Cards at the Top
st.markdown("### 📈 Summary Metrics")
render_metric_cards(df_movies)

st.markdown("---")

# 5. Render Interactive Plotly Dashboards & Charts
render_visual_dashboard(df_movies)

st.markdown("---")

# 6. Render Automated Insights
render_dynamic_insights(df_movies)

st.markdown("---")

# 7. Show Filtered Data Table
st.markdown("### 📋 Filtered Movie Records")
st.dataframe(df_movies, use_container_width=True)