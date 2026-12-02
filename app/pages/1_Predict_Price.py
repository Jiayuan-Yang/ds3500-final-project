import requests
import streamlit as st

from app.api_client import get_predict_options, post_predict

st.title("Predict a home's sale price")

try:
    options = get_predict_options()
except requests.RequestException:
    st.error("Can't reach the API. Start it with: python -m uvicorn main:app --reload")
    st.stop()

with st.form("predict_form"):
    # DATASET: widgets must match HouseFeatures in src/models.py
    neighborhood = st.selectbox("Neighborhood", options["categories"]["neighborhood"])
    gr_liv_area = st.number_input("Living area (sq ft)", 300, 6000, 1500, step=50)
    total_bsmt_sf = st.number_input("Basement area (sq ft)", 0, 6500, 800, step=50)
    year_built = st.number_input("Year built", 1800, 2026, 1975)
    overall_qual = st.slider("Overall quality (1 = poor, 10 = excellent)", 1, 10, 5)
    col1, col2, col3 = st.columns(3)
    bedroom_abvgr = col1.slider("Bedrooms", 0, 10, 3)
    full_bath = col2.slider("Full baths", 0, 5, 1)
    garage_cars = col3.slider("Garage (cars)", 0, 5, 1)
    submitted = st.form_submit_button("Predict")

if submitted:
    payload = {
        "gr_liv_area": gr_liv_area, "overall_qual": overall_qual, "year_built": year_built,
        "total_bsmt_sf": total_bsmt_sf, "garage_cars": garage_cars, "full_bath": full_bath,
        "bedroom_abvgr": bedroom_abvgr, "neighborhood": neighborhood,
    }
    try:
        price = post_predict(payload)
        st.metric("Predicted sale price", f"${price:,.0f}")
        mae = options["test_metrics"]["mae"]
        st.caption(f"Typical error on held-out sales: about ±${mae:,.0f} (MAE). "
                   "Based on Ames, Iowa sales from 2006-2010.")
    except ValueError as e:
        st.error(str(e))
    except requests.RequestException:
        st.error("The prediction request failed. Is the API running?")
