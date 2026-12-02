# koa-probe — run a Koa app without a port

Drive a [Koa](https://github.com/koajs/koa) application in-process against a synthetic request and get the response back — no `listen()`, no port, no socket.

**Why it was needed**: testing Koa middleware normally means starting a server and making a real HTTP request (`supertest`). That is slow, flaky under parallel tests, and impossible in environments without sockets.

## Usage

```js
const Koa = require('koa')
const probe = require('./extensions/koa-probe')

const app = new Koa()
app.use(ctx => { ctx.body = { ok: true } })

const res = await probe(app, { method: 'GET', url: '/users/1?q=x' })
res.status   // 200
res.text     // '{"ok":true}'
res.json()   // { ok: true }
```

Options: `method`, `url`, `headers`, `body`.

## How it works

Koa's `app.callback()` needs a Node `IncomingMessage` and `ServerResponse`; the module supplies a `Readable` request and a `Writable` response that collects chunks. One non-obvious detail: Koa's `ctx.writable` delegates to `res.socket.writable`, so the mock socket must expose `writable: true` — otherwise Koa silently drops the body and skips setting a status on errors.

## Verification

```bash
node --test extensions/koa-probe/test.js   # 8 passed
npm test                                   # 573 passed (565 baseline + 8)
```

## License

MIT — same as Koa.
