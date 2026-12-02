import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "model.joblib"
METRICS_PATH = ROOT / "model" / "metrics.json"

_cache = {}  # filled on first use, so the files are read only once


class ModelNotFoundError(Exception):
    """Raised when model.joblib or metrics.json has not been created yet."""


def _load():
    """Load the model and metrics once; return (model, info)."""
    if not _cache:
        if not MODEL_PATH.exists() or not METRICS_PATH.exists():
            raise ModelNotFoundError("Model files not found. Run: python -m model.train")
        _cache["model"] = joblib.load(MODEL_PATH)
        _cache["info"] = json.loads(METRICS_PATH.read_text())
    return _cache["model"], _cache["info"]


def get_info() -> dict:
    """Feature names, allowed categories and metrics saved by train.py."""
    _, info = _load()
    return info


def predict(features: dict) -> float:
    """features: {feature_name: value}. Returns the predicted price in dollars."""
    model, info = _load()
    row = pd.DataFrame([features])[info["features"]]
    return float(model.predict(row)[0])
