
#!/bin/bash

# This script helps set up a cron job to run the job monitor.

# Get the absolute path to the script's directory
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PROJECT_ROOT=$(dirname "$SCRIPT_DIR")

# Detect Python executable
PYTHON_EXEC=$(which python3 || which python)
if [ -z "$PYTHON_EXEC" ]; then
    echo "Error: Python executable not found. Please install Python 3." >&2
    exit 1
fi

# Paths
JOB_MONITOR_SCRIPT="$PROJECT_ROOT/src/job_monitor.py"
CONFIG_FILE="$PROJECT_ROOT/config.json"
LOG_FILE="$PROJECT_ROOT/logs/cron.log"

# Cron job command
CRON_COMMAND="$PYTHON_EXEC $JOB_MONITOR_SCRIPT --config $CONFIG_FILE"

# Cron schedule (6am and 6pm daily)
CRON_SCHEDULE="0 6,18 * * *"

# Instructions

echo "This script will help you set up a cron job to run the job monitor twice daily."
echo ""
echo "1. Make sure you have installed the required dependencies with:"
echo "   pip install -r $PROJECT_ROOT/requirements.txt"
echo ""
echo "2. Make sure you have created and configured your config.json file."
echo ""
echo "3. Run the following command to open your crontab for editing:"
echo "   crontab -e"
echo ""
echo "4. Add the following line to your crontab file and save it:"
echo ""
echo "   $CRON_SCHEDULE $CRON_COMMAND >> $LOG_FILE 2>&1"
echo ""
echo "This will run the job monitor at 6am and 6pm every day and log the output."
