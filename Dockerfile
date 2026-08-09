# ─────────────────────────────────────────────────────────────────────────────
# Dockerfile for Xento Creator Bot — Railway / Docker compatible
# Builds a Python 3.11 image with Chromium pre-installed for Playwright.
# ─────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim

# ─── Runtime env vars (Railway streams logs only if PYTHONUNBUFFERED=1) ──────
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PLAYWRIGHT_BROWSERS_PATH=/root/.cache/ms-playwright \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# ─── System dependencies required by Chromium / Playwright ───────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libatspi2.0-0 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# ─── Install Python dependencies ─────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ─── Install Playwright Chromium browser ─────────────────────────────────────
RUN python3 -m playwright install chromium

# ─── Copy application code ───────────────────────────────────────────────────
COPY . .

# ─── Persist runtime data (account storage) ──────────────────────────────────
RUN mkdir -p /app/data

# Railway injects TELEGRAM_BOT_TOKEN (and optional MAX_* vars) at runtime.
# The bot runs in long-polling mode — no HTTP port needs to be exposed.
CMD ["python3", "bot.py"]
