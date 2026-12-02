# github-lab

Small, real contributions to open-source developer tools — each built by reading the upstream codebase, reproducing it locally, and adding something that was missing.

Every piece here was verified against the upstream test suite (numbers are from actual local runs).

## Batch 1 — three extension architectures

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`jc-tasklist-parser`](jc-tasklist-parser/) | [kellyjonbrazil/jc](https://github.com/kellyjonbrazil/jc) (8.7k★) | Python | A `tasklist` parser plugin for Windows | 4 call modes tested, 540 processes parsed |
| [`toon-sortkeys`](toon-sortkeys/) | [toon-format/toon](https://github.com/toon-format/toon) (25.7k★) | TypeScript | A `sortKeys` encode option (SDK + `--sort-keys` CLI) | 713 + 260 tests pass, `tsc --noEmit` clean |
| [`doit-dependents`](doit-dependents/) | [pydoit/doit](https://github.com/pydoit/doit) (2.1k★) | Python | A `doit dependents` command for reverse dependency lookup | 790 tests pass, 8 plugin tests |

These three are deliberately different kinds of extension:

- **jc** — *directory-scan* plugin system (`jcparsers/*.py`). One file, no packaging.
- **toon** — *no plugin system*; extend the core `EncodeOptions` and thread it through.
- **doit** — *setuptools entry points* (`doit.COMMAND`), separately installable package.

## Batch 2 — three more surfaces

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`calcure-export`](calcure-export/) | [anufrievroman/calcure](https://github.com/anufrievroman/calcure) (2.4k★) | Python | Headless `--export json\|ics` + BOM and CRLF fixes | 17 tests pass, ICS round-trips to 2 VTODO + 2 VEVENT |
| [`mistune-ansi-renderer`](mistune-ansi-renderer/) | [lepture/mistune](https://github.com/lepture/mistune) (3.1k★) | Python | An `ANSIRenderer` for coloured terminal output | 1343 tests pass, renders its own README |
| [`refurb-use-dict-get`](refurb-use-dict-get/) | [dosisod/refurb](https://github.com/dosisod/refurb) (2.5k★) | Python | A new check, FURB193 `use-dict-get` | 4 true positives, 5 negative cases skipped, no side effects on existing test data |

- **calcure** — interactive TUI; the seam is the loader layer, not the UI.
- **mistune** — parser/renderer split; a renderer is just methods named after token types.
- **refurb** — AST analysis; checks register by their first parameter's type annotation.

## Batch 3 — depth: one L4, one L3, one L2

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`croner-pycron`](croner-pycron/) | [Hexagon/croner](https://github.com/Hexagon/croner) (2.6k★) | TypeScript → Python | **L4**: a from-scratch Python port of the cron pattern parser | 352 expressions match croner field-by-field; 14 unit tests |
| [`cerberus-jsonschema`](cerberus-jsonschema/) | [pyeve/cerberus](https://github.com/pyeve/cerberus) (3.3k★) | Python | **L3**: JSON Schema → Cerberus converter | 39 cases agree with the official `jsonschema`; 17 unit tests |
| [`nanostores-history`](nanostores-history/) | [nanostores/nanostores](https://github.com/nanostores/nanostores) (7.7k★) | TypeScript | **L2**: a `history` store with undo/redo | 84 tests pass (73 baseline + 11 new), oxlint clean |

## Batch 4 — three new domains, two more deep dives

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`lowdb-collection`](lowdb-collection/) | [typicode/lowdb](https://github.com/typicode/lowdb) (22.6k★) | TypeScript | **L3**: a `Collection` query layer | 22 tests pass (13 baseline + 9 new), tsc + eslint clean |
| [`citty-completions`](citty-completions/) | [unjs/citty](https://github.com/unjs/citty) (1.4k★) | TypeScript | Shell completion generator for bash/zsh/fish | 116 tests pass (109 baseline + 7 new), tsgo clean |
| [`pysemver`](pysemver/) | [npm/node-semver](https://github.com/npm/node-semver) (5.5k★) | JavaScript → Python | **L4**: a from-scratch Python port of version/range matching | 1258 version/range pairs match node-semver; 15 unit tests |

## Batch 5 — web, network and dates

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`koa-probe`](koa-probe/) | [koajs/koa](https://github.com/koajs/koa) (35.7k★) | JavaScript | **L3**: run a Koa app in-process without a server | 8 tests; full suite 573 passed (565 baseline + 8) |
| [`ofetch-dedupe`](ofetch-dedupe/) | [unjs/ofetch](https://github.com/unjs/ofetch) (5.4k★) | TypeScript | **L3**: coalesce identical concurrent requests | 8 tests; full suite 36 passed (28 baseline + 8) |
| [`dayjs-business-days`](dayjs-business-days/) | [iamkun/dayjs](https://github.com/iamkun/dayjs) (48.6k★) | JavaScript | **L2**: `businessDays` plugin (weekdays + holidays) | 12 tests; full suite 804/806 (2 pre-existing environment failures) |

## Batch 6 — compiler, security, statistics

| Project | Upstream | Language | What I added | Verification |
|---|---|---|---|---|
| [`pyexpr`](pyexpr/) | [silentmatt/expr-eval](https://github.com/silentmatt/expr-eval) (1.4k★) | JavaScript → Python | **L4**: a from-scratch Python port of the expression parser/evaluator | 61 expressions match expr-eval; 12 unit tests |
| [`helmet-audit`](helmet-audit/) | [helmetjs/helmet](https://github.com/helmetjs/helmet) (10.8k★) | TypeScript | **L3**: audit response security headers against Helmet's own defaults | 7 tests; tsc clean |
| [`d3-trimmed-mean`](d3-trimmed-mean/) | [d3/d3-array](https://github.com/d3/d3-array) (465★) | JavaScript | **L2**: `trimmedMean` statistic | 6 tests; full suite 537 passed |

## Quick start

Each directory has its own README with install/apply instructions and a `.patch` against the upstream commit it was built on.

## Four learning labs

[Four project labs](four-project-labs/) includes an Ollama quiz generator, a Dify evidence gate, a CPU training experiment using llm.c, and a French reading workbook for Koodo Reader. The lab README documents the setup and what was tested.

## License

MIT for this repository — see [LICENSE](LICENSE). Each subdirectory documents the upstream project whose license also applies to derivative portions (refurb's check is GPL-3.0-only to match upstream).
