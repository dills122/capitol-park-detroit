import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fromKey } from './clock.js'
import { parkScene } from './park-sound.js'
import { preferences } from './listen.js'
import { titles, playlists, effects } from './music.js'
import { soundFrame } from './kit/page/sound/adaptive.js'

const aspect = 16 / 9
const stage = {
  P: { eye: [52, -60, 43] }, D: { dark: 0, wet: 0, snow: 0, rain: 0 },
  whereabouts: ([x, y]) => [x * aspect / 100, y / 100],
}
const walkers = Array.from({ length: 12 }, (_, id) => ({ id, x: 48 + id, y: 45, v: 1.3, k: 1 }))
const tables = Array.from({ length: 6 }, (_, i) => ({ seat: { x: 66 + i, y: 61, i }, opacity: 1 }))
const car = { id: 'n1', x: 42, y: 32, v: 7, d: 0, brake: 0, kind: 'sedan' }
const base = {
  stage, aspect, view: { x: 0, y: 0, w: aspect, h: 1 },
  all: fromKey('2026-07-15') + 12.5, seconds: 100, moving: true, speed: 1,
  season: 'summer', walkers, groups: [], tables, cars: [car],
}
const sound = (patch, follow = true) => soundFrame(parkScene({ ...base, ...patch }, follow))

test('groups, guests taking their seats, and walkers come from the current frame', () => {
  const rush = sound({})
  assert.equal(rush.activity.walkers, 12)
  assert.equal(rush.activity.diners, 6)
  assert.ok(rush.activity.crowd > .8 && rush.activity.crowd < 1)
  assert.equal(rush.activity.dining, 1)
  const quiet = sound({ walkers: walkers.slice(0, 2), groups: [{ ...walkers[2], v: 0 }], tables: [{...tables[0], opacity: .5}] })
  assert.equal(quiet.activity.walkers, 3)
  assert.equal(quiet.activity.murmur, 0)
  assert.equal(quiet.activity.diners, .5)
  assert.equal(quiet.activity.dining, 0)
})

test('only moving trips in the crop can pass the listener', () => {
  const s = sound({ cars: [car, car, {...car, id: 'brake', brake: 1}, {...car, id: 'red', v: 0},
    {...car, id: 'parked', parked: true}, {...car, id: 'outside', x: -12}] })
  assert.equal(s.activity.movingCars, 1)
  assert.ok(s.cars[0].eta > 0 && s.cars[0].eta < 2)
  const paused = sound({ moving: false })
  assert.equal(paused.activity.traffic, 0)
  assert.equal(paused.events.length, 0)
})

test('looking away clears the crowd and road, fixed mode keeps the whole window', () => {
  const crop = { view: { x: 0, y: 0, w: .1 * aspect, h: .1 } }
  const z = sound(crop), fixed = sound(crop, false)
  assert.equal(z.activity.walkers + z.activity.diners + z.activity.movingCars, 0)
  assert.equal(fixed.zoom, 0)
  assert.deepEqual(fixed.activity, sound({}).activity)
})

test('winter footsteps, weather and the night clock follow the scene', () => {
  const s = sound({ season: 'winter', all: fromKey('2026-01-15') + 2, stage: { ...stage, D: { ...stage.D, snow: .9, dark: 1 } } })
  assert.ok(s.night && s.winter && !s.day)
  assert.equal(s.snow, .9)
  assert.equal(s.events[0].key, 'crunch')
  assert.equal(sound({}).events[0].key, 'heel')
})

test('upgrade old defaults, preserve deliberate changes and tolerate unavailable storage', () => {
  const get = old => preferences({ getItem: k => k === 'capitol-park-volumes' ? JSON.stringify(old) : null })
  assert.deepEqual(get({music: .1, street: .3, tables: .3}), {})
  assert.deepEqual(get({music: .45, street: 0, tables: .25}), {music: 45, street: 0, tables: 25})
  assert.deepEqual(preferences({getItem() { throw Error('storage disabled') }}), {})
})

test('all eight programme choices and the effects ship intact with the painting', () => {
  const read = name => readFileSync(new URL(name, import.meta.url))
  const digest = name => createHash('sha256').update(read(name)).digest('hex')
  const { samples } = JSON.parse(read('Sources.json'))
  assert.deepEqual(new Set(Object.values(playlists).flat()), new Set(Object.keys(titles)))
  for (const key of [...effects, ...Object.keys(titles).filter(k => !['stone','eleven'].includes(k))])
    assert.equal(digest('audio/' + key + '.mp3'), samples[key].sha256, key)
  for (const name of ['warm-stone','after-eleven']) assert.ok(read('music/' + name + '.mp3').length > 0)
  for (const name of ['sound', 'overlay']) {
    const {files} = JSON.parse(read('kit/' + name + '.json'))
    for (const [path, sha] of Object.entries(files)) assert.equal(digest('kit/' + path), sha, path)
  }
})
