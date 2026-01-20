# Rappi Analytics Challenge 2025 - Part 2: OpenWeather API Integration

**Real-time weather analysis for Bogotá, Colombia using OpenWeather API**

---

## 🎯 Project Overview

This project demonstrates integration with the OpenWeather API to extract, analyze, and visualize real-time weather data for specific locations across Bogotá, Colombia. The implementation showcases:

- ✅ External API integration with rate limiting
- ✅ Geospatial data processing
- ✅ Interactive visualizations (maps & dashboards)
- ✅ Statistical analysis and insights
- ✅ Professional reporting with Quarto

**Challenge Objective**: Extract weather data for 49 Bogotá coordinates, enrich with derived features, and present findings through visualizations and analysis.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) - Fast Python package manager
- OpenWeather API key (free tier) from [openweathermap.org](https://openweathermap.org/)

### Installation

1. **Clone or navigate to project directory**:
   ```bash
   cd ~/rappi-analytics-challenge-2
   ```

2. **Create virtual environment and install dependencies**:
   ```bash
   # Install uv if needed
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Create virtual environment
   uv venv

   # Activate virtual environment
   source .venv/bin/activate  # macOS/Linux
   # or
   .venv\Scripts\activate  # Windows

   # Install dependencies
   uv sync
   ```

3. **Setup environment variables**:
   ```bash
   # Copy example env file
   cp .env.example .env

   # Edit .env and add your OpenWeather API key
   # OPENWEATHER_API_KEY=your_actual_api_key_here
   ```

4. **Get your OpenWeather API key**:
   - Visit [https://openweathermap.org/](https://openweathermap.org/)
   - Create a free account
   - Go to API Keys section
   - Copy your API key and add to `.env` file

---

## 📁 Project Structure

```
rappi-analytics-challenge-2/
│
├── .env                          # API keys (create from .env.example)
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore rules
├── pyproject.toml                # Project dependencies (uv)
├── README.md                     # This file
│
├── data/
│   ├── raw/                      # Original data
│   │   └── Bogota_lat_lng.csv    # Bogotá coordinates
│   ├── processed/                # Processed data
│   │   └── bogota_weather_enriched.csv
│   └── outputs/                  # Final outputs
│
├── src/                          # Source code
│   ├── __init__.py
│   ├── config.py                 # Configuration & settings
│   ├── weather_api.py            # OpenWeather API client
│   ├── data_processor.py         # Data processing utilities
│   └── visualizations.py         # Visualization functions
│
├── notebooks/                    # Jupyter notebooks
│   ├── 01_weather_data_extraction.ipynb
│   ├── 02_weather_analysis.ipynb
│   └── 03_weather_visualizations.ipynb
│
├── reports/                      # Reports
│   └── weather_analysis_report.qmd  # Quarto report
│
└── outputs/                      # Generated outputs
    ├── figures/                  # Visualizations
    │   ├── weather_map.html
    │   ├── weather_dashboard.html
    │   ├── weather_analysis.png
    │   └── correlation_heatmap.png
    └── data/                     # Final datasets
```

---

## 📊 Usage

### Option 1: Run Jupyter Notebooks (Recommended)

```bash
# Activate virtual environment
source .venv/bin/activate

# Launch Jupyter
jupyter notebook
```

Then execute notebooks in order:

1. **`01_weather_data_extraction.ipynb`** - Extract weather data from API
2. **`02_weather_analysis.ipynb`** - Statistical analysis
3. **`03_weather_visualizations.ipynb`** - Create visualizations

### Option 2: Run Python Scripts

```bash
# Activate virtual environment
source .venv/bin/activate

# Example: Test API connection
python -c "from src.weather_api import OpenWeatherClient; client = OpenWeatherClient(); client.test_connection()"
```

### Option 3: Generate Quarto Report

```bash
# Render Quarto report to HTML
quarto render reports/weather_analysis_report.qmd

# Output: reports/weather_analysis_report.html
```

---

## 🌤️ Features Extracted

### From OpenWeather API:

**Temperature Metrics**:
- `temperature` - Actual temperature (°C)
- `feels_like` - Perceived temperature (°C)
- `temp_min` - Minimum temperature (°C)
- `temp_max` - Maximum temperature (°C)

**Atmospheric Conditions**:
- `humidity` - Humidity percentage (%)
- `pressure` - Atmospheric pressure (hPa)
- `sea_level` - Sea level pressure (hPa)
- `grnd_level` - Ground level pressure (hPa)
- `visibility` - Visibility (meters)

**Wind Data**:
- `wind_speed` - Wind speed (m/s)
- `wind_deg` - Wind direction (degrees)
- `wind_gust` - Wind gust speed (m/s)

**Precipitation & Clouds**:
- `clouds` - Cloud coverage (%)
- `rain_1h` - Rain volume last hour (mm)
- `rain_3h` - Rain volume last 3 hours (mm)
- `snow_1h` - Snow volume last hour (mm)
- `snow_3h` - Snow volume last 3 hours (mm)

**Weather Conditions**:
- `weather_main` - Main weather category (Rain, Clear, Clouds, etc.)
- `weather_description` - Detailed description
- `weather_icon` - Weather icon code

**Location & Time**:
- `lat` / `lon` - Coordinates
- `city_name` - Location name
- `country` - Country code
- `dt` - Data timestamp (Unix)
- `timezone` - Timezone offset (seconds)
- `sunrise` / `sunset` - Sun times (Unix)

### Derived Features:

- `is_hot` / `is_cold` - Temperature categories
- `temp_category` - Cold/Cool/Warm/Hot classification
- `is_raining` - Boolean rain indicator
- `is_cloudy` - High cloud coverage indicator
- `is_windy` - High wind indicator
- `high_humidity` - Humidity > 70%
- `humidity_category` - Low/Medium/High
- `wind_category` - Calm/Light/Moderate/Strong
- `temp_feels_diff` - Actual vs feels-like difference
- `delivery_difficulty` - Composite difficulty score

---

## 📈 Outputs

### Data Files

| File | Description | Location |
|------|-------------|----------|
| `bogota_weather_enriched.csv` | Complete weather dataset with derived features | `data/processed/` |

### Visualizations

| File | Type | Description |
|------|------|-------------|
| `weather_map.html` | Interactive | Folium map with markers & heatmap |
| `weather_dashboard.html` | Interactive | 6-panel Plotly dashboard |
| `weather_analysis.png` | Static | Multi-panel matplotlib analysis |
| `correlation_heatmap.png` | Static | Correlation matrix visualization |

### Reports

| File | Format | Description |
|------|--------|-------------|
| `weather_analysis_report.html` | HTML | Full Quarto report with embedded visualizations |
| `weather_analysis_report.pdf` | PDF | Print-ready version (optional) |

---

## 🔍 Analysis Included

### 1. Descriptive Statistics
- Temperature, humidity, wind, pressure distributions
- Mean, median, std deviation, min/max values
- Weather condition frequencies

### 2. Spatial Analysis
- Geographic distribution of weather variables
- Temperature variation across locations
- Microclimate detection

### 3. Correlation Analysis
- Relationships between weather variables
- Temperature vs humidity patterns
- Pressure vs temperature correlations

### 4. Derived Insights
- Delivery difficulty scoring
- Weather condition categorization
- Comfort index calculations

### 5. Visualizations
- Interactive maps (Folium)
- Dynamic dashboards (Plotly)
- Statistical plots (Matplotlib/Seaborn)
- Correlation heatmaps

---

## ⚙️ Technical Details

### Dependencies

Core libraries (see `pyproject.toml` for complete list):

```toml
dependencies = [
    "pandas>=2.2.0",
    "numpy>=1.26.0",
    "requests>=2.31.0",
    "python-dotenv>=1.0.0",
    "ratelimit>=2.2.1",
    "matplotlib>=3.8.0",
    "seaborn>=0.13.0",
    "plotly>=5.18.0",
    "folium>=0.15.0",
    "geopandas>=0.14.0",
    "jupyter>=1.0.0",
    "tqdm>=4.66.0",
]
```

### Rate Limiting

The API client implements automatic rate limiting to comply with OpenWeather free tier:

- **Limit**: 60 requests per minute
- **Implementation**: `@sleep_and_retry` decorator with `ratelimit` library
- **Safety Buffer**: 1.1 second delay between requests

### Error Handling

- **Network Errors**: Automatic retry with exponential backoff
- **Rate Limit Errors**: Wait 60 seconds and retry
- **Invalid API Key**: Clear error message with instructions
- **Missing Data**: Graceful handling with default values

### Data Validation

- Coordinate range validation (Bogotá bounds: ~4.4-4.8°N, 73.9-74.2°W)
- Null value detection and reporting
- Outlier identification for temperature (±1.5 std dev)
- Data quality metrics calculation

---

## 🎨 Visualization Examples

### Interactive Weather Map
![Weather Map](https://via.placeholder.com/800x400?text=Interactive+Folium+Map)
*Hover over markers to see detailed weather info. Toggle heatmap layer for temperature distribution.*

### Weather Dashboard
![Dashboard](https://via.placeholder.com/800x400?text=Plotly+Dashboard)
*6-panel interactive dashboard with temperature, humidity, wind, and condition distributions.*

### Static Analysis
![Static Plots](https://via.placeholder.com/800x400?text=Statistical+Analysis+Plots)
*High-resolution matplotlib plots for publication and presentations.*

---

## 💡 Business Insights for Rappi

### Operational Recommendations

1. **Weather-Based Pricing**
   - Implement dynamic pricing during adverse weather
   - Compensate couriers for difficult conditions
   - Adjust delivery fees based on real-time weather

2. **Courier Support**
   - Provide weather alerts to couriers
   - Offer weather-appropriate gear recommendations
   - Create incentive programs for challenging weather

3. **Route Optimization**
   - Integrate weather data into routing algorithms
   - Avoid high-wind or heavy-rain zones
   - Optimize delivery sequences based on conditions

4. **Demand Forecasting**
   - Correlate weather with order volume
   - Pre-position couriers in weather-affected areas
   - Predict busy periods based on weather patterns

### Strategic Insights

- **Uniform Conditions**: Minimal weather variation suggests city-wide policies
- **High Humidity**: Consider impact on food delivery and packaging
- **Moderate Temperatures**: Favorable for delivery operations year-round
- **Data-Driven Decisions**: Real-time weather enables dynamic operations

---

## ⚠️ Limitations & Assumptions

### Limitations

1. **Temporal Scope**
   - Data represents single snapshot in time
   - No historical trends or seasonal patterns
   - Cannot analyze weather evolution over time

2. **API Tier Constraints**
   - Free tier: 60 calls/minute, 1M calls/month
   - No access to historical data (paid feature)
   - Current weather only (no forecasts in this implementation)

3. **Geographic Coverage**
   - Limited to provided 49 coordinates
   - May not capture all microclimates
   - Fixed locations (not dynamic)

4. **Data Currency**
   - Weather data valid at extraction time only
   - Rapidly changing conditions not captured
   - Requires periodic updates for current data

### Assumptions

1. Provided coordinates are accurate and represent key Bogotá locations
2. OpenWeather API data is reliable and accurate
3. Free API tier is sufficient for challenge requirements
4. Weather patterns are relatively stable during short extraction period
5. Derived features accurately represent delivery difficulty

---

## 🔧 Troubleshooting

### Common Issues

**Issue**: "API key not found" error
**Solution**:
```bash
# Ensure .env file exists and has your key
echo "OPENWEATHER_API_KEY=your_key_here" > .env
```

**Issue**: Rate limit exceeded
**Solution**: The client automatically handles rate limiting. Wait 60 seconds and retry.

**Issue**: Import errors
**Solution**:
```bash
# Ensure you're in the virtual environment
source .venv/bin/activate
# Reinstall dependencies
uv sync
```

**Issue**: Jupyter kernel not found
**Solution**:
```bash
# Install kernel
python -m ipykernel install --user --name rappi-weather
```

**Issue**: Quarto not rendering
**Solution**:
```bash
# Install Quarto from https://quarto.org/
# Or use Homebrew:
brew install quarto
```

---

## 🌟 Next Steps

### Potential Enhancements

1. **Time-Series Analysis**
   - Collect data over multiple days/weeks
   - Identify weather patterns and trends
   - Seasonal analysis

2. **Integration with Orders Data**
   - Correlate weather with delivery acceptance rates
   - Analyze impact on delivery times
   - Optimize pricing based on weather

3. **Statistical Analysis**
   - Analyze weather impact on operations
   - Estimate courier availability patterns
   - Demand analysis with weather features

4. **Real-Time Dashboard**
   - Live weather monitoring
   - Alert system for adverse conditions
   - Automated reporting

5. **Additional Data Sources**
   - Traffic data integration
   - Historical weather patterns
   - Elevation/topographic data

---
