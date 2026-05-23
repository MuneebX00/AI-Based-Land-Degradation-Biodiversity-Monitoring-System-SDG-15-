"""Plotly chart helpers for dashboard visualizations."""

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.dashboard.components.sidebar import STATUS_COLORS


def ndvi_trend_chart(df: pd.DataFrame, title: str = "NDVI Trend Over Time") -> go.Figure:
    """
    Create Plotly line chart for NDVI time series.

    Args:
        df: DataFrame with 'date' and 'ndvi' columns.
        title: Chart title.

    Returns:
        go.Figure: Plotly figure.
    """
    chart_df = df.copy()
    if "date" in chart_df.columns:
        chart_df["date"] = pd.to_datetime(chart_df["date"])

    color_col = "district" if "district" in chart_df.columns else None

    fig = px.line(
        chart_df,
        x="date",
        y="ndvi",
        color=color_col,
        title=title,
        labels={"ndvi": "NDVI", "date": "Date"},
        markers=True,
    )
    fig.add_hline(y=0.55, line_dash="dash", line_color="green", annotation_text="Healthy")
    fig.add_hline(y=0.35, line_dash="dash", line_color="orange", annotation_text="At Risk")
    fig.update_layout(hovermode="x unified", height=450)
    return fig


def forecast_chart(
    predictions: list,
    historical: Optional[pd.DataFrame] = None,
    title: str = "6-Month NDVI Forecast",
) -> go.Figure:
    """
    Forecast chart: historical NDVI (blue solid) + predicted (orange dashed) + band.

    Args:
        predictions: List of forecast dicts with date, ndvi, lower_bound, upper_bound.
        historical: Optional DataFrame with date + ndvi columns (last 12 months).
        title: Chart title.

    Returns:
        go.Figure: Plotly figure.
    """
    df = pd.DataFrame(predictions)
    df["date"] = pd.to_datetime(df["date"])

    fig = go.Figure()

    if historical is not None and not historical.empty:
        hist = historical.copy()
        if "date" in hist.columns:
            hist["date"] = pd.to_datetime(hist["date"])
        y_col = "ndvi" if "ndvi" in hist.columns else "ndvi_mean"
        fig.add_trace(go.Scatter(
            x=hist["date"],
            y=hist[y_col],
            mode="lines+markers",
            name="Historical NDVI",
            line=dict(color="#4FC3F7", width=2),
            marker=dict(size=5, color="#4FC3F7"),
        ))

    if "upper_bound" in df.columns and "lower_bound" in df.columns:
        band_x = list(df["date"]) + list(df["date"])[::-1]
        band_y = list(df["upper_bound"]) + list(df["lower_bound"])[::-1]
        fig.add_trace(go.Scatter(
            x=band_x,
            y=band_y,
            fill="toself",
            fillcolor="rgba(255, 165, 0, 0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            name="Confidence (±0.05)",
            hoverinfo="skip",
        ))

    fig.add_trace(go.Scatter(
        x=df["date"],
        y=df["ndvi"],
        mode="lines+markers",
        name="Forecast NDVI",
        line=dict(color="#FF8C00", width=2, dash="dash"),
        marker=dict(size=8, color="#FF8C00"),
    ))

    fig.add_hline(
        y=0.55, line_dash="dot", line_color="#2ECC71",
        annotation_text="Healthy", annotation_font_color="white",
    )
    fig.add_hline(
        y=0.35, line_dash="dot", line_color="#F39C12",
        annotation_text="At Risk", annotation_font_color="white",
    )

    fig.update_layout(
        template="plotly_dark",
        title=title,
        title_font_color="white",
        xaxis_title="Date",
        yaxis_title="NDVI",
        height=450,
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.1)", title_font_color="white"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)", title_font_color="white"),
        legend=dict(font_color="white"),
    )
    return fig


LABEL_BAR_COLORS = {
    "Healthy": "#2ECC71",
    "At Risk": "#F39C12",
    "Degraded": "#E74C3C",
    "healthy": "#2ECC71",
    "at_risk": "#F39C12",
    "degraded": "#E74C3C",
}


def monthly_forecast_bar_chart(
    predictions: list,
    title: str = "Monthly Predicted NDVI",
) -> go.Figure:
    """
    Bar chart of monthly forecast NDVI with visible value labels (dark-theme safe).

    Args:
        predictions: Forecast dicts with date, ndvi, label.
        title: Chart title.

    Returns:
        go.Figure: Plotly bar chart.
    """
    df = pd.DataFrame(predictions)
    df["date"] = pd.to_datetime(df["date"])
    df["month_label"] = df["date"].dt.strftime("%b %Y")

    bar_colors = [
        LABEL_BAR_COLORS.get(str(lbl), "#4FC3F7")
        for lbl in df.get("label", ["Healthy"] * len(df))
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                x=df["month_label"],
                y=df["ndvi"],
                marker_color=bar_colors,
                marker_line=dict(color="rgba(255,255,255,0.35)", width=1),
                text=[f"{v:.3f}" for v in df["ndvi"]],
                textposition="outside",
                textfont=dict(color="#FFFFFF", size=13, family="Arial Black"),
                hovertemplate="%{x}<br>NDVI: %{y:.3f}<extra></extra>",
            )
        ]
    )

    fig.update_layout(
        template="plotly_dark",
        title=dict(text=title, font=dict(color="#FFFFFF", size=16)),
        xaxis=dict(
            title="Month",
            tickfont=dict(color="#E8E8E8"),
            titlefont=dict(color="#FFFFFF"),
            gridcolor="rgba(255,255,255,0.08)",
        ),
        yaxis=dict(
            title="Predicted NDVI",
            tickfont=dict(color="#E8E8E8"),
            titlefont=dict(color="#FFFFFF"),
            gridcolor="rgba(255,255,255,0.12)",
            range=[0, max(0.85, float(df["ndvi"].max()) + 0.12)],
        ),
        height=380,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(30,30,30,0.6)",
        font=dict(color="#FFFFFF"),
        margin=dict(t=50, b=40, l=50, r=20),
        bargap=0.25,
    )
    return fig


def status_distribution_chart(land_df: pd.DataFrame) -> go.Figure:
    """
    Create pie chart of land status distribution.

    Args:
        land_df: Land records DataFrame.

    Returns:
        go.Figure: Pie chart figure.
    """
    counts = land_df["land_status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    counts["color"] = counts["status"].map(STATUS_COLORS)

    fig = px.pie(
        counts,
        values="count",
        names="status",
        title="Land Health Distribution",
        color="status",
        color_discrete_map=STATUS_COLORS,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=400)
    return fig


def risk_by_district_chart(land_df: pd.DataFrame) -> go.Figure:
    """
    Create bar chart of average risk score by district.

    Args:
        land_df: Land records DataFrame.

    Returns:
        go.Figure: Bar chart figure.
    """
    agg = land_df.groupby("district")["risk_score"].mean().reset_index()
    agg = agg.sort_values("risk_score", ascending=True)

    fig = px.bar(
        agg,
        x="risk_score",
        y="district",
        orientation="h",
        title="Average Risk Score by District",
        color="risk_score",
        color_continuous_scale="RdYlGn_r",
    )
    fig.update_layout(height=400, showlegend=False)
    return fig
