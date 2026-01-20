"""
Time-Series Weather Analysis
Analyze temporal patterns in hourly weather data
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class WeatherTimeSeriesAnalyzer:
    """Analyze time-series weather patterns."""

    def __init__(self, master_file: str):
        self.master_file = Path(master_file)
        self.df = None

    def load_data(self):
        """Load master time-series data."""
        self.df = pd.read_csv(self.master_file)
        self.df['collection_timestamp'] = pd.to_datetime(
            self.df['collection_timestamp']
        )
        self.df = self.df.sort_values('collection_timestamp')
        print(f"Loaded {len(self.df)} weather records")
        print(f"Time range: {self.df['collection_timestamp'].min()} to "
              f"{self.df['collection_timestamp'].max()}")
        return self

    def get_hourly_aggregates(self) -> pd.DataFrame:
        """Aggregate data by hour."""
        hourly = self.df.groupby('collection_timestamp').agg({
            'temperature': ['mean', 'std', 'min', 'max'],
            'humidity': ['mean', 'std'],
            'wind_speed': ['mean', 'max'],
            'pressure': 'mean',
            'clouds': 'mean',
            'rain_1h': 'sum',
            'lat': 'count'  # Number of locations
        }).reset_index()

        hourly.columns = ['_'.join(col).strip('_') for col in hourly.columns]
        return hourly

    def analyze_hourly_patterns(self):
        """Analyze weather patterns by hour of day."""
        self.df['hour'] = self.df['collection_timestamp'].dt.hour

        hourly_patterns = self.df.groupby('hour').agg({
            'temperature': 'mean',
            'humidity': 'mean',
            'wind_speed': 'mean',
            'rain_1h': 'mean',
            'clouds': 'mean'
        }).reset_index()

        return hourly_patterns

    def analyze_daily_patterns(self):
        """Analyze weather patterns by day."""
        self.df['date'] = self.df['collection_timestamp'].dt.date

        daily_patterns = self.df.groupby('date').agg({
            'temperature': ['mean', 'min', 'max'],
            'humidity': 'mean',
            'rain_1h': 'sum',
            'wind_speed': 'mean'
        }).reset_index()

        return daily_patterns

    def detect_weather_events(self, temp_threshold=2, rain_threshold=5):
        """Detect significant weather events."""
        hourly = self.get_hourly_aggregates()

        events = []

        # Temperature spikes
        temp_mean = hourly['temperature_mean'].mean()
        temp_std = hourly['temperature_mean'].std()

        for idx, row in hourly.iterrows():
            # Cold spike
            if row['temperature_mean'] < temp_mean - temp_threshold * temp_std:
                events.append({
                    'timestamp': row['collection_timestamp'],
                    'type': 'cold_spike',
                    'value': row['temperature_mean'],
                    'severity': 'moderate'
                })

            # Hot spike
            if row['temperature_mean'] > temp_mean + temp_threshold * temp_std:
                events.append({
                    'timestamp': row['collection_timestamp'],
                    'type': 'heat_spike',
                    'value': row['temperature_mean'],
                    'severity': 'moderate'
                })

            # Heavy rain
            if row['rain_1h_sum'] > rain_threshold:
                events.append({
                    'timestamp': row['collection_timestamp'],
                    'type': 'heavy_rain',
                    'value': row['rain_1h_sum'],
                    'severity': 'high' if row['rain_1h_sum'] > 10 else 'moderate'
                })

        return pd.DataFrame(events)

    def plot_temperature_timeline(self):
        """Plot temperature over time."""
        hourly = self.get_hourly_aggregates()

        fig = go.Figure()

        # Mean temperature with error band
        fig.add_trace(go.Scatter(
            x=hourly['collection_timestamp'],
            y=hourly['temperature_mean'] + hourly['temperature_std'],
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=hourly['collection_timestamp'],
            y=hourly['temperature_mean'] - hourly['temperature_std'],
            mode='lines',
            line=dict(width=0),
            fillcolor='rgba(255, 0, 0, 0.2)',
            fill='tonexty',
            showlegend=False,
            hoverinfo='skip'
        ))

        fig.add_trace(go.Scatter(
            x=hourly['collection_timestamp'],
            y=hourly['temperature_mean'],
            mode='lines+markers',
            name='Mean Temperature',
            line=dict(color='red', width=2),
            marker=dict(size=6)
        ))

        fig.update_layout(
            title='Temperature Timeline - Bogotá',
            xaxis_title='Time',
            yaxis_title='Temperature (°C)',
            hovermode='x unified',
            height=500
        )

        return fig

    def create_comprehensive_dashboard(self):
        """Create comprehensive time-series dashboard."""
        hourly = self.get_hourly_aggregates()

        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                'Temperature Over Time',
                'Humidity Over Time',
                'Rainfall Accumulation',
                'Wind Speed Variation',
                'Hourly Pattern - Temperature',
                'Daily Averages'
            ),
            specs=[
                [{'secondary_y': False}, {'secondary_y': False}],
                [{'secondary_y': False}, {'secondary_y': False}],
                [{'secondary_y': False}, {'secondary_y': False}]
            ]
        )

        # Temperature
        fig.add_trace(
            go.Scatter(x=hourly['collection_timestamp'],
                      y=hourly['temperature_mean'],
                      mode='lines', name='Temp',
                      line=dict(color='red')),
            row=1, col=1
        )

        # Humidity
        fig.add_trace(
            go.Scatter(x=hourly['collection_timestamp'],
                      y=hourly['humidity_mean'],
                      mode='lines', name='Humidity',
                      line=dict(color='blue')),
            row=1, col=2
        )

        # Rainfall
        fig.add_trace(
            go.Bar(x=hourly['collection_timestamp'],
                  y=hourly['rain_1h_sum'],
                  name='Rain',
                  marker_color='lightblue'),
            row=2, col=1
        )

        # Wind
        fig.add_trace(
            go.Scatter(x=hourly['collection_timestamp'],
                      y=hourly['wind_speed_mean'],
                      mode='lines', name='Wind',
                      line=dict(color='green')),
            row=2, col=2
        )

        # Hourly pattern
        hourly_pattern = self.analyze_hourly_patterns()
        fig.add_trace(
            go.Bar(x=hourly_pattern['hour'],
                  y=hourly_pattern['temperature'],
                  name='Avg by Hour',
                  marker_color='orange'),
            row=3, col=1
        )

        # Daily pattern
        daily_pattern = self.analyze_daily_patterns()
        fig.add_trace(
            go.Scatter(x=daily_pattern['date'],
                      y=daily_pattern['temperature']['mean'],
                      mode='lines+markers',
                      name='Daily Avg',
                      line=dict(color='purple')),
            row=3, col=2
        )

        fig.update_layout(
            height=1000,
            showlegend=False,
            title_text="Weather Time-Series Dashboard - Bogotá"
        )

        return fig
