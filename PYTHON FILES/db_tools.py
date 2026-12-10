
import sqlite3
import pandas as pd
from pathlib import Path


# Database file location
BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "prices.db"


def get_conn():
    """Open SQLite database connection."""

    conn = sqlite3.connect(DB_FILE)

    # Enable foreign key support
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def q(sql, params=None):
    """Run SQL SELECT query and return a DataFrame."""

    conn = get_conn()

    try:
        return pd.read_sql_query(
            sql,
            conn,
            params=params
        )

    finally:
        conn.close()
