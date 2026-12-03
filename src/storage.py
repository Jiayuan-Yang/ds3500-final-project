from src.database import get_connection

def get_neighborhoods() -> list:
    """Neighborhoods stored in the database (used for the prediction form dropdown)."""
    conn = get_connection()
    try:
        rows = conn.execute("SELECT DISTINCT neighborhood FROM houses ORDER BY neighborhood").fetchall()
    finally:
        conn.close()
    return [r["neighborhood"] for r in rows]
