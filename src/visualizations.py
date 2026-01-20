"""Visualization functions for weather analysis."""

import logging
from pathlib import Path
from typing import Optional

import folium
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns
from folium.plugins import HeatMap
from plotly.subplots import make_subplots

logger = logging.getLogger(__name__)


def create_weather_map(
    df: pd.DataFrame, output_path: Optional[Path] = None
) -> folium.Map:
    """
    Create interactive weather map with temperature-colored markers.

    Args:
        df: DataFrame with weather data (must have lat, lon, temperature columns)
        output_path: Optional path to save HTML file

    Returns:
        Folium Map object
    """
    if df.empty:
        raise ValueError("DataFrame is empty")

    required_cols = ["lat", "lon", "temperature"]
    missing = set(required_cols) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Center on Bogotá
    center_lat = df["lat"].mean()
    center_lng = df["lon"].mean()

    # Create base map
    m = folium.Map(
        location=[center_lat, center_lng],
        zoom_start=11,
        tiles="OpenStreetMap",
    )

    # Normalize temperature for coloring
    temp_min = df["temperature"].min()
    temp_max = df["temperature"].max()

    # Add markers for each location
    for idx, row in df.iterrows():
        # Color by temperature (blue = cold, red = hot)
        if temp_max > temp_min:
            temp_norm = (row["temperature"] - temp_min) / (temp_max - temp_min)
        else:
            temp_norm = 0.5

        # RGB color from blue to red
        color = plt.cm.RdYlBu_r(temp_norm)
        color_hex = "#{:02x}{:02x}{:02x}".format(
            int(color[0] * 255), int(color[1] * 255), int(color[2] * 255)
        )

        # Create popup content
        popup_html = f"""
        <div style="font-family: Arial; min-width: 200px;">
            <h4 style="margin-bottom: 10px;">{row.get('city_name', 'Location')}</h4>
            <b>Weather:</b> {row.get('weather_description', 'N/A')}<br>
            <b>Temperature:</b> {row.get('temperature', 0):.1f}°C<br>
            <b>Feels like:</b> {row.get('feels_like', 0):.1f}°C<br>
            <b>Humidity:</b> {row.get('humidity', 0):.0f}%<br>
            <b>Wind:</b> {row.get('wind_speed', 0):.1f} m/s<br>
            <b>Clouds:</b> {row.get('clouds', 0):.0f}%<br>
            <b>Pressure:</b> {row.get('pressure', 0):.0f} hPa
        </div>
        """

        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=8,
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{row.get('temperature', 0):.1f}°C",
            color=color_hex,
            fill=True,
            fillColor=color_hex,
            fillOpacity=0.7,
            weight=2,
        ).add_to(m)

    # Add temperature heatmap layer
    if len(df) > 2:
        heat_data = [
            [row["lat"], row["lon"], row["temperature"]] for _, row in df.iterrows()
        ]
        HeatMap(
            heat_data,
            name="Temperature Heatmap",
            min_opacity=0.3,
            max_opacity=0.8,
            radius=15,
            blur=20,
            gradient={0.0: "blue", 0.5: "yellow", 1.0: "red"},
        ).add_to(m)

    # Add layer control
    folium.LayerControl().add_to(m)

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        m.save(str(output_path))
        logger.info(f"Saved weather map to {output_path}")

    return m


