// La Lanterna's guests come out of its door, walk to their chair and sit down, and go back in the same way.
// Like everybody here they follow from the clock alone: nothing is stored but what has been worked out already.
import { wants } from './hours.js'
import { over, time } from './regulars.js'
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (k) => k * k * (3 - 2 * k), ramp = (a, b, v) => ease(clamp((v - a) / (b - a)))
const LONG = 60, DOWN = 1.5 // no walk to a table takes longer than this many seconds; how long sitting down takes
export const party = (s) => s.at + (s.at === 'table' ? Math.round(s.table[0] * 3) * 1000 + Math.round(s.table[1] * 3) : s.i)

export class Diners {
  constructor(cast, regulars) { this.cast = cast; this.regulars = regulars; const tables = new Map(); this.guests = new Map(cast.seats.filter((s) => regulars.ways['lanterna>s' + s.i]).map((s) => { const id = party(s), n = tables.get(id) ?? 0; tables.set(id, n + 1); return [s, { s, id, name: 's' + s.i, wait: 1.5 * n, pace: .86 + .16 * cast.roll('guest', s.i), known: new Map() }] })) }
  /** the last time they changed their mind, to the second, and whether they would like to be out here */
  #mind(q, now) { const n = Math.floor(now), want = (k) => { let v = q.known.get(k); if (v === undefined) { if (q.known.size > 400) q.known.clear(); q.known.set(k, v = wants('table', q.id, k / 3600)) } return v }, out = want(n); for (let k = n; k > n - LONG; k--) if (want(k - 1) !== out) return { out, since: now - k - q.wait }; return { out, since: LONG } }
  #trip(q, way, t0, now) { const id = q.name + way + Math.round(now), { s } = q; return this.cast.trip(id, 2e6 + s.i, this.regulars.ways[way], t0, { pace: q.pace, stops: [], folk: [{ id: 'seat' + s.i, w: s.look, off: 0, back: 0, stride: 1.26, ph: this.cast.roll('step', s.i) }], pet: null }) }
  /** walk goes in with the crowd; still is drawn at the tables: { s, x, y, d, down, go, walked } */
  stage(all, t) { const walk = [], still = [], now = all * 3600
    for (const q of this.guests.values()) { const { s } = q, { out, since } = this.#mind(q, now), k = s.look.k, F = { x: s.x + .42 * k * Math.cos(s.d), y: s.y + .42 * k * Math.sin(s.d), d: s.d }, go = (way, u) => { const g = this.#trip(q, way, t - u, now - u), w = this.cast.where(g, g.t0 + u); g.bare = true; if (w) walk.push({ g, w, T: g.t0 + u, who: q.name, k: way.startsWith('lanterna') ? ramp(0, 1.4, u) : ramp(0, 1.4, g.lasts - u) }); return w ? null : u - g.lasts }
      if (out) { if (since < 0) continue; const way = 'lanterna>' + q.name, u = since >= LONG - q.wait ? LONG : go(way, since); if (u === null) continue; const R = this.regulars.ways[way], A = this.cast.stand(R, R.length), T = time(A, F); still.push({ s, ...over(A, F, u), down: ramp(T, T + DOWN, u), calm: ramp(T + .6, T + 3, u) }) }
      else { const was = since; if (was >= LONG) continue; const u = was - DOWN; const way = q.name + '>lanterna', Z = this.cast.stand(this.regulars.ways[way], 0), T = time(F, Z); if (u < DOWN) still.push({ s, ...F, go: 0, walked: 0, down: 1 - ramp(0, DOWN, u), calm: 1 - ramp(-1.3, 0, u) }); else if (u < DOWN + T) still.push({ s, ...over(F, Z, u - DOWN), down: 0, calm: 0 }); else go(way, u - DOWN - T) } }
    return { walk, still } }
}
