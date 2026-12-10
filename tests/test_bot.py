from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from bot.storage import Storage
from bot.timeparse import TimeParseError, parse_when, split_command

BAKU = ZoneInfo("Asia/Baku")
NOW = datetime(2026, 12, 10, 12, 0, tzinfo=BAKU)


@pytest.fixture
def storage():
    s = Storage(":memory:")
    yield s
    s.close()


@pytest.mark.parametrize(
    "token, expected",
    [
        ("30m", timedelta(minutes=30)),
        ("2h", timedelta(hours=2)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("1d", timedelta(days=1)),
    ],
)
def test_parse_durations(token, expected):
    assert parse_when(token, NOW) == NOW + expected


def test_parse_clock_later_today():
    assert parse_when("18:45", NOW) == NOW.replace(hour=18, minute=45)


def test_parse_clock_already_passed_means_tomorrow():
    assert parse_when("09:00", NOW) == (NOW + timedelta(days=1)).replace(hour=9, minute=0)


@pytest.mark.parametrize("token", ["", "abc", "0m", "25:00", "400d", "10"])
def test_parse_rejects_garbage(token):
    with pytest.raises(TimeParseError):
        parse_when(token, NOW)


def test_split_command():
    assert split_command("30m  buy bread ") == ("30m", "buy bread")
    with pytest.raises(TimeParseError):
        split_command("30m")


def test_notes_are_per_chat(storage):
    storage.add_note(1, "first")
    storage.add_note(1, "second")
    storage.add_note(2, "other chat")
    assert [n.text for n in storage.notes(1)] == ["first", "second"]
    assert [n.text for n in storage.notes(2)] == ["other chat"]


def test_delete_by_visible_number(storage):
    for text in ("a", "b", "c"):
        storage.add_note(1, text)
    assert storage.delete_note(1, 2).text == "b"
    assert [n.text for n in storage.notes(1)] == ["a", "c"]
    assert storage.delete_note(1, 5) is None


def test_due_reminders(storage):
    storage.add_reminder(1, "past", due=100)
    storage.add_reminder(1, "future", due=10_000)
    due = storage.due_reminders(now=500)
    assert [r.text for r in due] == ["past"]
    storage.mark_sent(due[0].id)
    assert storage.due_reminders(now=500) == []
    assert len(storage.pending_reminders()) == 1