def create_weather_dashboard(
    df: pd.DataFrame, output_path: Optional[Path] = None
) -> go.Figure:
    """
    Create comprehensive weather dashboard with multiple plots.

    Args:
        df: DataFrame with weather data
        output_path: Optional path to save HTML file

    Returns:
        Plotly Figure object
    """
    fig = make_subplots(
        rows=3,
        cols=2,
        subplot_titles=(
            "Temperature Distribution",
            "Humidity Distribution",
            "Wind Speed Distribution",
            "Weather Conditions",
            "Temperature vs Humidity",
            "Pressure Distribution",
        ),
        specs=[
            [{"type": "histogram"}, {"type": "histogram"}],
            [{"type": "histogram"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "histogram"}],
        ],
    )

    # 1. Temperature histogram
    fig.add_trace(
        go.Histogram(
            x=df["temperature"],
            name="Temperature",
            marker_color="red",
            opacity=0.7,
            nbinsx=20,
        ),
        row=1,
        col=1,
    )

    # 2. Humidity histogram
    fig.add_trace(
        go.Histogram(
            x=df["humidity"],
            name="Humidity",
            marker_color="blue",
            opacity=0.7,
            nbinsx=20,
        ),
        row=1,
        col=2,
    )

    # 3. Wind speed histogram
    fig.add_trace(
        go.Histogram(
            x=df["wind_speed"],
            name="Wind Speed",
            marker_color="green",
            opacity=0.7,
            nbinsx=15,
        ),
        row=2,
        col=1,
    )

    # 4. Weather conditions bar chart
    weather_counts = df["weather_main"].value_counts()
    fig.add_trace(
        go.Bar(
            x=weather_counts.index,
            y=weather_counts.values,
            name="Weather",
            marker_color="purple",
        ),
        row=2,
        col=2,
    )

    # 5. Temperature vs Humidity scatter
    fig.add_trace(
        go.Scatter(
            x=df["temperature"],
            y=df["humidity"],
            mode="markers",
            name="Temp vs Humidity",
            marker=dict(
                size=8,
                color=df["wind_speed"],
                colorscale="Viridis",
                showscale=True,
                colorbar=dict(title="Wind<br>Speed<br>(m/s)", x=0.46, y=0.17),
            ),
        ),
        row=3,
        col=1,
    )

    # 6. Pressure histogram
    fig.add_trace(
        go.Histogram(
            x=df["pressure"],
            name="Pressure",
            marker_color="orange",
            opacity=0.7,
            nbinsx=20,
        ),
        row=3,
        col=2,
    )

    # Update layout
    fig.update_layout(
        height=1200,
        width=1400,
        showlegend=False,
        title_text="<b>Bogotá Weather Dashboard</b>",
        title_font_size=24,
        title_x=0.5,
    )

    # Update axes labels
    fig.update_xaxes(title_text="Temperature (°C)", row=1, col=1)
    fig.update_xaxes(title_text="Humidity (%)", row=1, col=2)
    fig.update_xaxes(title_text="Wind Speed (m/s)", row=2, col=1)
    fig.update_xaxes(title_text="Condition", row=2, col=2)
    fig.update_xaxes(title_text="Temperature (°C)", row=3, col=1)
    fig.update_xaxes(title_text="Pressure (hPa)", row=3, col=2)

    fig.update_yaxes(title_text="Count", row=1, col=1)
    fig.update_yaxes(title_text="Count", row=1, col=2)
    fig.update_yaxes(title_text="Count", row=2, col=1)
    fig.update_yaxes(title_text="Count", row=2, col=2)
    fig.update_yaxes(title_text="Humidity (%)", row=3, col=1)
    fig.update_yaxes(title_text="Count", row=3, col=2)

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(str(output_path))
        logger.info(f"Saved dashboard to {output_path}")

    return fig


