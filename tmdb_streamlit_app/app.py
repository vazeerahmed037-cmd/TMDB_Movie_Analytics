
import streamlit as st

st.set_page_config(
    page_title="TMDB Movie Analytics Hub",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/0_Home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/1_Filters.py", title="Filters", icon="🔎"),
    st.Page("pages/2_Dashboard.py", title="Dashboard", icon="📊"),
    st.Page("pages/3_Query_Explorer.py", title="Query Explorer", icon="🧮"),
]

navigation = st.navigation(pages, position="sidebar")
navigation.run()
