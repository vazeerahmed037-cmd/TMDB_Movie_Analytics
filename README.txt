TMDB Movie Analytics UI Upgrade

Files:
- db_connection.py: PostgreSQL engine; configure credentials with .streamlit/secrets.toml or environment variables.
- filters.py: shared filter logic and PostgreSQL data access.
- dashboard.py: reusable KPI cards, charts, insights, and movie spotlight cards.
- pages/1_Filters.py: interactive filter/discovery page.
- pages/2_Dashboard.py: analytics dashboard.
- pages/3_Query_Explorer.py: saved SQL queries, safe read-only query editor, result table, CSV export, and chart builder.

Before running:
1. Back up your existing files.
2. Ensure your project has pandas, streamlit, sqlalchemy, psycopg2-binary, and plotly installed.
3. Configure `.streamlit/secrets.toml`:
   [postgres]
   user = "postgres"
   password = "YOUR_PASSWORD"
   host = "localhost"
   port = 5432
   database = "tmdb_movie_database"
4. Place the files at the matching paths in your project.
5. Launch the existing home entry file (for example: `streamlit run Home.py`).

Schema assumptions from the code you shared:
public.movies: movie_id, title, release_date, vote_average, vote_count, popularity, budget, revenue, original_language, runtime, overview
public.genres: genre_id, genre_name
public.movie_genres: movie_id, genre_id
public.cast: movie_id, person_id

Notes:
- Movie spotlight uses styled data cards, not posters, because no poster_path column was shown in the supplied schema. If your movies table has poster_path, it can be added.
- Revenue/budget values <= 0 are treated as unknown in the summary insights, consistent with the TMDB zero-value note.
- Query Explorer blocks common write/DDL statements and sets the transaction read-only. For production use, also configure the database account itself with SELECT-only privileges.
- The saved query "Top 10 movies by rating" uses a minimum vote_count threshold to reduce very-low-vote outliers.
