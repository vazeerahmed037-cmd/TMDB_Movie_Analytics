
import streamlit as st

st.set_page_config(
    page_title="TMDB Movie Analytics",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- PAGE STYLE --------------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d18 0%, #111827 55%, #171124 100%);
    color: #f8fafc;
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}
.hero {
    padding: 38px;
    border-radius: 24px;
    background:
        linear-gradient(90deg, rgba(8,13,24,.97),
        rgba(8,13,24,.76), rgba(8,13,24,.25)),
        url("https://image.tmdb.org/t/p/original/7CNCv9uhqdwK7Fv4b6Y5Q0p5l7y.jpg");
    background-size: cover;
    background-position: center;
    border: 1px solid #30384a;
    min-height: 300px;
}
.hero-label {
    color: #f5c518;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 3px;
}
.hero h1 {
    font-size: clamp(32px, 4vw, 52px);
    font-weight: 850;
    line-height: 1.12;
    color: white;
    margin: 14px 0;
}
.hero p {
    color: #d0d7e5;
    font-size: 16px;
    max-width: 650px;
}
.section-title {
    font-size: 25px;
    font-weight: 750;
    color: #f8fafc;
    margin-top: 30px;
    margin-bottom: 8px;
}
.section-subtitle {
    color: #9ca8bb;
    margin-bottom: 20px;
}
.metric-card {
    background: linear-gradient(145deg, #192235, #111827);
    border: 1px solid #303b50;
    padding: 22px;
    border-radius: 17px;
    min-height: 120px;
    transition: all .25s ease;
}
.metric-card:hover {
    border-color: #f5c518;
    transform: translateY(-4px);
}
.metric-label {
    color: #a9b4c7;
    font-size: 13px;
}
.metric-value {
    font-size: 30px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 7px;
}
.movie-card {
    background: #151e2e;
    border: 1px solid #2d374a;
    border-radius: 15px;
    overflow: hidden;
    padding-bottom: 13px;
    transition: transform .25s ease;
}
.movie-card:hover {
    transform: translateY(-5px);
    border-color: #f5c518;
}
.movie-info {
    padding: 12px 13px 0;
}
.movie-name {
    font-size: 15px;
    font-weight: 750;
    color: white;
}
.movie-meta {
    color: #a9b4c7;
    font-size: 12px;
    margin-top: 6px;
}
div.stButton > button {
    border-radius: 10px;
    border: 1px solid #3b465b;
    min-height: 44px;
    font-weight: 650;
    transition: all .2s ease;
}
div.stButton > button:hover {
    border-color: #f5c518;
    color: #f5c518;
}
</style>
""", unsafe_allow_html=True)

# -------------------- HERO SECTION --------------------
st.markdown("""
<div class="hero">
    <div class="hero-label">YOUR CINEMA. YOUR DATA.</div>
    <h1>Discover the Stories<br>Behind the Movies.</h1>
    <p>
        Explore movie ratings, box-office performance, genres,
        actors and directors through an interactive analytics experience.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")

# -------------------- QUICK NAVIGATION --------------------
st.markdown('<div class="section-title">Explore Your Workspace</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Choose where you want to begin.</div>',
    unsafe_allow_html=True
)

n1, n2, n3 = st.columns(3)

with n1:
    if st.button("🎛️  Movie Filters", use_container_width=True):
        st.switch_page("pages/1_Filters.py")

with n2:
    if st.button("📊  Analytics Dashboard", use_container_width=True):
        st.switch_page("pages/2_Dashboard.py")

with n3:
    if st.button("💻  SQL Query Explorer", use_container_width=True):
        st.switch_page("pages/3_Query_Explorer.py")

# -------------------- KPI CARDS --------------------
st.markdown('<div class="section-title">Your Movie Universe</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">'
    'A quick snapshot of the analytics workspace.</div>',
    unsafe_allow_html=True
)

# Replace these demo values with database queries.
metrics = [
    ("🎬", "Movies Tracked", "2,503"),
    ("🎭", "Genres", "19"),
    ("🌟", "Cast Records", "24,902"),
    ("⭐", "Average Rating", "Explore data"),
]

cols = st.columns(4)
for col, (emoji, label, value) in zip(cols, metrics):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{emoji} &nbsp; {label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

# -------------------- MOVIE GALLERY --------------------
st.markdown('<div class="section-title">Featured Movie Collection</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">'
    'Browse a sample collection of cinematic favourites.</div>',
    unsafe_allow_html=True
)

movies = [
    {
        "title": "Interstellar",
        "year": 2014,
        "genre": "Sci-Fi",
        "rating": "8.7",
        "poster": "https://image.tmdb.org/t/p/w500/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg"
    },
    {
        "title": "Inception",
        "year": 2010,
        "genre": "Thriller",
        "rating": "8.4",
        "poster": "https://image.tmdb.org/t/p/w500/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg"
    },
    {
        "title": "The Dark Knight",
        "year": 2008,
        "genre": "Action",
        "rating": "9.0",
        "poster": "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg"
    },
    {
        "title": "The Matrix",
        "year": 1999,
        "genre": "Sci-Fi",
        "rating": "8.2",
        "poster": "https://image.tmdb.org/t/p/w500/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg"
    },
    {
        "title": "Avatar",
        "year": 2009,
        "genre": "Adventure",
        "rating": "7.9",
        "poster": "https://image.tmdb.org/t/p/w500/kyeqWdyUXW608qlYkRqosgbbJyK.jpg"
    },
]

# Interactive gallery filters
f1, f2 = st.columns([2, 1])

with f1:
    genre_choice = st.selectbox(
        "Filter featured titles by genre",
        ["All", "Sci-Fi", "Thriller", "Action", "Adventure"]
    )

with f2:
    min_rating = st.slider(
        "Minimum sample rating",
        min_value=0.0,
        max_value=10.0,
        value=7.5,
        step=0.5
    )

filtered_movies = [
    movie for movie in movies
    if (genre_choice == "All" or movie["genre"] == genre_choice)
    and float(movie["rating"]) >= min_rating
]

if filtered_movies:
    poster_cols = st.columns(5)
    for index, movie in enumerate(filtered_movies):
        with poster_cols[index % 5]:
            st.markdown('<div class="movie-card">', unsafe_allow_html=True)
            st.image(movie["poster"], use_container_width=True)
            st.markdown(f"""
                <div class="movie-info">
                    <div class="movie-name">{movie["title"]}</div>
                    <div class="movie-meta">
                        {movie["year"]} · {movie["genre"]}<br>
                        ⭐ {movie["rating"]}/10
                    </div>
                </div>
            """, unsafe_allow_html=True)

            if st.button(
                "View title",
                key=f"movie_{index}_{movie['title']}",
                use_container_width=True
            ):
                st.session_state["selected_movie"] = movie["title"]
                st.info(f"Selected: {movie['title']}")
else:
    st.info("No featured titles match those selections.")

# -------------------- FOOTER --------------------
st.divider()
st.markdown(
    "<p style='text-align:center;color:#8490a5;'>"
    "TMDB Movie Analytics · Explore • Analyze • Discover"
    "</p>",
    unsafe_allow_html=True
)
