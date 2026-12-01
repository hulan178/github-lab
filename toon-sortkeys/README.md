# toon `sortKeys` option

Adds deterministic key ordering to [TOON](https://github.com/toon-format/toon) (Token-Oriented Object Notation).

**Why it was needed**: when the same data is built through different code paths, object key insertion order differs, so the encoded TOON differs — noisy diffs, broken snapshot tests, and missed prompt-cache hits. There is no way to ask TOON for stable output.

## What it adds

```ts
encode(value, { sortKeys: true })
```

```bash
toon --sort-keys < data.json
```

## How it works

`sortJsonKeys()` recursively copies the value, sorting each object's keys in ascending Unicode code point order. Array element order is never changed.

It is applied **after** the `replacer` and **before** encoding, which has a useful side effect: tabular headers get sorted automatically, because `extractTabularFields()` derives the field list from the first row's key order. That is why the whole feature is ~30 lines and touches no encoder internals.

## Files

| File | Role |
|---|---|
| `sort-keys.ts` | The implementation (drop into `packages/toon/src/encode/`) |
| `sort-keys.test.ts` | 9 tests (drop into `packages/toon/test/`) |
| `sortkeys.patch` | Full patch against upstream `main` (commit `ee45472`) |

## Apply

```bash
git clone https://github.com/toon-format/toon.git
cd toon
git apply /path/to/sortkeys.patch
pnpm install
pnpm -C packages/toon test --run     # 713 passed
pnpm -C packages/cli test --run      # 260 passed
```

> Note: remove the `"packageManager"` field from the root `package.json` before `pnpm install` if you are on pnpm 11 + Windows — it makes pnpm try to execute an extensionless script.

## Verify

```bash
echo '{"b":2,"a":1}' | node packages/cli/bin/toon.mjs --sort-keys
# a: 1
# b: 2
```

Two objects with different insertion orders now produce byte-identical output.

## Design note

`ResolvedEncodeOptions = Required<Omit<EncodeOptions, 'replacer' | 'indent'>>` means adding an optional field to `EncodeOptions` forces `resolveOptions()` to supply a default — TypeScript enforces the invariant that every option is resolved.

## License

MIT. TOON is MIT, © Johann Schopplich.
