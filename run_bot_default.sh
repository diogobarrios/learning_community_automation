#!/bin/bash

# Activate your virtual environment
source /path/to/your/venv/bin/activate

# Navigate to your Django project directory
cd /path/to/your/project

# Run the Django management command and log output with timestamp
echo "Running bot command at $(date)" >> /path/to/your/logs/bot_cron.log
python manage.py bot >> /path/to/your/logs/bot_cron.log 2>&1

# Deactivate virtual environment (optional)
deactivate