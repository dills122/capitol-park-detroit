import * as T from 'three'
import { Stage, ASPECT } from './stage.js'
import { puss } from './puss.js'
import { Fur } from './fur.js'
import { Bodies, Cars } from './figures.js'
import { Cast } from './cast.js'
import { Traffic } from './traffic.js'
import { Day, sun } from './day.js'
import { Shade } from './shade.js'
import { Regulars, STILL } from './regulars.js'
import { SEASONS, weather } from './season.js'
import { rainFrom } from './hours.js'
import { dayOf, real } from './clock.js'
import { framed } from './view.js'
import { open } from './controls.js'
import { unpack } from './shapes.js'
import { veil } from './veil.js'
import { q, still, clock, first, time, hung } from './start.js'
const $ = (s) => document.querySelector(s), load = (f) => fetch('data/' + f).then((r) => { if (!r.ok) throw new Error(f + ' is missing'); return r.arrayBuffer() })
// whatever is sure to be wanted is asked for at once, long before its turn comes; whoever needs it then finds it here
const soon = new Map(), ahead = (files) => Promise.allSettled(files.map((f) => { const p = load(f); p.catch(() => {}); soon.set(f, p); return p })), RAW = (f) => { const p = soon.get(f) ?? load(f); soon.delete(f); return p }, J = (f) => RAW(f).then((b) => JSON.parse(new TextDecoder().decode(b)))
// the big lists of numbers travel squeezed; an old browser that cannot open them gets the plain ones
const BIN = async (f) => { try { const b = await RAW(f + '.gz'), [x, y] = new Uint8Array(b, 0, 2); return x === 0x1f && y === 0x8b ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b } catch { return RAW(f) } }
await hung
try {
  let sky = first.sky; const season = SEASONS[time], own = (f) => season.own.includes(f) ? `${time}/${f}` : f, name = q.get('plate') ?? time + '-view', rain = time === 'winter' ? null : (h) => weather(time, still && h > STILL - 6 && h < STILL + 44 ? h - STILL : h, sky).rain, canvas = $('canvas'), gl = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: still, powerPreference: 'high-performance' }); gl.outputColorSpace = T.LinearSRGBColorSpace; gl.toneMapping = T.NoToneMapping; gl.setPixelRatio(1); gl.sortObjects = false /* everything is drawn one by one, in the order asked for */
  const JSONS = ['routes.json', own('ways.json'), 'place.json', 'light.json', 'cars.json', 'sky.json', own('shade.json')], BINS = ['cars.bin', 'sky.bin', own('shapes.bin'), own('shade-trees.bin')], LIGHT = ['a', 'b', 's0', 's1', 's2', 's3', 's4', 's5'].map((k) => own(`light-${k}.bin`))
  const sent = ahead([name + '/plate.json', ...JSONS, ...Stage.files(name), ...BINS.map((f) => f + '.gz')])
  const stage = new Stage(gl, { ...await J(name + '/plate.json'), name, wet: season.wet }, RAW); stage.instant = still; stage.ahead()
  const [cb, sb, walls, tt] = BINS.map(BIN), picture = Promise.all([walls.then(unpack), tt, stage.ready()]); picture.catch(() => {}) // the large files. In the meantime everything else is put together
  const [routes, ways, place, lh, ch, sh, th] = await Promise.all(JSONS.map(J))
  const bodies = new Bodies(stage.G), fur = new Fur(stage.G), cars = new Cars(stage.G, ch, await cb), cast = new Cast({ routes, place, season: { ...season, trees: Object.entries(th.put).filter(([k]) => k.endsWith('leaf')).flatMap(([, m]) => m.map((q) => [q[9], q[10]])).filter(([x, y]) => Math.hypot(x + 5, y - 10) < 75) }, grid: lh }), day = new Day(sh, await sb, place.rooms), traffic = new Traffic(), lamps = [1.15, .9, .5], regulars = cast.regulars = new Regulars(cast, Object.assign(ways, rain && { rain }), new Bodies(stage.G, 90, 18))
  // a step says how fine and how large to paint (pace.js); the tools, and an address with `fine` in it, choose for themselves
  const touch = matchMedia('(pointer:coarse)').matches, resize = (w, h, step) => { const { fine, k, sun } = q.has('fine') || still ? { fine: +(q.get('fine') ?? 5), k: still ? 1 : Math.min(devicePixelRatio, 1440 / h) } : step; gl.setSize(Math.round(w * k) & ~1, Math.round(h * k) & ~1, false); stage.size(canvas.width, canvas.height, { fine, sun: sun && Math.min(sun, touch ? 2048 : 4096) }) }
  // the light for one moment. Hours are Detroit's and count on from day to day, so that nothing starts over at midnight. The sun is moved in steps of a few seconds, far too small to see
  rainFrom(rain); if (rain) cast.rain = rain
  // The sun stands where it really stands over Detroit on that date; for the tools, which only give an hour, on one fixed day of the season
  let gap = 0, gapOf = null; const sunlit = (all) => { const d = dayOf(all); if (d !== gapOf) { gapOf = d; gap = real(d + 12) - (d + 12) * 36e5 } return all * 36e5 + gap }
  let shown = null; const moment = (all) => { if (shown != null && Math.abs(all - shown) < 1e-4) return; shown = all; regulars.read(all); day.kept = regulars.kept; const hour = ((all % 24) + 24) % 24; const ms = all < 1000 ? season.day + (hour < 4 ? hour + 24 : hour) * 36e5 : sunlit(all), D = day.at(ms, hour, weather(time, all, sky)), s = sun(Math.floor(ms / 4000) * 4000), c = Math.cos(s.el * Math.PI / 180); stage.sunDir = [Math.sin(s.az * Math.PI / 180) * c, Math.cos(s.az * Math.PI / 180) * c, Math.sin(s.el * Math.PI / 180)]; stage.moment(D, (all % 1536) * .5); cast.wet = D.wet; cast.under(D.lamps, D.sky.flat().reduce((a, b) => a + b) / 12) }
  // The light that people and cars stand in is the largest part of what has to come, and the picture itself can do without. So it opens without them, and they fade in as soon as they can
  let here = false, due = false, opened = null
  let run = 1; function draw(t, view, painted = true, crowd = true, hour = 21.4667) { crowd &&= here; moment(hour); cast.rate = run; cast.hourAt = traffic.hourAt = run > 60 ? () => hour : (u) => hour + (u - t) * run / 3600; stage.look(view); stage.marks.n = 0; stage.inside = null; bodies.begin(); let list = []; if (crowd) { cast.signals(t, bodies, place.signals); cast.frame(t, bodies, stage); stage.fade = 1; const at = cat.draw(fur, hour, t, bodies.met); if (at) regulars.places.cat = [at.x, at.y, at.z + .15]; if (at && at.z < .1) stage.shadow(at.x, at.y, at.x, at.y, .3, .3, [.6, .58, .55]); stage.inside = regulars.indoors(stage.D); list = traffic.at(t); for (const c of list) { const f = [Math.cos(c.d), Math.sin(c.d)], at = (a) => [c.x + f[0] * a, c.y + f[1] * a]; stage.shadow(...at(-1.6), ...at(1.6), 1.05, 1.05, [.8, .78, .72], 2); stage.beam(...at(1.6), ...at(17), .8, 2.7, lamps.map((v) => v * stage.D.lamps * (1 + .8 * stage.D.wet))); if (stage.D.wet > .02) stage.beam(...at(-1.9), ...at(-7), .5, .8, [1.5, .1, .05].map((v) => v * stage.D.lamps * stage.D.wet)) } } stage.draw(t % 7200, crowd ? [...cars.place(list), bodies.end(), ...fur.end(stage)] : [], painted); if (window.ready && !still) opened ??= performance.now(); if (due) { veil(canvas); due = false; here = true } return list }
  await regulars.wake(first.all ?? clock.all, () => new Promise((r) => setTimeout(r)))
  const [shapes, trees] = await picture; stage.shader = new Shade(gl, { ...shapes, trees: new Uint16Array(trees), head: th }, matchMedia('(pointer:coarse)').matches ? 2048 : 4096)
  const setSky = (to) => { sky = to; regulars.cat?.forget(); regulars.world = regulars.last = cast.diners = shown = null; cast.visitors?.forget() }, middle = { cx: ASPECT / 2, cy: .5, h: 1 }; if (still) resize(+(q.get('w') ?? 2560), +(q.get('h') ?? 1440))
  const cat = regulars.cat = puss(() => sky); window.api = { cat, draw: (t, v = {}, p, c, hour) => draw(t, framed({ ...middle, ...v }, canvas.width / canvas.height), p, c, hour), stage, day, cast, regulars, traffic, gl, bodies, rate: (r) => { run = r } }
  const nap = (ms) => new Promise((r) => setTimeout(r, ms)); let page = null; const people = async () => {
    await sent /* what the picture itself needs goes first */; const parts = (await Promise.all(LIGHT.map(BIN))).map((b) => new Uint16Array(b)); stage.light(parts, lh); cast.lit({ sky: parts[0], lamps: parts[1] }); shown = null; if (still) { here = true; return }
    // while they get ready and walk in, a late picture says nothing about the computer
    page.during((async () => { await stage.warm([stage.mixGrid, ...[bodies, regulars.room, { mesh: cars.place([{ kind: 'suv', x: 0, y: 0, d: 0, color: '#000' }])[0] }].flatMap(({ mesh }) => [mesh, mesh.twin])]); if (!window.ready || performance.now() - (opened ?? 1e12) < 250) { here = true; return }
      await nap(opened + 1700 - performance.now()); due = true; page.wake(); await nap(2500) })()).catch((e) => { here = true; console.warn(String(e)) }) }
  const come = async (wait = 5000) => { try { await people() } catch (e) { if (still) throw e; console.warn(String(e)); await nap(wait); return come(Math.min(12e4, wait * 2)) } }
  if (still) { await come(); window.ready = true } else { page = open({ q, clock, first, season: time, canvas, stage, cast, regulars, resize, setSky, draw: (t, view, all, rate) => { run = rate; return draw(t, view, true, true, all) },
    // everything the first picture is made with, and after that whatever anybody might come by in
    prepare: (t, view, all) => stage.warm(stage.needs(() => draw(t, view, true, true, all))), rest: () => stage.warm() }); come() }
} catch (e) { window.failed = e.stack ?? String(e); document.body.classList.add('failed'); throw e }
