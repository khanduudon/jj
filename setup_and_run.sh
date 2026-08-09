#!/bin/bash
# ================================================
# Xento.org Telegram Bot - Setup & Run Script
# ================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "================================================"
echo "  Xento.org Telegram Bot - Setup"
echo "================================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found! Please install Python 3.10+"
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install --break-system-packages python-telegram-bot playwright requests aiohttp 2>/dev/null || pip install python-telegram-bot playwright requests aiohttp

# Install Playwright browser
echo ""
echo "🌐 Installing Playwright Chromium..."
export PATH="$HOME/.local/bin:$PATH"
playwright install chromium

# Create data directory
mkdir -p data

echo ""
echo "✅ Setup complete!"
echo ""
echo "================================================"
echo "  Usage:"
echo "================================================"
echo ""
echo "  Run Telegram Bot:"
echo "    python3 bot.py YOUR_BOT_TOKEN"
echo ""
echo "  Or set environment variable:"
echo "    export TELEGRAM_BOT_TOKEN=your_token"
echo "    python3 bot.py"
echo ""
echo "  CLI Mode (direct account creation):"
echo "    python3 cli.py                          # Create account"
echo "    python3 cli.py -r ABCD2345             # With referral code"
echo "    python3 cli.py -r ABCD2345 -n 3        # Create 3 accounts"
echo "    python3 cli.py --no-headless            # Show browser"
echo ""
echo "================================================"
echo "  Getting a Telegram Bot Token:"
echo "================================================"
echo ""
echo "  1. Open Telegram, search @BotFather"
echo "  2. Send /newbot"
echo "  3. Choose a bot name (e.g., Xento Account Creator)"
echo "  4. Choose a username (e.g., xento_creator_bot)"
echo "  5. Copy the token and run this script"
echo ""

# If token provided, run the bot
if [ -n "$1" ]; then
    echo "🚀 Starting bot with provided token..."
    python3 bot.py "$1"
elif [ -n "$TELEGRAM_BOT_TOKEN" ]; then
    echo "🚀 Starting bot with TELEGRAM_BOT_TOKEN env var..."
    python3 bot.py
fi
