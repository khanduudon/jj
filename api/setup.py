"""
Vercel Serverless Function - Webhook Setup
==========================================
Visit this endpoint after deploying to set the Telegram webhook.
URL: https://your-app.vercel.app/api/setup?token=YOUR_BOT_TOKEN

This tells Telegram to send updates to your Vercel deployment.
"""

import os
import sys
import json
import logging
import requests
from http import HTTPStatus

logger = logging.getLogger("setup")


def handler(request):
    """Set up the Telegram webhook pointing to this Vercel deployment"""
    token = request.query.get("token", "") or os.environ.get("TELEGRAM_BOT_TOKEN", "")

    if not token:
        return {
            "statusCode": HTTPStatus.BAD_REQUEST,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "error": "Token required",
                "usage": "Visit /api/setup?token=YOUR_BOT_TOKEN",
            }),
        }

    # Determine webhook URL from request headers
    host = request.headers.get("host", "")
    x_forwarded_host = request.headers.get("x-forwarded-host", "")
    x_forwarded_proto = request.headers.get("x-forwarded-proto", "https")

    if x_forwarded_host:
        webhook_base = f"{x_forwarded_proto}://{x_forwarded_host}"
    elif host:
        proto = "https" if "vercel" in host else x_forwarded_proto
        webhook_base = f"{proto}://{host}"
    else:
        return {
            "statusCode": HTTPStatus.BAD_REQUEST,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Could not determine deployment URL"}),
        }

    webhook_url = f"{webhook_base}/api/webhook"

    # Set the webhook with Telegram
    api_url = f"https://api.telegram.org/bot{token}/setWebhook"

    try:
        resp = requests.post(api_url, json={
            "url": webhook_url,
            "allowed_updates": [
                "message",
                "callback_query",
                "edited_message",
            ],
            "drop_pending_updates": True,
        }, timeout=15)

        result = resp.json()

        if result.get("ok"):
            # Also get webhook info
            info_resp = requests.get(
                f"https://api.telegram.org/bot{token}/getWebhookInfo",
                timeout=10
            )
            info = info_resp.json()

            return {
                "statusCode": HTTPStatus.OK,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "status": "success",
                    "webhook_url": webhook_url,
                    "telegram_response": result,
                    "webhook_info": info.get("result", {}),
                }, indent=2),
            }
        else:
            return {
                "statusCode": HTTPStatus.BAD_REQUEST,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "status": "failed",
                    "webhook_url": webhook_url,
                    "telegram_response": result,
                }, indent=2),
            }

    except Exception as e:
        logger.error(f"Setup error: {e}", exc_info=True)
        return {
            "statusCode": HTTPStatus.INTERNAL_SERVER_ERROR,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)[:200]}),
        }
