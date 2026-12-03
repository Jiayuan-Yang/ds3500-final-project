import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

def valid_payload():
    opts = client.get("/predict/options")
    if opts.status_code == 503:
        pytest.skip("Run python -m model.train and python -m scripts.load_data first")
    neighborhood = opts.json()["categories"]["neighborhood"][0]
    # DATASET: keep in sync with HouseFeatures
    return {"gr_liv_area": 1500, "overall_qual": 6, "year_built": 1975, "total_bsmt_sf": 800,
            "garage_cars": 2, "full_bath": 2, "bedroom_abvgr": 3, "neighborhood": neighborhood}


def test_valid_input_returns_sensible_price():
    r = client.post("/predict", json=valid_payload())
    assert r.status_code == 200
    price = r.json()["prediction"]
    assert isinstance(price, float)
    assert 20_000 < price < 1_000_000


@pytest.mark.parametrize("field,bad_value", [
    ("gr_liv_area", -5),
    ("overall_qual", 99),
    ("year_built", 1200),
    ("garage_cars", 20),
])
def test_invalid_input_returns_422(field, bad_value):
    payload = valid_payload()
    payload[field] = bad_value
    assert client.post("/predict", json=payload).status_code == 422


def test_missing_field_returns_422():
    payload = valid_payload()
    del payload["gr_liv_area"]
    assert client.post("/predict", json=payload).status_code == 422


def test_unknown_neighborhood_returns_422():
    payload = valid_payload()
    payload["neighborhood"] = "Nowhere"
    assert client.post("/predict", json=payload).status_code == 422
