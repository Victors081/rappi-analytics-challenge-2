#!/bin/bash
# Setup CRON job for hourly weather collection

# Configuration
PROJECT_DIR="/Users/victor/Documents/rappi-analytics-challenge-2"
PYTHON_VENV="$PROJECT_DIR/.venv/bin/python"
SCRIPT_PATH="$PROJECT_DIR/src/collect_weather_hourly.py"
LOG_DIR="$PROJECT_DIR/logs"

# Create logs directory if not exists
mkdir -p "$LOG_DIR"

# CRON job definition
# Run every hour at minute 0
CRON_JOB="0 * * * * cd $PROJECT_DIR && $PYTHON_VENV $SCRIPT_PATH >> $LOG_DIR/cron_output.log 2>&1"

# End time: Monday Jan 19, 2026 at 12:00 PM
# We'll manually stop after this time

echo "Setting up CRON job for hourly weather collection..."
echo "Collection will run every hour (at :00 minutes)"
echo ""
echo "CRON job to be added:"
echo "$CRON_JOB"
echo ""

# Backup existing crontab
echo "Backing up existing crontab..."
crontab -l > "$PROJECT_DIR/crontab_backup.txt" 2>/dev/null || echo "No existing crontab"

# Add new CRON job (avoiding duplicates)
(crontab -l 2>/dev/null | grep -v "$SCRIPT_PATH"; echo "$CRON_JOB") | crontab -

echo ""
echo "✅ CRON job installed successfully!"
echo ""
echo "Current crontab:"
crontab -l
echo ""
echo "To verify it's working, check logs at:"
echo "  - $LOG_DIR/weather_collection.log"
echo "  - $LOG_DIR/cron_output.log"
echo ""
echo "To stop collection, run: ./scripts/stop_collection.sh"
