# github-lab

Three small, real contributions to open-source developer tools — each built by reading the upstream codebase, reproducing it locally, and adding something that was missing.

Every piece here was verified against the upstream test suite (numbers below are from actual local runs on 2026-12-01).

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`jc-tasklist-parser`](jc-tasklist-parser/) | [kellyjonbrazil/jc](https://github.com/kellyjonbrazil/jc) (8.7k★) | Python | A `tasklist` command parser plugin for Windows | 4 call modes tested, 540 processes parsed |
| [`toon-sortkeys`](toon-sortkeys/) | [toon-format/toon](https://github.com/toon-format/toon) (25.7k★) | TypeScript | A `sortKeys` encode option (SDK + `--sort-keys` CLI) | 713 + 260 tests pass, `tsc --noEmit` clean |
| [`doit-dependents`](doit-dependents/) | [pydoit/doit](https://github.com/pydoit/doit) (2.1k★) | Python | A `doit dependents` command for reverse dependency lookup | 790 tests pass, 8 plugin tests |

---

## Why these three

They are deliberately different kinds of extension, which is the point of the exercise:

- **jc** uses a *directory-scan* plugin system (`<user_data_dir>/jc/jcparsers/*.py`). The plugin is a single file — no packaging, no registration.
- **toon** has *no plugin system*; extending it means adding an option to the core `EncodeOptions` type and threading it through the encoder.
- **doit** uses *setuptools entry points* (`doit.COMMAND`), so the plugin is a separately installable package that never touches the core.

Same task — "add a feature to someone else's tool" — three different architectures.

---

## Quick start

### jc — `tasklist` parser

```bash
pip install jc
cp jc-tasklist-parser/tasklist.py "$(python -c 'from jc import appdirs; print(appdirs.user_data_dir("jc","jc"))')/jcparsers/"
tasklist | jc --tasklist -p
```

### toon — `sortKeys`

```bash
git clone https://github.com/toon-format/toon.git
cd toon
git apply /path/to/toon-sortkeys/sortkeys.patch
pnpm install && pnpm -C packages/toon test --run
echo '{"b":2,"a":1}' | node packages/cli/bin/toon.mjs --sort-keys
```

### doit — `dependents`

```bash
pip install -e doit-dependents/
doit dependents src/app.py     # which tasks rerun if I touch this file?
doit dependents --direct src/app.py
```

---

## License

MIT — see [LICENSE](LICENSE). Each subdirectory documents the upstream project whose license also applies to derivative portions.
