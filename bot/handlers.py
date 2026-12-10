from __future__ import annotations

from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import Message

from .storage import Storage
from .timeparse import TimeParseError, parse_when, split_command

HELP = (
    "<b>Notes</b>\n"
    "/add <i>text</i> — save a note (or just send me any text)\n"
    "/list — show your notes\n"
    "/del <i>number</i> — delete a note\n"
    "/clear — delete all notes\n\n"
    "<b>Reminders</b>\n"
    "/remind <i>30m</i> <i>text</i> — in 30 minutes\n"
    "/remind <i>2h15m</i> <i>text</i> — in 2 h 15 min\n"
    "/remind <i>18:45</i> <i>text</i> — at a time of day\n"
    "/reminders — upcoming reminders"
)


def build_router(storage: Storage, tz: ZoneInfo) -> Router:
    router = Router()

    @router.message(CommandStart())
    async def start(message: Message) -> None:
        name = escape(message.from_user.first_name) if message.from_user else "there"
        await message.answer(f"Hi, {name}! I keep your notes and remind you about things.\n\n{HELP}")

    @router.message(Command("help"))
    async def help_(message: Message) -> None:
        await message.answer(HELP)

    @router.message(Command("add"))
    async def add(message: Message, command: CommandObject) -> None:
        text = (command.args or "").strip()
        if not text:
            await message.answer("Usage: /add <i>text</i>")
            return
        storage.add_note(message.chat.id, text)
        await message.answer("Saved ✅")

    @router.message(Command("list"))
    async def list_(message: Message) -> None:
        notes = storage.notes(message.chat.id)
        if not notes:
            await message.answer("No notes yet. Send me any text to save it.")
            return
        lines = [f"{i}. {escape(n.text)}" for i, n in enumerate(notes, 1)]
        await message.answer("<b>Your notes</b>\n" + "\n".join(lines))

    @router.message(Command("del"))
    async def delete(message: Message, command: CommandObject) -> None:
        arg = (command.args or "").strip()
        if not arg.isdigit():
            await message.answer("Usage: /del <i>number</i> (see /list)")
            return
        note = storage.delete_note(message.chat.id, int(arg))
        if note is None:
            await message.answer("There is no note with that number.")
        else:
            await message.answer(f"Deleted: <s>{escape(note.text)}</s>")

    @router.message(Command("clear"))
    async def clear(message: Message) -> None:
        count = storage.clear_notes(message.chat.id)
        await message.answer(f"Deleted {count} note(s).")

    @router.message(Command("remind"))
    async def remind(message: Message, command: CommandObject) -> None:
        try:
            when_token, text = split_command(command.args)
            when = parse_when(when_token, datetime.now(tz))
        except TimeParseError:
            await message.answer("Usage: /remind <i>30m</i> <i>text</i> or /remind <i>18:45</i> <i>text</i>")
            return
        storage.add_reminder(message.chat.id, text, int(when.timestamp()))
        await message.answer(f"⏰ I'll remind you on {when:%d.%m at %H:%M}.")

    @router.message(Command("reminders"))
    async def reminders(message: Message) -> None:
        upcoming = [r for r in storage.pending_reminders() if r.chat_id == message.chat.id]
        if not upcoming:
            await message.answer("No upcoming reminders.")
            return
        lines = [
            f"{datetime.fromtimestamp(r.due, tz):%d.%m %H:%M} — {escape(r.text)}" for r in upcoming
        ]
        await message.answer("<b>Upcoming</b>\n" + "\n".join(lines))

    @router.message(F.text & ~F.text.startswith("/"))
    async def plain_text(message: Message) -> None:
        storage.add_note(message.chat.id, message.text.strip())
        await message.answer("Saved ✅  /list to see all notes")

    return router