def create_static_plots(df: pd.DataFrame, output_path: Optional[Path] = None) -> None:
    """
    Create static visualization plots with matplotlib/seaborn.

    Args:
        df: DataFrame with weather data
        output_path: Optional path to save PNG file
    """
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams["figure.figsize"] = (18, 12)

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    # 1. Temperature distribution
    axes[0, 0].hist(
        df["temperature"], bins=20, color="red", alpha=0.7, edgecolor="black"
    )
    axes[0, 0].set_xlabel("Temperature (°C)", fontsize=11)
    axes[0, 0].set_ylabel("Frequency", fontsize=11)
    axes[0, 0].set_title("Temperature Distribution", fontsize=13, fontweight="bold")
    axes[0, 0].axvline(
        df["temperature"].mean(),
        color="darkred",
        linestyle="--",
        linewidth=2,
        label=f"Mean: {df['temperature'].mean():.1f}°C",
    )
    axes[0, 0].legend()

    # 2. Actual vs Feels Like
    axes[0, 1].scatter(
        df["temperature"],
        df["feels_like"],
        alpha=0.6,
        c=df["humidity"],
        cmap="Blues",
        s=100,
        edgecolor="black",
        linewidth=0.5,
    )
    min_temp = min(df["temperature"].min(), df["feels_like"].min())
    max_temp = max(df["temperature"].max(), df["feels_like"].max())
    axes[0, 1].plot(
        [min_temp, max_temp], [min_temp, max_temp], "r--", linewidth=2, label="1:1 line"
    )
    axes[0, 1].set_xlabel("Actual Temperature (°C)", fontsize=11)
    axes[0, 1].set_ylabel("Feels Like (°C)", fontsize=11)
    axes[0, 1].set_title("Actual vs Feels Like Temperature", fontsize=13, fontweight="bold")
    axes[0, 1].legend()

    # 3. Humidity distribution
    axes[0, 2].hist(
        df["humidity"], bins=20, color="blue", alpha=0.7, edgecolor="black"
    )
    axes[0, 2].set_xlabel("Humidity (%)", fontsize=11)
    axes[0, 2].set_ylabel("Frequency", fontsize=11)
    axes[0, 2].set_title("Humidity Distribution", fontsize=13, fontweight="bold")
    axes[0, 2].axvline(
        df["humidity"].mean(),
        color="darkblue",
        linestyle="--",
        linewidth=2,
        label=f"Mean: {df['humidity'].mean():.1f}%",
    )
    axes[0, 2].legend()

    # 4. Weather conditions pie chart
    weather_counts = df["weather_main"].value_counts()
    colors = plt.cm.Set3(range(len(weather_counts)))
    axes[1, 0].pie(
        weather_counts.values,
        labels=weather_counts.index,
        autopct="%1.1f%%",
        colors=colors,
        startangle=90,
    )
    axes[1, 0].set_title("Weather Conditions Distribution", fontsize=13, fontweight="bold")

    # 5. Wind speed vs Temperature
    scatter = axes[1, 1].scatter(
        df["wind_speed"],
        df["temperature"],
        c=df["clouds"],
        cmap="gray_r",
        s=100,
        alpha=0.6,
        edgecolor="black",
        linewidth=0.5,
    )
    axes[1, 1].set_xlabel("Wind Speed (m/s)", fontsize=11)
    axes[1, 1].set_ylabel("Temperature (°C)", fontsize=11)
    axes[1, 1].set_title("Wind Speed vs Temperature", fontsize=13, fontweight="bold")
    cbar = plt.colorbar(scatter, ax=axes[1, 1])
    cbar.set_label("Cloud Coverage (%)", fontsize=10)

    # 6. Pressure distribution
    axes[1, 2].hist(
        df["pressure"], bins=20, color="green", alpha=0.7, edgecolor="black"
    )
    axes[1, 2].set_xlabel("Pressure (hPa)", fontsize=11)
    axes[1, 2].set_ylabel("Frequency", fontsize=11)
    axes[1, 2].set_title("Atmospheric Pressure Distribution", fontsize=13, fontweight="bold")
    axes[1, 2].axvline(
        df["pressure"].mean(),
        color="darkgreen",
        linestyle="--",
        linewidth=2,
        label=f"Mean: {df['pressure'].mean():.1f} hPa",
    )
    axes[1, 2].legend()

    plt.tight_layout()

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(output_path), dpi=300, bbox_inches="tight")
        logger.info(f"Saved static plots to {output_path}")

    plt.close()


def plot_correlation_heatmap(
    df: pd.DataFrame, output_path: Optional[Path] = None
) -> None:
    """
    Create correlation heatmap for numerical variables.

    Args:
        df: DataFrame with weather data
        output_path: Optional path to save PNG file
    """
    # Select numerical columns
    numeric_cols = [
        "temperature",
        "feels_like",
        "humidity",
        "wind_speed",
        "pressure",
        "clouds",
        "visibility",
    ]
    available_cols = [col for col in numeric_cols if col in df.columns]

    if len(available_cols) < 2:
        logger.warning("Not enough numerical columns for correlation analysis")
        return

    # Calculate correlation matrix
    corr_matrix = df[available_cols].corr()

    # Create figure
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8},
    )
    plt.title("Weather Variables Correlation Matrix", fontsize=14, fontweight="bold")
    plt.tight_layout()

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(output_path), dpi=300, bbox_inches="tight")
        logger.info(f"Saved correlation heatmap to {output_path}")

    plt.close()
