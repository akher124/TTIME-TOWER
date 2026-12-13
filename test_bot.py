#!/usr/bin/env python3
"""bot.py ke liye tests. Koi network nahi, koi real Telegram token nahi."""
import asyncio
import json
import os
import sys

os.environ["BOT_TOKEN"] = "123456:FAKE_TOKEN_FOR_TESTS"
os.environ["WEBAPP_URL"] = "https://tower.example.com"
os.environ["WEBHOOK_SECRET"] = "testsecret"
os.environ["PORT"] = "8099"

import bot  # noqa: E402
from aiohttp.test_utils import TestClient, TestServer  # noqa: E402
from telegram import Update  # noqa: E402

PASS, FAIL = [], []


def ok(name, cond, info=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS  " if cond else "FAIL  ") + name + ("" if cond else "  " + str(info)))


class Recorder:
    """bot.send_message ka nakli, jo message yaad rakhta hai."""

    def __init__(self):
        self.sent = []

    async def reply_text(self, text, **kw):
        self.sent.append({"text": text, **kw})
        return Recorder()

    async def send_message(self, chat_id=None, text=None, **kw):
        self.sent.append({"chat_id": chat_id, "text": text, **kw})
        return Recorder()

    async def set_webhook(self, **kw):
        return True

    async def set_chat_menu_button(self, **kw):
        return True


async def main():
    # ---- config ----
    ok("token env se aaya", bot.TOKEN == "123456:FAKE_TOKEN_FOR_TESTS", bot.TOKEN)
    ok("webapp url https -> public", bot.IS_PUBLIC is True)

    # token.txt fallback
    old = os.environ.pop("BOT_TOKEN")
    tf = bot.TOKEN_FILE
    tf.write_text("# comment\ntoken_from_file_999\n", encoding="utf-8")
    ok("token.txt fallback kaam karta hai", bot.read_token() == "token_from_file_999",
       bot.read_token())
    ok("token.txt me comment line skip hoti hai",
       "comment" not in bot.read_token())
    tf.unlink()
    os.environ["BOT_TOKEN"] = old

    # ---- keyboard ----
    kb = bot.play_keyboard()
    btn = kb.inline_keyboard[0][0]
    ok("play button me web_app url hai",
       btn.web_app is not None and btn.web_app.url == "https://tower.example.com")

    # ---- fake application ----
    class FakeApp:
        def __init__(self):
            self.bot = Recorder()
            self.seen = []

        async def process_update(self, u):
            self.seen.append(u)

    # ---- http server ----
    fake = FakeApp()
    webapp = bot.make_web_app(fake)
    client = TestClient(TestServer(webapp))
    await client.start_server()
    try:
        r = await client.get("/")
        body = await r.text()
        disk = bot.GAME_FILE.read_text(encoding="utf-8")
        ok("/ game return karta hai", r.status == 200 and body == disk, r.status)
        ok("/ ka content-type html hai", "text/html" in r.headers.get("Content-Type", ""),
           r.headers.get("Content-Type"))
        ok("/ me 'Time Tower' hai", "Time Tower" in body)
        ok("/ me demo disclaimer hai", "demo only" in body.lower() or "no real deposits" in body.lower())
        ok("/ me telegram sdk hai", "telegram-web-app.js" in body)
        ok("/ no-store cache header", r.headers.get("Cache-Control") == "no-store",
           r.headers.get("Cache-Control"))

        r = await client.get("/index.html")
        ok("/index.html bhi kaam karta hai", r.status == 200)

        r = await client.get("/healthz")
        data = await r.json()
        ok("/healthz ok", r.status == 200 and data.get("ok") is True, data)

        r = await client.get("/kuchbhi")
        ok("unknown path 404", r.status == 404, r.status)

        # webhook: secret ke bina
        r = await client.post("/hook", json={})
        ok("webhook bina secret 403", r.status == 403, r.status)

        # webhook: galat secret
        r = await client.post("/hook", json={}, headers={"X-Telegram-Bot-Api-Secret-Token": "nope"})
        ok("webhook galat secret 403", r.status == 403, r.status)

        # webhook: sahi secret, real update payload
        upd = {
            "update_id": 555,
            "message": {
                "message_id": 1,
                "date": 1765600000,
                "chat": {"id": 42, "type": "private"},
                "from": {"id": 42, "is_bot": False, "first_name": "T"},
                "text": "/play",
            },
        }
        r = await client.post("/hook", json=upd,
                              headers={"X-Telegram-Bot-Api-Secret-Token": "testsecret"})
        ok("webhook sahi secret 200", r.status == 200, r.status)
        ok("webhook ne update process kiya", len(fake.seen) == 1, len(fake.seen))
        ok("process hua update /play tha",
           fake.seen[0].effective_message.text == "/play")

        # webhook: kharab json
        r = await client.post("/hook", data="not json",
                              headers={"X-Telegram-Bot-Api-Secret-Token": "testsecret"})
        ok("webhook kharab json 400", r.status == 400, r.status)
    finally:
        await client.close()

    # ---- handlers ----
    def mkupdate(text, botstub):
        return Update.de_json(
            {
                "update_id": 1,
                "message": {
                    "message_id": 7,
                    "date": 1765600000,
                    "chat": {"id": 42, "type": "private"},
                    "from": {"id": 42, "is_bot": False, "first_name": "T"},
                    "text": text,
                },
            },
            botstub,
        )

    rec = Recorder()
    u = mkupdate("/start", rec)
    await bot.cmd_start(u, None)
    ok("/start ne message bheja", len(rec.sent) >= 1, rec.sent)
    first = rec.sent[0]
    ok("/start me play button hai", first.get("reply_markup") is not None)
    ok("/start HTML mode me hai", str(first.get("parse_mode")) in ("ParseMode.HTML", "HTML"),
       first.get("parse_mode"))
    ok("/start me demo disclaimer hai", "demo" in first["text"].lower())
    ok("/start me real paisa mention hai", "real paisa" in first["text"].lower())

    rec = Recorder()
    await bot.cmd_rules(mkupdate("/rules", rec), None)
    txt = rec.sent[0]["text"]
    ok("/rules me dono modes hain", "Normal" in txt and "Risky" in txt)
    ok("/rules me x24.86 hai", "x24.86" in txt)
    ok("/rules me x248.32 hai", "x248.32" in txt)

    rec = Recorder()
    await bot.cmd_about(mkupdate("/about", rec), None)
    at = rec.sent[0]["text"].lower()
    ok("/about me deposit nahi", "deposit nahi" in at)
    ok("/about me withdrawal nahi", "withdrawal nahi" in at)
    ok("/about me task coins deferred", "task" in at)

    rec = Recorder()
    await bot.cmd_play(mkupdate("/play", rec), None)
    ok("/play button deta hai", rec.sent[0].get("reply_markup") is not None)

    rec = Recorder()
    await bot.on_text(mkupdate("hello", rec), None)
    ok("random text pe reply", len(rec.sent) == 1)

    rec = Recorder()
    await bot.cmd_help_cmd(mkupdate("/help", rec), None)
    ok("/help list deta hai", "/rules" in rec.sent[0]["text"])

    # ---- public-url nahi hone par behaviour ----
    bot.IS_PUBLIC = False
    ok("non-public pe keyboard khali", len(bot.play_keyboard().inline_keyboard) == 0)
    rec = Recorder()
    await bot.cmd_play(mkupdate("/play", rec), None)
    ok("non-public pe /play https maangta hai", "https" in rec.sent[0]["text"].lower())
    bot.IS_PUBLIC = True

    # ---- build_application ----
    try:
        app = bot.build_application()
        ok("application banti hai", app is not None)
    except Exception as exc:
        ok("application banti hai", False, repr(exc))

    print()
    print("PASS: %d   FAIL: %d" % (len(PASS), len(FAIL)))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
