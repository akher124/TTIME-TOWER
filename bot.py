#!/usr/bin/env python3
"""
Time Tower - Telegram bot + Mini App host.

Ek hi process do kaam karta hai:
  1. Telegram bot  -> chat me "Play" button bhejta hai
  2. Web server    -> wahi game (index.html) serve karta hai, taaki Mini App khul sake

Chalane ka tarika (non-technical):
  - token.txt file me apna BotFather token paste karo (chat me kabhi mat bhejna)
  - python3 bot.py

Environment variables (hosting ke liye):
  BOT_TOKEN      token (agar token.txt nahi hai to ye use hoga)
  WEBAPP_URL     public https URL, jahan ye bot chal raha hai.
                 Render pe khud set ho jata hai (RENDER_EXTERNAL_URL se).
  PORT           server port, default 8080

SCOPE: sirf demo credits / play money. Koi real deposit nahi, koi withdrawal nahi,
koi payment gateway nahi. Task se coins abhi nahi hai.
"""

import asyncio
import logging
import os
import secrets
import sys
from pathlib import Path

from aiohttp import web
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Update,
    WebAppInfo,
)
from telegram.constants import ParseMode
from telegram.error import InvalidToken, NetworkError
from telegram.ext import Application, CommandHandler, ContextTypes

# ----------------------------------------------------------------------------
# config
# ----------------------------------------------------------------------------

HERE = Path(__file__).resolve().parent
GAME_FILE = HERE / "index.html"
TOKEN_FILE = HERE / "token.txt"

PORT = int(os.environ.get("PORT", "8080"))
WEBHOOK_PATH = "/hook"

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("timetower")


def read_token() -> str:
    """Token env var se, warna token.txt se. Chat me token kabhi nahi."""
    tok = (os.environ.get("BOT_TOKEN") or "").strip()
    if tok:
        return tok
    if TOKEN_FILE.exists():
        raw = TOKEN_FILE.read_text(encoding="utf-8", errors="ignore")
        for line in raw.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            return line
    return ""


def read_webapp_url() -> str:
    """Public URL jahan se game khulega."""
    for key in ("WEBAPP_URL", "RENDER_EXTERNAL_URL", "PUBLIC_URL"):
        v = (os.environ.get(key) or "").strip().rstrip("/")
        if v:
            return v
    return "http://127.0.0.1:%d" % PORT


TOKEN = read_token()
WEBAPP_URL = read_webapp_url()
IS_PUBLIC = WEBAPP_URL.startswith("https://")
WEBHOOK_SECRET = (os.environ.get("WEBHOOK_SECRET") or secrets.token_urlsafe(24)).strip()

# ----------------------------------------------------------------------------
# bot texts (Hinglish, simple)
# ----------------------------------------------------------------------------

WELCOME = (
    "<b>Time Tower</b>\n"
    "\n"
    "8 floor. Har floor pe glass hai, ek glass cracked hota hai.\n"
    "Sahi glass = agla floor. Cracked glass = stake gaya.\n"
    "\n"
    "Jab tak jeet rahe ho, <b>Take</b> dabao aur paisa safe karo.\n"
    "\n"
    "<i>Ye demo hai. Sirf play-money AGE hai. Koi real paisa nahi, "
    "na deposit na withdrawal. Task se coins abhi nahi hai.</i>"
)

HELP = (
    "<b>Commands</b>\n"
    "/start - game kholne ka button\n"
    "/play - wahi button dobara\n"
    "/rules - game ke rules\n"
    "/about - ye demo kya hai\n"
    "\n"
    "Koi dikkat ho to /play dabao."
)

RULES = (
    "<b>Kaise khelna hai</b>\n"
    "\n"
    "<b>Normal</b> - har floor pe 3 glass, 1 cracked. Multiplier x1.45 se x24.86 tak\n"
    "<b>Risky</b> - har floor pe 2 glass, 1 cracked. Multiplier x1.94 se x248.32 tak\n"
    "\n"
    "Stake chuno (1,000 / 2,500 / 5,000 / 7,500 / 10K), phir Start dabao.\n"
    "\n"
    "Har sahi glass pe multiplier badhta hai. <b>Take</b> dabao to utna paisa "
    "pakka ho jata hai aur round khatam.\n"
    "\n"
    "Cracked glass mila to poora stake chala jata hai.\n"
    "Risky me bust hone ka chance double hai, isliye wahan multiplier bhi double hai.\n"
    "\n"
    "<i>Odd simple hain: Normal me har floor pe 3 me se 1 cracked, Risky me 2 me se 1.</i>"
)

