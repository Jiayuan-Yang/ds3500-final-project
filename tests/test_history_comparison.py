from pathlib import Path

from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from app import api_client
from main import app

PAGE = Path(__file__).resolve().parents[1] / "app/pages/2_Prediction_History.py"


def test_compare_two_saved_estimates_and_respect_history_filter(monkeypatch):
    client = TestClient(app)
    features = {
        "gr_liv_area": 1500,
        "bedroom_abvgr": 3,
        "full_bath": 2,
        "neighborhood": "CollgCr",
        "overall_qual": 6,
        "year_built": 1975,
        "total_bsmt_sf": 800,
        "garage_cars": 2,
    }
    for payload in (features, {**features, "neighborhood": "NAmes", "bedroom_abvgr": 4}):
        response = client.post("/predict", json=payload)
        assert response.status_code == 200, response.text

    def get_history(params):
        response = client.get("/history", params=params)
        assert response.status_code == 200, response.text
        return response.json()

    monkeypatch.setattr(api_client, "get_history", get_history)
    newer, older = get_history({})
    page = AppTest.from_file(str(PAGE), default_timeout=20).run()
    assert not page.exception
    assert len(page.multiselect) == 1
    assert not page.metric

    page.multiselect[0].set_value([older["id"]]).run()
    assert not page.exception
    assert not page.metric

    page.multiselect[0].set_value([older["id"], newer["id"]]).run()
    assert not page.exception
    metrics = {metric.label: metric.value for metric in page.metric}
    assert metrics[f"Baseline #{older['id']}"] == f"${older['predicted_price']:,.2f}"
    assert metrics[f"Comparison #{newer['id']}"] == f"${newer['predicted_price']:,.2f}"
    difference = metrics["Price difference"].replace("−", "-").replace("$", "").replace(",", "")
    assert float(difference) == round(newer["predicted_price"] - older["predicted_price"], 2)

    comparison = page.dataframe[1].value.set_index("Input")
    assert comparison.loc["Bedrooms", f"Baseline #{older['id']}"] == "3"
    assert comparison.loc["Bedrooms", f"Comparison #{newer['id']}"] == "4"
    assert comparison.loc["Neighborhood", "Changed"]
    assert not comparison.loc["Living area (sq ft)", "Changed"]

    page.sidebar.text_input[0].set_value("CollgCr").run()
    assert not page.exception
    assert not page.multiselect
    assert not page.metric
    assert len(page.dataframe[0].value) == 1
