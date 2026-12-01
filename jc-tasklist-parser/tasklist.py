r"""jc - JSON Convert `tasklist` command parser (Windows)

Parses the default table output of the Windows `tasklist` command into
structured JSON. Also supports `tasklist /FO LIST` output.

This parser is distributed as a jc parser plugin. Install by copying this
file to:

    <user_data_dir>/jc/jcparsers/tasklist.py

On Windows that is typically:

    C:\Users\<you>\AppData\Local\jc\jc\jcparsers\tasklist.py

Usage (cli):

    $ tasklist | jc --tasklist -p

Usage (module):

    import jc
    result = jc.parse('tasklist', tasklist_output)

Schema:

    [
      {
        "image_name":         string,
        "pid":                integer,
        "session_name":       string,
        "session_number":     integer,
        "mem_usage":          string,
        "mem_usage_bytes":    integer
      }
    ]

Examples:

    $ tasklist | jc --tasklist -p
    [
      {
        "image_name": "System",
        "pid": 4,
        "session_name": "Services",
        "session_number": 0,
        "mem_usage": "3,040 K",
        "mem_usage_bytes": 3112960
      }
    ]
"""
from typing import Any, Dict, List, Optional, Union

__version__ = "0.1.0"


def _to_int(value: str) -> Optional[int]:
    value = value.strip().replace(',', '')
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _mem_to_bytes(value: str) -> Optional[int]:
    """Convert values like '3,040 K' / '113,736 K' / '1,234 M' to bytes."""
    value = value.strip()
    if not value:
        return None
    num = ''
    unit = ''
    for ch in value:
        if ch.isdigit() or ch in ',.':
            num += ch
        elif ch.isalpha():
            unit += ch
    try:
        amount = float(num.replace(',', ''))
    except ValueError:
        return None
    unit = unit.upper()
    if unit.startswith('K'):
        return int(amount * 1024)
    if unit.startswith('M'):
        return int(amount * 1024 * 1024)
    if unit.startswith('G'):
        return int(amount * 1024 * 1024 * 1024)
    return int(amount)


def _column_bounds(separator: str) -> List[tuple]:
    """Return (start, end) index pairs from a line like '===== ======= ===='."""
    bounds = []
    i = 0
    n = len(separator)
    while i < n:
        if separator[i] == '=':
            start = i
            while i < n and separator[i] == '=':
                i += 1
            bounds.append((start, i))
        else:
            i += 1
    return bounds


def _parse_table(data: str) -> List[Dict[str, Any]]:
    lines = data.splitlines()

    sep_index = None
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped and set(stripped) == {'='} and '  ' not in stripped:
            sep_index = idx
            break
        # separator may contain spaces between '=' groups
        if stripped and set(stripped) <= {'=', ' '} and '=' in stripped:
            sep_index = idx
            break

    if sep_index is None or sep_index == 0:
        return []

    header = lines[sep_index - 1]
    separator = lines[sep_index]
    bounds = _column_bounds(separator)
    if not bounds:
        return []

    keys = []
    for start, end in bounds:
        raw_name = header[start:end].strip().lower()
        name = raw_name.replace('#', ' number').replace(' ', '_')
        while '__' in name:
            name = name.replace('__', '_')
        name = name.strip('_')
        keys.append(name or f'column{len(keys)}')

    results = []
    for line in lines[sep_index + 1:]:
        if not line.strip():
            continue
        record: Dict[str, Any] = {}
        for key, (start, end) in zip(keys, bounds):
            record[key] = line[start:end].strip() if start < len(line) else ''
        if not record.get('image_name'):
            # 非表格行（例如 "INFO: No tasks..."）跳过
            continue
        record['pid'] = _to_int(record.get('pid', ''))
        if 'session_number' in record:
            record['session_number'] = _to_int(record['session_number'])
        mem = record.get('mem_usage', '')
        if mem:
            record['mem_usage_bytes'] = _mem_to_bytes(mem)
        results.append(record)

    return results


def _parse_list(data: str) -> List[Dict[str, Any]]:
    """Parse `tasklist /FO LIST` output (Key: value blocks separated by blank lines)."""
    alias = {
        'image name': 'image_name',
        'pid': 'pid',
        'session name': 'session_name',
        'session#': 'session_number',
        'mem usage': 'mem_usage',
    }
    results = []
    current: Dict[str, Any] = {}
    for line in data.splitlines():
        if not line.strip():
            if current:
                results.append(current)
                current = {}
            continue
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        key = key.strip().lower()
        value = value.strip()
        field = alias.get(key)
        if not field:
            continue
        if field in ('pid', 'session_number'):
            current[field] = _to_int(value)
        else:
            current[field] = value
            if field == 'mem_usage':
                current['mem_usage_bytes'] = _mem_to_bytes(value)
    if current:
        results.append(current)
    return results


def parse(
    data: Union[str, bytes],
    raw: bool = False,
    quiet: bool = False,
    **kwargs: Any,
) -> List[Dict[str, Any]]:
    """
    Main text parsing function

    Parameters:

        data:        (string or bytes) text data to parse
        raw:         (boolean)  raw output, no conversions
        quiet:       (boolean)  suppress warnings

    Returns:

        List of Dictionaries
    """
    if isinstance(data, bytes):
        data = data.decode('utf-8', 'replace')

    if not data or not data.strip():
        return []

    # /FO LIST 输出：出现 "Image Name:" 这种带冒号的键值行
    if any(
        line.strip().lower().startswith(('image name:', 'image name :'))
        for line in data.splitlines()
    ):
        results = _parse_list(data)
    else:
        results = _parse_table(data)

    if raw:
        # 原始模式：不做类型转换
        cleaned = []
        for r in results:
            item = {}
            for k, v in r.items():
                if k.endswith('_bytes'):
                    continue
                item[k] = '' if v is None else str(v)
            cleaned.append(item)
        return cleaned

    return results


class info:
    """Provides parser metadata (version, author, etc.)"""
    version = "0.1.0"
    description = "`tasklist` command parser (Windows)"
    author = "github-lab"
    author_email = "github-lab@localhost"
    compatible = ["win32"]
    magic_commands = ["tasklist"]
    tags = ['command']
    hidden = False
    deprecated = False
