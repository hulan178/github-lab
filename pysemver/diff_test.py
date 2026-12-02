"""Differential test: Python semver port vs node-semver.

Builds a corpus of (version, range) pairs, evaluates each pair with
node-semver and with the Python port, and requires identical results.

Usage (from the repository root):
    python extensions/pysemver/diff_test.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from semver import SemVerError, satisfies  # noqa: E402

ROOT = HERE.parents[1]
DUMPER = HERE / "diff" / "dump_semver.cjs"

VERSIONS = [
    "0.0.1",
    "0.1.0",
    "0.1.2",
    "0.2.3",
    "1.0.0",
    "1.2.3",
    "1.2.4",
    "1.3.0",
    "1.9.9",
    "2.0.0",
    "2.1.0",
    "10.0.0",
    "1.0.0-alpha",
    "1.0.0-alpha.1",
    "1.0.0-alpha.beta",
    "1.0.0-beta",
    "1.0.0-beta.2",
    "1.0.0-beta.11",
    "1.0.0-rc.1",
    "1.2.3-alpha",
    "1.2.3-alpha.1",
    "1.2.3-beta.2",
    "1.2.3-rc.1",
    "2.0.0-rc.1",
    "v1.2.3",
    "1.2.3+build.5",
    "0.0.0",
    "0.0.4",
    "1.0.0-0",
    "1.0.0-1",
    "1.0.0-alpha.0",
    "1.0.0-alpha.10",
    "1.0.0-beta.9",
    "1.0.0-beta.10",
    "1.0.0-rc.2",
    "3.0.0",
    "1.2.3-0",
]

RANGES = [
    "*",
    "",
    ">=1.0.0",
    ">1.0.0",
    "<2.0.0",
    "<=1.2.3",
    "=1.2.3",
    "1.2.3",
    "^1.2.3",
    "^0.2.3",
    "^0.0.3",
    "^1.0.0",
    "~1.2.3",
    "~1.2.0",
    "~1.0.0",
    ">=1.0.0 <2.0.0",
    ">=1.2.0 <1.3.0",
    "^1.0.0 || ^2.0.0",
    ">=1.2.3-alpha <1.2.3",
    "^1.2.3-beta.2",
    "~1.2.3-beta.2",
    ">1.2.3-alpha.1",
    "<1.2.3-beta",
    ">=1.0.0-0",
    "^0.0.0",
    "^0.0.1",
    "^0.1.0",
    "~0.1.2",
    ">=0.0.0",
    "<0.0.1",
    "1.0.0-alpha",
    ">1.0.0-alpha <1.0.0",
    "<=1.0.0-0",
    ">=1.0.0-beta.2 <1.0.0",
]


def build_pairs() -> list[list[str]]:
    return [[version, range_text] for version in VERSIONS for range_text in RANGES]


def main() -> int:
    if not DUMPER.exists():
        print(f"missing {DUMPER}", file=sys.stderr)
        return 2

    pairs = build_pairs()
    print(f"corpus: {len(pairs)} (version, range) pairs")

    with tempfile.TemporaryDirectory() as tmp:
        pairs_path = Path(tmp) / "pairs.json"
        pairs_path.write_text(json.dumps(pairs), encoding="utf-8")
        proc = subprocess.run(
            ["node", str(DUMPER), str(pairs_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode != 0:
            print("node-semver dump failed:\n" + proc.stderr, file=sys.stderr)
            return 2
        reference = json.loads(proc.stdout)

    mismatches = []
    checked = 0
    for item in reference:
        version, range_text = item["version"], item["range"]
        checked += 1

        try:
            actual_ok, actual = True, satisfies(version, range_text)
        except SemVerError:
            actual_ok, actual = False, None

        if actual_ok != item["ok"]:
            mismatches.append((version, range_text, "accept/reject", item, actual_ok))
        elif actual_ok and actual != item["value"]:
            mismatches.append((version, range_text, "satisfies", item["value"], actual))

    if mismatches:
        print(f"\n{len(mismatches)} mismatch(es) out of {checked}:")
        for version, range_text, field, expected, actual in mismatches[:20]:
            print(f"  {version!r} in {range_text!r}: {field} expected={expected} actual={actual}")
        return 1

    print(f"OK: all {checked} pairs agree with node-semver")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
