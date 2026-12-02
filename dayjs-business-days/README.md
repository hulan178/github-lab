# dayjs `businessDays` plugin

Business-day arithmetic for [Day.js](https://github.com/iamkun/dayjs): weekend detection, working-day counts between dates, and working-day addition — with optional holidays.

**Why it was needed**: Day.js has calendar-day arithmetic only. Business code constantly needs "how many working days until X" and "what date is 5 working days from now".

## Usage

```js
import dayjs from 'dayjs'
import businessDays from 'dayjs/plugin/businessDays'
dayjs.extend(businessDays)

dayjs('2026-12-07').businessDaysUntil('2026-12-11')          // 4 (Mon -> Fri)
dayjs('2026-12-04').businessDaysUntil('2026-12-07')          // 1 (Fri -> Mon)
dayjs('2026-12-11').businessDaysUntil('2026-12-07')          // -4 (backwards)
dayjs('2026-12-07').businessDaysUntil('2026-12-11', { holidays: ['2026-12-09'] }) // 3
dayjs('2026-12-04').addBusinessDays(1).format('YYYY-MM-DD')  // 2026-12-07
dayjs('2026-12-05').isWeekend()                               // true
```

Semantics: `businessDaysUntil` excludes the start date and includes the target; weekends and `holidays` are skipped; reversed arguments return a negative count.

## Files

| File | Role |
|---|---|
| `index.js` | Plugin (39 lines) |
| `businessDays.test.js` | 12 tests |
| `businessDays.d.ts` | TypeScript declarations |
| `dayjs-business-days.patch` | Patch against upstream `d3e43be` |

## Verification

```bash
npx jest test/plugin/businessDays.test.js --coverage=false   # 12 passed
npx jest test/plugin/declarations.test.js --coverage=false   # passes
npx eslint src/plugin/businessDays/index.js test/plugin/businessDays.test.js
```

Full suite: 804 passed of 806. The remaining two are independent of this plugin: one timezone DST test fails identically with the plugin removed, and the declarations test passes once `types/plugin/businessDays.d.ts` is included (it enforces a `.d.ts` per plugin).

## License

MIT — same as Day.js.
