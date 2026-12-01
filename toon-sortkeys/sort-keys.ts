import type { JsonObject, JsonValue } from '../types.ts'
import { setOwnProperty } from '../shared/object-utils.ts'
import { isJsonObject } from './normalize.ts'

/**
 * Returns a deep copy of `value` with every object's keys sorted in ascending
 * Unicode code point order.
 *
 * Array element order is preserved: only object key order is normalized. The
 * copy is structural – no values are converted – so the result is still a valid
 * `JsonValue` and round-trips through TOON unchanged.
 *
 * Sorting before encoding makes tabular headers deterministic too, because
 * `extractTabularFields()` derives its field list from the first row's keys.
 */
export function sortJsonKeys(value: JsonValue): JsonValue {
  if (Array.isArray(value)) {
    return value.map(item => sortJsonKeys(item))
  }

  if (isJsonObject(value)) {
    const sorted: JsonObject = {}
    for (const key of Object.keys(value).sort()) {
      setOwnProperty(sorted, key, sortJsonKeys(value[key] as JsonValue))
    }
    return sorted
  }

  return value
}
