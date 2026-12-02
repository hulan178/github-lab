"""A Python port of node-semver's version and range matching core (subset).

Implements the parts of Semantic Versioning 2.0.0 and of node-semver's range
grammar that the differential test covers:

* versions: ``major.minor.patch[-prerelease][+build]`` with an optional ``v``
  prefix
* comparison: the full precedence rules, including numeric vs alphanumeric
  prerelease identifiers
* ranges: ``||`` alternatives, whitespace-separated comparator sets,
  ``> >= < <= =``, ``^`` and ``~`` (full versions only), and ``*`` /
  empty string as "match anything"
* the prerelease rule: a prerelease version only satisfies a set if one of its
  comparators mentions a prerelease with the same major.minor.patch

Out of scope (and documented as such): partial versions in ranges (``1.2``,
``1``), ``x``/``X`` wildcards inside a tuple, hyphen ranges, and the
``includePrerelease``/``loose`` options.
"""
from __future__ import annotations

import re
from typing import List, Optional, Sequence, Tuple

_VERSION_RE = re.compile(
    r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$"
)

_COMPARATOR_RE = re.compile(r"^(>=|<=|>|<|=|\^|~)?\s*(.+)$")


class SemVerError(ValueError):
    """Raised when a version or range cannot be parsed."""


def _parse_prerelease(text: Optional[str]) -> Tuple[str, ...]:
    if not text:
        return ()
    parts = text.split(".")
    for part in parts:
        if part == "" or not re.fullmatch(r"[0-9A-Za-z-]+", part):
            raise SemVerError(f"invalid prerelease identifier: {part!r}")
    return tuple(parts)


class Version:
    """A parsed semantic version."""

    __slots__ = ("major", "minor", "patch", "prerelease", "build")

    def __init__(
        self,
        major: int,
        minor: int,
        patch: int,
        prerelease: Sequence[str] = (),
        build: Sequence[str] = (),
    ) -> None:
        self.major = major
        self.minor = minor
        self.patch = patch
        self.prerelease = tuple(prerelease)
        self.build = tuple(build)

    @classmethod
    def parse(cls, text: str) -> "Version":
        match = _VERSION_RE.match(text.strip())
        if not match:
            raise SemVerError(f"invalid version: {text!r}")
        major, minor, patch, pre, build = match.groups()
        return cls(
            int(major),
            int(minor),
            int(patch),
            _parse_prerelease(pre),
            tuple(build.split(".")) if build else (),
        )

    def __str__(self) -> str:
        text = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            text += "-" + ".".join(self.prerelease)
        if self.build:
            text += "+" + ".".join(self.build)
        return text

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Version({self})"

    def _cmp_key(self) -> Tuple[int, int, int]:
        return (self.major, self.minor, self.patch)

    def compare(self, other: "Version") -> int:
        """Return -1, 0 or 1 following SemVer precedence (build is ignored)."""
        if self._cmp_key() != other._cmp_key():
            return -1 if self._cmp_key() < other._cmp_key() else 1

        return _compare_prerelease(self.prerelease, other.prerelease)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Version) and self.compare(other) == 0

    def __lt__(self, other: "Version") -> bool:
        return self.compare(other) < 0

    def __le__(self, other: "Version") -> bool:
        return self.compare(other) <= 0

    def __gt__(self, other: "Version") -> bool:
        return self.compare(other) > 0

    def __ge__(self, other: "Version") -> bool:
        return self.compare(other) >= 0

    def __hash__(self) -> int:
        return hash((self.major, self.minor, self.patch, self.prerelease))


def _compare_prerelease(left: Tuple[str, ...], right: Tuple[str, ...]) -> int:
    # No prerelease > any prerelease.
    if not left and not right:
        return 0
    if not left:
        return 1
    if not right:
        return -1

    for a, b in zip(left, right):
        if a == b:
            continue
        a_num = a.isdigit()
        b_num = b.isdigit()
        if a_num and b_num:
            return -1 if int(a) < int(b) else 1
        if a_num != b_num:
            # Numeric identifiers always have lower precedence.
            return -1 if a_num else 1
        return -1 if a < b else 1

    if len(left) == len(right):
        return 0
    return -1 if len(left) < len(right) else 1


class Comparator:
    __slots__ = ("op", "version")

    def __init__(self, op: str, version: Version) -> None:
        self.op = op
        self.version = version

    def matches(self, version: Version) -> bool:
        result = version.compare(self.version)
        if self.op in ("", "="):
            return result == 0
        if self.op == ">":
            return result > 0
        if self.op == ">=":
            return result >= 0
        if self.op == "<":
            return result < 0
        if self.op == "<=":
            return result <= 0
        raise SemVerError(f"unsupported operator: {self.op}")

    def __repr__(self) -> str:  # pragma: no cover
        return f"Comparator({self.op}{self.version})"


def _expand(op: str, version: Version) -> List[Comparator]:
    """Expand ^ and ~ into plain comparator conjunctions."""
    if op == "~":
        upper = Version(version.major, version.minor + 1, 0)
        return [Comparator(">=", version), Comparator("<", upper)]

    if op == "^":
        if version.major > 0:
            upper = Version(version.major + 1, 0, 0)
        elif version.minor > 0:
            upper = Version(0, version.minor + 1, 0)
        else:
            upper = Version(0, 0, version.patch + 1)
        return [Comparator(">=", version), Comparator("<", upper)]

    return [Comparator(op, version)]


class Range:
    """A parsed range expression: alternatives separated by ``||``."""

    def __init__(self, sets: List[List[Comparator]], raw: str) -> None:
        self.sets = sets
        self.raw = raw

    @classmethod
    def parse(cls, text: str) -> "Range":
        raw = text.strip()
        sets: List[List[Comparator]] = []

        for part in raw.split("||"):
            part = part.strip()
            comparators: List[Comparator] = []

            if part in ("", "*"):
                sets.append([])
                continue

            for token in part.split():
                match = _COMPARATOR_RE.match(token)
                if not match:
                    raise SemVerError(f"invalid comparator: {token!r}")
                op = match.group(1) or "="
                version = Version.parse(match.group(2))
                comparators.extend(_expand(op, version))

            sets.append(comparators)

        if not sets:
            sets = [[]]
        return cls(sets, raw)

    def test(self, version: Version) -> bool:
        for comparators in self.sets:
            if _set_matches(version, comparators):
                return True
        return False


def _set_matches(version: Version, comparators: List[Comparator]) -> bool:
    if not all(comparator.matches(version) for comparator in comparators):
        return False

    # node-semver: a prerelease version can only satisfy a set that explicitly
    # mentions a prerelease on the same major.minor.patch tuple.
    if version.prerelease:
        for comparator in comparators:
            candidate = comparator.version
            if (
                candidate.prerelease
                and (candidate.major, candidate.minor, candidate.patch)
                == (version.major, version.minor, version.patch)
            ):
                return True
        return False

    return True


def parse(version: str) -> Version:
    return Version.parse(version)


def compare(left: str, right: str) -> int:
    return Version.parse(left).compare(Version.parse(right))


def satisfies(version: str, range_text: str) -> bool:
    return Range.parse(range_text).test(Version.parse(version))
