# ofetch `createDedupe`

Coalesce identical concurrent requests made through [ofetch](https://github.com/unjs/ofetch) into a single network round-trip.

**Why it was needed**: ofetch has retries, timeouts and hooks, but nothing that prevents two components from firing the same request at the same moment.

## Usage

```ts
import { $fetch, createDedupe } from "ofetch";

const fetch = createDedupe($fetch);

const [a, b] = await Promise.all([
  fetch("/api/users"),
  fetch("/api/users"),
]); // one network request, both get the same result
```

## Behaviour

- only "safe" methods are coalesced (GET/HEAD by default; configurable via `methods`)
- the cache key includes method, URL, `baseURL`, `params`, `query` and headers — requests differing in any of those are never merged
- entries are removed as soon as the request settles, so this is **in-flight coalescing, not caching**
- `.raw`, `.create` and `.native` are preserved via `Object.assign`

## Verification

```bash
pnpm install
pnpm exec vitest run     # 36 passed (28 baseline + 8 new)
pnpm run lint            # eslint + prettier
```

Covered: concurrent merge, no cross-request cache, distinct URLs, POST not merged, header/query separation, cleanup after failure, custom method list.

## Files

`dedupe.ts`, `dedupe.test.ts`, `ofetch-dedupe.patch` (against upstream `1dbc37f`).

## License

MIT — same as ofetch.
