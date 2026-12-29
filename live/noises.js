// The raw sounds of the park, made from numbers alone: nothing here was recorded or borrowed. Runs beside the page as a worker, so the picture never waits for it.
// make(kind) gives { rate, loop, takes: [[left, right?], ...] }. The long ones are loops whose ends are folded into their beginnings.
const TAU = Math.PI * 2
const chance = (seed) => { let s = seed >>> 0; return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
const mix = (a, b, k) => a + (b - a) * k, ease = (k) => k * k * (3 - 2 * k), clamp = (v) => Math.max(0, Math.min(1, v))
/** lay the end of a recording over its start, so that it can go round without a seam */
const fold = (x, n) => { const over = x.length - n; for (let i = 0; i < over; i++) { const k = i / over; x[i] = x[i] * Math.sin(k * Math.PI / 2) + x[n + i] * Math.cos(k * Math.PI / 2) } return x.slice(0, n) }
/** make the loudness of a recording what we ask for: its average, not its peak */
const level = (xs, rms) => { let s = 0, n = 0; for (const x of xs) for (const v of x) { s += v * v; n++ } const k = rms / Math.sqrt(s / n || 1); for (const x of xs) for (let i = 0; i < x.length; i++) x[i] *= k; return xs }
/** a resonance that can be moved while it sounds */
class Ring { a = 0; b = 0; g = 0; y1 = 0; y2 = 0; set(f, w, rate) { const r = Math.exp(-Math.PI * w / rate); this.a = 2 * r * Math.cos(TAU * f / rate); this.b = -r * r; this.g = (1 - r) * Math.sqrt(1 - 2 * r * Math.cos(2 * TAU * f / rate) + r * r) } go(x) { const y = this.g * x + this.a * this.y1 + this.b * this.y2; this.y2 = this.y1; return this.y1 = y } }
// pink: every octave as loud as the next
const pink = (r, n) => { const x = new Float32Array(n); let a = 0, b = 0, c = 0, d = 0, e = 0, f = 0, g = 0; for (let i = 0; i < n; i++) { const w = r() * 2 - 1; a = .99886 * a + w * .0555179; b = .99332 * b + w * .0750759; c = .969 * c + w * .153852; d = .8665 * d + w * .3104856; e = .55 * e + w * .5329522; f = -.7616 * f - w * .016898; x[i] = a + b + c + d + e + f + g + w * .5362; g = w * .115926 } return x }
// people talking: vowels gliding into each other, a breath of consonants, one speaker of a pair waiting for the other. From this far off nobody can make out a word, and there are none
const VOWELS = [[730, 1090, 2440], [570, 840, 2410], [440, 1020, 2240], [300, 870, 2240], [390, 1990, 2550], [270, 2290, 3010], [530, 1840, 2480], [660, 1720, 2410], [520, 1190, 2390], [490, 1350, 1690]]
function talk(seed, rate, long, pairs) {
  const over = Math.round(2.5 * rate), n = Math.round(long * rate), N = n + over, L = new Float32Array(N), R = new Float32Array(N), r = chance(seed)
  for (let p = 0; p < pairs; p++) { const pan = r(), near = .45 + .55 * r(), who = [0, 1].map(() => { const deep = r() < .5; return { f0: deep ? 92 + 40 * r() : 165 + 60 * r(), size: deep ? 1 : 1.16, talks: .75 + .5 * r(), rough: .1 + .25 * r() } }); let t = r() * 1.5, turn = r() < .5 ? 0 : 1
    while (t < long + 2.4) { const w = who[turn], says = Math.round(3 + 13 * r() * w.talks), laugh = r() < .06; let ph = 0, v = VOWELS[Math.floor(r() * 10)], at = Math.round(t * rate), soft = 0, last = 0, br = 0; const F = [new Ring(), new Ring(), new Ring()], S = new Ring(), tilt = laugh ? 1.45 : 1.08 + .14 * r(), loud = near * (laugh ? 1.1 : .75 + .35 * r()); S.set(3600 + 1600 * r(), 1500, rate)
      for (let k = 0; k < says; k++) { const len = laugh ? .17 : (.12 + .13 * r()) * (k === says - 1 ? 1.7 : 1), m = Math.round(len * rate), to = laugh ? VOWELS[0] : VOWELS[Math.floor(r() * 10)], hit = laugh ? .5 : r() < .45 ? .25 + .5 * r() : 0, stress = laugh ? 1 - .5 * k / says : .55 + .45 * r(), bend = 1 + .12 * (r() - .5)
        for (let i = 0; i < m; i++) { const j = at + i; if (j >= N) break; const u = i / m; if (i % 48 === 0) { const g = ease(Math.min(1, u * 2.2)); for (let q = 0; q < 3; q++) F[q].set(mix(v[q], to[q], g) * w.size, [70, 100, 160][q], rate) }
          const f = w.f0 * mix(tilt, .86, (k + u) / says) * mix(1, bend, Math.sin(u * Math.PI)) * (1 + .012 * Math.sin(TAU * 5.1 * j / rate)); ph += f / rate; if (ph >= 1) ph--; const pulse = ph < .42 ? .5 - .5 * Math.cos(Math.PI * ph / .42) : ph < .58 ? Math.cos(Math.PI * (ph - .42) / .32) : 0, puff = pulse - last; last = pulse; const env = stress * (laugh ? Math.sin(Math.PI * Math.min(1, u * 1.5)) : Math.min(1, u * 7) * Math.min(1, (1 - u) * 5 + .25)); soft += (env - soft) * .01; br = r() * 2 - 1
          const x = (puff * 7 + br * w.rough * .35 * (laugh ? 2.4 : 1)) * soft, y = F[0].go(x) + 1.1 * F[1].go(x) + .8 * F[2].go(x) + (hit ? S.go(br) * hit * .22 * Math.max(0, 1 - Math.abs(u - .08) / .16) * near : 0); const o = y * loud; L[j] += o * Math.cos(pan * 1.1 + .23); R[j] += o * Math.sin(pan * 1.1 + .23) } at += m; v = to; if (r() < .12) at += Math.round((.08 + .2 * r()) * rate) }
      t = at / rate + (r() < .7 ? .15 + .7 * r() : 1.5 + 3.5 * r()); if (r() < .8) turn = 1 - turn } }
  return level([fold(L, n), fold(R, n)], .1)
}
// plates, glasses and forks: a handful of tones that do not agree with each other, dying at their own pace
function clink(r, rate) { const kind = r(), glass = kind < .3, fork = kind > .72, n = Math.round((glass ? .9 : .5) * rate), x = new Float32Array(n), f = glass ? 1900 + 1500 * r() : fork ? 3200 + 2200 * r() : 1100 + 900 * r(), ratio = glass ? [1, 2.32, 4.25, 6.6] : fork ? [1, 1.52, 2.61, 3.9] : [1, 1.47, 2.09, 2.56, 3.4], hits = fork && r() < .6 ? 2 : r() < .25 ? 2 : 1
  for (let h = 0; h < hits; h++) { const s = Math.round(h * (.05 + .09 * r()) * rate), a = h ? .5 : 1; for (const q of ratio) { const w = f * q * (1 + .03 * (r() - .5)), d = (glass ? .16 : fork ? .045 : .06) * (1 + r()) / Math.sqrt(q), g = a * (.4 + .6 * r()) / q, p = r() * TAU; for (let i = s; i < n; i++) { const u = (i - s) / rate; x[i] += g * Math.exp(-u / d) * Math.min(1, u * 1500) * Math.sin(TAU * w * u + p) } } let y = 0; for (let i = s; i < Math.min(n, s + .02 * rate); i++) { const u = (i - s) / rate; y += ((r() * 2 - 1) - y) * .6; x[i] += y * a * .5 * Math.exp(-u / .004) } }
  for (let i = 0; i < n; i++) x[i] *= Math.min(1, (n - i) / (.05 * rate)); let top = 0; for (const v of x) top = Math.max(top, Math.abs(v)); return x.map((v) => v / top * .5) }
// rain: a hush made of thousands of small drops, some near enough to hear one by one
function rain(seed, rate, long) { const r = chance(seed), n = Math.round(long * rate), N = n + rate, out = []; for (let c = 0; c < 2; c++) { const x = pink(r, N), y = new Float32Array(N); let lo = 0, hi = 0; for (let i = 0; i < N; i++) { lo += (x[i] - lo) * .055; hi += ((x[i] - lo) - hi) * .62; y[i] = hi * .09 } out.push(y) }
  const drops = long * 520; for (let d = 0; d < drops; d++) { const at = Math.floor(r() * (N - 2000)), near = r() ** 7, f = 900 + 5200 * r() ** 1.6, a = .012 + .11 * near, T = (.0012 + .005 * r() * (.4 + near)) * rate, pan = r(), m = Math.round(T * 6), p = r() * TAU; for (let i = 0; i < m; i++) { const v = a * Math.exp(-i / T) * Math.min(1, i / 6) * Math.sin(TAU * f * i / rate * (1 + .15 * i / m) + p); out[0][at + i] += v * Math.cos(pan * 1.57); out[1][at + i] += v * Math.sin(pan * 1.57) } }
  return level(out.map((x) => fold(x, n)), .1) }
// sparrows, mostly; a robin early and late
const bird = (r, rate, robin) => { const notes = []; let t = .02; if (robin) for (let k = 0, m = 3 + Math.floor(r() * 4); k < m; k++) { const a = 1900 + 1100 * r(), len = .13 + .13 * r(); notes.push([t, len, a, a * (r() < .5 ? 1.25 : .8), .5 + .5 * r(), .25]); t += len + .05 + .07 * r() } else for (let k = 0, m = 1 + Math.floor(r() * 3); k < m; k++) { const a = 3000 + 900 * r(), len = .06 + .07 * r(); notes.push([t, len, a, a * (.86 + .5 * r()), .6 + .4 * r(), 1.1]); t += len + .09 + .22 * r() }
  const x = new Float32Array(Math.round((t + .05) * rate)); for (const [s, len, a, b, g, edge] of notes) { let p = 0; const m = Math.round(len * rate), i0 = Math.round(s * rate); for (let i = 0; i < m; i++) { const u = i / m, f = mix(a, b, robin ? Math.sin(u * Math.PI) : u < .35 ? u / .35 : 1 - .5 * (u - .35)); p += f / rate; const e = Math.sin(Math.PI * Math.min(1, u * 1.02)) ** 1.4; x[i0 + i] += .3 * g * e * (Math.sin(TAU * p) + .22 * edge * Math.sin(2 * TAU * p) + .1 * edge * Math.sin(3 * TAU * p)) } } return x }
// crickets on a warm night
function crickets(seed, rate, long) { const r = chance(seed), n = Math.round(long * rate), N = n + rate, L = new Float32Array(N), R = new Float32Array(N); for (let c = 0; c < 6; c++) { const f = 4150 + 750 * r(), beat = .52 + .3 * r(), a = .25 + .75 * r() ** 2, pan = r(), pulse = .021 + .006 * r(); let t = r() * beat, sings = 6 + 20 * r(); while (t < long + .9) { for (let q = 0; q < 3; q++) { const i0 = Math.round((t + q * pulse * 1.75) * rate), m = Math.round(pulse * rate); for (let i = 0; i < m && i0 + i < N; i++) { const v = a * Math.sin(Math.PI * i / m) ** 2 * Math.sin(TAU * f * (i0 + i) / rate); L[i0 + i] += v * Math.cos(pan * 1.57); R[i0 + i] += v * Math.sin(pan * 1.57) } } t += beat * (.97 + .06 * r()); if (--sings < 0) { sings = 8 + 26 * r(); t += 1 + 4 * r() } } } return level([fold(L, n), fold(R, n)], .05) }
// the last of a sound among brick walls
const room = (rate) => { const r = chance(77), n = Math.round(1.3 * rate); return [0, 1].map(() => { const x = new Float32Array(n); let y = 0; for (let i = 0; i < n; i++) { const u = i / rate; y += ((r() * 2 - 1) - y) * (.62 * Math.exp(-u * 2.2) + .06); x[i] = y * Math.exp(-u / .27) * (1 - Math.exp(-u / .006)) } for (const [t, g] of [[.013, .5], [.021, .34], [.034, .3], [.052, .2]]) x[Math.round((t + .004 * r()) * rate)] += g; let s = 0; for (const v of x) s += v * v; return x.map((v) => v / Math.sqrt(s)) }) }
/** hz: how fast the player runs; only the echo has to match it */
export function make(kind, hz = 48000) {
  const r = chance([...kind].reduce((h, c) => Math.imul(h, 31) + c.charCodeAt(0) | 0, 7)), many = (n, f) => Array.from({ length: n }, f)
  if (kind === 'talk-a') return { rate: 22050, loop: true, takes: [talk(11, 22050, 37, 5)] }
  if (kind === 'talk-b') return { rate: 22050, loop: true, takes: [talk(29, 22050, 29, 4)] }
  if (kind === 'air') return { rate: 22050, loop: true, takes: [level([0, 1].map(() => fold(pink(r, 21 * 22050), 19 * 22050)), .1)] }
  if (kind === 'rain-a') return { rate: 32000, loop: true, takes: [rain(5, 32000, 13)] }
  if (kind === 'rain-b') return { rate: 32000, loop: true, takes: [rain(6, 32000, 9.7)] }
  if (kind === 'crickets') return { rate: 22050, loop: true, takes: [crickets(3, 22050, 23)] }
  if (kind === 'clinks') return { rate: 32000, takes: many(16, () => [clink(r, 32000)]) }
  if (kind === 'sparrows') return { rate: 22050, takes: many(12, () => [bird(r, 22050)]) }
  if (kind === 'robins') return { rate: 22050, takes: many(7, () => [bird(r, 22050, true)]) }
  if (kind === 'room') return { rate: hz, takes: [room(hz)] }
}
if (typeof WorkerGlobalScope !== 'undefined') onmessage = (e) => { for (const kind of e.data.kinds) { const o = make(kind, e.data.hz); postMessage({ kind, ...o }, o.takes.flat().map((x) => x.buffer)) } }
