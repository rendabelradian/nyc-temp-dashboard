# app/charts.py
import plotly.express as px

def plot_annual(annual_df, equip_mode: str):
    """
    Plot annual runtime hours with an average line.
    Excludes 2025 since it's incomplete.
    """
    # Exclude 2025
    annual_df = annual_df[annual_df["Year"] < 2025]

    if equip_mode in annual_df.columns:
        plot_df = annual_df[["Year", equip_mode]]

        # Calculate average
        avg_value = plot_df[equip_mode].mean()

        fig = px.bar(
            plot_df,
            x="Year",
            y=equip_mode,
            title=f"Annual {equip_mode} Hours (Excluding 2025)",
            labels={equip_mode: "Hours"}
        )

        # Add average line
        fig.add_hline(
            y=avg_value,
            line_dash="dot",
            line_color="green",
            annotation_text=f"Avg {equip_mode}: {avg_value:.0f}",
            annotation_position="top left"
        )

        return fig
    else:
        return None


def plot_monthly(monthly_df, equip_mode: str):
    """
    Plot bar chart of monthly runtime hours for the selected equipment type.
    """
    monthly_df = monthly_df.copy()
    monthly_df["Month_Year"] = (
        monthly_df["Year"].astype(str) + "-" + monthly_df["Month"].astype(str).str.zfill(2)
    )

    if equip_mode in monthly_df.columns:
        plot_df = monthly_df[["Month_Year", equip_mode]]
        fig = px.bar(
            plot_df,
            x="Month_Year",
            y=equip_mode,
            title=f"Monthly {equip_mode} Hours",
            labels={equip_mode: "Hours"}
        )
        return fig
    else:
        return None


def plot_daily(daily_df, year_choice, equip_mode: str):
    """
    Plot daily runtime hours for the selected year and equipment type.
    """
    daily_filtered = daily_df[daily_df["Day"].astype(str).str.startswith(str(year_choice))]

    if equip_mode in daily_filtered.columns:
        plot_df = daily_filtered[["Day", equip_mode]]
        fig = px.line(
            plot_df,
            x="Day",
            y=equip_mode,
            title=f"Daily {equip_mode} Hours ({year_choice})",
            labels={equip_mode: "Hours"}
        )
        return fig
    else:
        return None


def plot_seasonal(seasonal_df, equip_mode: str, year_choice=None):
    """
    Plot seasonal runtime hours for the selected equipment type.
    If year_choice is provided, filter to that year only.
    """
    seasonal_df = seasonal_df.reset_index()

    if year_choice is not None:
        seasonal_df = seasonal_df[seasonal_df["Year"] == year_choice]

    if equip_mode in seasonal_df.columns:
        plot_df = seasonal_df[["Season", "Year", equip_mode]]
        fig = px.bar(
            plot_df,
            x="Season",
            y=equip_mode,
            color="Season",
            barmode="group",
            category_orders={"Season": ["Winter", "Spring", "Summer", "Fall"]},
            title=f"Seasonal {equip_mode} Hours ({year_choice if year_choice else 'All Years'})",
            labels={equip_mode: "Hours"}
        )
        return fig
    else:
        return None
