"""Minimal Python port of croner's ``CronPattern`` parser (subset).

croner (TypeScript) parses a cron expression into fixed-size bitmask arrays:

    second      60 entries (0-59)
    minute      60 entries (0-59)
    hour        24 entries (0-23)
    day         31 entries (1-31)
    month       12 entries (1-12)
    dayOfWeek    7 entries (0-6, Sunday = 0), each holding an *occurrence* bitmask

This module reproduces that representation exactly for the subset of the
grammar documented in ``README.md``. It exists to be differential-tested
against the original implementation, not to replace it.
"""
from __future__ import annotations

from typing import Dict, List, Sequence

#: Every weekday occurrence (1st..5th and "last"). croner sets this for plain
#: weekday values and ranges; the more specific bitmasks are only produced by
#: the out-of-scope ``L`` / ``#`` modifiers.
ANY_OCCURRENCE = 0b111111

MONTH_NAMES = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}

DOW_NAMES = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}

FIELD_RANGES = {
    "second": (0, 59),
    "minute": (0, 59),
    "hour": (0, 23),
    "day": (1, 31),
    "month": (1, 12),
    "dayOfWeek": (0, 6),
}

FIELD_SIZES = {
    "second": 60,
    "minute": 60,
    "hour": 24,
    "day": 31,
    "month": 12,
    "dayOfWeek": 7,
}


class CronPatternError(ValueError):
    """Raised when an expression cannot be parsed."""


def _resolve(token: str, field: str) -> int:
    """Resolve a numeric literal or a month/weekday name."""
    upper = token.upper()
    if field == "month" and upper in MONTH_NAMES:
        return MONTH_NAMES[upper]
    if field == "dayOfWeek" and upper in DOW_NAMES:
        return DOW_NAMES[upper]
    try:
        return int(token)
    except ValueError:
        raise CronPatternError(f"Invalid value '{token}' for {field} field")


def _expand(token: str, field: str) -> Sequence[int]:
    """Expand one comma-separated component (``*``, ``a``, ``a-b``, ``a/n``)."""
    step = 1
    has_step = "/" in token
    if has_step:
        token, _, step_text = token.partition("/")
        try:
            step = int(step_text)
        except ValueError:
            raise CronPatternError(f"Invalid step '{step_text}' for {field} field")
        if step < 1:
            raise CronPatternError(f"Step must be >= 1 for {field} field")

    low, high = FIELD_RANGES[field]

    if token == "*":
        start, end = low, high
    elif "-" in token:
        left, _, right = token.partition("-")
        start = _resolve(left, field)
        end = _resolve(right, field)
        if start > end:
            raise CronPatternError(f"Range start > end for {field} field")
    else:
        # croner only allows a step after '*' or a range, never after a bare
        # number ("5/10" is a syntax error).
        if has_step:
            raise CronPatternError(
                f"Stepping with a numeric prefix ('{token}/{step}') is not allowed; "
                f"use '*/{step}' or 'min-max/{step}'"
            )
        start = end = _resolve(token, field)

    if not (low <= start <= high and low <= end <= high):
        raise CronPatternError(f"Value out of range for {field} field")

    return list(range(start, end + 1, step))


def _parse_field(text: str, field: str) -> List[int]:
    if text == "":
        raise CronPatternError(f"Empty {field} field")
    # croner accepts '?' as a wildcard in any field, not just day/day-of-week.
    if text == "?":
        text = "*"

    values: set[int] = set()
    for component in text.split(","):
        if component == "":
            raise CronPatternError(f"Empty component in {field} field")
        if component == "?":
            component = "*"
        values.update(_expand(component, field))

    low, high = FIELD_RANGES[field]
    return sorted(v for v in values if low <= v <= high)


def _to_bitmask(values: Sequence[int], size: int, offset: int = 0) -> List[int]:
    mask = [0] * size
    for value in values:
        index = value - offset
        if 0 <= index < size:
            mask[index] = 1
    return mask


def parse(expression: str) -> Dict[str, List[int]]:
    """Parse a 5- or 6-part cron expression into croner-compatible bitmasks.

    Returns a dict with keys ``second``, ``minute``, ``hour``, ``day``,
    ``month``, ``dayOfWeek`` and ``nearestWeekdays``.
    """
    parts = expression.split()
    if len(parts) == 5:
        second_text = "0"
        minute_text, hour_text, day_text, month_text, dow_text = parts
    elif len(parts) == 6:
        second_text, minute_text, hour_text, day_text, month_text, dow_text = parts
    else:
        raise CronPatternError(
            f"Expected 5 or 6 fields, got {len(parts)}: {expression!r}"
        )

    second = _parse_field(second_text, "second")
    minute = _parse_field(minute_text, "minute")
    hour = _parse_field(hour_text, "hour")
    day = _parse_field(day_text, "day")
    month = _parse_field(month_text, "month")
    dow = _parse_field(dow_text, "dayOfWeek")

    return {
        "second": _to_bitmask(second, FIELD_SIZES["second"]),
        "minute": _to_bitmask(minute, FIELD_SIZES["minute"]),
        "hour": _to_bitmask(hour, FIELD_SIZES["hour"]),
        "day": _to_bitmask(day, FIELD_SIZES["day"], offset=1),
        "month": _to_bitmask(month, FIELD_SIZES["month"], offset=1),
        "dayOfWeek": [ANY_OCCURRENCE if d in dow else 0 for d in range(7)],
        "nearestWeekdays": [0] * 31,
    }
