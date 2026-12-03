"""Time helpers. The database stores times in UTC; people in Pakistan think in Pakistan time.

"Today" for the daily coin cap and for streaks means today in Pakistan (Asia/Karachi),
so a day ends at midnight in Pakistan, not at 5 AM (which is midnight UTC).
"""
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

PAKISTAN = ZoneInfo("Asia/Karachi")  # on Windows this needs the "tzdata" package (in requirements.txt)


def utc_now() -> datetime:
    """The current time in UTC, without timezone info (the way the database stores it)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_pakistan(utc_naive: datetime) -> datetime:
    """Convert a stored UTC time into Pakistan time."""
    return utc_naive.replace(tzinfo=timezone.utc).astimezone(PAKISTAN)


def pakistan_date(utc_naive: datetime) -> date:
    """Which calendar day it was in Pakistan at this UTC moment."""
    return to_pakistan(utc_naive).date()


def pakistan_day_bounds_utc(day: date) -> tuple[datetime, datetime]:
    """Start and end of a Pakistan calendar day, given as UTC times (for database queries)."""
    start_pk = datetime.combine(day, time.min, tzinfo=PAKISTAN)
    end_pk = start_pk + timedelta(days=1)
    to_utc = lambda d: d.astimezone(timezone.utc).replace(tzinfo=None)
    return to_utc(start_pk), to_utc(end_pk)


def format_pakistan(utc_naive: datetime | None) -> str:
    """Show a stored UTC time as Pakistan time, e.g. '03 Dec 2026, 17:04'."""
    if utc_naive is None:
        return ""
    return to_pakistan(utc_naive).strftime("%d %b %Y, %H:%M")
