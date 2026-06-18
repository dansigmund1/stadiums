from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import snowflake.connector
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"]
)

def get_conn():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database="STADIUMS_DB",
        schema="RAW_MARTS",
        role="TRANSFORMER"
    )

@app.get("/stadium-locations")
def get_stadium_locations():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM MART_STADIUM_LOCATIONS LIMIT 100")
    cols = [desc[0] for desc in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]

@app.get("/teams-by-division")
def teams_by_division():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM MART_TEAMS_BY_DIVISION")
    cols = [desc[0] for desc in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]

@app.get("/teams-by-league")
def teams_by_league():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM MART_TEAMS_BY_LEAGUE")
    cols = [desc[0] for desc in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]