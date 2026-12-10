"""Parse reminder times like "30m", "2h", "1h30m", "1d" or "18:45"."""

from __future__ import annotations

import re
from datetime import datetime, timedelta

DURATION = re.compile(r"^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?$")
CLOCK = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")

MAX_AHEAD = timedelta(days=365)


class TimeParseError(ValueError):
    pass


def parse_when(token: str, now: datetime) -> datetime:
    token = token.strip().lower()

    if m := CLOCK.match(token):
        target = now.replace(hour=int(m[1]), minute=int(m[2]), second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return target

    m = DURATION.match(token)
    if not token or not m or not any(m.groups()):
        raise TimeParseError(token)
    days, hours, minutes = (int(g or 0) for g in m.groups())
    delta = timedelta(days=days, hours=hours, minutes=minutes)
    if delta <= timedelta(0) or delta > MAX_AHEAD:
        raise TimeParseError(token)
    return now + delta


def split_command(args: str | None) -> tuple[str, str]:
    """'30m buy bread' -> ('30m', 'buy bread')"""
    parts = (args or "").strip().split(maxsplit=1)
    if len(parts) < 2:
        raise TimeParseError(args or "")
    return parts[0], parts[1].strip()
