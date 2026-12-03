import pandas as pd
# DATASET: Ames. Everything that depends on the dataset is defined here.
TARGET = "sale_price"
NUMERIC_FEATURES = [
    "gr_liv_area", "overall_qual", "year_built", "total_bsmt_sf",
    "garage_cars", "full_bath", "bedroom_abvgr",
]
CATEGORICAL_FEATURES = ["neighborhood"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def clean_ames(df):
    """Snake_case the columns, keep what we use, fix missing values, drop outliers."""
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_").replace("/", "_") for c in df.columns]
    df = df.rename(columns={"saleprice": TARGET})

    df = df[["pid"] + FEATURES + [TARGET]]

    # No basement / no garage is stored as a missing value; that means 0.
    df["total_bsmt_sf"] = df["total_bsmt_sf"].fillna(0)
    df["garage_cars"] = df["garage_cars"].fillna(0)
    df = df.dropna()

    # The dataset's authors recommend dropping the few huge houses (> 4000 sq ft).
    df = df[df["gr_liv_area"] <= 4000]
    return df.reset_index(drop=True)
