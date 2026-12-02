# helmet-audit — check that a response actually uses Helmet's defaults

Audit an HTTP response's security headers against the defaults set by [Helmet](https://github.com/helmetjs/helmet).

**Why it was needed**: Helmet sets 13 groups of security headers, but nothing verifies that a deployed service actually returns them — and a header can be present yet weakened (`Strict-Transport-Security: max-age=0`).

## Usage

```ts
import { audit } from "./extensions/helmet-audit/index.js";

const { score, findings } = audit(response.headers);
// score: 0-100
// findings: [{ header, status: "missing" | "mismatch", expected, actual? }]
```

## Design

The expected values are **not a hard-coded table**. The audit runs Helmet itself against a stub `ServerResponse`, captures every header it sets, and compares the response against that. The rules therefore cannot drift from Helmet's real defaults when Helmet is upgraded.

`X-Powered-By` is checked in reverse: Helmet removes it, so the audit flags it whenever it is present.

## Verification

```bash
npx tsx --test test/helmet-audit.test.ts    # 7 passed
npx tsc --noEmit                            # clean
```

Full suite: 127 of 135 pass; the 8 failures are the repository's `project-setups` packaging tests, which fail identically in isolation in this environment.

## Files

`index.ts` (80 lines), `helmet-audit.test.ts`, `helmet-audit.patch`.

## License

MIT — same as Helmet.
