# UAEU Research Hub Demo (PostgreSQL)

This version uses PostgreSQL instead of SQLite.

## Demo users
- `admin1`
- `faculty1`
- `student1`

## Option 1: connect to an existing PostgreSQL database
Set a `DATABASE_URL` environment variable before running:

```bash
export DATABASE_URL='postgresql://postgres:postgres@localhost:5432/uaeu_research_hub'
pip install -r requirements.txt
streamlit run app.py
```

The app will auto-create the tables and seed demo data the first time it runs.

## Option 2: run PostgreSQL locally with Docker
```bash
docker run --name uaeu-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=uaeu_research_hub \
  -p 5432:5432 \
  -d postgres:16

export DATABASE_URL='postgresql://postgres:postgres@localhost:5432/uaeu_research_hub'
pip install -r requirements.txt
streamlit run app.py
```

## Resetting demo data
Use the **Reset Demo** button inside the app. It drops and recreates the schema, then re-seeds the PostgreSQL database.

## Notes
- Data persists in PostgreSQL across restarts.
- The app still uses `st.session_state` only for UI state such as the logged-in user and active chat.
- If your PostgreSQL user cannot create databases automatically, create the database manually first, then run the app.
