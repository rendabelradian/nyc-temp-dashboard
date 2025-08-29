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
    """Return season name (Northern Hemisphere)."""
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Spring"
    elif month in [6, 7, 8]:
        return "Summer"
    else:
        return "Fall"


def process_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Parse DATE column and extract time fields."""
    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    df["Hour"] = df["DATE"].dt.hour
    df["Year"] = df["DATE"].dt.year
    df["Month"] = df["DATE"].dt.month
    df["Day"] = df["DATE"].dt.date
    df["Season"] = df["Month"].apply(get_season)
    return df


def classify_hours(df: pd.DataFrame, mode: str, occ_start: int, occ_end: int) -> pd.DataFrame:
    """
    Label runtime hours based on user inputs.
    - mode: "Heating" or "Cooling"
    - occ_start, occ_end: operating hours window
    """
    if occ_start < occ_end:
        df = df[(df["Hour"] >= occ_start) & (df["Hour"] < occ_end)].copy()
    else:
        # Wrap-around case (e.g., 6PM–6AM)
        df = df[(df["Hour"] >= occ_start) | (df["Hour"] < occ_end)].copy()

    if mode == "Heating":
        df["Mode"] = np.where(df["TEMP_F"] < 50, "Heating", "Idle")
    else:  # Cooling
        df["Mode"] = np.where(df["TEMP_F"] >= 50, "Cooling", "Idle")

    return df


def aggregate_hours(df: pd.DataFrame) -> dict:
    """
    Aggregate runtime hours by day, month, year, season.
    Ensure we count unique hours, not duplicate reports.
    """
    # Drop duplicates so we only count each Day+Hour+Mode once
    df_unique = df.drop_duplicates(subset=["Day", "Hour", "Mode"])

    daily = df_unique.groupby(["Day", "Mode"]).size().unstack(fill_value=0)
    monthly = df_unique.groupby(["Year", "Month", "Mode"]).size().unstack(fill_value=0)
    annual = df_unique.groupby(["Year", "Mode"]).size().unstack(fill_value=0)
    seasonal = df_unique.groupby(["Year", "Season", "Mode"]).size().unstack(fill_value=0)

    return {
        "daily": daily,
        "monthly": monthly,
        "annual": annual,
        "seasonal": seasonal
    }


def process_pipeline(df: pd.DataFrame, mode: str, occ_start: int, occ_end: int) -> dict:
    """
    Full pipeline:
    1. Clean temperature
    2. Parse datetime
    3. Classify runtime hours (with user params)
    4. Aggregate results (unique hours only)
    """
    df = clean_temperature(df)
    df = process_datetime(df)
    df = classify_hours(df, mode, occ_start, occ_end)

    # Count only runtime (exclude Idle)
    runtime = df[df["Mode"] != "Idle"]

    results = aggregate_hours(runtime)
    return results
