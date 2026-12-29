// What the time of year changes: which picture, how high the sun climbs, what people wear, how many come out, and the weather.
import { dice } from './people.js'
const roll = dice('weather'), clamp = (v) => Math.max(0, Math.min(1, v)), ramp = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k) }
// day: midnight in Detroit, on the date the season's sun is taken from. own: files that differ from summer's, in data/<season>/
const LIGHT = ['a', 'b', 's0', 's1', 's2', 's3', 's4', 's5'].map((k) => `light-${k}.bin`)
export const SEASONS = {
  summer: { name: 'Summer', wet: 'summer-wet-view', day: Date.UTC(2026, 5, 20, 4), crowd: 1, clothes: 'light', seats: true, own: [] },
  autumn: { name: 'Autumn', wet: 'autumn-wet-view', day: Date.UTC(2026, 9, 18, 4), crowd: .9, clothes: 'mild', seats: true, leaves: true, own: [...LIGHT, 'shade.json', 'shade-trees.bin'] },
  winter: { name: 'Winter', day: Date.UTC(2026, 11, 28, 5), crowd: .62, clothes: 'warm', seats: false, own: [...LIGHT, 'shade.json', 'shade-trees.bin', 'shade-v.bin', 'shade-i.bin', 'ways.json'] } }
/** the season at an hour that counts on from 1970 on Detroit's clock: spring borrows summer's picture until it has one of its own */
export const seasonOn = (all) => { const d = new Date(all * 36e5), k = (d.getUTCMonth() + 1) * 100 + d.getUTCDate(); return k >= 1201 || k < 316 ? 'winter' : k >= 922 ? 'autumn' : 'summer' }
/** What the sky is doing. grey: how much of it is one even cloud; snow, rain: how hard they fall; wet: how wet the streets are, which outlasts the rain.
 *  all: hours, counting on from day to day; a small number is just an hour of a fixed day: dry, or in winter with snow from the afternoon on.
 *  sky: 'clear', or 'falling' for rain (in winter, snow) all day long; on the fixed day that is one long shower into the evening */
export function weather(season, all, sky) {
  const o = { grey: 0, snow: 0, rain: 0, wet: 0 }, winter = season === 'winter'; if (sky === 'clear') return o
  const snows = (from, to, hard) => { o.grey = Math.max(o.grey, ramp(from - 2.2, from - .1, all) * (1 - ramp(to + .2, to + 2.4, all))); o.snow = Math.max(o.snow, hard * ramp(from - .2, from + 1.1, all) * (1 - ramp(to - 1.1, to + .3, all))) }
  const rains = (from, to, hard) => { o.grey = Math.max(o.grey, ramp(from - 1.3, from - .1, all) * (1 - ramp(to - .1, to + 1.5, all))); o.rain = Math.max(o.rain, hard * ramp(from, from + .4, all) * (1 - ramp(to - .5, to, all))); o.wet = Math.max(o.wet, ramp(from, from + .5, all) * (1 - ramp(to + .8, to + 3.8, all))) }
  if (all < 1000) { if (winter) snows(14.6, 27, 1); else if (sky === 'falling') rains(16.6, 21.3, 1); return o }
  if (sky === 'falling') { const f = .78 + .2 * Math.sin(all * 1.9) * Math.sin(all * .7); return winter ? { ...o, grey: 1, snow: f } : { ...o, grey: 1, rain: f, wet: 1 } }
  const d = Math.floor(all / 24); for (let k = d - 1; k <= d + 1; k++) {
    if (winter) { if (roll(k, 'snows') < .62) { const from = k * 24 + 7 + 12 * roll(k, 'from'); snows(from, from + 4 + 8 * roll(k, 'long'), .45 + .55 * roll(k, 'hard')) } }
    else if (roll(k, 'rains') < (season === 'autumn' ? .42 : .34)) { const from = k * 24 + 5 + 16 * roll(k, 'from'); rains(from, from + (season === 'autumn' ? 2 + 5.5 * roll(k, 'long') : .9 + 2.2 * roll(k, 'long')), .45 + .55 * roll(k, 'hard')) } }
  return o
}
