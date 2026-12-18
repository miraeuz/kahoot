import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
import { createHash } from 'node:crypto'

test('QR matrix preserves leading zeros and changes with the room PIN', () => {
  const context = {}
  runInNewContext(readFileSync(new URL('../public/vendor/room-qr.js', import.meta.url), 'utf8'), context)
  const encode = pin => context.roomQR('https://mirae-arena.onrender.com/#join=' + pin)
  const matrix = encode('012345')
  // Fixture decoded from a Chromium screenshot with ZBar.
  assert.equal(createHash('sha256').update(JSON.stringify(matrix)).digest('hex'),
    '70c3385348cb1a264bf12f9946fa508fe03681cc4fb2344b0e0f7fbc5bebe50b')
  assert.notDeepEqual(matrix, encode('012346'))
})
