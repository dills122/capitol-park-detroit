// What there is to see on a day, and what to call the hour. All of it is read from the sun, the weather and the regulars' own plans.
import { dayOf, hourOf, sunTimes, keyOf, fromKey } from './clock.js'
import { weather } from './season.js'
const HOUR = 36e5
/** the name of a moment. D: the light and weather of it; winter: no tables outside */
export function phase(all, D, winter) {
  const h = hourOf(all), { rise, set } = sunTimes(all), weekend = [0, 6].includes(new Date(dayOf(all) * HOUR).getUTCDay())
  if (D.snow > .12) return 'Snow over the park'; if (D.rain > .1) return 'Rain over the park'
  if (all > rise - .75 && all < rise + .8) return 'First light'; if (all > set - 1.1 && all < set) return 'Golden hour'; if (all >= set && all < set + .75) return 'Blue hour'
  if (h >= 1 && h < 5) return 'After hours'; if (h < 1) return 'The last lights'
  if (all < rise) return 'Before sunrise'; if (h < 9.4) return weekend ? 'A slow morning' : 'The morning commute'; if (h < 11.5) return 'Morning in the park'; if (h < 13.7) return winter ? 'Lunch hour' : 'Lunch on the square'
  if (h < 17.2 && all < set) return 'Afternoon in the park'; if (h < 20.3) return 'Dinner on Griswold'; return h < 22 ? 'Evening lights' : winter ? 'A quiet night' : 'The late tables'
}
// the steps of the regulars that are worth a look: title, who to lean in on, and how long after its start (seconds)
const LEGS = { walt: { 'malcomDoor>away': [(h) => h < 10 ? 'Walt and Biscuit’s first walk' : h < 17 ? 'Walt and Biscuit, once more around' : 'Walt and Biscuit’s evening walk', 6], 'rail:': ['Biscuit has a friend at La Lanterna', 14] },
  june: { 'riverEast>farwellDoor': ['June comes to work', 42], 'benchJ:': ['June’s lunch in the park', 30], 'farwellDoor>lanterna': [(h) => h < 17 ? 'June goes out for lunch' : 'June crosses over for supper', 6], 'farwellDoor>chair': ['June crosses over for supper', 6], 'farwellDoor>riverEast': ['June heads home', 6] } }
/** the day's list: [{ all, title, who }] in order. regulars has read an hour of that day */
export function moments(all, regulars, season, sky, winter) {
  const d = dayOf(all), { rise, set } = sunTimes(d), list = [{ all: rise - .05, title: 'First light' }, { all: set - .75, title: 'Golden hour' }, { all: set + .3, title: 'The lamps come on' }, { all: d + 23.75, title: 'The last lights' }]
  const from = Math.max(d * HOUR, regulars.world.epoch), to = Math.min((d + 24) * HOUR, regulars.until)
  for (const e of regulars.world.events(from, to)) { if (e.start < from) continue
    if (e.type === 'shift') list.push({ all: e.start / HOUR + .4, title: hourOf(e.start / HOUR) < 14 ? 'Lunch at La Lanterna' : 'Dinner at La Lanterna' })
    if (e.type === 'leg') for (const [step, [title, wait]] of Object.entries(LEGS[e.data.who] ?? {})) if (step.endsWith(':') ? e.data.step.startsWith(step) : e.data.step === step) list.push({ all: (e.start / 1000 + wait) / 3600, title: typeof title === 'function' ? title(hourOf(e.start / HOUR)) : title, who: e.data.who }) }
  // the weather of the day, looked up every ten minutes
  if (sky === 'any') { let was = 1; for (let h = d - 1 / 6; h < d + 24; h += 1 / 6) { const w = weather(season, h, sky), falls = Math.max(w.rain, w.snow); if (h >= d && falls > .12 && was <= .12) list.push({ all: h + .25, title: winter ? 'Snow over the park' : 'Rain over the park' }); was = falls } }
  return list.filter((m) => m.all >= d && m.all < d + 24).sort((a, b) => a.all - b.all)
}
/** a few good moments to begin with, in the year of all */
export const SCENES = [
  { title: 'Summer', note: 'June evening', date: '06-20', sky: 'clear', at: (d) => sunTimes(d).set - .55 },
  { title: 'Autumn', note: 'October afternoon', date: '10-18', sky: 'clear', at: (d) => sunTimes(d).set - 1.3 },
  { title: 'Snowfall', note: 'January dusk', date: '01-16', sky: 'falling', at: (d) => sunTimes(d).set + .2 },
  { title: 'Quiet rain', note: 'September dusk', date: '09-26', sky: 'falling', at: (d) => sunTimes(d).set + .2 }]
export const sceneAt = (s, all) => s.at(fromKey(keyOf(all).slice(0, 5) + s.date))
