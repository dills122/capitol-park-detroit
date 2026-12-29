// The sound of the place, off until you ask for it, with a volume each for the music, the street and the restaurant.
const $ = (s) => document.querySelector(s), KEY = 'capitol-park-volume', START = { music: .3, street: .7, tables: .7 }
const save = (v) => { try { localStorage.setItem(KEY, JSON.stringify(v)) } catch {} }, load = () => { try { return JSON.parse(localStorage.getItem(KEY)) ?? {} } catch { return {} } }
export function listen(season) {
  const speaker = $('#speaker'), adjust = $('#adjust'), mix = $('#mix'), next = $('#next'), song = $('#song'), kept = { ...START, ...load() }; let sound = null, music = null, asked = false, lost = false, name = null, heard = 0, hark = 0
  const panel = (show) => { mix.hidden = !show; adjust.setAttribute('aria-expanded', show) }
  const show = () => { const s = asked ? 'Mute sound' : 'Turn on sound'; speaker.setAttribute('aria-label', s); speaker.setAttribute('aria-pressed', asked); speaker.title = s + ' (M)'; $('#waves').setAttribute('d', asked ? 'M16 8q4 4 0 8m2-11q7 7 0 14' : 'm16 10 5 5m0-5-5 5'); next.disabled = !asked || !music; song.textContent = lost ? 'No sound here' : !asked ? 'Sound off' : name === null ? 'Tuning in…' : name || 'Just the park' }
  const begin = async () => { const ctx = new AudioContext({ latencyHint: 'playback' }); if (navigator.audioSession) navigator.audioSession.type = 'playback'; ctx.resume(); const [{ Sound, KINDS }, { Music }] = await Promise.all([import('./sound.js'), import('./music.js')]); sound = new Sound(ctx, season, Math.floor(Math.random() * 1e6)); music = new Music(ctx, sound.music, (n) => { name = n; show() }); for (const k in START) sound.loud(k, kept[k])
    for (let i = 0; i < 2; i++) { const maker = new Worker(new URL('./noises.js', import.meta.url), { type: 'module' }), mine = KINDS.filter((_, n) => n % 2 === i); let left = mine.length; maker.onmessage = (e) => { sound.add(e.data); if (!--left) maker.terminate() }; maker.postMessage({ kinds: mine, hz: ctx.sampleRate }) } }
  let starting = null; const sync = async () => { show(); if (asked && !sound) try { await (starting ??= begin()) } catch { starting = null; asked = false; lost = true; panel(true); return show() }
    if (!sound) return; clearTimeout(heard); if (asked && !document.hidden) { sound.ctx.resume(); sound.play(true) } else { sound.play(false); heard = setTimeout(() => sound.ctx.suspend(), 1200) } show() }
  const turn = (on) => { asked = on; lost = false; sync() }
  for (const k in START) { const s = $('#' + k), pct = $('#' + k + 'Pct'), say = () => { const p = Math.round(kept[k] * 100) + '%'; s.style.setProperty('--level', p); s.setAttribute('aria-valuetext', p); pct.value = p }; s.value = kept[k] * 100; say(); s.addEventListener('input', () => { kept[k] = s.value / 100; sound?.loud(k, kept[k]); say(); save(kept) }) }
  speaker.addEventListener('click', () => turn(!asked)); adjust.addEventListener('click', () => panel(mix.hidden)); next.addEventListener('click', () => music?.next()); document.addEventListener('visibilitychange', () => { if (sound) sync() })
  const box = $('#audio'); addEventListener('pointerdown', (e) => { if (!box.contains(e.target)) panel(false); if (asked) sound?.ctx.resume() }, { passive: true }); box.addEventListener('focusout', (e) => { if (e.relatedTarget && !box.contains(e.relatedTarget)) panel(false) }); show()
  return { turn, panel, get on() { return asked }, get open() { return !mix.hidden }, get playing() { return { state: sound?.ctx.state ?? 'none', name, which: music?.which } },
    /** scene: a function that says what there is to hear, asked a few times a second */
    tick(ms, scene) { if (!sound?.on || ms - hark < 120) return; hark = ms; const o = scene(); sound.tick(o); music.tick(o.D.lamps) } }
}
