import os
import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

@st.cache_resource
def get_db_engine():
    """Create one cached PostgreSQL engine. Prefer Streamlit secrets or environment variables."""
    try:
        cfg = st.secrets.get("postgres", {})
    except Exception:
        cfg = {}

    user = cfg.get("user") or os.getenv("PGUSER", "postgres")
    password = cfg.get("password") or os.getenv("PGPASSWORD")
    host = cfg.get("host") or os.getenv("PGHOST", "localhost")
    port = str(cfg.get("port") or os.getenv("PGPORT", "5432"))
    database = cfg.get("database") or os.getenv("PGDATABASE", "tmdb_movie_database")

    if not password:
        raise RuntimeError(
            "PostgreSQL password is not configured. Add [postgres] settings "
            "to .streamlit/secrets.toml or set PGPASSWORD."
        )

    url = URL.create(
        "postgresql+psycopg2",
        username=user,
        password=password,
        host=host,
        port=int(port),
        database=database,
    )
    return create_engine(url, pool_pre_ping=True)

get_engine = get_db_engine
