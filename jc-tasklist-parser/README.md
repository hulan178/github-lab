# jc `tasklist` parser plugin

A [jc](https://github.com/kellyjonbrazil/jc) parser plugin that turns Windows `tasklist` output into JSON.

**Why it was needed**: jc ships 203 parsers, including 40+ for Linux `/proc` files, but none for Windows `tasklist` — one of the most common Windows commands.

## Install

```bash
pip install jc
python -c "from jc import appdirs; print(appdirs.user_data_dir('jc','jc'))"
# copy tasklist.py into <that path>/jcparsers/
```

On Windows the default location is `%LOCALAPPDATA%\jc\jc\jcparsers\`.

## Use

```powershell
tasklist | jc --tasklist -p
```

```json
[
  {
    "image_name": "System",
    "pid": 4,
    "session_name": "Services",
    "session_number": 0,
    "mem_usage": "3,048 K",
    "mem_usage_bytes": 3121152
  }
]
```

Also works with `/FO LIST`:

```powershell
tasklist /FO LIST | jc --tasklist -p
```

And as a library:

```python
import jc
result = jc.parse('tasklist', output)
```

## How it works

Two details matter:

1. **Column boundaries come from the separator line, not from whitespace.** The `Image Name` column contains process names with spaces (`System Idle Process`), so splitting on whitespace breaks. Instead the parser finds the `===== ======== ...` line and derives `(start, end)` offsets from each run of `=`.
2. **It follows jc's plugin contract exactly**: a module with an `info` class and a `parse(data, raw=False, quiet=False)` function. jc loads it through the same code path as built-in parsers, so all output formats (`-p`, `-y`, `-r`, `--slurp`) work with no extra code.

## Test

```bash
python -m pytest test_tasklist.py -q
```

## License

MIT. jc itself is MIT, © Kelly Brazil.
