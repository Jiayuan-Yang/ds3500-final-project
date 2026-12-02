import sqlite3
from pathlib import Path

from data_pipeline import clean_ames, load_ames

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "ames.db"


def build_database():
    """Create data/ames.db from the CSV (cleaned by data_pipeline)."""
    df = clean_ames(load_ames())
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("houses", conn, if_exists="replace", index=False)
    conn.close()


def get_connection():
    if not DB_PATH.exists():  # sqlite3.connect would silently create an empty file
        raise FileNotFoundError("Database not found. Run the API once to build it.")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