ABOUT = (
    "<b>Ye demo hai</b>\n"
    "\n"
    "- Sirf play-money AGE credits. Koi real rupee nahi.\n"
    "- Koi deposit nahi, koi withdrawal nahi, koi UPI/card nahi.\n"
    "- Balance tumhare device me hi save hota hai, server pe nahi.\n"
    "- Task se coins wala system abhi banaya nahi gaya.\n"
    "\n"
    "Isliye ise paisa kamane ke liye use mat karo. Ye sirf game design "
    "dekhne ke liye hai."
)

NEEDS_PUBLIC_URL = (
    "<b>Game abhi khul nahi sakta</b>\n\n"
    "Mini App ke liye public <b>https</b> link chahiye. Abhi bot ke paas wo nahi hai, "
    "isliye sirf localhost chal raha hai.\n\n"
    "Hosting wale README ke steps follow karo, phir /play se button aa jayega."
)


def play_keyboard() -> InlineKeyboardMarkup:
    if not IS_PUBLIC:
        return InlineKeyboardMarkup([])
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(text="Play Time Tower", web_app=WebAppInfo(url=WEBAPP_URL))]]
    )


# ----------------------------------------------------------------------------
# handlers
# ----------------------------------------------------------------------------

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = await update.message.reply_text(
        WELCOME,
        parse_mode=ParseMode.HTML,
        reply_markup=play_keyboard(),
        disable_web_page_preview=True,
    )
    if not IS_PUBLIC:
        await msg.reply_text(NEEDS_PUBLIC_URL, parse_mode=ParseMode.HTML)


async def cmd_play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not IS_PUBLIC:
        await update.message.reply_text(NEEDS_PUBLIC_URL, parse_mode=ParseMode.HTML)
        return
    await update.message.reply_text(
        "<b>Time Tower</b> - neeche button dabao",
        parse_mode=ParseMode.HTML,
        reply_markup=play_keyboard(),
    )


