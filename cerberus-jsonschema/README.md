# cerberus-jsonschema — validate JSON Schema payloads with Cerberus (L3)

A converter that turns a subset of **JSON Schema** into a **Cerberus** schema, so Cerberus can act as the validation backend for OpenAPI components, event contracts or config files.

## Usage

```python
from converter import validate

schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "age": {"type": "integer", "minimum": 0},
    },
    "required": ["name", "age"],
    "additionalProperties": False,
}

ok, errors = validate({"name": "Ada", "age": 30}, schema)
```

## Supported keywords

`type` (including `["<type>", "null"]`), `properties`, `required`, `additionalProperties`, `enum`, `const`, `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, `format`, `items`, `minItems`, `maxItems`, `nullable`, `default`.

Formats: `email`, `date`, `date-time`, `time`, `uuid`, `uri`, `ipv4`.

**Anything else raises `UnsupportedKeyword`** — silently dropping a constraint like `anyOf` would produce a validator that accepts data the JSON Schema rejects.

## One semantic gap that had to be closed

JSON Schema does not consider `true` an integer, but Python's `bool` is a subclass of `int`, so Cerberus' `integer` check accepts it. The converter emits a `not_bool` rule for integer fields and ships a `JsonSchemaValidator(Validator)` subclass that implements it.

## Verification

```bash
python -m pytest extensions/cerberus_jsonschema/tests -q    # 17 passed
python extensions/cerberus_jsonschema/diff_test.py          # 39 cases agree with jsonschema
```

The differential test validates every `(schema, data)` pair with both the official `jsonschema` library and the converted Cerberus schema, requiring identical accept/reject decisions.

## Files

`converter.py`, `tests/test_converter.py`, `diff_test.py`, `cerberus-jsonschema.patch` (against upstream `83f5dad`).

## License

ISC — same as Cerberus.
