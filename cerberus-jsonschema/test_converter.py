"""Tests for the JSON Schema -> Cerberus converter."""
import os
import sys

import pytest
from cerberus import Validator

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from converter import UnsupportedKeyword, build_validator, to_cerberus, validate  # noqa: E402


PERSON = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1, "maxLength": 20},
        "age": {"type": "integer", "minimum": 0, "maximum": 150},
        "email": {"type": "string", "format": "email"},
        "tags": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["name", "age"],
    "additionalProperties": False,
}


def test_required_fields():
    ok, errors = validate({"name": "Ada"}, PERSON)
    assert not ok
    assert "age" in errors


def test_type_mapping():
    rules = to_cerberus({"type": "object", "properties": {"when": {"type": "string", "format": "date"}}})
    assert rules["type"] == "dict"
    assert rules["schema"]["when"]["type"] == "string"
    assert "regex" in rules["schema"]["when"]


def test_numeric_bounds():
    ok, errors = validate({"name": "Ada", "age": 200}, PERSON)
    assert not ok
    assert "max" in str(errors["age"])


def test_string_length():
    ok, errors = validate({"name": "", "age": 30}, PERSON)
    assert not ok
    assert "min length" in str(errors["name"]).lower()


def test_format_email():
    assert validate({"name": "Ada", "age": 30, "email": "ada@example.com"}, PERSON)[0]
    assert not validate({"name": "Ada", "age": 30, "email": "not-an-email"}, PERSON)[0]


def test_array_items_and_length():
    assert validate({"name": "Ada", "age": 30, "tags": ["a", "b"]}, PERSON)[0]
    ok, errors = validate({"name": "Ada", "age": 30, "tags": ["a", "b", "c", "d"]}, PERSON)
    assert not ok
    assert "max length" in str(errors["tags"]).lower()
    assert not validate({"name": "Ada", "age": 30, "tags": [1]}, PERSON)[0]


def test_additional_properties_false():
    assert not validate({"name": "Ada", "age": 30, "extra": 1}, PERSON)[0]


def test_additional_properties_allowed_by_default():
    schema = {"type": "object", "properties": {"a": {"type": "string"}}}
    assert validate({"a": "x", "extra": 1}, schema)[0]


def test_enum():
    schema = {"type": "object", "properties": {"color": {"enum": ["red", "green"]}}}
    assert validate({"color": "red"}, schema)[0]
    assert not validate({"color": "blue"}, schema)[0]


def test_nullable_and_type_list():
    schema = {"type": "object", "properties": {"n": {"type": ["integer", "null"]}}}
    assert validate({"n": None}, schema)[0]
    assert validate({"n": 3}, schema)[0]
    assert not validate({"n": "3"}, schema)[0]


def test_nested_objects():
    schema = {
        "type": "object",
        "properties": {
            "address": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            }
        },
    }
    assert validate({"address": {"city": "Berlin"}}, schema)[0]
    assert not validate({"address": {}}, schema)[0]


def test_array_of_objects():
    schema = {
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
    assert validate({"rows": [{"id": 1}, {"id": 2}]}, schema)[0]
    assert not validate({"rows": [{"id": "x"}]}, schema)[0]


def test_unsupported_keyword_is_rejected():
    with pytest.raises(UnsupportedKeyword):
        to_cerberus({"type": "object", "anyOf": []})


def test_unsupported_format_is_rejected():
    with pytest.raises(UnsupportedKeyword):
        to_cerberus({"type": "string", "format": "hostname"})


def test_required_property_must_be_declared():
    with pytest.raises(UnsupportedKeyword):
        to_cerberus({"type": "object", "properties": {}, "required": ["x"]})


def test_build_validator_returns_validator():
    assert isinstance(build_validator(PERSON), Validator)


def test_integer_rejects_boolean():
    # JSON Schema does not treat booleans as integers, but Python's bool is an
    # int subclass and Cerberus' integer check would otherwise accept it.
    schema = {"type": "object", "properties": {"n": {"type": "integer"}}}
    ok, errors = validate({"n": True}, schema)
    assert not ok
    assert "boolean" in str(errors["n"]).lower()
    assert validate({"n": 5}, schema)[0]
