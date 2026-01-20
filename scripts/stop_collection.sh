#!/bin/bash
# Stop the hourly weather collection CRON job

PROJECT_DIR="/Users/victor/Documents/rappi-analytics-challenge-2"
SCRIPT_PATH="$PROJECT_DIR/src/collect_weather_hourly.py"

echo "Stopping hourly weather collection..."

# Remove CRON job
crontab -l 2>/dev/null | grep -v "$SCRIPT_PATH" | crontab -

echo "✅ CRON job removed"
echo ""
echo "Final crontab:"
crontab -l
echo ""
echo "Collection has been stopped."
echo "Data remains in: $PROJECT_DIR/data/timeseries/"
