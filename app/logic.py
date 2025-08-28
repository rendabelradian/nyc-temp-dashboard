# app/logic.py
import pandas as pd
import numpy as np

def clean_temperature(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean NOAA TMP column:
    - Strip quality flag
    - Convert tenths of °C to °F
    """
    # Keep only numeric part before comma
    df["TMP"] = df["TMP"].astype(str).str.split(",").str[0]

    # Convert to numeric (tenths of °C)
    df["TMP"] = pd.to_numeric(df["TMP"], errors="coerce") / 10.0

    # Convert to °F
    df["TEMP_F"] = df["TMP"] * 9/5 + 32

    return df


def get_season(month: int) -> str:
    """
    Return season name given a month (Northern Hemisphere).
    """
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Spring"
    elif month in [6, 7, 8]:
        return "Summer"
    else:
        return "Fall"


def process_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse DATE column and extract useful time fields.
    """
    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    df["Hour"] = df["DATE"].dt.hour
    df["Year"] = df["DATE"].dt.year
    df["Month"] = df["DATE"].dt.month
    df["Day"] = df["DATE"].dt.date
    df["Season"] = df["Month"].apply(get_season)
    return df


def classify_hours(df: pd.DataFrame) -> pd.DataFrame:
    """
    Label hours as Heating vs Cooling based on TEMP_F.
    Only keep occupied hours: 6 AM - 6 PM.
    """
    df = df[(df["Hour"] >= 6) & (df["Hour"] < 18)].copy()
    df["Mode"] = np.where(df["TEMP_F"] < 50, "Heating", "Cooling")
    return df


def aggregate_hours(df: pd.DataFrame) -> dict:
    """
    Aggregate heating vs cooling hours by day, month, year, season.
    Returns dict of DataFrames.
    """
    daily = df.groupby(["Day", "Mode"]).size().unstack(fill_value=0)
    monthly = df.groupby(["Year", "Month", "Mode"]).size().unstack(fill_value=0)
    annual = df.groupby(["Year", "Mode"]).size().unstack(fill_value=0)
    seasonal = df.groupby(["Year", "Season", "Mode"]).size().unstack(fill_value=0)

    return {
        "daily": daily,
        "monthly": monthly,
        "annual": annual,
        "seasonal": seasonal
    }


def process_pipeline(df: pd.DataFrame) -> dict:
    """
    Full pipeline:
    1. Clean temperature
    2. Parse datetime
    3. Classify hours
    4. Aggregate results
    """
    df = clean_temperature(df)
    df = process_datetime(df)
    df = classify_hours(df)
    results = aggregate_hours(df)
    return results
