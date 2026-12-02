/** Evaluate semver.satisfies() for a list of [version, range] pairs. */
const fs = require('node:fs')
const semver = require('../../../index.js')

const file = process.argv[2]
if (!file) {
  console.error('usage: dump_semver.cjs <pairs.json>')
  process.exit(1)
}

const pairs = JSON.parse(fs.readFileSync(file, 'utf8'))
const results = pairs.map(([version, range]) => {
  try {
    return { version, range, ok: true, value: semver.satisfies(version, range) }
  } catch (error) {
    return { version, range, ok: false, error: String(error) }
  }
})

console.log(JSON.stringify(results))
