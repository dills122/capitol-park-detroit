// The park's cat: her places and her habits. cat.js says how she moves. She lives in the planting in the middle of the park, sleeps on its warm stone edge, and is good friends with everybody who sits near a sandwich.
import { Cat, Ways, lin } from './cat.js'
import { sunTimes } from './clock.js'
import { weather, seasonOn } from './season.js'
// the stone edge around the planting, from corner to corner, as blender/scene.py builds it: 48 cm high and 33 wide
const W = [-12.02, -10.42], S = [-9.82, -14.42], E = [-5.67, -12.14], N = [-7.88, -8.15], MID = [(W[0] + E[0]) / 2, (W[1] + E[1]) / 2]
const edge = (a, b, k, out = -.135, z = .48) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); return [a[0] + dx * k + dy / l * out, a[1] + dy * k - dx / l * out, z] }, way = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0])
// the one bench nobody else ever takes. u along it, w out to its front
const A = .5, seat = (u, w, z) => [-6.6 - Math.sin(A) * u + Math.cos(A) * w, -15.4 + Math.cos(A) * u + Math.sin(A) * w, z]
const WAYS = new Ways({
  home: [-10, -12, .4], rim: edge(S, E, .3), stone: edge(S, E, .8), stone2: edge(S, E, .52), down: edge(S, E, .68), turnE: edge(S, E, .965), side: edge(E, N, .45),
  brick: edge(S, E, .68, .75, 0), by: seat(.45, .72, 0), bench: seat(.45, 0, .475), shade: edge(E, N, .5, .8, 0), lawn: edge(E, N, .6, 2, 0) },
[['home', 'rim'], ['rim', 'stone2'], ['stone2', 'down'], ['down', 'stone'], ['stone', 'turnE'], ['turnE', 'side'], ['down', 'brick'], ['brick', 'by'], ['by', 'bench'], ['side', 'shade'], ['shade', 'lawn']])
const LONG = way(S, E), OUT = LONG - Math.PI / 2
const mild = (k) => (all) => seasonOn(all) === 'winter' ? 0 : k // nobody sleeps in the snow. The bench is dry
const SPOTS = { home: { f: 0, nap: 1, out: true }, stone: { f: LONG + Math.PI, sit: OUT + .2, nap: mild(.8) }, stone2: { f: LONG, sit: OUT - .2, nap: mild(.6) }, side: { f: way(E, N), sit: way(E, N) - 1.3, nap: mild(.5) }, bench: { f: A + Math.PI / 2, sit: A - .5, nap: .7 }, lawn: { f: LONG, sit: LONG + .4, nap: mild(.3) } }
export const HOME = WAYS.nodes.home
export const puss = (sky) => new Cat({ ways: WAYS, spots: SPOTS, looks: { k: 1.3, fur: lin('#b9855a'), dark: lin('#835a3d'), pale: lin('#dcd5c6') }, plan: (n, go, roll) => { const d = n * 24, rain = (h) => { const w = weather(seasonOn(d + h), d + h, sky()); return (w.rain ?? 0) + (w.snow ?? 0) > .03 }, { rise, set } = sunTimes(d + 12), up = rise - d, down = set - d; let h = Math.max(6.5, up + .3) + roll('up'); const bed = 24.2 + 1.2 * roll('bed')
  for (let i = 0; h < bed; i++) { if (rain(h) || rain(h + .2)) { go('home', h); h += .4; continue }
    const r = roll('where', i), cold = seasonOn(d + h) === 'winter'; let stay = .35 + .8 * roll('stay', i); const k = cold ? r < .45 ? 'bench' : r < .6 ? 'stone' : r < .7 ? 'side' : 'home' : h < down - .4 ? r < .34 ? 'stone' : r < .56 ? 'bench' : r < .76 ? 'stone2' : r < .9 ? 'side' : 'home' : r < .4 ? 'stone' : r < .65 ? 'side' : r < .8 ? 'lawn' : 'home'
    if (cold && k !== 'bench' && k !== 'home') stay *= .35
    for (let q = 0; q < stay; q += .1) if (rain(h + q)) { stay = Math.max(.1, q - .15); break }
    h = Math.max(h + stay, go(k, h) + .15) }
  go('home', h) } })
const SAYS = { stone: ['Asleep on the warm stone, tail over the edge.', 'Sitting on the stone edge, watching who has lunch.'], stone2: ['Asleep between the grasses and the walk.', 'Washing a paw by the tall grass.'], side: ['Asleep by the flowers.', 'Sitting by the flowers, counting pigeons.'], bench: ['Asleep on the bench that is hers.', 'On her bench, as if she were waiting for somebody.'], lawn: ['Dozing on the brick.', 'Out on the brick. The night shift.'] }
/** for the daybook, as the regulars do it: what she is up to, where, and if she is out of sight, when to look in again */
export const tell = (cat, all) => { const q = cat.at(all), name = 'The park cat'; if (q.out) { const n = cat.next(all); return { name, says: 'Somewhere in the planting. Nobody knows where.', near: [WAYS.nodes.stone2[0], WAYS.nodes.stone2[1], .6], back: n && (n[0] + 4 / 3600) * 36e5 } }
  return { name, says: (q.go ?? 0) > 0 || q.air ? 'Off for a stroll.' : SAYS[q.k][q.L > .5 ? 0 : 1], near: [q.x, q.y, q.z + .15] } }
