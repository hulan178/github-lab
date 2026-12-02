# nanostores `history` store

A writable store with undo/redo for [nanostores](https://github.com/nanostores/nanostores).

**Why it was needed**: the Nano Stores ecosystem has `persistent`, `router`, `query` and other smart stores, but nothing for one of the most common editor/form requirements — undo and redo.

## Usage

```js
import { history } from 'nanostores'

let $text = history('')
$text.set('a')
$text.set('ab')

$text.undo()      // 'a'
$text.redo()      // 'ab'
$text.canUndo()   // false
$text.canRedo()   // true
$text.clear()
```

Options:

```js
history('', { limit: 20 })   // keep at most 20 undo steps (default 100)
```

## Design notes

A nanostores store is a plain object (`{ value, get, set, listen, notify, eq, off }`), so the store is composed by wrapping `set` rather than subclassing:

- each `set()` records the **previous** value on the undo stack and clears the redo stack
- `undo()` / `redo()` call the **original** setter, so history actions are never recorded themselves
- the wrapper checks `$store.eq(oldValue, newValue)` first — nanostores' own `set` short-circuits equal values, and without this check a no-op set would create a bogus history entry
- `limit` drops the oldest entries

## Files

| File | Role |
|---|---|
| `index.js` | Implementation (45 lines) |
| `index.d.ts` | Types (`HistoryStore`, `HistoryOptions`) |
| `index.test.ts` | 11 tests |
| `nanostores-history.patch` | Patch against upstream `7b86b32` (adds the module and the two root re-exports) |

## Verification

```bash
pnpm install
node_modules/.bin/bnt        # 84 passed (73 baseline + 11 new)
pnpm run test:lint           # oxlint: 0 warnings, 0 errors
```

> Note: `pnpm run test:types` (`check-dts`) crashes with `Cannot read properties of undefined (reading 'program')` in this environment — `check-dts@2.0.1` against `typescript@7.0.2`. The crash reproduces with this change removed, so it is a pre-existing tooling incompatibility.

## License

MIT — same as Nano Stores, © Andrey Sitnik.
