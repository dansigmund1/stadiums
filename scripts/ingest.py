"""
pro_stadiums.csv → Snowflake RAW schema ingestion script
Usage: python ingest.py [--csv PATH] [--truncate]
"""
 
import os
import csv
import argparse
import logging
from pathlib import Path
from dotenv import load_dotenv
import snowflake.connector
from snowflake.connector import DictCursor
 
load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)
 
# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------
 
DDL_DATABASE = "CREATE DATABASE IF NOT EXISTS STADIUMS_DB;"
 
DDL_SCHEMA = "CREATE SCHEMA IF NOT EXISTS STADIUMS_DB.RAW;"
 
DDL_TABLE = """
CREATE TABLE IF NOT EXISTS STADIUMS_DB.RAW.RAW_STADIUMS (
    TEAM        VARCHAR(100)  NOT NULL,
    LEAGUE      VARCHAR(50)   NOT NULL,
    DIVISION    VARCHAR(100)  NOT NULL,
    LAT         FLOAT         NOT NULL,
    LONG        FLOAT         NOT NULL,
    _LOADED_AT  TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);
"""
 
INSERT_SQL = """
INSERT INTO STADIUMS_DB.RAW.RAW_STADIUMS
    (TEAM, LEAGUE, DIVISION, LAT, LONG)
VALUES
    (%s, %s, %s, %s, %s)
"""
 
# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
 
def get_connection():
    required = ["SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD",
                "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_ROLE"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        raise EnvironmentError(f"Missing env vars: {', '.join(missing)}")
 
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        role=os.environ["SNOWFLAKE_ROLE"],
    )
 
 
def read_csv(path: Path) -> list[tuple]:
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                rows.append((
                    row["Team"].strip(),
                    row["League"].strip(),
                    row["Division"].strip(),
                    float(row["Lat"]),
                    float(row["Long"]),
                ))
            except (KeyError, ValueError) as e:
                log.warning(f"Skipping row {i}: {e} — {dict(row)}")
    return rows
 
 
def setup_objects(cur):
    for stmt in [DDL_DATABASE, DDL_SCHEMA, DDL_TABLE]:
        cur.execute(stmt)
        log.info(f"Executed: {stmt.strip()[:60]}…")
 
 
def truncate_table(cur):
    cur.execute("TRUNCATE TABLE IF EXISTS STADIUMS_DB.RAW.RAW_STADIUMS;")
    log.info("Table truncated.")
 
 
def load_rows(cur, rows: list[tuple]) -> int:
    cur.executemany(INSERT_SQL, rows)
    return len(rows)
 
 
# def verify(cur) -> int:
#     cur.execute("SELECT COUNT(*) AS n FROM STADIUMS_DB.RAW.RAW_STADIUMS;")
#     return cur.fetchone()[0]

def verify(cur) -> int:
    cur.execute("SELECT COUNT(*) AS n FROM STADIUMS_DB.RAW.RAW_STADIUMS;")
    return cur.fetchone()["N"]
 
# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
 
def main():
    parser = argparse.ArgumentParser(description="Load stadiums CSV into Snowflake RAW schema")
    parser.add_argument("--csv", default="pro_stadiums.csv", help="Path to CSV file (default: pro_stadiums.csv)")
    parser.add_argument("--truncate", action="store_true", help="Truncate table before loading")
    args = parser.parse_args()
 
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = Path(os.path.join(BASE_DIR, "data", args.csv))
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
 
    log.info(f"Reading {csv_path}…")
    rows = read_csv(csv_path)
    log.info(f"Parsed {len(rows)} rows.")
 
    log.info("Connecting to Snowflake…")
    conn = get_connection()
 
    try:
        with conn.cursor(DictCursor) as cur:
            setup_objects(cur)
 
            if args.truncate:
                truncate_table(cur)
 
            log.info("Loading rows…")
            loaded = load_rows(cur, rows)
            conn.commit()
            log.info(f"Inserted {loaded} rows.")
 
            count = verify(cur)
            log.info(f"Verification: {count} rows in STADIUMS_DB.RAW.RAW_STADIUMS ✓")
 
    finally:
        conn.close()
        log.info("Connection closed.")
 
 
if __name__ == "__main__":
    main()