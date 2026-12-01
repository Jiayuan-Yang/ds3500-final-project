"""Reusable analysis page. All information comes through HTTP API calls."""
import os
import altair as alt
import pandas as pd
import requests
import streamlit as st


def request_data(base_url, route, params=None):
    try:
        response = requests.get(base_url.rstrip("/") + route, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as error:
        try:
            detail = error.response.json().get("detail", "Request failed")
        except ValueError:
            detail = "Unexpected server response."
        st.error(f"API error: {detail}")
    except (requests.RequestException, ValueError):
        st.error("Cannot load API data. Check the backend address and start FastAPI.")
    return None


def render_insights(api_url=None):
    base_url = api_url or os.environ.get("API_URL", "http://127.0.0.1:8013")
    st.title("Model Insights & Comparable Homes")
    st.caption("Ames Housing · Historical 2006–2010 sale prices in USD")
    st.info("These results describe a historical Ames model. They do not estimate current market values.")
    model_tab, comparable_tab = st.tabs(["Model insights", "Comparable homes"])
    with model_tab:
        report = request_data(base_url, "/model-info")
        if report is not None:
            st.subheader(report["model_name"])
            st.caption(f"Model ID: {report['model_id']} · {report['test_rows']} held-out rows · {report['split_description']}")
            c1, c2, c3 = st.columns(3)
            c1.metric("MAE · USD", f"${report['metrics']['mae']:,.0f}")
            c2.metric("RMSE · USD", f"${report['metrics']['rmse']:,.0f}")
            c3.metric("R²", f"{report['metrics']['r2']:.3f}")
            st.subheader("Which inputs does this model rely on?")
            st.caption(report["importance_method"])
            importance = pd.DataFrame(report["feature_importances"])
            bars = alt.Chart(importance).mark_bar(color="#287D8E").encode(
                x=alt.X("importance:Q", title="Decrease in held-out R² when shuffled"),
                y=alt.Y("feature:N", sort="-x", title="Input feature"),
                tooltip=["feature:N", alt.Tooltip("importance:Q", format=".4f"), alt.Tooltip("std:Q", format=".4f")])
            st.altair_chart(bars, use_container_width=True)
            st.caption("Higher means the model relied more on this input. Values are not percentages or causal effects; correlated inputs can share importance.")
            st.subheader("Predicted vs. actual sale prices")
            points = pd.DataFrame(report["evaluation_points"])
            lower = min(points.actual.min(), points.predicted.min())
            upper = max(points.actual.max(), points.predicted.max())
            scatter = alt.Chart(points).mark_circle(size=40, opacity=0.45, color="#287D8E").encode(
                x=alt.X("actual:Q", title="Actual sale price (USD)", scale=alt.Scale(zero=False)),
                y=alt.Y("predicted:Q", title="Predicted sale price (USD)", scale=alt.Scale(zero=False)),
                tooltip=[alt.Tooltip("actual:Q", format="$,.0f"), alt.Tooltip("predicted:Q", format="$,.0f")])
            diagonal = alt.Chart(pd.DataFrame({"actual": [lower, upper], "predicted": [lower, upper]})).mark_line(color="#D07C33", strokeDash=[5, 5]).encode(x="actual:Q", y="predicted:Q")
            st.altair_chart(scatter + diagonal, use_container_width=True)
            st.caption(f"{len(points)} held-out points shown. The dashed line indicates a perfect prediction.")
            with st.expander("Data and interpretation"):
                st.write(report["dataset"])
                for note in report["notes"]:
                    st.write("• " + note)
    with comparable_tab:
        st.subheader("Find actual sales with similar characteristics")
        st.caption("Exact neighborhood and bedroom count; living area within your selected percentage. Results are ordered by closest area.")
        neighborhoods = request_data(base_url, "/comparables/neighborhoods")
        if neighborhoods:
            with st.form("person3_comparables"):
                c1, c2 = st.columns(2)
                neighborhood = c1.selectbox("Neighborhood", neighborhoods,
                    index=neighborhoods.index("NAmes") if "NAmes" in neighborhoods else 0)
                bedrooms = c1.number_input("Bedrooms above ground", min_value=0, max_value=10, value=3, step=1)
                area = c2.number_input("Above-ground living area (sq ft)", min_value=1, max_value=10000, value=1500, step=50)
                tolerance = c2.slider("Living area tolerance (%)", 0, 50, 20)
                limit = st.slider("Maximum comparable homes", 1, 50, 10)
                submitted = st.form_submit_button("Find comparable homes", type="primary")
            if submitted:
                result = request_data(base_url, "/comparables", params={
                    "neighborhood": neighborhood, "living_area": area, "bedrooms": bedrooms,
                    "size_tolerance": tolerance / 100, "limit": limit})
                if result is not None:
                    st.caption(f"Submitted search: {result['neighborhood']}, {result['bedrooms']} bedrooms, {result['min_area']:,.0f}–{result['max_area']:,.0f} sq ft.")
                    if result["homes"]:
                        table = pd.DataFrame(result["homes"])
                        st.success(f"Found {result['count']} comparable homes.")
                        st.dataframe(table, hide_index=True, width="stretch",
                            column_config={"sale_price": st.column_config.NumberColumn("Actual sale price · USD", format="$%.0f"),
                                           "living_area": "Living area · sq ft", "source_id": "Ames PID"})
                        st.caption(result["price_basis"] + " Sales span different years and property conditions; this is context, not an appraisal.")
                    else:
                        st.info("No matching sales. Try a wider area tolerance or another neighborhood.")
        elif neighborhoods == []:
            st.info("No comparable homes have been imported yet.")

if __name__ == "__main__":
    st.set_page_config(page_title="Ames Model Insights", page_icon="🏡", layout="wide")
    render_insights()
