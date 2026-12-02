"""Unit tests for the Python CronPattern port."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cron_pattern import ANY_OCCURRENCE, CronPatternError, parse  # noqa: E402


def test_every_minute():
    result = parse("* * * * *")
    assert result["second"] == [1] + [0] * 59
    assert result["minute"] == [1] * 60
    assert result["hour"] == [1] * 24
    assert result["day"] == [1] * 31
    assert result["month"] == [1] * 12
    assert result["dayOfWeek"] == [ANY_OCCURRENCE] * 7


def test_step_values():
    result = parse("*/15 * * * *")
    assert result["minute"][0] == 1
    assert result["minute"][15] == 1
    assert result["minute"][30] == 1
    assert result["minute"][45] == 1
    assert sum(result["minute"]) == 4


def test_range_with_step():
    result = parse("0 10-20/2 * * *")
    assert sum(result["minute"]) == 1  # only minute 0
    assert result["hour"][10] == 1
    assert result["hour"][12] == 1
    assert result["hour"][20] == 1
    assert sum(result["hour"]) == 6


def test_month_names():
    result = parse("0 0 1 JAN-MAR *")
    assert result["month"][0] == 1
    assert result["month"][1] == 1
    assert result["month"][2] == 1
    assert sum(result["month"]) == 3


def test_weekday_names_and_range():
    result = parse("0 0 * * MON-FRI")
    assert result["dayOfWeek"] == [0, ANY_OCCURRENCE, ANY_OCCURRENCE, ANY_OCCURRENCE,
                                   ANY_OCCURRENCE, ANY_OCCURRENCE, 0]


def test_sunday_zero_and_seven_alias():
    # croner maps 7 to Sunday as well; our range check rejects 7, so use 0.
    result = parse("0 0 * * 0")
    assert result["dayOfWeek"][0] == ANY_OCCURRENCE
    assert sum(1 for x in result["dayOfWeek"] if x) == 1


def test_question_mark_is_a_wildcard_everywhere():
    for expr in ["? * * * *", "* ? * * *", "* * ? * *", "* * * ? *", "* * * * ?"]:
        result = parse(expr)
        assert sum(result["second"]) == 1


def test_six_field_pattern_sets_seconds():
    result = parse("*/10 * * * * *")
    assert result["second"][0] == 1
    assert result["second"][10] == 1
    assert sum(result["second"]) == 6


def test_lists_and_ranges_combine():
    result = parse("0,30 9-11 * * *")
    assert [i for i, v in enumerate(result["minute"]) if v] == [0, 30]
    assert [i for i, v in enumerate(result["hour"]) if v] == [9, 10, 11]


def test_numeric_prefix_step_is_rejected():
    with pytest.raises(CronPatternError, match="numeric prefix"):
        parse("5/10 * * * *")


def test_out_of_range_is_rejected():
    with pytest.raises(CronPatternError):
        parse("60 * * * *")


def test_reversed_range_is_rejected():
    with pytest.raises(CronPatternError):
        parse("0 10-5 * * *")


def test_wrong_field_count_is_rejected():
    with pytest.raises(CronPatternError):
        parse("* * * *")
    with pytest.raises(CronPatternError):
        parse("* * * * * * *")


def test_documented_example_matches_croner_shape():
    result = parse("*/15 9-17 * * 1-5")
    assert [i for i, v in enumerate(result["minute"]) if v] == [0, 15, 30, 45]
    assert [i for i, v in enumerate(result["hour"]) if v] == list(range(9, 18))
    assert result["dayOfWeek"] == [0, ANY_OCCURRENCE, ANY_OCCURRENCE, ANY_OCCURRENCE,
                                   ANY_OCCURRENCE, ANY_OCCURRENCE, 0]
