import type { ReadableAtom } from '../atom/index.js'

export interface HistoryOptions {
  /**
   * Maximum number of undo steps kept. Older steps are dropped.
   *
   * @default 100
   */
  limit?: number
}

/**
 * Store with undo/redo history.
 */
export interface HistoryStore<Value> extends ReadableAtom<Value> {
  /**
   * Clear both the undo and redo stacks.
   */
  clear(): void
  /**
   * Returns `true` if there is a step to redo.
   */
  canRedo(): boolean
  /**
   * Returns `true` if there is a step to undo.
   */
  canUndo(): boolean
  /**
   * Move one step forward in history. Returns `false` if there is nothing to
   * redo.
   */
  redo(): boolean
  /**
   * Set a new value and record the previous one in the undo stack.
   */
  set(value: Value): void
  /**
   * Move one step back in history. Returns `false` if there is nothing to
   * undo.
   */
  undo(): boolean
}

/**
 * Create a store with undo/redo history.
 *
 * ```js
 * import { history } from 'nanostores'
 *
 * let $text = history('')
 * $text.set('a')
 * $text.set('ab')
 * $text.undo() // 'a'
 * ```
 *
 * @param initialValue Initial store value.
 * @param options History options.
 */
export function history<Value>(
  initialValue: Value,
  options?: HistoryOptions
): HistoryStore<Value>
