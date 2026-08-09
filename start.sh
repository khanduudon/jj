#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# Start script for Railway / Docker / local.
# Build phase already installs Playwright + Chromium, so we just launch the bot.
# ─────────────────────────────────────────────────────────────────────────────
set -e

# Sanity check: Telegram token must be present
if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    echo "ERROR: TELEGRAM_BOT_TOKEN environment variable is not set."
    echo "Set it in Railway: Variables > New Variable > TELEGRAM_BOT_TOKEN"
    exit 1
fi

# Create data dir if missing (account storage)
mkdir -p data

echo "Starting Xento Creator Bot..."
exec python3 bot.py
