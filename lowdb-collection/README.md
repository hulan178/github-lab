# lowdb `Collection` 查询层

A thin query layer over [lowdb](https://github.com/typicode/lowdb)'s `db.data` array.

**Why it was needed**: lowdb deliberately ships no query API — every write is `db.data.x.push(...)` + `db.write()`. Real projects repeat that pattern for every collection.

## Usage

```ts
const db = await JSONFilePreset('db.json', { users: [] })
const users = new Collection<User>(db, 'users')

await users.insert({ name: 'Ada' })   // auto id
users.find({ age: 20 })               // field matcher
users.find(u => u.age! > 30)          // predicate
users.findOne({ name: 'Bob' })
await users.update(id, { age: 37 })   // patch or function
await users.remove(id)
users.count()
await users.clear()
```

A `CollectionSync` counterpart exists for `LowSync`.

## Design notes

- every write goes through `db.write()`, so adapters, atomic writes and presets keep working
- `insert()` generates ids with `crypto.randomUUID()` and rejects duplicates
- the constructor validates that `db.data[key]` is an array
- all reads return shallow copies (`all()`) or the live records (`find`)

## Verification

```bash
npm test          # 22 passed (13 baseline + 9 new)
npm run build     # tsc
npm run lint      # eslint + prettier
```

## Files

`collection.ts`, `collection.test.ts`, `lowdb-collection.patch` (against upstream `8a6fce9`).

## License

MIT — same as lowdb.
