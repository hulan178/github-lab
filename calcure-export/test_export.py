"""Tests for the headless export module and BOM-tolerant CSV loading."""
import json
from types import SimpleNamespace

from calcure.data import Frequency, Status, Task, Timer, UserEvent, Events, Tasks
from calcure.exporter import export_data, task_to_dict, to_ics
from calcure.loaders import TaskLoaderCSV


def make_task(item_id=0, name="Buy milk", status=Status.NORMAL, privacy=False,
              year=2026, month=12, day=5, stamps=()):
    return Task(item_id, name, status, Timer(list(stamps)), privacy, year, month, day)


def make_event(item_id=0, name="Meeting", year=2026, month=12, day=10,
               repetition=1, frequency=Frequency.ONCE, status=Status.NORMAL,
               privacy=False, hour=None, minute=None):
    return UserEvent(item_id, year, month, day, name, repetition, frequency,
                     status, privacy, hour=hour, minute=minute)


def collections(tasks=(), events=()):
    t = Tasks()
    t.items = list(tasks)
    e = Events()
    e.items = list(events)
    return t, e


# ---------------------------------------------------------------- JSON export

def test_task_dict_basic_fields():
    d = task_to_dict(make_task())
    assert d["type"] == "task"
    assert d["name"] == "Buy milk"
    assert d["status"] == "normal"
    assert d["due"] == "2026-12-05"


def test_task_without_date_has_null_due():
    assert task_to_dict(make_task(year=0, month=0, day=0))["due"] is None


def test_task_privacy_flag():
    assert task_to_dict(make_task(privacy=True))["private"] is True


def test_event_dict_includes_frequency_and_time():
    from calcure.exporter import event_to_dict
    d = event_to_dict(make_event(frequency=Frequency.YEARLY, hour=9, minute=30))
    assert d["frequency"] == "yearly"
    assert d["time"] == "09:30"
    assert d["date"] == "2026-12-10"


def test_export_data_shape():
    tasks, events = collections([make_task()], [make_event()])
    payload = export_data(tasks, events)
    assert payload["generated_by"] == "calcure"
    assert len(payload["tasks"]) == 1
    assert len(payload["events"]) == 1
    json.dumps(payload)  # must be JSON-serialisable


# ---------------------------------------------------------------- ICS export

def test_ics_contains_todo_and_event():
    tasks, events = collections([make_task()], [make_event()])
    ics = to_ics(tasks, events)
    assert "BEGIN:VCALENDAR" in ics
    assert "BEGIN:VTODO" in ics
    assert "BEGIN:VEVENT" in ics
    assert "SUMMARY:Buy milk" in ics
    assert "UID:task-0@calcure" in ics
    assert "UID:event-0@calcure" in ics


def test_ics_done_task_is_completed():
    tasks, events = collections([make_task(status=Status.DONE)], [])
    assert "STATUS:COMPLETED" in to_ics(tasks, events)


def test_ics_timed_event_uses_datetime():
    tasks, events = collections([], [make_event(hour=14, minute=0)])
    ics = to_ics(tasks, events)
    assert "DTSTART:20261210T140000" in ics


def test_ics_empty_collections_still_valid():
    ics = to_ics(*collections())
    assert "BEGIN:VCALENDAR" in ics and "END:VCALENDAR" in ics


def test_ics_roundtrips_through_icalendar_parser():
    """Guards the CRLF contract: a compliant parser must read our output back."""
    from icalendar import Calendar
    tasks, events = collections([make_task()], [make_event(hour=9, minute=0)])
    raw = to_ics(tasks, events).encode("utf-8")
    cal = Calendar.from_ical(raw)
    names = [component.name for component in cal.walk()]
    assert names.count("VTODO") == 1
    assert names.count("VEVENT") == 1


def test_run_export_writes_ics_bytes_without_newline_corruption(tmp_path):
    from calcure.exporter import run_export
    from icalendar import Calendar

    class FakeConfig:
        pass

    out = tmp_path / "backup.ics"
    import calcure.exporter as exporter
    original = exporter.load_collections
    exporter.load_collections = lambda cf: (*collections([make_task()], []), [], [])
    try:
        run_export(FakeConfig(), "ics", str(out))
    finally:
        exporter.load_collections = original

    raw = out.read_bytes()
    assert b"\r\r\n" not in raw
    assert Calendar.from_ical(raw).walk("VTODO")


# ---------------------------------------------------------------- BOM handling

def test_task_loader_accepts_utf8_bom(tmp_path):
    path = tmp_path / "tasks.csv"
    path.write_text('2026,12,5,"Buy milk",normal\n', encoding="utf-8-sig")

    cf = SimpleNamespace(TASKS_FILE=path, HIDE_DONE_TASKS=False,
                         USE_PERSIAN_CALENDAR=False)
    tasks = TaskLoaderCSV(cf).load()

    assert len(tasks.items) == 1
    assert tasks.items[0].year == 2026
    assert tasks.items[0].name == "Buy milk"


def test_task_loader_without_bom_still_works(tmp_path):
    path = tmp_path / "tasks.csv"
    path.write_text('2026,1,2,"Plain",done\n', encoding="utf-8")

    cf = SimpleNamespace(TASKS_FILE=path, HIDE_DONE_TASKS=False,
                         USE_PERSIAN_CALENDAR=False)
    tasks = TaskLoaderCSV(cf).load()

    assert tasks.items[0].status == Status.DONE
