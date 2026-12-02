import { Low, LowSync } from '../core/Low.js'

export type CollectionItem = Record<string, unknown> & {
  id?: number | string
}

export type Predicate<T> = (item: T, index: number) => boolean
export type Matcher<T> = Partial<T>
export type Query<T> = Matcher<T> | Predicate<T>

function isMatcher<T>(query: Query<T>): query is Matcher<T> {
  return typeof query !== 'function'
}

function matches<T extends CollectionItem>(item: T, query: Query<T>): boolean {
  if (!isMatcher(query)) return false
  return Object.entries(query).every(([key, value]) => item[key] === value)
}

function randomId(): string {
  const crypto = globalThis.crypto
  if (crypto?.randomUUID) return crypto.randomUUID()
  return `id-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
}

/**
 * A typed view over one array inside a lowdb document.
 *
 * lowdb deliberately ships no query layer: you read and write `db.data`
 * yourself. This class adds just enough structure for the common
 * "array of records with an id" case, while still persisting through the
 * underlying `Low` instance (so adapters, atomic writes and presets all keep
 * working).
 *
 * ```ts
 * const db = await JSONFilePreset('db.json', { users: [] })
 * const users = new Collection<{ id?: string, name: string }>(db, 'users')
 * await users.insert({ name: 'Ada' })
 * users.find({ name: 'Ada' })
 * ```
 */
export class Collection<T extends CollectionItem> {
  #db: Low<Record<string, unknown>>
  #key: string

  constructor(db: Low<Record<string, unknown>>, key: string) {
    const value = db.data[key]
    if (!Array.isArray(value)) {
      throw new Error(
        `lowdb: collection "${key}" must be an array in the database document`,
      )
    }
    this.#db = db
    this.#key = key
  }

  get items(): T[] {
    return this.#db.data[this.#key] as T[]
  }

  all(): T[] {
    return [...this.items]
  }

  find(query?: Query<T>): T[] {
    if (!query) return this.all()
    if (isMatcher(query)) {
      return this.items.filter((item) => matches(item, query))
    }
    return this.items.filter((item, index) => query(item, index))
  }

  findOne(query: Query<T>): T | undefined {
    if (isMatcher(query)) {
      return this.items.find((item) => matches(item, query))
    }
    return this.items.find((item, index) => query(item, index))
  }

  findById(id: number | string): T | undefined {
    return this.items.find((item) => item.id === id)
  }

  count(query?: Query<T>): number {
    return this.find(query).length
  }

  async insert(item: Omit<T, 'id'> & { id?: number | string }): Promise<T> {
    const record = { ...item } as T
    if (record.id === undefined) record.id = randomId()

    if (this.findById(record.id) !== undefined) {
      throw new Error(
        `lowdb: duplicate id "${String(record.id)}" in "${this.#key}"`,
      )
    }

    this.items.push(record)
    await this.#db.write()
    return record
  }

  async update(
    id: number | string,
    patch: Partial<T> | ((item: T) => Partial<T>),
  ): Promise<T | undefined> {
    const item = this.findById(id)
    if (!item) return undefined

    Object.assign(item, typeof patch === 'function' ? patch(item) : patch)
    await this.#db.write()
    return item
  }

  async remove(id: number | string): Promise<boolean> {
    const index = this.items.findIndex((item) => item.id === id)
    if (index === -1) return false

    this.items.splice(index, 1)
    await this.#db.write()
    return true
  }

  async clear(): Promise<void> {
    this.items.splice(0, this.items.length)
    await this.#db.write()
  }
}

/**
 * Synchronous counterpart of {@link Collection}, for `LowSync`.
 */
export class CollectionSync<T extends CollectionItem> {
  #db: LowSync<Record<string, unknown>>
  #key: string

  constructor(db: LowSync<Record<string, unknown>>, key: string) {
    const value = db.data[key]
    if (!Array.isArray(value)) {
      throw new Error(
        `lowdb: collection "${key}" must be an array in the database document`,
      )
    }
    this.#db = db
    this.#key = key
  }

  get items(): T[] {
    return this.#db.data[this.#key] as T[]
  }

  all(): T[] {
    return [...this.items]
  }

  find(query?: Query<T>): T[] {
    if (!query) return this.all()
    if (isMatcher(query)) {
      return this.items.filter((item) => matches(item, query))
    }
    return this.items.filter((item, index) => query(item, index))
  }

  findOne(query: Query<T>): T | undefined {
    if (isMatcher(query)) {
      return this.items.find((item) => matches(item, query))
    }
    return this.items.find((item, index) => query(item, index))
  }

  findById(id: number | string): T | undefined {
    return this.items.find((item) => item.id === id)
  }

  count(query?: Query<T>): number {
    return this.find(query).length
  }

  insert(item: Omit<T, 'id'> & { id?: number | string }): T {
    const record = { ...item } as T
    if (record.id === undefined) record.id = randomId()

    if (this.findById(record.id) !== undefined) {
      throw new Error(
        `lowdb: duplicate id "${String(record.id)}" in "${this.#key}"`,
      )
    }

    this.items.push(record)
    this.#db.write()
    return record
  }

  update(
    id: number | string,
    patch: Partial<T> | ((item: T) => Partial<T>),
  ): T | undefined {
    const item = this.findById(id)
    if (!item) return undefined

    Object.assign(item, typeof patch === 'function' ? patch(item) : patch)
    this.#db.write()
    return item
  }

  remove(id: number | string): boolean {
    const index = this.items.findIndex((item) => item.id === id)
    if (index === -1) return false

    this.items.splice(index, 1)
    this.#db.write()
    return true
  }

  clear(): void {
    this.items.splice(0, this.items.length)
    this.#db.write()
  }
}
