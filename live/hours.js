// How the park fills and empties over a day. Shares run from 0 (nobody) to 1 (an evening in June); hours are Detroit's, and may count on past 24 from one day to the next.
import { dice } from './people.js'
const roll = dice('hours'), clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (k) => k * k * (3 - 2 * k)
const read = (T, h) => { h = ((h % 24) + 24) % 24; let i = 0; while (i < T.length - 2 && h > T[i + 1][0]) i++; const [a, u] = T[i], [b, v] = T[i + 1]; return u + (v - u) * ease(clamp((h - a) / (b - a))) }
const WALK = [[0, .32], [1.5, .2], [2.6, .1], [4, .04], [5.5, .08], [7, .4], [8.3, .72], [10, .5], [12.2, 1.02], [13.5, .8], [15.5, .65], [17.3, 1.02], [21.7, 1.02], [23, .55], [24, .32]]
const TABLE = [[0, .12], [.8, 0], [11, 0], [12.2, .95], [13.6, .7], [15.5, .3], [18.4, 1.02], [21.8, 1.02], [23, .45], [24, .12]]
const BENCH = [[0, .15], [2, .06], [6.5, .06], [9, .6], [12, 1.02], [21.8, 1.02], [23, .5], [24, .15]]
const CARS = [[0, .35], [2, .2], [4, .1], [6, .4], [8, 1], [10, .75], [12, .9], [15, .8], [17, 1.1], [19.5, .95], [21.8, 1], [23, .55], [24, .35]]
export const walkers = (h) => read(WALK, h), diners = (h) => read(TABLE, h), cars = (h) => read(CARS, h)
let rain = null
/** tell the hours what the rain is doing: a function from hours to 0..1, or null for a dry year */
export const rainFrom = (f) => { rain = f }
/** 1 while somebody stays out in the open, 0 once it rains too hard for them */
const stays = (id, h, soft) => { if (!rain) return 1; const now = rain(h), most = .05 + .22 * roll(id, 'mind the rain'), was = rain(h - soft); if (now < 1e-4 && was < 1e-4) return 1; const a = now > most, b = was > most; return a === b ? (a ? 0 : 1) : a ? 1 - ease(clamp((now - most) / Math.max(1e-6, now - was))) : ease(clamp((most - now) / Math.max(1e-6, was - now))) }
const LONG = { table: 1.1, bench: .55 }, on = (T, id, n, long) => roll(id, n, 'in') < read(T, (n + .5 - roll(id, 'phase')) * long)
/** whether a guest would like to be at a table outside at this hour, yes or no */
export const wants = (kind, id, h) => on(TABLE, id, Math.floor(h / LONG[kind] + roll(id, 'phase')), LONG[kind]) && !(rain && rain(h) > .05 + .22 * roll(id, 'mind the rain'))
/** the same for anybody: would they like to be there in their n-th turn, when those turns begin for them, how long one is in hours, and whether it rains too hard for them */
export const wish = (kind, id, n) => on(kind === 'table' ? TABLE : kind === 'bench' ? BENCH : WALK, id, n, turnOf(kind)), turnOf = (kind) => LONG[kind] ?? .3, phase = (id) => roll(id, 'phase'), soaked = (id, h) => !!rain && rain(h) > .05 + .22 * roll(id, 'mind the rain')
/** somebody who comes and goes, when the day runs too fast to watch anybody walk up: 0 away, 1 here, fading for a few seconds in between. kind: table, bench or knot. rate: how fast the day runs */
export function here(kind, id, h, rate = 1) {
  const T = kind === 'table' ? TABLE : kind === 'bench' ? BENCH : WALK, long = LONG[kind] ?? .3, u = h / long + roll(id, 'phase'), b = Math.floor(u), soft = Math.min(.25, 3 * Math.max(1, rate) / 3600 / long), at = (n) => on(T, id, n, long) ? 1 : 0
  const k = u - b; return stays(id, h, soft * long) * (k < soft ? at(b - 1) + (at(b) - at(b - 1)) * ease(k / soft) : at(b))
}
