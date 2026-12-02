"""Differential test: JSON Schema -> Cerberus converter vs the official jsonschema.

Every (schema, data) pair is validated twice:

* ``jsonschema.validate`` — the reference implementation
* ``converter.validate`` — Cerberus driven by a converted schema

The pass/fail decisions must agree. Formats are excluded from the differential
corpus on purpose: ``jsonschema`` only enforces them when a ``FormatChecker`` is
supplied, and format semantics are not the point of this converter.

Usage (from the repository root):
    python extensions/cerberus_jsonschema/diff_test.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import jsonschema  # noqa: E402

from converter import UnsupportedKeyword, validate  # noqa: E402


def _person_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "name": {"type": "string", "minLength": 1, "maxLength": 20},
            "age": {"type": "integer", "minimum": 0, "maximum": 150},
        },
        "required": ["name", "age"],
        "additionalProperties": False,
    }


def build_corpus() -> list[tuple[str, dict, object]]:
    """Return (label, schema, data) triples."""
    person = _person_schema()
    nested = {
        "type": "object",
        "properties": {
            "address": {
                "type": "object",
                "properties": {"city": {"type": "string"}, "zip": {"type": "string"}},
                "required": ["city"],
            }
        },
        "required": ["address"],
    }
    rows = {
        "type": "object",
        "properties": {
            "rows": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"id": {"type": "integer"}},
                    "required": ["id"],
                },
            }
        },
    }
    tags = {
        "type": "object",
        "properties": {
            "tags": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3}
        },
    }
    enum = {
        "type": "object",
        "properties": {"color": {"enum": ["red", "green", "blue"]}},
    }
    const = {"type": "object", "properties": {"kind": {"const": "user"}}}
    pattern = {"type": "object", "properties": {"code": {"type": "string", "pattern": "^[A-Z]{2}-\\d{3}$"}}}
    nullable = {"type": "object", "properties": {"note": {"type": ["string", "null"]}}}
    strict = {"type": "object", "properties": {"a": {"type": "string"}}, "additionalProperties": False}

    cases = [
        ("valid person", person, {"name": "Ada", "age": 30}),
        ("missing required age", person, {"name": "Ada"}),
        ("missing required name", person, {"age": 30}),
        ("age wrong type", person, {"name": "Ada", "age": "30"}),
        ("age negative", person, {"name": "Ada", "age": -1}),
        ("age too large", person, {"name": "Ada", "age": 200}),
        ("name too short", person, {"name": "", "age": 30}),
        ("name too long", person, {"name": "x" * 21, "age": 30}),
        ("extra property rejected", person, {"name": "Ada", "age": 30, "x": 1}),
        ("nested ok", nested, {"address": {"city": "Berlin"}}),
        ("nested missing required", nested, {"address": {"zip": "10115"}}),
        ("nested wrong type", nested, {"address": {"city": 5}}),
        ("missing nested object", nested, {}),
        ("rows ok", rows, {"rows": [{"id": 1}, {"id": 2}]}),
        ("rows item missing id", rows, {"rows": [{"id": 1}, {}]}),
        ("rows item wrong type", rows, {"rows": [{"id": "1"}]}),
        ("rows not a list", rows, {"rows": {"id": 1}}),
        ("tags ok", tags, {"tags": ["a"]}),
        ("tags empty", tags, {"tags": []}),
        ("tags too many", tags, {"tags": ["a", "b", "c", "d"]}),
        ("tags wrong item type", tags, {"tags": [1]}),
        ("enum ok", enum, {"color": "red"}),
        ("enum invalid", enum, {"color": "cyan"}),
        ("const ok", const, {"kind": "user"}),
        ("const invalid", const, {"kind": "admin"}),
        ("pattern ok", pattern, {"code": "AB-123"}),
        ("pattern invalid", pattern, {"code": "abc-123"}),
        ("nullable null", nullable, {"note": None}),
        ("nullable string", nullable, {"note": "hi"}),
        ("nullable wrong type", nullable, {"note": 5}),
        ("strict ok", strict, {"a": "x"}),
        ("strict extra", strict, {"a": "x", "b": 1}),
        ("boolean ok", {"type": "object", "properties": {"ok": {"type": "boolean"}}}, {"ok": True}),
        ("boolean wrong", {"type": "object", "properties": {"ok": {"type": "boolean"}}}, {"ok": "true"}),
        ("number ok", {"type": "object", "properties": {"x": {"type": "number"}}}, {"x": 1.5}),
        ("number as int", {"type": "object", "properties": {"x": {"type": "number"}}}, {"x": 2}),
        ("number wrong", {"type": "object", "properties": {"x": {"type": "number"}}}, {"x": "2"}),
        ("integer rejects bool", {"type": "object", "properties": {"n": {"type": "integer"}}}, {"n": True}),
        ("integer accepts int", {"type": "object", "properties": {"n": {"type": "integer"}}}, {"n": 5}),
    ]
    return cases


def main() -> int:
    mismatches = []
    skipped = 0
    checked = 0

    for label, schema, data in build_corpus():
        try:
            jsonschema.validate(data, schema)
            reference = True
        except jsonschema.ValidationError:
            reference = False

        try:
            actual, _errors = validate(data, schema)
        except UnsupportedKeyword:
            skipped += 1
            continue

        checked += 1
        if actual != reference:
            mismatches.append((label, reference, actual, data))

    if mismatches:
        print(f"{len(mismatches)} mismatch(es) out of {checked}:")
        for label, reference, actual, data in mismatches:
            print(f"  {label}: jsonschema={reference} cerberus={actual} data={data!r}")
        return 1

    print(f"OK: {checked} cases agree with jsonschema ({skipped} skipped as unsupported)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
