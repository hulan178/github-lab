"""Differential test: Python CronPattern port vs croner's TypeScript parser.

Generates a corpus of 5/6-field expressions, asks croner to parse each one,
parses the same expressions with the Python port, and compares the bitmask
arrays field by field.

Usage (from the repository root):
    python extensions/pycron/diff/diff_test.py
"""
from __future__ import annotations

import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from cron_pattern import CronPatternError, parse  # noqa: E402

ROOT = HERE.parents[2]
TSX = ROOT / "node_modules" / "tsx" / "dist" / "cli.mjs"
DUMPER = HERE / "dump_croner.ts"


def build_corpus() -> list[str]:
    """Deterministic corpus covering each field's grammar."""
    seconds = ["0", "30", "*", "*/10", "0,30"]
    minutes = ["*", "0", "5", "*/15", "0,15,30,45", "10-20", "10-20/2", "59"]
    hours = ["*", "0", "9-17", "*/2", "0,12", "23"]
    days = ["*", "1", "1-15", "*/5", "?", "15,20"]
    months = ["*", "JAN", "1", "JAN-MAR", "*/3", "DEC", "2"]
    dows = ["*", "MON", "1", "1-5", "MON-FRI", "0,6", "?", "SUN"]

    corpus: list[str] = []

    # 5-field combinations: sample the cartesian product deterministically.
    all_five = list(itertools.product(minutes, hours, days, months, dows))
    step = max(1, len(all_five) // 220)
    for combo in all_five[::step]:
        corpus.append(" ".join(combo))

    # 6-field combinations (explicit seconds).
    all_six = list(itertools.product(seconds, minutes, hours, days, months, dows))
    step_six = max(1, len(all_six) // 120)
    for combo in all_six[::step_six]:
        corpus.append(" ".join(combo))

    # A few hand-picked edge cases.
    corpus.extend([
        "* * * * *",
        "0 0 1 * *",
        "59 23 31 DEC SAT",
        "0 0 * * 0",
        "*/1 * * * *",
        "0 */1 * * *",
        "5/10 * * * *",
        "0 0 1-31 * *",
        "0 0 * 1-12 *",
        "0 0 * * 0-6",
        "0 0 ? * MON",
        "0 0 15 ? *",
    ])

    # Deduplicate while preserving order.
    seen: set[str] = set()
    unique = []
    for expr in corpus:
        if expr not in seen:
            seen.add(expr)
            unique.append(expr)
    return unique


FIELDS = ("second", "minute", "hour", "day", "month", "dayOfWeek")


def parse_with_python(expr: str):
    try:
        return True, parse(expr)
    except CronPatternError as exc:
        return False, str(exc)


def main() -> int:
    if not TSX.exists():
        print(f"tsx not found at {TSX}; run `npm install` first", file=sys.stderr)
        return 2

    corpus = build_corpus()
    print(f"corpus: {len(corpus)} expressions")

    with tempfile.TemporaryDirectory() as tmp:
        corpus_path = Path(tmp) / "corpus.json"
        corpus_path.write_text(json.dumps(corpus), encoding="utf-8")
        proc = subprocess.run(
            ["node", str(TSX), str(DUMPER), str(corpus_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode != 0:
            print("croner dump failed:\n" + proc.stderr, file=sys.stderr)
            return 2
        reference = {item["expr"]: item for item in json.loads(proc.stdout)}

    mismatches = []
    for expr in corpus:
        expected = reference[expr]
        ok, result = parse_with_python(expr)

        if ok != expected["ok"]:
            mismatches.append((expr, "accept/reject mismatch", expected.get("error"), result))
            continue
        if not ok:
            continue

        for field in FIELDS:
            if result[field] != expected[field]:
                mismatches.append((expr, field, expected[field], result[field]))
                break

    if mismatches:
        print(f"\n{len(mismatches)} mismatch(es):")
        for expr, field, expected, actual in mismatches[:15]:
            print(f"  {expr!r} [{field}]")
            print(f"    croner: {expected}")
            print(f"    python: {actual}")
        return 1

    print(f"\nOK: all {len(corpus)} expressions match croner field-by-field")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
