import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

# ---------------------------------------------------------
# PostgreSQL Connection Configuration
# Adjust credentials to match your local or cloud Postgres database
# ---------------------------------------------------------
DB_USER = "postgres"
DB_PASSWORD = "admin"
DB_HOST = "localhost"       # or "127.0.0.1" / Cloud Host
DB_PORT = "5432"
DB_NAME = "tmdb_movie_database"     # Your PostgreSQL database name

@st.cache_resource
def get_db_engine():
    """Creates and caches the SQLAlchemy database engine."""
    connection_url = f"postgresql://postgres:admin@localhost:5432/tmdb_movie_database"
    return create_engine(connection_url)

# Alias to support imports asking for get_engine
get_engine = get_db_engine

@st.cache_data
def load_data():
    """Loads all movies from PostgreSQL and cleans numeric types."""
    engine = get_db_engine()
    
    # PostgreSQL Query: Extract release year using EXTRACT(YEAR FROM release_date)
    query = """
    SELECT 
        movie_id AS id, 
        title, 
        original_language, 
        release_date, 
        EXTRACT(YEAR FROM release_date)::INTEGER AS release_year,
        vote_average, 
        vote_count,
        budget, 
        revenue,
        popularity,
        runtime,
        status,
        overview
    FROM movies;
    """

@st.cache_data
def get_unique_years():
    engine = get_db_engine()
    
    # Query extracting year directly from release_date
    query = """
    SELECT DISTINCT EXTRACT(YEAR FROM release_date)::int AS year 
    FROM public.movies 
    WHERE release_date IS NOT NULL 
    ORDER BY year;
    """
    
    with engine.connect() as conn:
        df = pd.read_sql_query(text(query), conn)
        
    # Return as a clean list of integers for Streamlit sliders or selectboxes
    years = df['year'].dropna().astype(int).tolist()
    return years
    
    df = pd.read_sql_query(query, engine)
    
    # Ensure numeric columns are properly cast
    df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce').fillna(0)
    df['budget'] = pd.to_numeric(df['budget'], errors='coerce').fillna(0)
    df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce').fillna(0)
    
    return df

@st.cache_data
def get_filter_options():
    """Extracts unique genres, release year range, and languages for Streamlit filters."""
    df = load_data()
    
    # 1. Parse individual unique genres
    all_genres = set()
    for g_str in df['genres'].dropna():
        for g in str(g_str).split(','):
            all_genres.add(g.strip())
    sorted_genres = sorted(list(all_genres))
    
    # 2. Parse year range (min_year, max_year)
    valid_years = df['release_year'].dropna()
    min_year = int(valid_years.min()) if not valid_years.empty else 1980
    max_year = int(valid_years.max()) if not valid_years.empty else 2026
    year_range = (min_year, max_year)
    
    # 3. Parse languages
    sorted_languages = ["All"] + sorted(df['original_language'].dropna().unique().tolist())
    
    # MUST return exactly 3 items matching: genres, (min_yr, max_yr), languages
    return sorted_genres, year_range, sorted_languages

def apply_filters(df, filters):
    """Filters the loaded DataFrame in memory based on st.session_state selections."""
    filtered_df = df.copy()

    # Genre Filter
    if filters.get('selected_genres'):
        pattern = '|'.join(filters['selected_genres'])
        filtered_df = filtered_df[filtered_df['genres'].str.contains(pattern, case=False, na=False)]

    # Year Range Filter
    if filters.get('year_range'):
        min_yr, max_yr = filters['year_range']
        filtered_df = filtered_df[
            (filtered_df['release_year'] >= min_yr) & 
            (filtered_df['release_year'] <= max_yr)
        ]

    # Minimum Rating Filter
    if filters.get('min_rating'):
        filtered_df = filtered_df[filtered_df['vote_average'] >= filters['min_rating']]

    # Language Filter
    if filters.get('selected_language') and filters['selected_language'] != "All":
        filtered_df = filtered_df[filtered_df['original_language'] == filters['selected_language']]

    return filtered_df

def run_custom_query(sql_query):
    """Executes arbitrary SQL queries on PostgreSQL for the Query Explorer page."""
    engine = get_db_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(text(sql_query), conn)
    return df