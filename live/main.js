import * as T from 'three'
import { Stage, ASPECT } from './stage.js'
import { Bodies, Cars } from './figures.js'
import { Cast } from './cast.js'
import { Traffic } from './traffic.js'
import { Day, sun } from './day.js'
import { Shade } from './shade.js'
import { Regulars, STILL } from './regulars.js'
import { SEASONS, seasonOn, weather } from './season.js'
import { rainFrom } from './hours.js'
import { Clock, dayOf, real } from './clock.js'
import { framed } from './view.js'
import { open, wanted } from './controls.js'
// what somebody asks for: a note left by the page itself on its way to another season, or the address. No note and a bare address: live
const q = window.asked ?? new URLSearchParams(location.search), clock = new Clock(), $ = (s) => document.querySelector(s), J = (f) => fetch('data/' + f).then((r) => r.json()), RAW = (f) => fetch('data/' + f).then((r) => { if (!r.ok) throw new Error(f + ' is missing'); return r.arrayBuffer() })
// the big lists of numbers travel squeezed; an old browser that cannot open them gets the plain ones
const BIN = async (f) => { try { const b = await RAW(f + '.gz'), [x, y] = new Uint8Array(b, 0, 2); return x === 0x1f && y === 0x8b ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b } catch { return RAW(f) } }
try {
  const still = q.has('still'), first = wanted(q, clock.all); let sky = first.sky; const time = still && SEASONS[q.get('season')] ? q.get('season') : seasonOn(first.all ?? clock.all), season = SEASONS[time], own = (f) => season.own.includes(f) ? `${time}/${f}` : f, name = q.get('plate') ?? time + '-view', rain = time === 'winter' ? null : (h) => weather(time, still && h > STILL - 6 && h < STILL + 44 ? h - STILL : h, sky).rain, canvas = $('canvas'), gl = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: still, powerPreference: 'high-performance' }); gl.outputColorSpace = T.LinearSRGBColorSpace; gl.toneMapping = T.NoToneMapping; gl.setPixelRatio(1)
  const [plate, routes, ways, place, lh, ch, cb, sh, sb, th, tv, ti, tt, ...lb] = await Promise.all([J(name + '/plate.json'), J('routes.json'), J(own('ways.json')), J('place.json'), J('light.json'), J('cars.json'), BIN('cars.bin'), J('sky.json'), BIN('sky.bin'), J(own('shade.json')), ...['shade-v.bin', 'shade-i.bin', 'shade-trees.bin', ...['a', 'b', 's0', 's1', 's2', 's3', 's4', 's5'].map((k) => `light-${k}.bin`)].map((f) => BIN(own(f)))])
  const stage = new Stage(gl, { ...plate, name, wet: season.wet }, 'data/'); stage.instant = still; await stage.ready(); const parts = lb.map((b) => new Uint16Array(b)); stage.light(parts, lh); stage.shader = new Shade(gl, { v: new Float32Array(tv), i: new Uint32Array(ti), trees: new Uint16Array(tt), head: th }, matchMedia('(pointer:coarse)').matches ? 2048 : 4096)
  const bodies = new Bodies(stage.G), cars = new Cars(stage.G, ch, cb), cast = new Cast({ routes, place, season: { ...season, trees: Object.entries(th.put).filter(([k]) => k.endsWith('leaf')).flatMap(([, m]) => m.map((q) => [q[9], q[10]])).filter(([x, y]) => Math.hypot(x + 5, y - 10) < 75) }, grid: { ...lh, sky: parts[0], lamps: parts[1] } }), day = new Day(sh, sb, place.rooms), traffic = new Traffic(), lamps = [1.15, .9, .5], regulars = cast.regulars = new Regulars(cast, Object.assign(ways, rain && { rain }), new Bodies(stage.G, 90, 18))
  // finest brush and full size to begin with
  const STEPS = [[5, 1440], [4, 1440], [4, 1080], [3, 900]], resize = (w, h, step) => { const [fine, tall] = q.has('fine') || still ? [+(q.get('fine') ?? 5), 1440] : STEPS[step], k = still ? 1 : Math.min(devicePixelRatio, tall / h); gl.setSize(Math.round(w * k) & ~1, Math.round(h * k) & ~1, false); stage.size(canvas.width, canvas.height, { fine }) }
  // the light for one moment. Hours are Detroit's and count on from day to day, so that nothing starts over at midnight. The sun is moved in steps of a few seconds, far too small to see
  rainFrom(rain); if (rain) cast.rain = rain
  // The sun stands where it really stands over Detroit on that date; for the tools, which only give an hour, on one fixed day of the season
  let gap = 0, gapOf = null; const sunlit = (all) => { const d = dayOf(all); if (d !== gapOf) { gapOf = d; gap = real(d + 12) - (d + 12) * 36e5 } return all * 36e5 + gap }
  let shown = null; const moment = (all) => { if (shown != null && Math.abs(all - shown) < 1e-4) return; shown = all; regulars.read(all); day.kept = regulars.kept; const hour = ((all % 24) + 24) % 24; const ms = all < 1000 ? season.day + (hour < 4 ? hour + 24 : hour) * 36e5 : sunlit(all), D = day.at(ms, hour, weather(time, all, sky)), s = sun(Math.floor(ms / 4000) * 4000), c = Math.cos(s.el * Math.PI / 180); stage.sunDir = [Math.sin(s.az * Math.PI / 180) * c, Math.cos(s.az * Math.PI / 180) * c, Math.sin(s.el * Math.PI / 180)]; stage.moment(D, (all % 1536) * .5); cast.wet = D.wet; cast.under(D.lamps, D.sky.flat().reduce((a, b) => a + b) / 12) }
  let run = 1; function draw(t, view, painted = true, crowd = true, hour = 21.4667) { moment(hour); cast.rate = run; cast.hourAt = traffic.hourAt = still || run > 60 ? () => hour : (u) => hour + (u - t) * run / 3600; stage.look(view); stage.marks.n = 0; stage.inside = null; bodies.begin(); let list = []; if (crowd) { cast.signals(t, bodies, place.signals); cast.frame(t, bodies, stage); stage.inside = regulars.indoors(stage.D); list = traffic.at(t); for (const c of list) { const f = [Math.cos(c.d), Math.sin(c.d)], at = (a) => [c.x + f[0] * a, c.y + f[1] * a]; stage.shadow(...at(-1.6), ...at(1.6), 1.05, 1.05, [.8, .78, .72], 2); stage.beam(...at(1.6), ...at(17), .8, 2.7, lamps.map((v) => v * stage.D.lamps * (1 + .8 * stage.D.wet))); if (stage.D.wet > .02) stage.beam(...at(-1.9), ...at(-7), .5, .8, [1.5, .1, .05].map((v) => v * stage.D.lamps * stage.D.wet)) } } stage.draw(t % 7200, crowd ? [...cars.place(list), bodies.end()] : [], painted); return list }
  const setSky = (to) => { sky = to; regulars.world = regulars.last = cast.diners = shown = null }, middle = { cx: ASPECT / 2, cy: .5, h: 1 }; if (still) resize(+(q.get('w') ?? 2560), +(q.get('h') ?? 1440))
  window.api = { draw: (t, v = {}, p, c, hour) => draw(t, framed({ ...middle, ...v }, canvas.width / canvas.height), p, c, hour), stage, day, cast, regulars, traffic, gl, bodies, rate: (r) => { run = r } }
  if (still) window.ready = true; else open({ q, clock, first, season: time, canvas, stage, cast, regulars, resize, STEPS, setSky, draw: (t, view, all, rate) => { run = rate; return draw(t, view, true, true, all) } })
} catch (e) { window.failed = e.stack ?? String(e); document.body.classList.add('failed'); throw e }
