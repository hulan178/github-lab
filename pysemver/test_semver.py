"""Unit tests for the Python semver port."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from semver import SemVerError, Version, compare, parse, satisfies  # noqa: E402


def test_parse_basic():
    v = parse("1.2.3")
    assert (v.major, v.minor, v.patch) == (1, 2, 3)
    assert v.prerelease == ()


def test_parse_prerelease_and_build():
    v = parse("v1.2.3-alpha.1+build.7")
    assert str(v) == "1.2.3-alpha.1+build.7"


def test_parse_rejects_invalid():
    for bad in ["1.2", "1.2.3.4", "a.b.c", "1.2.3-", "1.2.3-!"]:
        with pytest.raises(SemVerError):
            parse(bad)


def test_semver_precedence_sequence():
    # The example from the SemVer 2.0.0 spec, in ascending order.
    ordered = [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-alpha.beta",
        "1.0.0-beta",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0-rc.1",
        "1.0.0",
    ]
    for lower, higher in zip(ordered, ordered[1:]):
        assert compare(lower, higher) == -1
        assert compare(higher, lower) == 1


def test_build_metadata_is_ignored():
    assert compare("1.2.3+build.1", "1.2.3+build.2") == 0


def test_exact_satisfies():
    assert satisfies("1.2.3", "1.2.3")
    assert satisfies("1.2.3", "=1.2.3")
    assert not satisfies("1.2.4", "1.2.3")


def test_comparison_operators():
    assert satisfies("1.5.0", ">1.0.0")
    assert satisfies("1.5.0", ">=1.5.0")
    assert satisfies("1.5.0", "<2.0.0")
    assert satisfies("1.5.0", "<=1.5.0")
    assert not satisfies("1.5.0", ">1.5.0")


def test_caret_rules():
    assert satisfies("1.9.9", "^1.2.3")
    assert not satisfies("2.0.0", "^1.2.3")
    assert satisfies("0.2.9", "^0.2.3")
    assert not satisfies("0.3.0", "^0.2.3")
    assert satisfies("0.0.3", "^0.0.3")
    assert not satisfies("0.0.4", "^0.0.3")


def test_tilde_rules():
    assert satisfies("1.2.9", "~1.2.3")
    assert not satisfies("1.3.0", "~1.2.3")
    assert satisfies("1.2.0", "~1.2.0")


def test_range_sets_and_alternatives():
    assert satisfies("1.5.0", ">=1.0.0 <2.0.0")
    assert not satisfies("2.0.0", ">=1.0.0 <2.0.0")
    assert satisfies("2.5.0", "^1.0.0 || ^2.0.0")
    assert not satisfies("3.0.0", "^1.0.0 || ^2.0.0")


def test_wildcard_ranges():
    assert satisfies("0.0.1", "*")
    assert satisfies("99.99.99", "")


def test_prerelease_exclusion_rule():
    # A prerelease only matches when the range mentions a prerelease on the
    # same major.minor.patch tuple.
    assert not satisfies("1.2.3-alpha", ">=1.0.0")
    assert satisfies("1.2.3-alpha", ">=1.2.3-alpha <1.2.3")
    assert satisfies("1.2.3-beta.2", "^1.2.3-beta.2")
    assert not satisfies("1.2.4-alpha", "^1.2.3-beta.2")


def test_prerelease_numeric_identifiers_compare_numerically():
    assert compare("1.0.0-alpha.2", "1.0.0-alpha.10") == -1
    assert compare("1.0.0-1", "1.0.0-alpha") == -1


def test_range_parse_errors():
    with pytest.raises(SemVerError):
        satisfies("1.0.0", ">=")
    with pytest.raises(SemVerError):
        satisfies("1.0.0", "^not-a-version")


def test_version_equality_and_hash():
    assert Version.parse("1.2.3") == Version.parse("v1.2.3")
    assert len({Version.parse("1.2.3"), Version.parse("1.2.3+build")}) == 1
