from __future__ import annotations

import asyncio
import logging
import os
from html import escape
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramForbiddenError
from aiogram.types import BotCommand
from dotenv import load_dotenv

from .handlers import build_router
from .storage import Storage

log = logging.getLogger("notes-bot")

COMMANDS = [
    BotCommand(command="list", description="Show notes"),
    BotCommand(command="add", description="Add a note"),
    BotCommand(command="remind", description="Set a reminder"),
    BotCommand(command="reminders", description="Upcoming reminders"),
    BotCommand(command="help", description="How to use"),
]


async def reminder_loop(bot: Bot, storage: Storage, interval: float = 20) -> None:
    """Check the database every few seconds and send what is due.

    Reminders live in SQLite, so nothing is lost when the bot restarts.
    """
    while True:
        for r in storage.due_reminders():
            try:
                await bot.send_message(r.chat_id, f"⏰ <b>Reminder</b>\n{escape(r.text)}")
            except TelegramForbiddenError:
                log.info("chat %s blocked the bot, dropping reminder %s", r.chat_id, r.id)
            except Exception:
                log.exception("could not send reminder %s, will retry", r.id)
                continue
            storage.mark_sent(r.id)
        await asyncio.sleep(interval)


async def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN is not set. Copy .env.example to .env and put your token there.")

    tz = ZoneInfo(os.getenv("TZ_NAME", "Asia/Baku"))
    storage = Storage(os.getenv("DB_PATH", "notes.db"))

    bot = Bot(token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(build_router(storage, tz))

    await bot.set_my_commands(COMMANDS)
    loop_task = asyncio.create_task(reminder_loop(bot, storage))
    try:
        log.info("bot started")
        await dp.start_polling(bot)
    finally:
        loop_task.cancel()
        storage.close()
        await bot.session.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    asyncio.run(main())
