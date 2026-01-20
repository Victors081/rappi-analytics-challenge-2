#!/bin/bash
# Test the collection script manually before setting up CRON

PROJECT_DIR="/Users/victor/Documents/rappi-analytics-challenge-2"
PYTHON_VENV="$PROJECT_DIR/.venv/bin/python"
SCRIPT_PATH="$PROJECT_DIR/src/collect_weather_hourly.py"

echo "Testing weather collection script..."
echo ""

cd "$PROJECT_DIR"
$PYTHON_VENV $SCRIPT_PATH

echo ""
echo "Test completed. Check logs at:"
echo "  - $PROJECT_DIR/logs/weather_collection.log"
