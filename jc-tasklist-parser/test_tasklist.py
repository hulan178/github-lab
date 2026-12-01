"""Tests for the jc `tasklist` parser plugin."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tasklist import parse  # noqa: E402


TABLE = """Image Name                     PID Session Name        Session#    Mem Usage
========================= ======== ================ =========== ============
System Idle Process              0 Services                   0          8 K
System                           4 Services                   0      3,040 K
smss.exe                      1208 Services                   0      1,660 K
"""

LIST = """Image Name:   System Idle Process
PID:          0
Session Name: Services
Session#:     0
Mem Usage:    8 K

Image Name:   System
PID:          4
Session Name: Services
Session#:     0
Mem Usage:    3,040 K
"""


def test_table_parses_all_rows():
    rows = parse(TABLE)
    assert len(rows) == 3
    assert rows[0]['image_name'] == 'System Idle Process'
    assert rows[1]['pid'] == 4


def test_table_column_names():
    row = parse(TABLE)[0]
    assert set(row) == {
        'image_name', 'pid', 'session_name', 'session_number',
        'mem_usage', 'mem_usage_bytes',
    }


def test_table_types():
    rows = parse(TABLE)
    assert isinstance(rows[0]['pid'], int)
    assert isinstance(rows[0]['session_number'], int)
    assert rows[0]['mem_usage_bytes'] == 8 * 1024


def test_megabyte_values():
    out = """Image Name                     PID Session Name        Session#    Mem Usage
========================= ======== ================ =========== ============
big.exe                       100 Services                   0       1,234 M
"""
    assert parse(out)[0]['mem_usage_bytes'] == 1234 * 1024 * 1024


def test_list_format():
    rows = parse(LIST)
    assert len(rows) == 2
    assert rows[0]['image_name'] == 'System Idle Process'
    assert rows[1]['mem_usage_bytes'] == 3040 * 1024


def test_raw_mode_keeps_strings():
    rows = parse(TABLE, raw=True)
    assert rows[0]['pid'] == '0'
    assert 'mem_usage_bytes' not in rows[0]


def test_empty_input():
    assert parse('') == []
    assert parse('   \n') == []


def test_info_contract():
    import tasklist
    assert hasattr(tasklist.info, 'version')
    assert 'tasklist' in tasklist.info.magic_commands
