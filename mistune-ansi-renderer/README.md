# mistune ANSI renderer

Adds a terminal renderer to [mistune](https://github.com/lepture/mistune): render Markdown as coloured ANSI text instead of HTML.

**Why it was needed**: mistune ships HTML, Markdown, RST and AST renderers, but nothing that can print formatted Markdown to a terminal — the most common target for CLI tools.

## What it adds

```bash
python -m mistune -r ansi -f README.md
python -m mistune -r ansi --no-color -f README.md   # pipes / logs
```

```python
import mistune
md = mistune.create_markdown(renderer=mistune.ANSIRenderer())
print(md("# Hello **world**"))
```

| Markdown | Terminal |
|---|---|
| headings | coloured `# Title` (different colour per level) |
| bold / italic / strike / mark / insert | ANSI `1 / 3 / 9 / 7 / 4` |
| inline code / code block | cyan / indented + dim, with `[lang]` label |
| link | underlined text + dim `(url)` |
| image | `[image] alt url` |
| lists / task lists | markers, `[x]` green |
| blockquote | `│ ` prefix |
| thematic break | `────` |
| table | aligned ASCII grid (widths computed ignoring ANSI escapes) |

## Files

| File | Role |
|---|---|
| `ansi.py` | New renderer (158 lines) — drop into `src/mistune/renderers/` |
| `test_renderer_ansi.py` | 16 tests — drop into `tests/` |
| `mistune-ansi.patch` | Full patch against upstream commit `f7ec702` |

## Apply

```bash
git clone https://github.com/lepture/mistune.git
cd mistune
git apply /path/to/mistune-ansi.patch
python -m pytest tests -q      # 1343 passed
python -m mistune -r ansi -f README.md
```

## Design note

`BaseRenderer.render_token()` dispatches by token type name: a token called `heading` calls the renderer's `heading()` method. So a new renderer is just a class with the right method names — but every token type a plugin can emit must be implemented, or you get a runtime `AttributeError`. That's why the test file covers tables, task lists and strikethrough as well as core syntax.

## License

MIT. mistune is MIT, © Hsiaoming Yang.
