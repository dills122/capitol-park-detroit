// For kit/page/crowd/watch.mjs: nobody may appear or vanish where they can be seen.   node kit/page/crowd/watch.mjs [season ...]
import { HOME } from './puss.js'
export default {
  page: (day) => `?still=1&season=${day.split(' ').at(-1)}&w=1280&h=720&fine=5`,
  // the third one has a shower in the afternoon: HOURS=14.43,14.48,15 to see people leave for it
  days: { summer: '2027-07-10', autumn: '2026-10-17', 'rainy summer': '2027-06-15', winter: '2026-12-19' },
  hours: [7.4, 8.6, 10.7, 12.3, 14.1, 16.2, 17.6, 18.4, 20.1, 21.6, 23.3, 1.2], seconds: 90,
  // a step inside each door (IN in routes.mjs), where people come out of the dark of it. And the cat's den, deep in the planting
  doors: [[-34.6, 28.9], [-34.8, -9], [-34.8, -29], [25.4, 11.5], HOME], reach: 1.6,
  /** runs in the page: one moment, and whoever is out in it */
  draw: (all) => { api.bodies.met = []; api.draw(all * 3600, {}, false, true, all); return api.bodies.met },
  /** and the same moment painted, close to one place */
  look: async (all, at) => { const [cx, cy] = api.stage.whereabouts(at), go = () => api.draw(all * 3600, { cx, cy, h: .1 }, true, true, all); go(); for (let i = 0; i < 200 && api.stage.missing; i++) { await new Promise((r) => setTimeout(r, 30)); go() } return document.querySelector('canvas').toDataURL('image/jpeg', .9) } }
