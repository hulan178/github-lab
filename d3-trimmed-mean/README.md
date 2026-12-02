# d3-array `trimmedMean`

A trimmed mean for [d3-array](https://github.com/d3/d3-array): drop the lowest and highest `p` fraction of observations, then average.

**Why it was needed**: d3-array ships mean, median, quantile, variance and many other statistics, but no robust mean that resists outliers.

## Usage

```js
import { trimmedMean } from "d3-array";

trimmedMean([1, 2, 3, 4, 5, 100], 0.2);          // 3.5
trimmedMean([1, 2, 3, 4, 5, 6, 7, 8, 9, 1000]); // 5.5 (default p = 0.1)
```

## Behaviour

- follows `mean`'s numeric filtering: `null`, `undefined` and `NaN` are ignored
- `p` must be in `[0, 0.5)`, otherwise `RangeError`
- trims `floor(n * p)` values from each end; `p = 0` is the ordinary mean
- returns `undefined` when there are no observed values (same as `mean`)

## Verification

```bash
npx vitest run test/trimmedMean-test.js   # 6 passed
npx vitest run                            # 537 passed | 1 skipped
npm run lint                              # eslint clean
```

## Files

`trimmedMean.js` (25 lines), `trimmedMean-test.js`, `d3-trimmed-mean.patch`.

## License

BSD-3-Clause — same as d3-array.
