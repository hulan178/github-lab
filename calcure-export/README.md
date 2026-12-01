# calcure headless export

Adds `--export json|ics` to [calcure](https://github.com/anufrievroman/calcure) so its tasks and events can be dumped without starting the curses UI.

**Why it was needed**: calcure stores everything in a plain-text CSV but has no non-interactive output path — no backups, no scripting, no CI integration.

## What it adds

```bash
calcure --export json
calcure --export ics --export-output backup.ics
```

- **JSON**: tasks / events / ics_tasks / ics_events, with id, name, status, privacy, due date, recurrence and timer state.
- **ICS**: `VTODO` for tasks, `VEVENT` for events, with UIDs and `STATUS`.

## Files

| File | Role |
|---|---|
| `exporter.py` | New module (153 lines) — drop into `calcure/` |
| `test_export.py` | 11 tests — drop into `tests/` |
| `calcure-export.patch` | Full patch against upstream commit `1bf0c18` |

## Apply

```bash
git clone https://github.com/anufrievroman/calcure.git
cd calcure
git apply /path/to/calcure-export.patch
python -m pytest tests -q          # 17 passed
python -m calcure --export json --folder ./examples/demo-data
```

## Two bugs fixed along the way

1. **UTF-8 BOM broke CSV loading.** Files saved by Notepad or Excel on Windows start with `\ufeff`; `int(row[0])` then raised `ValueError: invalid literal for int() with base 10: '\ufeff2026'`. Fixed by reading with `encoding="utf-8-sig"` — transparent for files without a BOM.
2. **ICS was corrupted by Windows newline translation.** `Path.write_text()` converts `\n` to `\r\n`, turning the CRLF the iCalendar spec requires into `\r\r\n`, which no compliant parser accepts. Fixed by writing raw bytes.

## Verification

- 17 tests pass (4 upstream + 13 new)
- JSON export: 2 tasks + 2 events
- ICS export parsed back with `icalendar`: **2 VTODO + 2 VEVENT**

## License

MIT. calcure is MIT, © Roman Anufriev.
