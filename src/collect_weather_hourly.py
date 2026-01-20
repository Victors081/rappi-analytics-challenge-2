#!/usr/bin/env python3
"""
Automated Hourly Weather Data Collection Script
Designed to run via CRON every hour
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd
from typing import Dict, List
import time

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.weather_api import OpenWeatherClient
from src.config import get_settings

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging():
    """Setup logging to file and console."""
    log_dir = project_root / 'logs'
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / 'weather_collection.log'

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# ============================================================================
# DATA COLLECTION
# ============================================================================

class HourlyWeatherCollector:
    """Manages hourly weather data collection."""

    def __init__(self):
        self.client = OpenWeatherClient()
        self.coords_file = project_root / 'data' / 'raw' / 'Bogota_lat_lng.csv'
        self.timeseries_dir = project_root / 'data' / 'timeseries' / 'raw'
        self.master_file = project_root / 'data' / 'timeseries' / 'weather_master_timeseries.csv'
        self.metadata_file = project_root / 'data' / 'timeseries' / 'collection_metadata.json'

        # Create directories
        self.timeseries_dir.mkdir(parents=True, exist_ok=True)

    def load_coordinates(self) -> pd.DataFrame:
        """Load Bogotá coordinates."""
        try:
            df = pd.read_csv(self.coords_file)
            logger.info(f"Loaded {len(df)} coordinates from {self.coords_file}")
            return df
        except Exception as e:
            logger.error(f"Failed to load coordinates: {e}")
            raise

    def collect_weather_data(self, coords_df: pd.DataFrame) -> pd.DataFrame:
        """Collect weather data for all coordinates."""
        weather_records = []
        collection_time = datetime.now()

        logger.info(f"Starting weather collection for {len(coords_df)} locations")

        for idx, row in coords_df.iterrows():
            try:
                lat = row['LAT']
                lng = row['LNG']

                # Get weather data
                weather_data = self.client.get_weather(lat, lng)

                if weather_data:
                    # Extract features
                    features = self.client.extract_features(weather_data)

                    # Add metadata
                    features['original_lat'] = lat
                    features['original_lng'] = lng
                    features['collection_timestamp'] = collection_time.isoformat()
                    features['collection_hour'] = collection_time.hour
                    features['collection_day'] = collection_time.strftime('%Y-%m-%d')
                    features['collection_weekday'] = collection_time.strftime('%A')
                    features['collection_epoch'] = int(collection_time.timestamp())

                    weather_records.append(features)

                # Rate limiting: 60 calls/min = 1 per second
                time.sleep(1.1)

                if (idx + 1) % 20 == 0:
                    logger.info(f"Processed {idx + 1}/{len(coords_df)} locations")

            except Exception as e:
                logger.warning(f"Failed to get weather for ({lat}, {lng}): {e}")
                continue

        logger.info(f"Collected {len(weather_records)} weather records")
        return pd.DataFrame(weather_records)

    def save_hourly_snapshot(self, df: pd.DataFrame, timestamp: datetime):
        """Save hourly snapshot to individual file."""
        filename = f"weather_{timestamp.strftime('%Y%m%d_%H')}.csv"
        filepath = self.timeseries_dir / filename

        df.to_csv(filepath, index=False)
        logger.info(f"Saved hourly snapshot to {filepath}")
        return filepath

    def append_to_master(self, df: pd.DataFrame):
        """Append new data to master time-series file."""
        if self.master_file.exists():
            # Append to existing
            df.to_csv(self.master_file, mode='a', header=False, index=False)
            logger.info(f"Appended {len(df)} records to master file")
        else:
            # Create new master file
            df.to_csv(self.master_file, index=False)
            logger.info(f"Created master file with {len(df)} records")

    def update_metadata(self, timestamp: datetime, num_records: int,
                       execution_time: float):
        """Update collection metadata."""
        metadata = {
            'last_collection': timestamp.isoformat(),
            'last_collection_records': num_records,
            'last_execution_time_seconds': execution_time,
            'total_collections': 1,
            'collection_start': timestamp.isoformat()
        }

        # Load existing metadata if available
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                existing = json.load(f)
                metadata['total_collections'] = existing.get('total_collections', 0) + 1
                metadata['collection_start'] = existing.get('collection_start',
                                                           timestamp.isoformat())

        # Save updated metadata
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Updated metadata: Collection #{metadata['total_collections']}")

    def run(self):
        """Main execution function."""
        start_time = time.time()
        collection_time = datetime.now()

        logger.info("="*70)
        logger.info(f"HOURLY WEATHER COLLECTION - {collection_time.isoformat()}")
        logger.info("="*70)

        try:
            # Load coordinates
            coords_df = self.load_coordinates()

            # Collect weather data
            weather_df = self.collect_weather_data(coords_df)

            if len(weather_df) == 0:
                logger.error("No weather data collected!")
                return False

            # Save hourly snapshot
            self.save_hourly_snapshot(weather_df, collection_time)

            # Append to master file
            self.append_to_master(weather_df)

            # Update metadata
            execution_time = time.time() - start_time
            self.update_metadata(collection_time, len(weather_df), execution_time)

            logger.info(f"Collection completed successfully in {execution_time:.2f}s")
            logger.info("="*70)

            return True

        except Exception as e:
            logger.error(f"Collection failed: {e}", exc_info=True)
            logger.info("="*70)
            return False

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    collector = HourlyWeatherCollector()
    success = collector.run()
    sys.exit(0 if success else 1)
