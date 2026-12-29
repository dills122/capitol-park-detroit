// Signals and slow cars. Everything follows from the clock: each green light's cars are worked out from scratch and remembered.
import { dice } from './people.js'
import { cars as share } from './hours.js'
const GRIS = [[70.6, -115.8], [55.6, -92.5], [35.8, -62], [33.33, -53.34], [30.35, -40.33], [29.63, -36.56], [25.18, -21.12], [21.61, -13.87], [19.59, -9.78], [-11.84, 50], [-19.96, 65.41], [-25.75, 76.46], [-29.07, 88.45], [-42.4, 138.6], [-62, 212]]
const RIVER = [[-190, 73.7], [-50.5, 74.9], [-37.4, 75], [-25.75, 76.46], [-15.3, 81.8], [11.9, 97.6], [53.9, 121.9], [120, 161]]
export const CYCLE = 80, STEP = .2
const wrap = (t) => ((t % CYCLE) + CYCLE) % CYCLE
/** may cars go, and may people start across?  'griswold' and 'river'/'state' are the streets being driven or crossed */
export const go = (street, t) => { const c = wrap(t); return street === 'griswold' ? c < 34 : c >= 40 && c < 74 }
export const walk = (street, t) => { const c = wrap(t); return street === 'griswold' ? c >= 41 && c < 57 : c >= 1 && c < 18 }
function line(p) { const s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); const at = (d) => { let i = 1; while (i < p.length - 1 && s[i] < d) i++; const k = (d - s[i - 1]) / (s[i] - s[i - 1]); return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k] }
  return { length: s.at(-1), s, on(d, side) { let x = 0, y = 0; for (let k = -2; k <= 2; k++) { const q = at(d + k * 1.6); x += q[0] / 5; y += q[1] / 5 } const a = at(d - 4), b = at(d + 4), h = Math.atan2(b[1] - a[1], b[0] - a[0]); return { x: x + Math.sin(h) * side, y: y - Math.cos(h) * side, d: h } } } }
const north = line(GRIS), south = line([...GRIS].reverse()), east = line(RIVER), west = line([...RIVER].reverse()), n = GRIS.length - 1, r = RIVER.length - 1
const LANES = [{ name: 'n', street: 'griswold', path: north, stops: [north.s[3] - 12, north.s[11] - 17.5], many: 2.6 }, { name: 's', street: 'griswold', path: south, stops: [south.s[n - 11] - 17.5, south.s[n - 3] - 18.4], many: 2.4 }, { name: 'e', street: 'river', path: east, stops: [east.s[3] - 17], many: 1.8 }, { name: 'w', street: 'river', path: west, stops: [west.s[r - 3] - 19.2], many: 1.6 }]
const COLORS = ['#15171b', '#c3c6c8', '#2b3442', '#7a1d1a', '#d8d5cd', '#4b5054', '#1f3450', '#8b8f92', '#9a2a20', '#33463f'], KINDS = ['suv', 'sedan', 'hatch', 'suv', 'van', 'sedan']
export class Traffic {
  constructor(seed = 5) { this.roll = dice(seed); this.known = new Map() }
  hourAt = () => 21.4667
  #group(L, k) { const full = share(this.hourAt(k * CYCLE)), key = L.name + k + (full < .98 ? ':' + Math.round(full * 20) : ''); let g = this.known.get(key); if (g) return g
    const roll = this.roll, open = k * CYCLE + (L.street === 'griswold' ? 0 : 40), reach = L.stops[0] / 7.4, many = Math.floor(Math.min(1.1, full) * (L.many - .6) + roll(key, 'many') * 2.2 * Math.min(1, full + .1)), cars = []
    for (let i = 0; i < many; i++) { const enter = open - reach + (-26 + 54 * (i + .15 + .7 * roll(key, i, 'gap')) / many); cars.push({ id: key + i, enter, v0: 6.6 + 1.6 * roll(key, i, 'pace'), kind: KINDS[Math.floor(roll(key, i, 'kind') * 6)], color: COLORS[Math.floor(roll(key, i, 'paint') * 10)], d: 0, v: 0, D: [], A: [], next: 0 }) }
    cars.sort((a, b) => a.enter - b.enter); const t0 = cars.length ? cars[0].enter : open; let t = t0, left = cars.length
    for (let i = 0; left && i < 2400; i++, t += STEP) for (let j = 0; j < cars.length; j++) { const c = cars[j]; if (t < c.enter || c.done) continue; if (!c.D.length) { c.from = t; c.v = c.v0 }
      let gap = 1e3, dv = 0; const f = cars[j - 1]; if (f && !f.done && f.d > c.d) { gap = f.d - c.d - 5.1; dv = c.v - f.v }
      while (c.next < L.stops.length && c.d > L.stops[c.next] + .6) c.next++; if (c.next < L.stops.length && !go(L.street, t)) { const s = L.stops[c.next] - c.d; if (s < gap && s > c.v * c.v / 7 - .4) { gap = Math.max(.1, s + 1.6); dv = c.v } }
      const want = 2 + Math.max(0, c.v * 1.3 + c.v * dv / 3.1); let a = 1.35 * (1 - (c.v / c.v0) ** 4 - (want / Math.max(gap, .3)) ** 2); a = Math.max(-4.5, a); c.D.push(c.d); c.A.push(a); const v = Math.max(0, c.v + a * STEP); c.d += (c.v + v) / 2 * STEP; c.v = v; if (c.d > L.path.length) { c.done = 1; left-- } }
    g = cars.filter((c) => c.D.length > 1); this.known.set(key, g); if (this.known.size > 90) this.known.delete(this.known.keys().next().value); return g }
  at(t) { const out = []; for (const L of LANES) { const k = Math.floor(t / CYCLE); for (let q = k - 3; q <= k + 1; q++) for (const c of this.#group(L, q)) { const u = (t - c.from) / STEP, i = Math.floor(u); if (i < 1 || i >= c.D.length - 2) continue
    const f = u - i, [a, b, e, g] = [c.D[i - 1], c.D[i], c.D[i + 1], c.D[i + 2]], d = b + .5 * f * (e - a + f * (2 * a - 5 * b + 4 * e - g + f * (3 * (b - e) + g - a))), brake = Math.min(1, Math.max(0, -(c.A[i] * (1 - f) + c.A[i + 1] * f) * .9)), v = (e - b) / STEP; out.push({ id: c.id, ...L.path.on(d, 1.85), kind: c.kind, color: c.color, brake: v < .3 ? 1 : brake, v }) } } return out }
}
