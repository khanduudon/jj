# 🤖 Xento Account Creator Bot

Telegram bot that creates xento.org accounts using temporary email + OTP verification, with referral support and quest completion.

## Features

- 🔐 **Auto Account Creation** — Temporary email + OTP verification
- 🔗 **Referral Support** — Use referral code/link during signup
- 🔥 **Mass Creation** — Bulk accounts with parallel processing (up to 7 concurrent)
- 🎯 **Quest Completion** — Auto-complete quests 07 (X), 08 (Instagram), 10 (YouTube)
- 📧 **Multi Email Providers** — 6+ temp email services with round-robin load balancing
- 📊 **Live Progress UI** — Real-time emoji progress bar for mass creation

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message & instructions |
| `/create` | Create a single account (auto-quest) |
| `/create CODE` | Create with referral code |
| `/mass` | Bulk account creation (parallel) |
| `/quest` | Complete quests 07, 08, 10 |
| `/status` | Check bot status |
| `/help` | Help message |
| `/cancel` | Cancel current operation |

## Email Providers (Round-Robin)

The bot uses multiple temp email services with round-robin load balancing:

1. **mail.tm** — Primary, most reliable
2. **1secmail.com** — Fast, simple API
3. **TempMail.plus** — 1secmail-compatible domains
4. **Guerrilla Mail** — Session-based fallback
5. **Tempmail.lol** — Modern API
6. **Mailnesia** — Free inbox

Each account creation request cycles to the next provider, so parallel requests don't overwhelm a single service. On failure, it retries with the next provider.

## Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new?template=https://github.com/AyanooXD/xento-creator-bot&envs=TELEGRAM_BOT_TOKEN&TELEGRAM_BOT_TOKENDesc=Your+Telegram+Bot+Token+from+@BotFather)

### One-click Deploy

1. Click the **Deploy on Railway** button above.
2. When prompted, paste your **Telegram Bot Token** (from [@BotFather](https://t.me/BotFather)).
3. Railway will auto-build with Nixpacks: install Python deps → install Playwright Chromium → start `python3 bot.py`.
4. The bot starts polling Telegram automatically — no webhook setup needed.

### Manual Railway Deployment

1. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**.
2. Select this repository.
3. Go to the **Variables** tab and add:
   - `TELEGRAM_BOT_TOKEN` = your bot token from @BotFather (required)
   - `MAX_CONCURRENT_ACCOUNTS` = 7 (optional, default 7)
   - `MAX_MASS_LIMIT` = 500 (optional, default 500)
4. Railway auto-detects the Nixpacks config (`nixpacks.toml`) and builds the image.
5. The bot starts in **long-polling mode** — no HTTP port or webhook config required.
6. Watch logs in the **Deployments** tab to confirm `Bot is running!`.

> ℹ️ The bot runs as a long-polling worker. Railway will keep it alive and auto-restart on failure (configured in `railway.json`).

### Local Development

```bash
# Install dependencies + Playwright browser
bash setup.sh

# Run the bot
TELEGRAM_BOT_TOKEN=your_token_here python3 bot.py
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ Yes | — | Telegram bot token from @BotFather |
| `MAX_CONCURRENT_ACCOUNTS` | No | 7 | Max parallel browser instances for /mass |
| `MAX_MASS_LIMIT` | No | 500 | Max accounts per /mass command |

## Railway Build Configuration

| File | Purpose |
|------|---------|
| `railway.json` | Railway build/deploy settings (Nixpacks builder, restart policy) |
| `railway.toml` | Same as above in TOML format |
| `nixpacks.toml` | Nixpacks build phases: install Python deps → install Playwright Chromium → start bot |
| `Dockerfile` | Alternative Docker-based build (Railway auto-detects if `nixpacks.toml` is absent) |
| `Procfile` | Heroku/Railway process declaration (`web: python3 bot.py`) |
| `start.sh` | Runtime start script (validates env, then launches bot) |
| `requirements.txt` | Python dependencies |

> ℹ️ The `api/` directory and `vercel.json` are retained for users who prefer **Vercel webhook mode**. Railway deployment uses the long-polling mode defined in `bot.py` and ignores these files.

## Quest Screenshots

Place proof screenshots in the `proofs/` directory:

- `quest_07_x.jpg` — X (Twitter) follow screenshot
- `quest_08_instagram.jpg` — Instagram follow screenshot
- `quest_10_youtube.jpg` — YouTube subscribe screenshot

## Architecture

```
bot.py           → Telegram bot entry point (long-polling, Railway mode)
bot_core.py      → Handler implementations (shared between polling & webhook modes)
api/webhook.py   → Vercel serverless webhook handler (optional alternative)
api/setup.py     → Vercel webhook setup endpoint (optional alternative)
temp_mail.py     → Multi-provider temp email with round-robin
xento_signup.py  → Playwright browser automation for account creation
xento_quests.py  → Quest completion via browser automation
proofs/          → Quest proof screenshots
data/            → Account data storage (accounts.json)
```

## License

MIT
