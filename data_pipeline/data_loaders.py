from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "AmesHousing.csv"

def load_ames(path=CSV_PATH):
    """Read the raw Ames CSV. PID is read as text to keep its leading zeros."""
    return pd.read_csv(path, dtype={"PID": str})
