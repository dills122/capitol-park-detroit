// The days of the people you get to know, kept by Ordinary Hours: who does what, when, and what follows from what.
// How any of it looks is in regulars.js. Time here is the park's own: Detroit's hours in milliseconds, counted as if there were no time zones.
//   Walt and his dog Biscuit live in the Malcomson. Out at dawn, noon and dusk; after dark they go home by way of La Lanterna.
//   Nico waits tables at La Lanterna, lunch and dinner. Rosa has Tuesdays. Either of them will drop everything for Biscuit.
//   June works late in the Farwell, Sundays off. When June is done while the kitchen is still open, supper is at La Lanterna.
// When it rains (W.rain, from hours to 0..1) June eats indoors too, and Walt does not stay long.
// In winter (W.cold) there are no tables outside: the waiter only steps out for Biscuit, June eats indoors, and nobody sits on a cold bench for long.
import { createWorld, HOUR, MINUTE, DAY } from './vendor/ordinary-hours.js'
import { here } from './hours.js'
export const PACE = { walt: .8, june: .92, nico: .9, rosa: .94 }
const DAWN = 4 // a day runs from four in the morning to four in the morning, when everybody is home
export const table = ([x, y]) => 'table' + (Math.round(x * 3) * 1000 + Math.round(y * 3))
export const length = (R) => { let l = 0; for (let i = 1; i < R.points.length; i++) l += Math.hypot(R.points[i][0] - R.points[i - 1][0], R.points[i][1] - R.points[i - 1][1]); return l }

