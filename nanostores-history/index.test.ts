import { deepStrictEqual, equal, ok, throws } from 'node:assert'
import { test } from 'node:test'

import { history } from './index.js'

test('starts with the initial value and no history', () => {
  let $value = history('a')
  equal($value.get(), 'a')
  equal($value.canUndo(), false)
  equal($value.canRedo(), false)
  equal($value.undo(), false)
  equal($value.redo(), false)
})

test('undo moves back through set calls', () => {
  let $value = history(0)
  $value.set(1)
  $value.set(2)

  equal($value.get(), 2)
  equal($value.canUndo(), true)

  equal($value.undo(), true)
  equal($value.get(), 1)
  equal($value.undo(), true)
  equal($value.get(), 0)
  equal($value.undo(), false)
  equal($value.get(), 0)
})

test('redo replays undone values', () => {
  let $value = history('a')
  $value.set('b')
  $value.undo()

  equal($value.canRedo(), true)
  equal($value.redo(), true)
  equal($value.get(), 'b')
  equal($value.redo(), false)
})

test('a new set clears the redo stack', () => {
  let $value = history(0)
  $value.set(1)
  $value.set(2)
  $value.undo()

  $value.set(3)
  equal($value.get(), 3)
  equal($value.canRedo(), false)
  equal($value.redo(), false)
})

test('setting an equal value does not create a history entry', () => {
  let $value = history('a')
  $value.set('a')
  equal($value.canUndo(), false)
})

test('history is capped at the configured limit', () => {
  let $value = history(0, { limit: 2 })
  $value.set(1)
  $value.set(2)
  $value.set(3)

  equal($value.undo(), true)
  equal($value.get(), 2)
  equal($value.undo(), true)
  equal($value.get(), 1)
  equal($value.undo(), false)
})

test('rejects a non-positive limit', () => {
  throws(() => history(0, { limit: 0 }), RangeError)
})

test('clear drops both stacks', () => {
  let $value = history(0)
  $value.set(1)
  $value.set(2)
  $value.undo()
  equal($value.canUndo(), true)
  equal($value.canRedo(), true)

  $value.clear()
  equal($value.canUndo(), false)
  equal($value.canRedo(), false)
  equal($value.get(), 1)
})

test('listeners are notified on undo and redo', () => {
  let $value = history(0)
  let calls: number[] = []
  let unbind = $value.listen(value => calls.push(value))

  $value.set(1)
  $value.undo()
  $value.redo()

  deepStrictEqual(calls, [1, 0, 1])
  unbind()
})

test('works with objects and keeps references', () => {
  let first = { n: 1 }
  let second = { n: 2 }
  let $value = history(first)

  $value.set(second)
  equal($value.get(), second)
  $value.undo()
  equal($value.get(), first)
})

test('history module is re-exported from the package root', async () => {
  let root = await import('../index.js')
  ok(typeof root.history === 'function')
})
