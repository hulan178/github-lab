import { describe, expect, it } from 'vitest'
import { decode, encode } from '../src/index'

describe('sortKeys option', () => {
  it('keeps insertion order when disabled (default)', () => {
    const value = { zebra: 1, apple: 2, mango: 3 }
    expect(encode(value)).toBe('zebra: 1\napple: 2\nmango: 3')
  })

  it('sorts top-level keys', () => {
    const value = { zebra: 1, apple: 2, mango: 3 }
    expect(encode(value, { sortKeys: true })).toBe('apple: 2\nmango: 3\nzebra: 1')
  })

  it('sorts keys recursively', () => {
    const value = {
      outer: { beta: 2, alpha: 1, nested: { delta: 4, charlie: 3 } },
      first: true,
    }
    expect(encode(value, { sortKeys: true })).toBe(
      [
        'first: true',
        'outer:',
        '  alpha: 1',
        '  beta: 2',
        '  nested:',
        '    charlie: 3',
        '    delta: 4',
      ].join('\n'),
    )
  })

  it('sorts tabular header fields', () => {
    const value = {
      users: [
        { name: 'Ada', id: 1, role: 'admin' },
        { name: 'Bob', id: 2, role: 'user' },
      ],
    }
    expect(encode(value, { sortKeys: true })).toBe(
      ['users[2]{id,name,role}:', '  1,Ada,admin', '  2,Bob,user'].join('\n'),
    )
  })

  it('produces identical output for different insertion orders', () => {
    const a = { b: { d: 4, c: 3 }, a: [1, 2] }
    const b = { a: [1, 2], b: { c: 3, d: 4 } }
    expect(encode(a, { sortKeys: true })).toBe(encode(b, { sortKeys: true }))
  })

  it('never reorders array elements', () => {
    const value = { list: [{ z: 1 }, { a: 2 }] }
    expect(encode(value, { sortKeys: true })).toBe(
      ['list[2]:', '  - z: 1', '  - a: 2'].join('\n'),
    )
  })

  it('round-trips to the same semantic value', () => {
    const value = { z: [1, 2, 3], a: { y: true, b: null } }
    expect(decode(encode(value, { sortKeys: true }))).toEqual(value)
  })

  it('applies after the replacer', () => {
    const value = { b: 2, a: 1 }
    const sortKeysReplacer = (key: string, val: unknown) =>
      key === '' ? { ...(val as object), z_added: 0 } : val
    expect(encode(value, { sortKeys: true, replacer: sortKeysReplacer as never })).toBe(
      'a: 1\nb: 2\nz_added: 0',
    )
  })

  it('works together with a custom delimiter', () => {
    const value = { rows: [{ b: 2, a: 1 }, { b: 4, a: 3 }] }
    expect(encode(value, { sortKeys: true, delimiter: '|' })).toBe(
      ['rows[2|]{a|b}:', '  1|2', '  3|4'].join('\n'),
    )
  })
})
