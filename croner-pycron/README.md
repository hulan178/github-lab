# croner `CronPattern` — Python port (L4)

A from-scratch Python implementation of [croner](https://github.com/Hexagon/croner)'s `CronPattern` parser, validated by **differential testing** against the TypeScript original.

## What it does

Parses a 5- or 6-field cron expression into the same bitmask arrays croner produces:

| field | size | meaning |
|---|---|---|
| `second` / `minute` | 60 | index = value, `1` = allowed |
| `hour` | 24 | index = value |
| `day` | 31 | index = day - 1 |
| `month` | 12 | index = month - 1 |
| `dayOfWeek` | 7 | index = weekday (0 = Sunday), value = occurrence bitmask |

## Scope

Supported: `*`, `?` (wildcard in any field), numbers, lists, ranges, steps (`*/n`, `a-b/n`), month/weekday names, 5/6-field patterns.

Deliberately out of scope: `L` / `W` / `#` modifiers, 7-field year patterns, timezone/DST handling (those live in croner's `CronDate`, not the pattern parser).

## Verification

```bash
# from the croner repository root, after `npm install`
python extensions/pycron/diff/diff_test.py
# corpus: 352 expressions
# OK: all 352 expressions match croner field-by-field

python -m pytest extensions/pycron/tests -q    # 14 passed
```

The differential test caught two rules that the documentation does not state: numeric-prefix stepping (`5/10`) is a syntax error, and `?` is accepted as a wildcard in **every** field, not just day/weekday.

## Files

`cron_pattern.py` (parser), `diff_test.py` + `dump_croner.ts` (differential harness), `test_cron_pattern.py` (unit tests), `croner-pycron.patch` (full patch against upstream `3a7d002`).

## License

MIT — same as croner, © Hexagon.
