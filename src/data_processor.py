"""Data processing utilities for weather analysis."""

import logging
from pathlib import Path
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


def load_coordinates(file_path: str | Path) -> pd.DataFrame:
    """
    Load and validate Bogotá coordinates from CSV file.

    Args:
        file_path: Path to the CSV file containing LAT and LNG columns

    Returns:
        DataFrame with validated coordinates

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If required columns are missing
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    logger.info(f"Loading coordinates from {file_path}")
    df = pd.read_csv(file_path)

    # Validate columns
    required_cols = ["LAT", "LNG"]
    missing_cols = set(required_cols) - set(df.columns)

    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}. "
            f"Found columns: {df.columns.tolist()}"
        )

    # Validate Bogotá bounds (approximately)
    # Bogotá: Lat 4.4-4.8, Lng -74.2 to -73.9
    lat_valid = df["LAT"].between(4.0, 5.0)
    lng_valid = df["LNG"].between(-75.0, -73.5)

    invalid_coords = ~(lat_valid & lng_valid)
    if invalid_coords.any():
        logger.warning(
            f"{invalid_coords.sum()} coordinates outside typical Bogotá bounds"
        )

    logger.info(f"Loaded {len(df)} coordinates")
    logger.info(f"Lat range: {df['LAT'].min():.4f} to {df['LAT'].max():.4f}")
    logger.info(f"Lng range: {df['LNG'].min():.4f} to {df['LNG'].max():.4f}")

    return df


def save_weather_data(df: pd.DataFrame, output_path: str | Path) -> None:
    """
    Save weather data to CSV file.

    Args:
        df: DataFrame containing weather data
        output_path: Path where the CSV file will be saved
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)
    logger.info(f"Saved {len(df)} records to {output_path}")


def validate_weather_data(df: pd.DataFrame) -> dict:
    """
    Validate weather data and return quality metrics.

    Args:
        df: DataFrame containing weather data

    Returns:
        Dictionary with validation metrics
    """
    metrics = {
        "total_records": len(df),
        "null_counts": df.isnull().sum().to_dict(),
        "duplicate_coords": df.duplicated(subset=["lat", "lon"]).sum(),
        "date_range": (df["extraction_time"].min(), df["extraction_time"].max())
        if "extraction_time" in df.columns
        else None,
    }

    # Check for reasonable value ranges
    if "temperature" in df.columns:
        metrics["temp_range"] = (df["temperature"].min(), df["temperature"].max())
        metrics["temp_outliers"] = (
            (df["temperature"] < -10) | (df["temperature"] > 45)
        ).sum()

    if "humidity" in df.columns:
        metrics["humidity_range"] = (df["humidity"].min(), df["humidity"].max())
        metrics["humidity_outliers"] = (
            (df["humidity"] < 0) | (df["humidity"] > 100)
        ).sum()

    logger.info(f"Data validation metrics: {metrics}")
    return metrics


def create_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create derived features from weather data.

    Args:
        df: DataFrame containing weather data

    Returns:
        DataFrame with additional derived features
    """
    df = df.copy()

    # Temperature categories
    if "temperature" in df.columns:
        df["is_hot"] = df["temperature"] > 25
        df["is_cold"] = df["temperature"] < 15
        df["temp_category"] = pd.cut(
            df["temperature"],
            bins=[-float("inf"), 15, 20, 25, float("inf")],
            labels=["Cold", "Cool", "Warm", "Hot"],
        )

    # Weather conditions
    if "weather_main" in df.columns:
        df["is_raining"] = df["weather_main"] == "Rain"
        df["is_clear"] = df["weather_main"] == "Clear"

    # Humidity categories
    if "humidity" in df.columns:
        df["high_humidity"] = df["humidity"] > 70
        df["humidity_category"] = pd.cut(
            df["humidity"], bins=[0, 30, 60, 100], labels=["Low", "Medium", "High"]
        )

    # Cloud coverage
    if "clouds" in df.columns:
        df["is_cloudy"] = df["clouds"] > 50

    # Wind categories
    if "wind_speed" in df.columns:
        df["is_windy"] = df["wind_speed"] > 5
        df["wind_category"] = pd.cut(
            df["wind_speed"],
            bins=[0, 2, 5, 10, float("inf")],
            labels=["Calm", "Light", "Moderate", "Strong"],
        )

    # Temperature comfort index
    if "feels_like" in df.columns and "temperature" in df.columns:
        df["temp_feels_diff"] = df["temperature"] - df["feels_like"]

    # Delivery difficulty score (example composite metric)
    if all(col in df.columns for col in ["is_raining", "is_hot", "is_windy"]):
        df["delivery_difficulty"] = (
            df["is_raining"].astype(int) * 3
            + df["is_hot"].astype(int) * 1
            + df["is_windy"].astype(int) * 2
        )

    logger.info(f"Created {len(df.columns) - len(df.columns)} derived features")
    return df


def get_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate summary statistics for numerical columns.

    Args:
        df: DataFrame containing weather data

    Returns:
        DataFrame with summary statistics
    """
    numeric_cols = df.select_dtypes(include=["number"]).columns
    return df[numeric_cols].describe()
