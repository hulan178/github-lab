# refurb `use-dict-get` (FURB193)

A new check for [refurb](https://github.com/dosisod/refurb): replace `d[k] if k in d else default` with `d.get(k, default)`.

**Why it was needed**: refurb has `no-in-dict-keys` (drop the `.keys()`) but nothing that collapses the "check then look up" ternary, which is a very common pattern.

## What it detects

```python
# Bad
age = d["age"] if "age" in d else 0

# Good
age = d.get("age", 0)
```

## What it deliberately does not touch

| Case | Why |
|---|---|
| `d[k] if k not in d else default` | `not in` flips the semantics — the lookup raises `KeyError` when the key exists, so `.get()` is not equivalent |
| different key or different mapping | not the same lookup |
| `d.get(k) if k in d else default` | already uses `.get()` |
| custom class with `__contains__` / `__getitem__` | `is_mapping()` uses mypy's type information, so non-Mapping types are skipped |

## Files

| File | Role |
|---|---|
| `use_dict_get.py` | The check (44 lines) — drop into `refurb/checks/readability/` |
| `err_193.py` | Test data (matches + non-matches) |
| `err_193.txt` | Expected output |
| `refurb-use-dict-get.patch` | Full patch against upstream commit `3555534` |

## Apply

```bash
git clone https://github.com/dosisod/refurb.git
cd refurb
git apply /path/to/refurb-use-dict-get.patch
pip install -e . "mypy==1.15.0"
refurb test/data/err_193.py     # 4 FURB193 errors
refurb --explain FURB193
```

> Note: `test/test_checks.py` compares expected `.txt` files that use forward slashes against `str(error)` output, which uses the OS separator. It therefore cannot pass on Windows regardless of this change. Run it on Linux/macOS or normalise separators.

## Verification

```
test/data/err_193.py:5:5 [FURB193]: Replace `d["key"] if "key" in d else "default"` with `d.get("key", "default")`
test/data/err_193.py:8:5 [FURB193]: Replace `d[key] if key in d else "default"` with `d.get(key, "default")`
test/data/err_193.py:12:12 [FURB193]: Replace `m["x"] if "x" in m else 0` with `m.get("x", 0)`
test/data/err_193.py:19:12 [FURB193]: Replace `m["y"] if "y" in m else -1` with `m.get("y", -1)`
```

No other file in `test/data` triggers FURB193, and the full suite has the same failure count before and after the change on Windows (18 pre-existing environment failures).

## License

GPL-3.0-only — same as refurb.
