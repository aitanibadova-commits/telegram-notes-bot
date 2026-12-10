"""SQLite storage for notes and reminders."""

from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id  INTEGER NOT NULL,
    text     TEXT    NOT NULL,
    created  INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS notes_chat ON notes(chat_id);

CREATE TABLE IF NOT EXISTS reminders (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id  INTEGER NOT NULL,
    text     TEXT    NOT NULL,
    due      INTEGER NOT NULL,
    sent     INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS reminders_due ON reminders(sent, due);
"""


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: int


@dataclass(frozen=True)
class Reminder:
    id: int
    chat_id: int
    text: str
    due: int


class Storage:
    def __init__(self, path: str | Path = "notes.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # notes ------------------------------------------------------------------
    def add_note(self, chat_id: int, text: str) -> int:
        with self.db:
            cur = self.db.execute(
                "INSERT INTO notes (chat_id, text, created) VALUES (?, ?, ?)",
                (chat_id, text, int(time.time())),
            )
        return cur.lastrowid

    def notes(self, chat_id: int) -> list[Note]:
        rows = self.db.execute(
            "SELECT id, text, created FROM notes WHERE chat_id = ? ORDER BY id", (chat_id,)
        ).fetchall()
        return [Note(*r) for r in rows]

    def delete_note(self, chat_id: int, position: int) -> Note | None:
        """Delete by the number the user sees in /list (1-based)."""
        notes = self.notes(chat_id)
        if not 1 <= position <= len(notes):
            return None
        note = notes[position - 1]
        with self.db:
            self.db.execute("DELETE FROM notes WHERE id = ?", (note.id,))
        return note

    def clear_notes(self, chat_id: int) -> int:
        with self.db:
            return self.db.execute("DELETE FROM notes WHERE chat_id = ?", (chat_id,)).rowcount

    # reminders --------------------------------------------------------------
    def add_reminder(self, chat_id: int, text: str, due: int) -> Reminder:
        with self.db:
            cur = self.db.execute(
                "INSERT INTO reminders (chat_id, text, due) VALUES (?, ?, ?)", (chat_id, text, due)
            )
        return Reminder(cur.lastrowid, chat_id, text, due)

    def pending_reminders(self) -> list[Reminder]:
        rows = self.db.execute(
            "SELECT id, chat_id, text, due FROM reminders WHERE sent = 0 ORDER BY due"
        ).fetchall()
        return [Reminder(*r) for r in rows]

    def due_reminders(self, now: int | None = None) -> list[Reminder]:
        now = int(time.time()) if now is None else now
        return [r for r in self.pending_reminders() if r.due <= now]

    def mark_sent(self, reminder_id: int) -> None:
        with self.db:
            self.db.execute("UPDATE reminders SET sent = 1 WHERE id = ?", (reminder_id,))
