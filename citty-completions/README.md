# citty shell completions

Generate bash / zsh / fish completion scripts from a [citty](https://github.com/unjs/citty) `CommandDef`.

**Why it was needed**: citty renders `--help` from the command definition but has no way to generate shell completions — the most common quality-of-life feature for a CLI.

## Usage

```ts
import { defineCommand, generateCompletions } from "citty";

const main = defineCommand({ /* meta, args, subCommands */ });
console.log(await generateCompletions(main, "bash"));
```

Supported shells: `bash`, `zsh`, `fish`.

Generated output covers:

- subcommand names, skipping `meta.hidden` entries
- option names and aliases (`--verbose`, `-v`)
- descriptions (zsh `[description]`, fish `-d`)
- each shell's native syntax (`complete -F`, `#compdef` + `_arguments`, `complete -c`)

## Verification

```bash
pnpm install
pnpm exec vitest run     # 116 passed + 1 expected fail (109 baseline + 7 new)
pnpm run test:types      # tsgo --noEmit
pnpm run lint            # oxlint + oxfmt
```

## Design note

`CommandDef` is the single source of truth: help text and completions are both derived from it. TypeScript variance is the trap — `CommandDef<Specific>` is not assignable to `CommandDef<ArgsDef>` because `run(context)` is contravariant in its parameter, so the generator accepts `CommandDef<any>` (it only reads `meta`/`args`).

## Files

`completions.ts`, `completions.test.ts`, `citty-completions.patch` (against upstream `3e342fe`).

## License

MIT — same as citty.
