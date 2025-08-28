# app/charts.py
import plotly.express as px

def plot_annual(annual_df):
    """
    Plot stacked bar of annual Heating vs Cooling hours.
    """
    fig = px.bar(
        annual_df,
        x="Year",
        y=["Heating", "Cooling"],
        title="Annual Heating vs Cooling Hours",
        barmode="stack"
    )
    return fig


def plot_monthly(monthly_df):
    """
    Plot stacked bar of monthly Heating vs Cooling hours.
    """
    monthly_df = monthly_df.copy()
    monthly_df["Month_Year"] = (
        monthly_df["Year"].astype(str) + "-" + monthly_df["Month"].astype(str).str.zfill(2)
    )

    fig = px.bar(
        monthly_df,
        x="Month_Year",
        y=["Heating", "Cooling"],
        title="Monthly Heating vs Cooling Hours",
        barmode="stack"
    )
    return fig


def plot_daily(daily_df, year_choice):
    """
    Plot daily Heating vs Cooling hours for a selected year.
    """
    daily_filtered = daily_df[daily_df["Day"].astype(str).str.startswith(str(year_choice))]

    fig = px.line(
        daily_filtered,
        x="Day",
        y=["Heating", "Cooling"],
        title=f"Daily Heating vs Cooling Hours ({year_choice})"
    )
    return fig


def plot_seasonal(seasonal_df, year_choice=None):
    """
    Plot seasonal Heating vs Cooling hours.
    If year_choice is provided, filter to that year only.
    """
    seasonal_df = seasonal_df.reset_index()

    if year_choice is not None:
        seasonal_df = seasonal_df[seasonal_df["Year"] == year_choice]

    fig = px.bar(
        seasonal_df,
        x="Season",
        y=["Heating", "Cooling"],
        color="Season",
        barmode="group",
        category_orders={"Season": ["Winter", "Spring", "Summer", "Fall"]},
        title=f"Seasonal Heating vs Cooling Hours ({year_choice if year_choice else 'All Years'})"
    )
    return fig
