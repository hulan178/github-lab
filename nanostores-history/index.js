import { atom } from '../atom/index.js'

/**
 * Writable store with undo/redo history.
 *
 * Every `set()` pushes the previous value onto the undo stack. `undo()` and
 * `redo()` move through that stack without recording new entries.
 *
 * @param initialValue Initial store value.
 * @param options.limit Maximum number of undo steps kept. Defaults to 100.
 */
export const history = (initialValue, options = {}) => {
  let limit = options.limit ?? 100
  if (limit < 1) throw new RangeError('history() limit must be >= 1')

  let past = []
  let future = []

  let $store = atom(initialValue)
  let originalSet = $store.set

  $store.set = newValue => {
    let oldValue = $store.value
    if ($store.eq(oldValue, newValue)) return

    past.push(oldValue)
    if (past.length > limit) past.shift()
    future = []

    originalSet(newValue)
  }

  $store.undo = () => {
    if (past.length === 0) return false
    future.push($store.value)
    originalSet(past.pop())
    return true
  }

  $store.redo = () => {
    if (future.length === 0) return false
    past.push($store.value)
    originalSet(future.pop())
    return true
  }

  $store.canUndo = () => past.length > 0
  $store.canRedo = () => future.length > 0
  $store.clear = () => {
    past = []
    future = []
  }

  return $store
}
