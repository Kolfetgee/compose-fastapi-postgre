import os

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/")
def root():
    return {"message": "FastAPI app is running"}


@app.get("/db-check")
def db_check():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise HTTPException(503, "Database not configured")
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            version = conn.execute("SELECT version()").fetchone()[0]
    except psycopg.Error:
        raise HTTPException(503, "Database unavailable") from None

    return {
        "status": "ok",
        "postgres_version": version,
    }
