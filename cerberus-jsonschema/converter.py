"""Convert a subset of JSON Schema to a Cerberus validation schema.

Cerberus validates Python dicts against its own compact schema language. Many
projects already describe their payloads as JSON Schema (OpenAPI components,
config files, event contracts). This module lets Cerberus act as the validation
backend for those schemas without rewriting them by hand.

Only the subset listed in ``SUPPORTED_KEYWORDS`` is supported. Anything else
raises :class:`UnsupportedKeyword` instead of being silently ignored — a
converter that drops constraints is worse than no converter at all.

Usage::

    from converter import to_cerberus
    schema = to_cerberus({
        "type": "object",
        "properties": {"name": {"type": "string", "minLength": 1}},
        "required": ["name"],
        "additionalProperties": False,
    })
    Validator(schema).validate({"name": "Ada"})
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from cerberus import Validator as ValidatorBase

SUPPORTED_KEYWORDS = {
    "$schema", "title", "description", "$comment", "examples", "default",
    "type", "properties", "required", "additionalProperties",
    "enum", "const",
    "minimum", "maximum",
    "minLength", "maxLength", "pattern", "format",
    "items", "minItems", "maxItems",
    "nullable",
}

#: JSON Schema ``format`` values we can express as a regex. Formats that need
#: semantic validation (e.g. "hostname") are intentionally absent.
FORMAT_PATTERNS = {
    "email": r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    "date": r"^\d{4}-\d{2}-\d{2}$",
    "date-time": r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})$",
    "time": r"^\d{2}:\d{2}:\d{2}(\.\d+)?$",
    "uuid": r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$",
    "uri": r"^[A-Za-z][A-Za-z0-9+.-]*:\S+$",
    "ipv4": r"^(\d{1,3}\.){3}\d{1,3}$",
}

TYPE_MAP = {
    "object": "dict",
    "array": "list",
    "string": "string",
    "integer": "integer",
    "number": "number",
    "boolean": "boolean",
    "null": "null",
}


class UnsupportedKeyword(ValueError):
    """Raised when the schema uses something this converter cannot express."""


def _check_keywords(schema: Dict[str, Any], path: str) -> None:
    unknown = set(schema) - SUPPORTED_KEYWORDS
    if unknown:
        raise UnsupportedKeyword(
            f"Unsupported JSON Schema keyword(s) at {path or '$'}: {', '.join(sorted(unknown))}"
        )


def _resolve_type(schema: Dict[str, Any], path: str) -> tuple[Optional[str], bool]:
    """Return (cerberus type, nullable)."""
    raw = schema.get("type")
    nullable = bool(schema.get("nullable", False))

    if raw is None:
        return None, nullable

    if isinstance(raw, str):
        if raw == "null":
            raise UnsupportedKeyword(f"A 'null' type at {path} cannot be a Cerberus field")
        if raw not in TYPE_MAP:
            raise UnsupportedKeyword(f"Unknown JSON Schema type {raw!r} at {path}")
        return TYPE_MAP[raw], nullable

    if isinstance(raw, list):
        non_null = [t for t in raw if t != "null"]
        if len(non_null) != 1 or len(raw) - len(non_null) > 1:
            raise UnsupportedKeyword(
                f"Union types are only supported as ['<type>', 'null'] at {path}: {raw!r}"
            )
        if "null" in raw:
            nullable = True
        return _resolve_type({"type": non_null[0]}, path)[0], nullable

    raise UnsupportedKeyword(f"Invalid 'type' at {path}: {raw!r}")


def to_cerberus(schema: Dict[str, Any], path: str = "$") -> Dict[str, Any]:
    """Convert one JSON Schema node into a Cerberus rules dict."""
    if not isinstance(schema, dict):
        raise UnsupportedKeyword(f"Schema node at {path} must be an object")

    _check_keywords(schema, path)

    cerberus_type, nullable = _resolve_type(schema, path)
    rules: Dict[str, Any] = {}

    if cerberus_type:
        rules["type"] = cerberus_type
    if nullable:
        rules["nullable"] = True
    if "default" in schema:
        rules["default"] = schema["default"]
    if "const" in schema:
        rules["allowed"] = [schema["const"]]
    if "enum" in schema:
        rules["allowed"] = list(schema["enum"])

    if cerberus_type == "dict":
        properties = schema.get("properties", {})
        rules["schema"] = {
            name: to_cerberus(sub, f"{path}.properties.{name}")
            for name, sub in properties.items()
        }
        for name in schema.get("required", []):
            if name not in properties:
                raise UnsupportedKeyword(
                    f"Required property {name!r} is not declared in properties at {path}"
                )
            rules["schema"][name]["required"] = True
        if schema.get("additionalProperties") is False:
            rules["allow_unknown"] = False

    elif cerberus_type == "list":
        if "items" in schema:
            rules["schema"] = to_cerberus(schema["items"], f"{path}.items")
        if "minItems" in schema:
            rules["minlength"] = schema["minItems"]
        if "maxItems" in schema:
            rules["maxlength"] = schema["maxItems"]

    elif cerberus_type == "string":
        if "minLength" in schema:
            rules["minlength"] = schema["minLength"]
        if "maxLength" in schema:
            rules["maxlength"] = schema["maxLength"]
        if "pattern" in schema:
            rules["regex"] = schema["pattern"]
        fmt = schema.get("format")
        if fmt:
            if fmt not in FORMAT_PATTERNS:
                raise UnsupportedKeyword(f"Unsupported format {fmt!r} at {path}")
            rules["regex"] = FORMAT_PATTERNS[fmt]

    elif cerberus_type in ("integer", "number"):
        if "minimum" in schema:
            rules["min"] = schema["minimum"]
        if "maximum" in schema:
            rules["max"] = schema["maximum"]
        if cerberus_type == "integer":
            # JSON Schema does not consider `True` an integer, but Python's
            # bool is a subclass of int and Cerberus' integer check accepts it.
            rules["not_bool"] = True

    return rules


class JsonSchemaValidator(ValidatorBase):
    """Cerberus validator with the extra semantics JSON Schema requires."""

    def _validate_not_bool(self, constraint, field, value):
        """{'type': 'boolean'}"""
        if constraint and isinstance(value, bool):
            self._error(field, "must not be a boolean")


def build_validator(schema: Dict[str, Any]):
    """Build a configured Cerberus ``Validator`` from a root JSON Schema object."""
    converted = to_cerberus(schema)
    if converted.get("type") != "dict":
        raise UnsupportedKeyword("Root JSON Schema must describe an object")

    return JsonSchemaValidator(
        converted.get("schema", {}),
        allow_unknown=converted.get("allow_unknown", True),
    )


def validate(data: Any, schema: Dict[str, Any]) -> tuple[bool, Dict[str, Any]]:
    """Validate ``data`` against a JSON Schema using Cerberus as the engine.

    Returns ``(is_valid, errors)`` where ``errors`` is Cerberus' error dict.
    """
    validator = build_validator(schema)
    is_valid = validator.validate(data)
    return is_valid, validator.errors
