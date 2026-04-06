"""
telegram_service.py - Sends fuel price alerts via Telegram Bot API.
Uses requests directly (no python-telegram-bot library needed).
"""

import logging
import os
from typing import Dict

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"


class TelegramService:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")

        if not self.bot_token:
            logger.error("TELEGRAM_BOT_TOKEN not set in .env")
        if not self.chat_id:
            logger.error("TELEGRAM_CHAT_ID not set in .env")

    def send_alert(self, change: Dict):
        """Send a Telegram alert for a price change."""
        if not self.bot_token or not self.chat_id:
            logger.error("Telegram not configured — check .env")
            return

        location = change.get("location", "Unknown")
        station = change.get("station", "Unknown")
        new_price = change.get("new_price", 0)
        change_amount = change.get("change_amount", 0)
        change_type = change.get("change_type", "increase")

        emoji = "📈" if change_type == "increase" else "📉"
        sign = "+" if change_type == "increase" else "-"
        label = "Price Increase" if change_type == "increase" else "Price Drop"

        message = (
            f"⛽ Fuel Update:\n"
            f"Location: {location}\n"
            f"Station: {station}\n"
            f"New Price: ₦{new_price:,.2f}\n"
            f"Change: {sign}₦{change_amount:,.2f} ({label} {emoji})"
        )

        try:
            url = TELEGRAM_API_URL.format(token=self.bot_token)
            response = requests.post(
                url,
                json={"chat_id": self.chat_id, "text": message},
                timeout=10,
            )
            response.raise_for_status()
            logger.info("Telegram alert sent for %s", location)

        except requests.exceptions.RequestException as e:
            logger.error("Failed to send Telegram alert: %s", e)

    def send_message(self, text: str):
        """Send a plain text message — useful for testing."""
        if not self.bot_token or not self.chat_id:
            logger.error("Telegram not configured")
            return
        try:
            url = TELEGRAM_API_URL.format(token=self.bot_token)
            response = requests.post(
                url,
                json={"chat_id": self.chat_id, "text": text},
                timeout=10,
            )
            response.raise_for_status()
            logger.info("Telegram message sent successfully")
        except requests.exceptions.RequestException as e:
            logger.error("Failed to send Telegram message: %s", e)