// The first thing to see: a finished painting of the park at about this hour, in about this weather, without anybody in it. It is there within a moment and stays until the living one takes over. stills.mjs makes them
import { sunTimes, dayOf } from './clock.js'
import { seasonOn, weather } from './season.js'
/** the hours there is a painting of, on the day of that moment */
export const hours = (all) => { const d = dayOf(all), { rise, set } = sunTimes(all), noon = (rise + set) / 2; return { late: d + 3, dawn: rise + .1, morning: (rise + noon) / 2, noon, afternoon: (noon + set) / 2, golden: set - .7, dusk: set + .35, night: d + 22 } }
/** the kinds of day there is a painting of, and the weather in it (season.js) */
export const KINDS = Object.fromEntries(['summer', 'autumn', 'winter'].flatMap((s) => [[s, {}], [s + '-gray', s === 'winter' ? { grey: 1 } : { grey: 1, wet: .7 }]]))
/** which one is closest: its name */
export function glimpse(all, sky) {
  const at = hours(all), far = (h) => Math.min(...[-24, 0, 24].map((o) => Math.abs(h + o - all))), [name] = Object.entries(at).sort((a, b) => far(a[1]) - far(b[1]))[0], season = seasonOn(all)
  return `${season}${weather(season, all, sky).grey > .5 ? '-gray' : ''}-${name}`
}
