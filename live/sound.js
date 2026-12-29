// What the park sounds like from where you are looking. Two sounds with a volume each: the street (air, cars, birds, rain) and the restaurant (talk, plates, glasses). Music has a third and comes from music.js.
// Everything follows the picture: a car is heard where it is seen, the tables are as loud as they are full, and leaning in brings a place closer. The sounds themselves are made in noises.js.
import { dice } from './people.js'
import { walkers, diners } from './hours.js'
// how strong each slider makes its sound. The music is set so that its first setting, 30%, sits just under a quiet street
const strength = (which, v) => which === 'music' ? 1.6 * v ** 1.15 : 1.6 * v * v
export const KINDS = ['air', 'talk-a', 'talk-b', 'clinks', 'room', 'rain-a', 'rain-b', 'sparrows', 'robins', 'crickets']
const roll = dice('sound'), clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ramp = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k) }, mix = (a, b, k) => a + (b - a) * k, TABLES = [21.2, 9.2, 1], CARS = 5
export class Sound {
  // ctx: where to play. season: summer, autumn or winter. shift: where to begin in the endless list of chances
  constructor(ctx, season, shift = 0) {
    this.ctx = ctx; this.season = season; this.shift = shift; this.takes = {}; this.voices = []; this.slot = {}; this.on = false; this.volume = { music: .3, street: .7, tables: .7 }
    const G = (v, to) => { const g = ctx.createGain(); g.gain.value = v; g.connect(to); return g }, F = (type, f, to, q = .5) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.connect(to); return b }; Object.assign(this, { G, F })
    const soft = ctx.createDynamicsCompressor(); soft.threshold.value = -16; soft.knee.value = 12; soft.ratio.value = 6; soft.attack.value = .01; soft.release.value = .4; soft.connect(ctx.destination); this.master = G(0, soft); this.music = G(0, this.master)
    // the street, muffled by snow; the tables, muffled when everybody sits indoors
    this.street = G(this.volume.street, this.master); this.hush = F('lowpass', 16000, this.street); this.tables = G(this.volume.tables, this.master); this.wall = F('lowpass', 7000, this.tables); this.room = ctx.createConvolver(); this.wet = G(.5, this.room); this.room.connect(this.wall); this.echo = ctx.createConvolver(); this.farRoom = G(.3, this.echo); this.echo.connect(this.hush)
  }
  /** a sound has arrived from the makers */
  add({ kind, rate, loop, takes }) {
    const { ctx, G, F } = this, bufs = takes.map((t) => { const b = ctx.createBuffer(t.length, t[0].length, rate); t.forEach((x, i) => b.copyToChannel(x, i)); return b }); this.takes[kind] = bufs; if (kind === 'room') { this.room.buffer = this.echo.buffer = bufs[0]; return } if (!loop) return
    const play = (to, speed = 1, from = 0) => { const s = ctx.createBufferSource(); s.buffer = bufs[0]; s.loop = true; s.playbackRate.value = speed; s.connect(to); s.start(ctx.currentTime, from % bufs[0].duration); return s }
    if (kind === 'air') { // the far city as a low hum, nearer streets above it, wind in the leaves, and the tires of whatever drives by
      this.hum = G(0, this.hush); play(F('lowpass', 150, this.hum), .5); this.murmur = G(0, this.hush); const band = F('bandpass', 420, this.murmur, .6); play(band, .83, 5); this.leaves = G(0, this.hush); this.leafy = F('bandpass', 3000, this.leaves, .5); play(this.leafy, 1, 9)
      for (let i = 0; i < CARS; i++) { const pan = ctx.createStereoPanner(), g = G(0, pan), low = F('lowpass', 190, G(1.6, g)), tires = F('bandpass', 900, G(.8, g), .55), hiss = G(0, g), spray = F('highpass', 2400, hiss); pan.connect(this.hush); play(low, .71 + .05 * i, i * 3.1); play(tires, 1 + .04 * i, i * 2.3 + 1); play(spray, 1.1 + .03 * i, i * 1.7); this.voices.push({ id: null, g, pan, tires, hiss, level: 0 }) } }
    if (kind.startsWith('talk')) { const g = this[kind] = G(0, this.wall), body = F('highpass', 170, g); play(body, kind === 'talk-a' ? 1 : .985, 3); g.connect(this.wet) }
    if (kind.startsWith('rain')) { const g = this[kind] = G(0, this.hush); play(F('highpass', 520, g), kind === 'rain-a' ? 1 : .94) }
    if (kind === 'crickets') { this.crickets = G(0, this.hush); play(this.crickets) }
  }
  /** turn everything on or off, over a moment */
  play(on) { this.on = on; const { master, ctx } = this, now = ctx.currentTime; master.gain.cancelScheduledValues(now); master.gain.setTargetAtTime(on ? 1 : 0, now, on ? .7 : .18) }
  /** which: music, street or tables; v: 0 to 1 as on the slider */
  loud(which, v) { this.volume[which] = v; this[which].gain.setTargetAtTime(strength(which, v), this.ctx.currentTime, .06) }
  #to(param, v, soft = .5) { if (param) param.setTargetAtTime(v, this.ctx.currentTime, soft) }
  // one short sound: which take, how loud, where, how fast, straight into the street or among the tables
  #once(kind, take, at, gain, pan, speed, to, echo) { const { ctx } = this, b = this.takes[kind]?.[take]; if (!b || gain < .0004) return; const s = ctx.createBufferSource(), g = ctx.createGain(), p = ctx.createStereoPanner(); s.buffer = b; s.playbackRate.value = speed; g.gain.value = gain; p.pan.value = clamp(pan, -1, 1); s.connect(g).connect(p).connect(to); if (echo) p.connect(echo); s.start(at); s.onended = () => p.disconnect() }
  // chances come in slots of time, so that a sound never depends on how often we are asked
  #each(name, long, f) { const now = this.ctx.currentTime, n = Math.floor((now + .4) / long); if (this.slot[name] === undefined) this.slot[name] = n; for (let k = Math.max(this.slot[name] + 1, n - 3); k <= n; k++) f(k + this.shift, Math.max(now, (k + roll(name, k + this.shift, 'at')) * long)); this.slot[name] = Math.max(this.slot[name], n) }
  /** hour of the day; view { cx, cy, h, w } ; cars [{ id, x, y, v }] ; D the light and weather of the moment; place: from the park to the picture; quick: the clock is running fast */
  tick({ hour, view, cars, D, place, quick }) {
    const now = this.ctx.currentTime, soft = quick ? 1.2 : .5, winter = this.season === 'winter', white = winter ? 1 : 0, rain = D.rain ?? 0, close = clamp(1 - Math.log(Math.max(.07, view.h)) / Math.log(.07)), near = 1 - close, city = clamp(.14 + .8 * walkers(hour)), dark = clamp(D.lamps ?? 0)
    this.#to(this.hush.frequency, mix(15000, 2600, white), soft)
    // the air: always there, always moving a little; at three in the morning hardly more than a breath
    const gust = .55 + .45 * Math.sin(now * .083 + 2 * Math.sin(now * .031)) * Math.sin(now * .047 + 1); this.#to(this.hum?.gain, .19 * (.35 + .65 * city) * mix(1, .8, white) * mix(.75, 1, near) * (.9 + .1 * gust), soft); this.#to(this.murmur?.gain, .075 * city * mix(1, .55, white) * (.8 + .2 * gust), soft)
    this.#to(this.leaves?.gain, (winter ? .012 : this.season === 'autumn' ? .034 : .024) * gust * gust * mix(1.25, .8, near), 1); this.#to(this.leafy?.frequency, 2300 + 1500 * gust, 1)
    this.#to(this['rain-a']?.gain, .19 * rain ** .8 * mix(1.25, .8, near), soft); this.#to(this['rain-b']?.gain, .15 * rain ** 1.4 * mix(1.35, .7, near), soft)
    const warm = this.season === 'summer' ? 1 : this.season === 'autumn' ? .22 : 0; this.#to(this.crickets?.gain, .075 * warm * ramp(21.2, 22.4, hour < 6 ? hour + 24 : hour) * (1 - ramp(28.2, 29.6, hour < 6 ? hour + 24 : hour)) * (1 - ramp(.02, .15, rain)) * mix(1.2, .5, near), soft)
    // cars: the ones nearest to where we look get a voice; a voice changes hands only once it has faded
    if (this.voices.length) { const heard = (c) => { const [x, y] = place([c.x, c.y, .5]), d = Math.hypot(x - view.cx, y - view.cy, .62 * view.h + .05); return { c, pan: clamp((x - view.cx) / Math.max(.3, view.w) * 1.3, -.85, .85), g: (.16 + .84 / (1 + (d / .24) ** 2)) * clamp(.1 + c.v / 7, .1, 1.1) * mix(1, .6, white) } }, list = quick ? [] : cars.map(heard).sort((a, b) => b.g - a.g).slice(0, CARS), free = new Map(list.map((o) => [o.c.id, o]))
      for (const v of this.voices) { const o = free.get(v.id); if (o) { free.delete(v.id); v.level = o.g; this.#to(v.g.gain, o.g * .3, .22); this.#to(v.pan.pan, o.pan, .22); this.#to(v.tires.frequency, 560 + 75 * o.c.v, .3); this.#to(v.hiss.gain, 1.5 * (D.wet ?? 0) * clamp(o.c.v / 6), .3) } else if (v.id !== null) { this.#to(v.g.gain, 0, .35); v.gone ??= now; if (now - v.gone > 2.2) { v.id = null; v.gone = undefined } } }
      for (const [id, o] of free) { const v = this.voices.find((q) => q.id === null); if (!v) break; v.id = id; v.gone = undefined; v.pan.pan.setValueAtTime(o.pan, now) } }
    // the tables: how many are out, how near we are, and whether they are out at all
    const at = place(TABLES), d = Math.hypot(at[0] - view.cx, at[1] - view.cy, .7 * view.h), by = .07 + .93 / (1 + (d / .15) ** 2), indoors = winter ? 1 : ramp(.04, .2, rain), open = hour > 11.4 && hour < 15.6 || hour > 16.8 || hour < .4, full = open ? clamp(diners(hour) / 1.02) : 0, pan = clamp((at[0] - view.cx) / Math.max(.3, view.w), -.6, .6)
    this.#to(this.wall.frequency, mix(6500, 620, indoors) * mix(.62, 1, by), soft); const talk = by * Math.sqrt(full) * mix(1, .5, indoors); this.#to(this['talk-a']?.gain, .62 * talk, soft); this.#to(this['talk-b']?.gain, .58 * talk * ramp(.3, .8, full), soft); this.#to(this.wet.gain, mix(.34, .75, near), soft)
    if (this.on && !quick) { this.#each('clink', .55, (k, when) => { if (roll('clink', k) < .5 * full) this.#once('clinks', Math.floor(roll('clink', k, 'which') * 16), when, .4 * by * mix(1, .4, indoors) * (.25 + .75 * roll('clink', k, 'loud') ** 2), pan + roll('clink', k, 'pan') - .5, .85 + .35 * roll('clink', k, 'speed'), this.wall, this.wet) })
      // birds: sparrows while it is light, robins around sunrise and sunset; fewer in the cold, none in the rain
      const light = 1 - ramp(.05, .6, dark), some = { summer: .5, autumn: .3, winter: .1 }[this.season] * light * (1 - ramp(.02, .2, rain)) * (1 - .7 * (D.snow ?? 0)), early = this.season === 'summer' ? Math.max(ramp(4.7, 5.3, hour) * (1 - ramp(7.5, 9, hour)), ramp(19.6, 20.4, hour) * (1 - ramp(21.2, 21.6, hour))) : 0
      this.#each('sparrow', .9, (k, when) => { if (roll('sparrow', k) < some * (.35 + .65 * roll('flock', Math.floor(k / 9)))) this.#once('sparrows', Math.floor(roll('sparrow', k, 'which') * 12), when, .1 * mix(1, .5, near) * (.2 + .8 * roll('sparrow', k, 'loud') ** 2), 1.7 * roll('sparrow', k, 'pan') - .85, .88 + .24 * roll('sparrow', k, 'speed'), this.hush, this.farRoom) })
      this.#each('robin', 2.6, (k, when) => { if (roll('robin', k) < .75 * early * (1 - ramp(.02, .2, rain))) this.#once('robins', Math.floor(roll('robin', k, 'which') * 7), when, .1 * (.3 + .7 * roll('robin', k, 'loud')), 1.4 * roll('robin', Math.floor(k / 6), 'pan') - .7, .92 + .16 * roll('robin', k, 'speed'), this.hush, this.farRoom) }) }
  }
}
