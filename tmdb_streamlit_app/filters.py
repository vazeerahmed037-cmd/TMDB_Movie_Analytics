import pandas as pd
import streamlit as st
from sqlalchemy import text
from db_connection import get_db_engine

st.success("✅ Page 1_Filters is active and running!")

DEFAULTS = {
    "filter_genres": [],
    "filter_years": None,
    "filter_min_rating": 0.0,
    "filter_language": "All languages",
}

def initialize_filter_state(years=None):
    if years and len(years) > 0:
        default_years = (int(years[0]), int(years[-1]))
    else:
        default_years = (2000, 2026)

    if "filter_genres" not in st.session_state:
        st.session_state["filter_genres"] = DEFAULTS["filter_genres"]
    if "filter_years" not in st.session_state or st.session_state["filter_years"] is None:
        st.session_state["filter_years"] = default_years
    if "filter_min_rating" not in st.session_state:
        st.session_state["filter_min_rating"] = DEFAULTS["filter_min_rating"]
    if "filter_language" not in st.session_state:
        st.session_state["filter_language"] = DEFAULTS["filter_language"]

@st.cache_data(ttl=300)
def get_filter_options():
    engine = get_db_engine()
    with engine.connect() as conn:
        try:
            df_movies = pd.read_sql_query(text("""
                SELECT release_date 
                FROM public.movies 
                WHERE release_date IS NOT NULL
            """), conn)
        except Exception:
            df_movies = pd.DataFrame()
        
        years_set = set()
        for _, row in df_movies.iterrows():
            rd = row["release_date"]
            if pd.notna(rd):
                try:
                    parsed_date = pd.to_datetime(rd, errors="coerce")
                    if pd.notna(parsed_date):
                        years_set.add(int(parsed_date.year))
                except Exception:
                    pass
        
        years = sorted(list(years_set))
        if not years:
            years = [2000, 2026] # Fallback bounds

        try:
            languages = pd.read_sql_query(text("""
                SELECT DISTINCT original_language 
                FROM public.movies 
                WHERE original_language IS NOT NULL AND original_language <> ''
                ORDER BY original_language
            """), conn)["original_language"].tolist()
        except Exception:
            languages = []

        try:
            genres = pd.read_sql_query(text("""
                SELECT genre_name FROM public.genres ORDER BY genre_name
            """), conn)["genre_name"].dropna().tolist()
        except Exception:
            genres = []
        
    return genres, years, languages

def get_filter_values():
    genres, years, languages = get_filter_options()
    initialize_filter_state(years)
    
    f_years = st.session_state.get("filter_years")
    if not f_years or not isinstance(f_years, (list, tuple)) or len(f_years) != 2:
        f_years = (int(years[0]), int(years[-1]))
        st.session_state["filter_years"] = f_years

    return {
        "genres": st.session_state["filter_genres"],
        "years": f_years,
        "min_rating": float(st.session_state["filter_min_rating"]),
        "language": st.session_state["filter_language"],
    }

def movie_filter_sql(filters, alias="m"):
    clauses = ["1=1"]
    params = {"min_rating": filters["min_rating"]}
    clauses.append(f"COALESCE({alias}.vote_average, 0) >= :min_rating")

    years = filters.get("years")
    if years:
        clauses.append(f"""
            EXTRACT(YEAR FROM NULLIF({alias}.release_date::text, '')::date)::int BETWEEN :year_min AND :year_max
        """)
        params["year_min"], params["year_max"] = int(years[0]), int(years[1])

    language = filters.get("language", "All languages")
    if language and language != "All languages":
        clauses.append(f"{alias}.original_language = :language")
        params["language"] = language

    genres = filters.get("genres") or []
    if genres:
        clauses.append(f"""
            EXISTS (
                SELECT 1
                FROM public.movie_genres mgf
                JOIN public.genres gf ON gf.genre_id = mgf.genre_id
                WHERE mgf.movie_id = {alias}.movie_id
                  AND gf.genre_name = ANY(:genres)
            )
        """)
        params["genres"] = genres

    return " AND ".join(clauses), params

def load_filtered_movies(filters):
    where_sql, params = movie_filter_sql(filters)
    query = f"""
        SELECT m.movie_id, m.title,
               EXTRACT(YEAR FROM NULLIF(m.release_date::text, '')::date)::int AS release_year,
               m.release_date, m.vote_average, m.vote_count, m.popularity,
               m.budget, m.revenue, m.original_language
        FROM public.movies m
        WHERE {where_sql}
        ORDER BY m.title
    """
    with get_db_engine().connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params)

def get_movie_genres(movie_ids=None):
    if movie_ids is not None and len(movie_ids) == 0:
        return pd.DataFrame(columns=["movie_id", "genre_name"])
    query = """
        SELECT mg.movie_id, g.genre_name
        FROM public.movie_genres mg
        JOIN public.genres g ON g.genre_id = mg.genre_id
    """
    params = {}
    if movie_ids is not None:
        query += " WHERE mg.movie_id = ANY(:movie_ids)"
        params["movie_ids"] = [int(x) for x in movie_ids]
    with get_db_engine().connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params)

def get_filtered_actor_count(movie_ids):
    if len(movie_ids) == 0:
        return 0
    query = text("""
        SELECT COUNT(DISTINCT c.person_id) AS actor_count
        FROM public.cast c
        WHERE c.movie_id = ANY(:movie_ids)
    """)
    with get_db_engine().connect() as conn:
        result = conn.execute(query, {"movie_ids": [int(x) for x in movie_ids]}).scalar()
    return int(result or 0)

def count_genres_represented(movie_ids):
    if len(movie_ids) == 0:
        return 0
    query = text("""
        SELECT COUNT(DISTINCT mg.genre_id)
        FROM public.movie_genres mg
        WHERE mg.movie_id = ANY(:movie_ids)
    """)
    with get_db_engine().connect() as conn:
        result = conn.execute(query, {"movie_ids": [int(x) for x in movie_ids]}).scalar()
    return int(result or 0)