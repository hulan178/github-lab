import { deepEqual, equal, ok, rejects, throws } from 'node:assert/strict'
import test from 'node:test'

import { Memory, MemorySync } from '../adapters/Memory.js'
import { Low, LowSync } from '../core/Low.js'
import { Collection, CollectionSync } from './index.js'

type User = {
  id?: number | string
  name: string
  age?: number
}

function createCollection() {
  const db = new Low<Record<string, unknown>>(new Memory(), { users: [] })
  return { db, users: new Collection<User>(db, 'users') }
}

await test('Collection: rejects a key that is not an array', () => {
  const db = new Low<Record<string, unknown>>(new Memory(), { users: {} })
  throws(() => new Collection<User>(db, 'users'), /must be an array/)
})

await test('Collection: insert assigns an id and persists', async () => {
  const { db, users } = createCollection()
  const user = await users.insert({ name: 'Ada' })

  ok(user.id !== undefined)
  equal(users.count(), 1)
  deepEqual(db.data['users'], [user])
})

await test('Collection: insert keeps an explicit id and rejects duplicates', async () => {
  const { users } = createCollection()
  await users.insert({ id: 7, name: 'Ada' })

  equal(users.findById(7)?.name, 'Ada')
  await users.insert({ id: '7', name: 'Bob' })
  equal(users.count(), 2)

  await users.insert({ id: 8, name: 'Cid' })
  await rejects(users.insert({ id: 8, name: 'Dup' }), /duplicate id/)
})

await test('Collection: find supports matchers and predicates', async () => {
  const { users } = createCollection()
  await users.insert({ name: 'Ada', age: 36 })
  await users.insert({ name: 'Bob', age: 20 })
  await users.insert({ name: 'Cid', age: 20 })

  equal(users.find({ age: 20 }).length, 2)
  equal(users.find((user) => user.age !== undefined && user.age > 30).length, 1)
  equal(users.find()[0]?.name, 'Ada')
  equal(users.findOne({ name: 'Bob' })?.age, 20)
  equal(users.findOne((user) => user.name === 'Cid')?.name, 'Cid')
  equal(users.findOne({ name: 'Nobody' }), undefined)
})

await test('Collection: update accepts a patch or a function', async () => {
  const { users } = createCollection()
  const user = await users.insert({ name: 'Ada', age: 36 })

  const patched = await users.update(user.id!, { age: 37 })
  equal(patched?.age, 37)

  const computed = await users.update(user.id!, (item) => ({
    age: (item.age ?? 0) + 1,
  }))
  equal(computed?.age, 38)

  equal(await users.update('missing', { age: 1 }), undefined)
})

await test('Collection: remove returns whether something was removed', async () => {
  const { users } = createCollection()
  const user = await users.insert({ name: 'Ada' })

  equal(await users.remove(user.id!), true)
  equal(users.count(), 0)
  equal(await users.remove(user.id!), false)
})

await test('Collection: clear empties the array and persists', async () => {
  const { db, users } = createCollection()
  await users.insert({ name: 'Ada' })
  await users.insert({ name: 'Bob' })

  await users.clear()
  equal(users.count(), 0)
  deepEqual(db.data['users'], [])
})

await test('Collection: count without a query counts everything', async () => {
  const { users } = createCollection()
  await users.insert({ name: 'Ada' })
  await users.insert({ name: 'Bob' })

  equal(users.count(), 2)
  equal(users.count({ name: 'Ada' }), 1)
})

await test('CollectionSync: mirrors the async API', () => {
  const db = new LowSync<Record<string, unknown>>(new MemorySync(), {
    users: [],
  })
  const users = new CollectionSync<User>(db, 'users')

  const user = users.insert({ name: 'Ada' })
  equal(users.count(), 1)
  equal(users.update(user.id!, { age: 36 })?.age, 36)
  equal(users.remove(user.id!), true)
  equal(users.count(), 0)
})
