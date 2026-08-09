"""
Vercel Serverless Function - Telegram Webhook Handler
=====================================================
Entry point for Vercel deployment.
Receives POST requests from Telegram's webhook API,
processes the update, and returns 200.

Environment Variables (set in Vercel dashboard):
  TELEGRAM_BOT_TOKEN - Your Telegram bot token
  WEBHOOK_URL - The full URL of this Vercel deployment (for setting webhook)

Setup:
  After deploying, set the webhook by visiting:
  https://your-app.vercel.app/api/setup?token=YOUR_BOT_TOKEN
"""

import os
import sys
import json
import asyncio
import logging

# ─── Setup paths ─────────────────────────────────────────────────────────────
# Vercel puts api/ files in a different location, add project root to path
_api_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_api_dir)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
if _api_dir not in sys.path:
    sys.path.insert(0, _api_dir)

# ─── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="[%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("webhook")

# ─── Global bot application (cached across warm invocations) ─────────────────
_bot_app = None
_init_lock = asyncio.Lock()


async def _get_bot_app():
    """Get or initialize the bot application (cached globally in warm starts)"""
    global _bot_app

    if _bot_app is not None:
        return _bot_app

    async with _init_lock:
        if _bot_app is not None:
            return _bot_app

        from telegram.ext import Application
        from bot_core import register_handlers

        token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
        if not token:
            logger.error("TELEGRAM_BOT_TOKEN not set!")
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

        app = (
            Application.builder()
            .token(token)
            .concurrent_updates(True)
            .build()
        )

        register_handlers(app)

        # Initialize the app (without starting polling)
        await app.initialize()
        await app.start()

        _bot_app = app
        logger.info("Bot application initialized (webhook mode)")
        return _bot_app


async def _process_update(update_data: dict):
    """Process a single Telegram update"""
    try:
        from telegram import Update
        app = await _get_bot_app()

        update = Update.de_json(update_data, app.bot)
        if update:
            await app.process_update(update)
        else:
            logger.warning(f"Could not deserialize update: {json.dumps(update_data)[:200]}")
    except Exception as e:
        logger.error(f"Error processing update: {e}", exc_info=True)


# ═══════════════════════════════════════════════════════════════════════════════
# Vercel Python Runtime Handler
# ═══════════════════════════════════════════════════════════════════════════════
# Vercel Python serverless functions use this signature:
#   def handler(request) -> dict
# Or for ASGI: the file can export an ASGI app

from http import HTTPStatus


def handler(request):
    """
    Vercel Python serverless function handler.
    Receives HTTP requests from Telegram webhook.
    """
    if request.method == "GET":
        # Health check
        return {
            "statusCode": HTTPStatus.OK,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "status": "ok",
                "bot": "xento-creator",
                "mode": "webhook",
                "docs": "POST Telegram updates here",
            }),
        }

    if request.method != "POST":
        return {
            "statusCode": HTTPStatus.METHOD_NOT_ALLOWED,
            "body": json.dumps({"error": "Method not allowed"}),
        }

    try:
        # Parse the incoming Telegram update
        body = request.body
        if isinstance(body, bytes):
            body = body.decode("utf-8")

        update_data = json.loads(body)
        logger.info(f"Received update: {json.dumps(update_data)[:300]}")

        # Process update asynchronously
        loop = asyncio.get_event_loop()
        loop.run_until_complete(_process_update(update_data))

        return {
            "statusCode": HTTPStatus.OK,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"ok": True}),
        }

    except Exception as e:
        logger.error(f"Webhook handler error: {e}", exc_info=True)
        return {
            "statusCode": HTTPStatus.INTERNAL_SERVER_ERROR,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)[:200]}),
        }
