# pysemver — a Python port of node-semver's core (L4)

A from-scratch Python implementation of [node-semver](https://github.com/npm/node-semver)'s version and range matching, validated by **differential testing** against the JavaScript original.

## Scope

Supported: full SemVer 2.0.0 precedence (including numeric vs alphanumeric prerelease identifiers), `||` alternatives, comparator sets (`> >= < <= =`), `^`, `~`, `*` / empty range, and node-semver's prerelease rule.

Out of scope, documented rather than silently wrong: partial versions in ranges (`1.2`, `1`), `x` wildcards inside a tuple, hyphen ranges, `includePrerelease` / `loose` options.

## Usage

```python
from semver import parse, compare, satisfies

satisfies("1.2.3", "^1.0.0")           # True
satisfies("2.0.0", "^1.0.0")           # False
satisfies("1.2.3-alpha", ">=1.0.0")    # False (prerelease rule)
compare("1.0.0-alpha.1", "1.0.0-alpha.beta")  # -1
```

## Verification

```bash
# copy this directory to <node-semver>/extensions/pysemver, then:
python extensions/pysemver/diff_test.py
# corpus: 1258 (version, range) pairs
# OK: all 1258 pairs agree with node-semver

python -m pytest extensions/pysemver/tests -q    # 15 passed
```

node-semver's own test suite also passes unchanged: 54 tap test files, exit 0.

The corpus is the cartesian product of 38 versions and 33 ranges. The first 624-pair version passed on the first try, so the corpus was extended with `^0.0.0` / `^0.0.1` / `^0.1.0`, prerelease bounds and numeric-identifier ordering (`alpha.2` vs `alpha.10`).

## Files

| File | Role |
|---|---|
| `semver.py` | Implementation (199 lines) |
| `diff_test.py` + `dump_semver.cjs` | Differential harness |
| `test_semver.py` | 15 unit tests |

There is no `.patch` for this one: node-semver's `.gitignore` ignores `/*`, so the extension lives as a plain folder rather than a tracked change.

## License

ISC — same as node-semver.
