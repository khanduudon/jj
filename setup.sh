#!/bin/bash
# Setup script for local development (mirrors what Railway's build phase does).
set -e

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Installing Playwright Chromium browser..."
python3 -m playwright install chromium

echo "Setup complete!"
echo "Run: TELEGRAM_BOT_TOKEN=xxx python3 bot.py"
