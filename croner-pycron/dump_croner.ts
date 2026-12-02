/** Dump croner's parsed pattern bitmasks for a list of expressions. */
import { readFileSync } from "node:fs";
import { CronPattern } from "../../../src/pattern.ts";

const file = process.argv[2];
if (!file) {
  console.error("usage: dump_croner.ts <corpus.json>");
  process.exit(1);
}

const expressions: string[] = JSON.parse(readFileSync(file, "utf8"));
const results = expressions.map((expr) => {
  try {
    const pattern = new CronPattern(expr, "UTC", { mode: "auto" });
    return {
      expr,
      ok: true,
      second: pattern.second,
      minute: pattern.minute,
      hour: pattern.hour,
      day: pattern.day,
      month: pattern.month,
      dayOfWeek: pattern.dayOfWeek,
    };
  } catch (error) {
    return { expr, ok: false, error: String(error) };
  }
});

console.log(JSON.stringify(results));
