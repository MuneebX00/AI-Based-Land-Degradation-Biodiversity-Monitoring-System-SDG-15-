"""Folium map helpers for Punjab land health visualization."""

import folium
import pandas as pd

from src.dashboard.components.sidebar import STATUS_COLORS

PUNJAB_CENTER = [31.0, 72.0]
PUNJAB_BOUNDS = [[27.7, 69.3], [34.2, 75.4]]

FOLIUM_COLORS = {
    "healthy": "#2ecc71",
    "at_risk": "#f39c12",
    "degraded": "#e74c3c",
}


def create_punjab_map(
    land_df: pd.DataFrame,
    zoom_start: int = 7,
    use_cluster: bool = False,
) -> folium.Map:
    """
    Create Folium map with color-coded land health markers.

    MarkerCluster is disabled by default — it often causes split/broken
    map tiles when embedded in Streamlit.

    Args:
        land_df: DataFrame with latitude, longitude, land_status, ndvi_value.
        zoom_start: Initial map zoom level (7 = full Punjab).
        use_cluster: Whether to cluster markers (not recommended for Streamlit).

    Returns:
        folium.Map: Interactive map object.
    """
    m = folium.Map(
        location=PUNJAB_CENTER,
        zoom_start=zoom_start,
        tiles="CartoDB positron",
        width="100%",
        height=500,
    )

    folium.Rectangle(
        bounds=PUNJAB_BOUNDS,
        color="#3498db",
        weight=2,
        fill=False,
        popup="Punjab Region",
    ).add_to(m)

    if land_df.empty:
        folium.Marker(
            PUNJAB_CENTER,
            popup="No data available",
            icon=folium.Icon(color="gray"),
        ).add_to(m)
        return m

    # Add markers directly to the map (avoids MarkerCluster iframe split bug)
    for _, row in land_df.iterrows():
        status = row.get("land_status", "at_risk")
        color = FOLIUM_COLORS.get(status, "#95a5a6")
        district = row.get("district", "N/A")
        ndvi = row.get("ndvi_value", 0)
        risk = row.get("risk_score", 0)

        popup_html = f"""
        <div style="font-family:Arial;font-size:13px;">
            <b>District:</b> {district}<br>
            <b>NDVI:</b> {ndvi:.3f}<br>
            <b>Land Status:</b> {status.replace('_', ' ').title()}<br>
            <b>Risk Score:</b> {risk:.2f}
        </div>
        """

        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=10,
            color="#FFFFFF",
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=240),
            tooltip=f"{district} — {status.replace('_', ' ').title()}",
        ).add_to(m)

    return m


def render_punjab_map(land_df: pd.DataFrame) -> None:
    """
    Render Punjab map in Streamlit with correct sizing (single full-width pane).

    Args:
        land_df: Land records DataFrame.
    """
    from streamlit_folium import st_folium

    m = create_punjab_map(land_df.head(300) if not land_df.empty else land_df)
    st_folium(m, width=None, height=500, returned_objects=[], use_container_width=True)


def add_district_labels(m: folium.Map) -> folium.Map:
    """
    Add major Punjab city labels to map.

    Args:
        m: Folium map object.

    Returns:
        folium.Map: Map with district labels added.
    """
    cities = {
        "Lahore": (31.5204, 74.3587),
        "Faisalabad": (31.4504, 73.1350),
        "Multan": (30.1575, 71.5249),
        "Rawalpindi": (33.5651, 73.0169),
        "Gujranwala": (32.1877, 74.1945),
    }

    for name, (lat, lon) in cities.items():
        folium.Marker(
            [lat, lon],
            popup=name,
            tooltip=name,
            icon=folium.DivIcon(
                html=f'<div style="font-size:10pt;font-weight:bold;color:#2c3e50;">{name}</div>',
            ),
        ).add_to(m)

    return m
