"""OpenWeather API client with rate limiting."""

import logging
import time
from datetime import datetime
from typing import Dict, Optional

import requests
from ratelimit import limits, sleep_and_retry

from .config import get_settings

logger = logging.getLogger(__name__)


class OpenWeatherClient:
    """OpenWeather API client with automatic rate limiting."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the OpenWeather API client.

        Args:
            api_key: OpenWeather API key. If None, will try to load from settings.

        Raises:
            ValueError: If API key is not provided or found in settings
        """
        settings = get_settings()
        self.api_key = api_key or settings.openweather_api_key

        if not self.api_key:
            raise ValueError(
                "API key not found. Set OPENWEATHER_API_KEY in .env file or pass to constructor."
            )

        self.base_url = settings.base_url
        self.rate_limit_calls = settings.rate_limit_calls
        self.rate_limit_period = settings.rate_limit_period

        logger.info(f"Initialized OpenWeather client (rate limit: {self.rate_limit_calls}/{self.rate_limit_period}s)")

    @sleep_and_retry
    @limits(calls=60, period=60)  # 60 calls per minute
    def get_weather(self, lat: float, lng: float) -> Optional[Dict]:
        """
        Get current weather for given coordinates with automatic rate limiting.

        Args:
            lat: Latitude
            lng: Longitude

        Returns:
            Weather data dictionary or None if error occurs
        """
        params = {
            "lat": lat,
            "lon": lng,
            "appid": self.api_key,
            "units": "metric",  # Celsius, m/s
            "lang": "es",  # Spanish
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            logger.debug(f"Successfully fetched weather for ({lat:.4f}, {lng:.4f})")
            return data

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                logger.error("Invalid API key. Check your OPENWEATHER_API_KEY.")
            elif e.response.status_code == 429:
                logger.warning("Rate limit exceeded. Waiting before retry...")
                time.sleep(60)  # Wait 1 minute
                return self.get_weather(lat, lng)  # Retry
            elif e.response.status_code == 404:
                logger.error(f"Location not found for ({lat:.4f}, {lng:.4f})")
            else:
                logger.error(f"HTTP error {e.response.status_code} for ({lat:.4f}, {lng:.4f}): {e}")
            return None

        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for ({lat:.4f}, {lng:.4f})")
            return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for ({lat:.4f}, {lng:.4f}): {e}")
            return None

    def extract_features(self, weather_data: Dict) -> Dict:
        """
        Extract relevant features from OpenWeather API response.

        Args:
            weather_data: Raw JSON response from OpenWeather API

        Returns:
            Dictionary with extracted features
        """
        if not weather_data:
            return {}

        try:
            # Safe get with defaults
            coord = weather_data.get("coord", {})
            weather_list = weather_data.get("weather", [{}])
            weather_primary = weather_list[0] if weather_list else {}
            main = weather_data.get("main", {})
            wind = weather_data.get("wind", {})
            clouds = weather_data.get("clouds", {})
            rain = weather_data.get("rain", {})
            snow = weather_data.get("snow", {})
            sys_info = weather_data.get("sys", {})

            features = {
                # Location information
                "city_name": weather_data.get("name", ""),
                "country": sys_info.get("country", ""),
                "lat": coord.get("lat"),
                "lon": coord.get("lon"),

                # Weather condition
                "weather_id": weather_primary.get("id"),
                "weather_main": weather_primary.get("main", ""),
                "weather_description": weather_primary.get("description", ""),
                "weather_icon": weather_primary.get("icon", ""),

                # Temperature (Celsius)
                "temperature": main.get("temp"),
                "feels_like": main.get("feels_like"),
                "temp_min": main.get("temp_min"),
                "temp_max": main.get("temp_max"),

                # Atmospheric pressure (hPa)
                "pressure": main.get("pressure"),
                "sea_level": main.get("sea_level"),
                "grnd_level": main.get("grnd_level"),

                # Humidity (%)
                "humidity": main.get("humidity"),

                # Visibility (meters)
                "visibility": weather_data.get("visibility"),

                # Wind (m/s, degrees)
                "wind_speed": wind.get("speed"),
                "wind_deg": wind.get("deg"),
                "wind_gust": wind.get("gust"),

                # Cloud coverage (%)
                "clouds": clouds.get("all"),

                # Rain (mm)
                "rain_1h": rain.get("1h", 0),
                "rain_3h": rain.get("3h", 0),

                # Snow (mm)
                "snow_1h": snow.get("1h", 0),
                "snow_3h": snow.get("3h", 0),

                # Timestamp information
                "dt": weather_data.get("dt"),  # Unix timestamp
                "timezone": weather_data.get("timezone"),
                "sunrise": sys_info.get("sunrise"),
                "sunset": sys_info.get("sunset"),

                # Extraction metadata
                "extraction_time": datetime.now().isoformat(),
            }

            return features

        except Exception as e:
            logger.error(f"Error extracting features from weather data: {e}")
            return {}

    def test_connection(self) -> bool:
        """
        Test API connection with a sample request.

        Returns:
            True if connection successful, False otherwise
        """
        # Test with Bogotá center coordinates
        test_lat, test_lng = 4.6964062, -74.0652613

        logger.info("Testing OpenWeather API connection...")
        result = self.get_weather(test_lat, test_lng)

        if result:
            logger.info(f"✓ Connection successful! Weather: {result.get('weather', [{}])[0].get('description', 'N/A')}")
            return True
        else:
            logger.error("✗ Connection test failed")
            return False


def get_client(api_key: Optional[str] = None) -> OpenWeatherClient:
    """
    Get or create an OpenWeather client instance.

    Args:
        api_key: Optional API key override

    Returns:
        OpenWeatherClient instance
    """
    return OpenWeatherClient(api_key=api_key)