async def cmd_rules(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(RULES, parse_mode=ParseMode.HTML)


async def cmd_about(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(ABOUT, parse_mode=ParseMode.HTML)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Kuch bhi likha to silently ignore nahi karte - help bhej dete hain."""
    await update.message.reply_text(
        "Samajh nahi aaya. /play dabao game ke liye, ya /help dekho.",
    )


# ----------------------------------------------------------------------------
# web server (game + webhook)
# ----------------------------------------------------------------------------

def make_web_app(application: Application) -> web.Application:
    app = web.Application()

    async def serve_game(request: web.Request) -> web.StreamResponse:
        if not GAME_FILE.exists():
            return web.Response(text="index.html nahi mila", status=500)
        return web.Response(
            text=GAME_FILE.read_text(encoding="utf-8"),
            content_type="text/html",
            charset="utf-8",
            headers={"Cache-Control": "no-store"},
        )

    async def healthz(request: web.Request) -> web.StreamResponse:
        return web.json_response({"ok": True, "public": IS_PUBLIC})

    async def webhook(request: web.Request) -> web.StreamResponse:
        # serve-only mode me bot hi nahi hai
        if application is None:
            return web.Response(status=200, text="serve-only")
        # Telegram ka secret header check karo, warna koi bhi fake update bhej sakta hai
        if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
            return web.Response(status=403, text="forbidden")
        try:
            data = await request.json()
        except Exception:
            return web.Response(status=400, text="bad json")
        try:
            update = Update.de_json(data, application.bot)
            if update is not None:
                await application.process_update(update)
        except Exception:
            # Telegram ko 200 hi chahiye, warna dobara dobara bhejta rehta hai
            log.exception("update process fail hua")
        return web.Response(status=200, text="ok")

    app.router.add_get("/", serve_game)
    app.router.add_get("/index.html", serve_game)
    app.router.add_get("/healthz", healthz)
    app.router.add_post(WEBHOOK_PATH, webhook)
    return app


async def poll_loop(application: Application) -> None:
    """Local testing ke liye manual long-poll (webhook ke bina)."""
    offset = None
    log.info("polling mode chalu (localhost test)")
    while True:
        try:
            updates = await application.bot.get_updates(
                offset=offset,
                timeout=30,
                allowed_updates=Update.ALL_TYPES,
            )
            for u in updates:
                offset = u.update_id + 1
                try:
                    await application.process_update(u)
                except Exception:
                    log.exception("update process fail hua")
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # network blip, token galat, etc.
            log.warning("polling error: %s", exc)
            await asyncio.sleep(5)


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def build_application() -> Application:
    app = (
        Application.builder()
        .token(TOKEN)
        .updater(None)          # HTTP hum khud sambhalte hain
        .build()
    )
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("play", cmd_play))
    app.add_handler(CommandHandler("rules", cmd_rules))
    app.add_handler(CommandHandler("about", cmd_about))
    app.add_handler(CommandHandler("help", cmd_help_cmd))
    from telegram.ext import MessageHandler, filters
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    return app


async def cmd_help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP, parse_mode=ParseMode.HTML)


async def serve_only() -> int:
    """Bot ke bina sirf game serve karo. Token ki zarurat nahi.

    Laptop pe browser me game dekhne ke liye:
        python3 bot.py --serve-only
    """
    application = None
    runner = web.AppRunner(make_web_app(application))
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(
        "\n"
        "Game chalu hai (bot ke bina).\n"
        "\n"
        "Browser me kholo:  http://localhost:%d\n"
        "Phone se kholna ho (same wifi pe) to apne laptop ka IP daalo.\n"
        "\n"
        "Band karne ke liye Ctrl+C dabao.\n" % PORT
    )
    try:
        await asyncio.Event().wait()
    except (asyncio.CancelledError, KeyboardInterrupt):
        pass
    finally:
        await runner.cleanup()
    return 0


async def amain() -> int:
    application = build_application()

    # Server pehle chalu karte hain, taaki game turant khule.
    runner = web.AppRunner(make_web_app(application))
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    log.info("server chalu: port %d", PORT)
    print("game yahan chal raha hai: %s" % WEBAPP_URL)

    # Ab bot ko Telegram se jodte hain.
    try:
        await application.initialize()
        await application.start()
    except InvalidToken:
        print(
            "\n"
            "Token galat hai (Telegram ne mana kar diya).\n"
            "\n"
            "BotFather se jo token mila tha, wo poora copy karke token.txt me\n"
            "paste karo. Beech me kuch bhi na chhodo. Phir dobara chalao.\n"
        )
        await runner.cleanup()
        return 1
    except NetworkError:
        print(
            "\n"
            "Internet nahi mil raha, isliye Telegram se baat nahi ho payi.\n"
            "Net check karke dobara chalao.\n"
        )
        await runner.cleanup()
        return 1

    tasks = []
    if IS_PUBLIC:
        hook_url = WEBAPP_URL + WEBHOOK_PATH
        try:
            await application.bot.set_webhook(
                url=hook_url,
                secret_token=WEBHOOK_SECRET,
                allowed_updates=Update.ALL_TYPES,
                drop_pending_updates=True,
            )
            await application.bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(
                    text="Play", web_app=WebAppInfo(url=WEBAPP_URL)
                )
            )
            log.info("webhook set: %s", hook_url)
            log.info("menu button set (Play)")
        except Exception as exc:
            log.error("webhook/menu set nahi hua: %s", exc)
    else:
        log.info("WEBAPP_URL https nahi hai -> sirf localhost + polling")
        tasks.append(asyncio.create_task(poll_loop(application)))

    log.info("bot ready")
    try:
        await asyncio.Event().wait()
    finally:
        for t in tasks:
            t.cancel()
        await runner.cleanup()
        try:
            await application.stop()
            await application.shutdown()
        except Exception:
            pass
    return 0


def main() -> None:
    args = [a.strip() for a in sys.argv[1:]]

    # Bot ke bina sirf game dekhna hai? Token ki zarurat nahi.
    if "--serve-only" in args or os.environ.get("SERVE_ONLY") == "1":
        if not GAME_FILE.exists():
            print("index.html isi folder me hona chahiye. Abhi nahi mila.")
            sys.exit(1)
        try:
            sys.exit(asyncio.run(serve_only()))
        except KeyboardInterrupt:
            print("\nband kar diya.")
        return

    if not TOKEN:
        print(
            "\n"
            "Token nahi mila.\n\n"
            "1. Telegram me @BotFather kholo\n"
            "2. /newbot bhejo, naam aur username do\n"
            "3. Jo token milega use is folder ki 'token.txt' file me paste karo\n"
            "   (chat me kabhi mat bhejna)\n"
            "4. Phir dobara: python3 bot.py\n"
        )
        sys.exit(1)

    if ":" not in TOKEN:
        print(
            "\n"
            "Token adhura lag raha hai. BotFather ka token aisa dikhta hai:\n"
            "1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n"
            "Poora token token.txt me paste karo, bina space.\n"
        )
        sys.exit(1)

    if not GAME_FILE.exists():
        print("index.html isi folder me hona chahiye. Abhi nahi mila.")
        sys.exit(1)

    try:
        sys.exit(asyncio.run(amain()))
    except KeyboardInterrupt:
        print("\nband kar diya.")


if __name__ == "__main__":
    main()