/** the month that ms falls in. W: data/ways.json */
export function month(ms, W) {
  const poor = (t) => W.cold || (W.rain?.(t / HOUR) ?? 0) > .08, lunch = (t) => poor(t) || poor(t + .6 * HOUR)
  const d = new Date(ms - DAWN * HOUR), y = d.getUTCFullYear(), m = d.getUTCMonth(), epoch = Date.UTC(y, m, 1) + DAWN * HOUR
  // the longest a walk can take, in seconds: every stop made and every light just missed
  const most = (way, who) => { const R = W.ways[way], l = length(R); return l / PACE[who] / .96 + 7 + 64 * R.cross.length + (who === 'walt' ? 10 * Math.floor(l / 22) : 0) }
  // a step is a walk, 'away>rail'; a stay, 'rail:4-6' in minutes; or a stay until some hour, 'desk@21.5'
  const lasts = (step, who, time, random) => { if (step.includes('>')) return Math.ceil(most(step, who) * 1000); const [, at] = step.split('@'); if (at) return Math.max(10 * MINUTE, Math.round(Math.floor((time - epoch) / DAY) * DAY + epoch + (at - DAWN) * HOUR - time)); const [a, b] = step.split(':')[1].split('-').map(Number); return Math.round((a + (b - a) * random('long')) * MINUTE) }
  const open = (state, time, left) => state.serving !== null && state.serving.until - time > left * MINUTE
  const TURN = {
    '?rail': (s, t) => open(s, t, 19) ? ['away>rail', 'rail:4.5-6', 'rail>malcomDoor'] : ['away>malcomDoor'],
    '?supper': (s, t) => open(s, t, 47) ? poor(t) || poor(t + .6 * HOUR) ? ['farwellDoor>lanterna', 'inside:30-42', 'lanterna>riverEast'] : ['farwellDoor>chair', 'chair:30-42', 'chair>riverEast'] : ['farwellDoor>riverEast'] }
  // what the waiter does next. Leaves a note of it in state
  const round = ({ state, time, random }) => {
    const s = state.serving; if (!s || s.until - time < 4 * MINUTE) return null
    const { walt, june } = state.now, go = (to, pause, stay) => [{ who: s.who, to, pause, stay }, Math.ceil((pause + stay + (to ? most('lanterna>' + to, s.who) + most(to + '>lanterna', s.who) : 0)) * 1000)]
    if (walt?.step.startsWith('rail:') && state.met !== walt.id) { state.met = walt.id; state.treats++; return go('host', 3, 58 + 26 * random('stay')) }
    if (june?.step.startsWith('chair:')) { const p = state.supper?.id === june.id ? state.supper : { id: june.id, at: [] }, n = p.at.length; if (n < 4 && time - june.start > [.5, 3, 9, 24][n] * MINUTE) { const pause = 6 + 14 * random('pause'), to = 't' + W.june; state.supper = { id: p.id, at: [...p.at, time + Math.round((pause + length(W.ways['lanterna>' + to]) / PACE[s.who] + 5) * 1000)] }; return go(to, pause, 12 + 8 * random('stay')) } }
    const busy = W.tables.map((t, i) => [t, i]).filter(([t, i]) => i !== W.june && here('table', table(t), time / HOUR) > .9).map(([, i]) => i)
    return busy.length ? go('t' + busy[Math.floor(random('table') * busy.length)], 20 + 95 * random('pause') ** 1.4, 11 + 20 * random('stay')) : go(null, 70 + 80 * random('pause'), 0)
  }
  return createWorld({
    seed: `Capitol Park ${y}-${m + 1}`, epoch, checkpoints: { key: 'capitol-park', revision: '1' },
    // now: what each of them is in the middle of. It is kept here, rather than read off the active events, because between one event and the next there is a millisecond with neither
    initial: { now: { walt: null, june: null, host: null }, serving: null, supper: null, met: null, treats: 0 },
    plan({ day, random, after }) {
      const at = (h, spread, k) => Math.round((h - DAWN + spread * (2 * random(k) - 1)) * HOUR), abs = (h) => epoch + day * DAY + (h - DAWN) * HOUR, weekday = new Date(epoch + day * DAY).getUTCDay()
      const set = (who, when, steps) => after('leg', when, { who, step: steps[0], rest: steps.slice(1) }, Math.ceil(most(steps[0], who) * 1000))
      set('walt', at(7.1, .3, 'dawn'), ['malcomDoor>away', 'away:9-16', 'away>benchW', lunch(abs(7.4)) ? 'benchW:3-5' : 'benchW:7-12', 'benchW>malcomDoor'])
      set('walt', at(12.65, .12, 'noon'), ['malcomDoor>away', 'away:4-7', 'away>benchW', lunch(abs(12.75)) ? 'benchW:3-5' : 'benchW:9-13', 'benchW>malcomDoor'])
      set('walt', at(20.6, .3, 'dusk'), ['malcomDoor>away', 'away:7-13', '?rail'])
      if (weekday !== 0) set('june', at(9.6, .3, 'in'), ['riverEast>farwellDoor', 'up:2-3', `desk@${(12.55 + .12 * random('hungry')).toFixed(3)}`, 'down:2-3', ...(lunch(abs(12.6)) ? ['farwellDoor>lanterna', 'inside:30-40', 'lanterna>farwellDoor'] : ['farwellDoor>benchJ', 'benchJ:25-33', 'benchJ>farwellDoor']), 'up:2-3', `desk@${(21.35 + 2 * random('late')).toFixed(3)}`, 'down:2.5-4', '?supper'])
      const who = weekday === 2 ? 'rosa' : 'nico'; after('shift', at(11.25, .1, 'lunch'), { who }, Math.round(3.4 * HOUR)); after('shift', at(16.6, .1, 'dinner'), { who }, Math.round(7 * HOUR))
    },
    rules: {
      leg: {
        start({ state, event, active, end }) {
          const { who } = event.data, was = state.now[who]; state.now[who] = { ...event.data, id: event.id, start: event.start, end: event.end, was: was && { id: was.id, step: was.step, start: was.start } }
          // Biscuit is at the rail: if the waiter is indoors, whatever was next can wait
          if (event.data.step.startsWith('rail:')) for (const e of active) if (e.type === 'round' && (!e.data.to || event.start < e.start + e.data.pause * 1000)) end(e.id)
        },
        end({ state, event, time, random, after }) {
          const { who } = event.data; let { rest } = event.data; if (rest[0]?.startsWith('?')) rest = TURN[rest[0]](state, time)
          if (rest.length) after('leg', 1, { who, step: rest[0], rest: rest.slice(1) }, lasts(rest[0], who, time + 1, random)); else state.now[who] = null
        }
      },
      shift: { start({ state, event, after }) { state.serving = { who: event.data.who, until: event.end }; after('round', 40000, { who: event.data.who, to: null, pause: 60, stay: 0 }, 60000) }, end({ state }) { state.serving = null } },
      round: {
        start({ state, event }) { state.now.host = { ...event.data, id: event.id, start: event.start, end: event.end } },
        end(ctx) { const next = round(ctx); if (next) ctx.after('round', 1, ...next); else ctx.state.now.host = null }
      }
    }
  })
}
