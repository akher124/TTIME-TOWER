#!/usr/bin/env python3
"""
Time Tower - Telegram Mini App launcher bot (optional).

Ye bot chat me ek button bhejta hai jo game (index.html) Telegram ke andar kholta hai.
Game khud web app hai, isliye Telegram sirf URL open karta hai.

Setup:
    pip install python-telegram-bot
    export BOT_TOKEN="123456789:AAE..."       # @BotFather se
    export WEBAPP_URL="https://tumhara-link"  # public HTTPS URL, index.html wala
    python3 bot.py

Note: WEBAPP_URL HTTPS hona chahiye. Telegram http:// ya localhost accept nahi karta.
Kisi bhi payment ya real-money ko is bot se mat jodo.
"""

import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("timetower")

BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBAPP_URL = os.environ.get("WEBAPP_URL")

WELCOME = (
    "Time Tower\n\n"
    "8 floors. Har floor pe glass pick karo.\n"
    "Cracked glass = stake gaya. Safe = agla floor.\n\n"
    "Neeche button se game kholo."
)


def _keyboard() -> InlineKeyboardMarkup:
    btn = InlineKeyboardButton(
        text="Play Time Tower",
        web_app=WebAppInfo(url=WEBAPP_URL),
    )
    return InlineKeyboardMarkup([[btn]])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send the play button."""
    await update.message.reply_text(
        WELCOME,
        reply_markup=_keyboard(),
        disable_web_page_preview=True,
    )


async def play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Same button, via /play."""
    await update.message.reply_text("Tap to open:", reply_markup=_keyboard())


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/start - game open karne ka button\n"
        "/play - wahi button dobara\n\n"
        "Ye prototype play money hai, koi real deposit nahi."
    )


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN env var set karo (@BotFather se milega).")
    if not WEBAPP_URL:
        raise SystemExit("WEBAPP_URL env var set karo (public https link).")
    if not WEBAPP_URL.startswith("https://"):
        log.warning("WEBAPP_URL https:// se shuru nahi hota - Telegram button reject kar dega.")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("play", play))
    app.add_handler(CommandHandler("help", help_cmd))

    log.info("Bot chal raha hai. Game URL: %s", WEBAPP_URL)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
