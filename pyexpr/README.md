# pyexpr — a Python port of expr-eval's core (L4)

A from-scratch Python implementation of [expr-eval](https://github.com/silentmatt/expr-eval)'s expression parser and evaluator, validated by **differential testing** against the JavaScript original.

## Scope

Supported: numbers/variables/constants, `+ - * / %`, exponentiation `^` (right-associative), postfix factorial `!`, unary `- + not`, comparisons, ternary `?:`, and 13 built-in functions.

Out of scope: array/object literals, `||` list concatenation, `in`, assignment, property access, custom operators.

## Why the port is non-obvious

expr-eval deliberately redefines operators: `^` is **exponentiation** (not xor), `!` is a **postfix factorial** (not logical not), `||` is **array concatenation**. A port written from JavaScript intuition gets all three wrong — the differential test caught exactly that on the first run (12 mismatches), plus `round()` being half-up rather than Python's banker's rounding.

## Verification

```bash
# from the expr-eval repository root, after `npm install --legacy-peer-deps && npm run build`
python extensions/pyexpr/diff_test.py
# corpus: 61 expressions
# OK: all 61 expressions agree with expr-eval

python -m pytest extensions/pyexpr/tests -q    # 12 passed
```

## Files

`expr.py` (232 lines), `diff_test.py` + `dump_expr.cjs`, `test_expr.py`, `pyexpr.patch`.

## License

MIT — same as expr-eval.
