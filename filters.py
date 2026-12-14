import pandas as pd
import streamlit as st
from sqlalchemy import text
from db_connection import get_db_engine

DEFAULTS = {
    "filter_genres": [],
    "filter_years": None,
    "filter_min_rating": 0.0,
    "filter_language": "All languages",
}

@st.cache_data(ttl=300)
def get_filter_options():
    """Return genres, available release years, and languages from the normalized schema."""
    with get_db_engine().connect() as conn:
        genres = pd.read_sql_query(text("""
            SELECT genre_name
            FROM public.genres
            WHERE genre_name IS NOT NULL
            ORDER BY genre_name
        """), conn)["genre_name"].dropna().astype(str).tolist()

        years_df = pd.read_sql_query(text("""
            SELECT DISTINCT EXTRACT(YEAR FROM release_date::date)::int AS year
            FROM public.movies
            WHERE release_date IS NOT NULL
              AND release_date::text ~ '^\\d{4}-\\d{2}-\\d{2}'
            ORDER BY year
        """), conn)
        years = years_df["year"].dropna().astype(int).tolist()

        languages = pd.read_sql_query(text("""
            SELECT DISTINCT original_language
            FROM public.movies
            WHERE original_language IS NOT NULL AND TRIM(original_language) <> ''
            ORDER BY original_language
        """), conn)["original_language"].dropna().astype(str).tolist()

    if not years:
        years = [1980, 2026]
    return genres, years, languages

def initialize_filter_state(years=None):
    years = years or [1980, 2026]
    year_bounds = (int(min(years)), int(max(years)))
    if year_bounds[0] == year_bounds[1]:
        year_bounds = (year_bounds[0], year_bounds[1])

    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value

    current = st.session_state.get("filter_years")
    if not isinstance(current, (tuple, list)) or len(current) != 2:
        st.session_state["filter_years"] = year_bounds
    else:
        lo = max(year_bounds[0], min(int(current[0]), year_bounds[1]))
        hi = max(lo, min(int(current[1]), year_bounds[1]))
        st.session_state["filter_years"] = (lo, hi)

def get_filter_values():
    _, years, _ = get_filter_options()
    initialize_filter_state(years)
    return {
        "genres": st.session_state["filter_genres"],
        "years": tuple(st.session_state["filter_years"]),
        "min_rating": float(st.session_state["filter_min_rating"]),
        "language": st.session_state["filter_language"],
    }

def movie_filter_sql(filters, alias="m"):
    # alias is an internal constant supplied by this project, never user input.
    clauses = ["1=1", f"COALESCE({alias}.vote_average, 0) >= :min_rating"]
    params = {"min_rating": float(filters.get("min_rating", 0))}
    years = filters.get("years")
    if years and len(years) == 2:
        clauses.append(
            f"({alias}.release_date IS NOT NULL AND "
            f"EXTRACT(YEAR FROM NULLIF({alias}.release_date::text, '')::date)::int "
            "BETWEEN :year_min AND :year_max)"
        )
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
        params["genres"] = list(genres)
    return " AND ".join(clauses), params

@st.cache_data(ttl=180)
def load_filtered_movies(filters):
    where_sql, params = movie_filter_sql(filters)
    query = f"""
        SELECT m.movie_id, m.title,
               EXTRACT(YEAR FROM NULLIF(m.release_date::text, '')::date)::int AS release_year,
               m.release_date, m.vote_average, m.vote_count, m.popularity,
               m.budget, m.revenue, m.original_language, m.runtime, m.overview
        FROM public.movies m
        WHERE {where_sql}
        ORDER BY m.title
    """
    with get_db_engine().connect() as conn:
        df = pd.read_sql_query(text(query), conn, params=params)
    for col in ["vote_average", "vote_count", "popularity", "budget", "revenue", "runtime"]:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df

@st.cache_data(ttl=300)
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
    with get_db_engine().connect() as conn:
        value = conn.execute(text("""
            SELECT COUNT(DISTINCT c.person_id)
            FROM public.cast c
            WHERE c.movie_id = ANY(:movie_ids)
        """), {"movie_ids": [int(x) for x in movie_ids]}).scalar()
    return int(value or 0)

def count_genres_represented(movie_ids):
    if len(movie_ids) == 0:
        return 0
    with get_db_engine().connect() as conn:
        value = conn.execute(text("""
            SELECT COUNT(DISTINCT mg.genre_id)
            FROM public.movie_genres mg
            WHERE mg.movie_id = ANY(:movie_ids)
        """), {"movie_ids": [int(x) for x in movie_ids]}).scalar()
    return int(value or 0)
