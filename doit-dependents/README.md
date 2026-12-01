# doit `dependents` command

A [doit](https://github.com/pydoit/doit) command plugin for **reverse dependency lookup**.

**Why it was needed**: doit (like Make, npm scripts, and most build tools) only tracks forward edges — "what does this task depend on?". The question people actually ask when debugging is the opposite: *"if I change this file, which tasks will rerun?"* There was no way to answer it.

## Install

```bash
pip install -e .
```

That registers a `doit.COMMAND` entry point. No part of doit is modified.

## Use

```console
$ doit dependents compile
compile  [task]
  <- package  (direct)
  <- test  (direct)
  <- all  (transitive, depth 2)

$ doit dependents src/app.py
src\app.py  [file]
  <- compile  (direct)
  <- package  (transitive, depth 2)
  <- test  (transitive, depth 2)
  <- all  (transitive, depth 3)

$ doit dependents --direct src/app.py
src\app.py  [file]
  <- compile  (direct)
```

## Behaviour

- Accepts **task names and file paths** in the same invocation.
- File paths are normalised (`normcase(normpath())`), so `./src/app.py`, `src\app.py` and `SRC/APP.PY` are the same dependency on Windows.
- Counts `task_dep`, `setup_tasks` and `calc_dep` as dependencies — not just `task_dep`.
- `--direct` skips the transitive closure.
- Exit code 1 when a given dependency has no dependents (useful in scripts).

## Implementation

Two reverse indexes are built from the loaded task list:

- `task name → {tasks that depend on it}`
- `normalised path → {tasks that list it in file_dep}`

A BFS over those indexes produces the closure with depth tracking.

```python
class Dependents(DoitCmdBase):
    doc_purpose = "list tasks that depend on given tasks or files"
    cmd_options = (opt_direct,)

    def _execute(self, pos_args, direct=False):
        ...
```

`DoitCmdBase.execute()` binds CLI options to `_execute` parameters via `inspect.signature`, so declaring an option and naming a parameter is the whole wiring.

## Test

```bash
python -m pytest tests -q     # 8 passed
```

## License

MIT. doit is MIT, © Eduardo Naufel Schettino.
