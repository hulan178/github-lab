"""Headless export of calcure tasks and events.

Adds a non-interactive code path to calcure: everything the TUI shows can be
dumped as JSON or iCalendar without starting curses. Useful for backups,
scripting, CI checks, and syncing into other tools.

Usage:
    calcure --export json
    calcure --export ics --export-output backup.ics
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

from icalendar import Calendar
from icalendar import Event as ICalEvent
from icalendar import Todo

from calcure.data import Status


def _date_parts(obj):
    """Return (year, month, day) or None when the item has no date."""
    year = getattr(obj, "year", 0) or 0
    month = getattr(obj, "month", 0) or 0
    day = getattr(obj, "day", 0) or 0
    if year and month and day:
        return year, month, day
    return None


def _iso_date(obj):
    parts = _date_parts(obj)
    if not parts:
        return None
    try:
        return date(*parts).isoformat()
    except ValueError:
        return None


def _iso_time(obj):
    hour = getattr(obj, "hour", None)
    minute = getattr(obj, "minute", None)
    if hour is None:
        return None
    return f"{hour:02d}:{minute or 0:02d}"


def task_to_dict(task):
    """Serialise one Task into a JSON-safe dict."""
    stamps = [str(stamp) for stamp in getattr(task.timer, "stamps", [])]
    return {
        "type": "task",
        "id": task.item_id,
        "name": task.name,
        "status": task.status.name.lower(),
        "private": bool(task.privacy),
        "due": _iso_date(task),
        "timer": {
            "started": task.timer.is_started,
            "running": task.timer.is_counting,
            "stamps": stamps,
        },
    }


def event_to_dict(event):
    """Serialise one UserEvent into a JSON-safe dict."""
    frequency = getattr(event, "frequency", None)
    return {
        "type": "event",
        "id": event.item_id,
        "name": event.name,
        "status": event.status.name.lower(),
        "private": bool(event.privacy),
        "date": _iso_date(event),
        "time": _iso_time(event),
        "repetition": int(getattr(event, "repetition", 1) or 1),
        "frequency": frequency.name.lower() if frequency else None,
    }


def export_data(user_tasks, user_events, ics_tasks=None, ics_events=None):
    """Build the full export payload."""
    return {
        "generated_by": "calcure",
        "tasks": [task_to_dict(t) for t in getattr(user_tasks, "items", [])],
        "events": [event_to_dict(e) for e in getattr(user_events, "items", [])],
        "ics_tasks": [task_to_dict(t) for t in getattr(ics_tasks, "items", []) if hasattr(t, "item_id")],
        "ics_events": [event_to_dict(e) for e in getattr(ics_events, "items", []) if hasattr(e, "item_id")],
    }


def _ical_status(status):
    return "COMPLETED" if status == Status.DONE else "NEEDS-ACTION"


def to_ics(user_tasks, user_events, ics_tasks=None, ics_events=None) -> str:
    """Serialise tasks and events as an iCalendar document."""
    calendar = Calendar()
    calendar.add("prodid", "-//calcure//export//EN")
    calendar.add("version", "2.0")

    for task in getattr(user_tasks, "items", []):
        todo = Todo()
        todo.add("summary", task.name)
        todo.add("uid", f"task-{task.item_id}@calcure")
        todo.add("status", _ical_status(task.status))
        parts = _date_parts(task)
        if parts:
            try:
                todo.add("due", date(*parts))
            except ValueError:
                pass
        calendar.add_component(todo)

    for event in getattr(user_events, "items", []):
        vevent = ICalEvent()
        vevent.add("summary", event.name)
        vevent.add("uid", f"event-{event.item_id}@calcure")
        parts = _date_parts(event)
        if parts:
            try:
                if getattr(event, "hour", None) is not None:
                    vevent.add("dtstart", datetime(parts[0], parts[1], parts[2],
                                                   event.hour, getattr(event, "minute", 0) or 0))
                else:
                    vevent.add("dtstart", date(*parts))
            except ValueError:
                pass
        calendar.add_component(vevent)

    return calendar.to_ical().decode("utf-8")


def load_collections(cf):
    """Load every collection the TUI would load, without touching curses."""
    from calcure.loaders import (
        EventLoaderCSV,
        EventLoaderICS,
        TaskLoaderCSV,
        TaskLoaderICS,
    )

    return (
        TaskLoaderCSV(cf).load(),
        EventLoaderCSV(cf).load(),
        TaskLoaderICS(cf).load(),
        EventLoaderICS(cf).load(),
    )


def run_export(cf, fmt: str, output: str | None = None) -> None:
    """Load data and write the export to a file or stdout."""
    user_tasks, user_events, ics_tasks, ics_events = load_collections(cf)

    if fmt == "json":
        payload = export_data(user_tasks, user_events, ics_tasks, ics_events)
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    elif fmt == "ics":
        text = to_ics(user_tasks, user_events, ics_tasks, ics_events)
    else:  # pragma: no cover - argparse restricts the choices
        raise ValueError(f"unknown export format: {fmt}")

    if output:
        if fmt == "ics":
            # iCalendar is CRLF-delimited by spec. Text-mode writes on Windows
            # would translate '\n' to '\r\n' and turn CRLF into CRCRLF, which
            # breaks every compliant parser. Write raw bytes instead.
            Path(output).write_bytes(text.encode("utf-8"))
        else:
            Path(output).write_text(text, encoding="utf-8", newline="")
        sys.stderr.write(f"Exported {fmt} to {output}\n")
    else:
        if fmt == "ics":
            sys.stdout.buffer.write(text.encode("utf-8"))
            sys.stdout.buffer.flush()
        else:
            sys.stdout.write(text)
            if not text.endswith("\n"):
                sys.stdout.write("\n")
