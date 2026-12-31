import { parkScene } from './park-sound.js'
import { recordings } from './music.js'
import { stottSound } from './sound.js'

const KEY = 'capitol-park-detroit.mix.v1'
const channels = ['music', 'street', 'tables']
const sliders = [...channels, 'trafficTrim', 'peopleTrim', 'weatherTrim']

// Restore deliberate changes but leave the old default values to the SDK.
export function preferences(storage) {
  try {
    const stored = JSON.parse(storage.getItem(KEY))
    if (stored && typeof stored === 'object') return stored
    const old = JSON.parse(storage.getItem('capitol-park-volumes'))
    const result = {}
    for (const [key, initial] of Object.entries({ music: .1, street: .3, tables: .3 })) {
      const v = old?.[key]
      if (Number.isFinite(v) && v >= 0 && v <= 1 && v !== initial) result[key] = Math.round(v * 100)
    }
    return result
  } catch { return {} }
}

export function listen({ nodes, panel }) {
  const { speaker, next, song, soundScene, focusSound } = nodes
  let ctx, audio, pending, title = '', wanted = false, revision = 0, timer, last = -Infinity
  let saved = {}
  try { saved = preferences(localStorage) } catch {}
  let follow = saved.follow !== false
  const silent = () => channels.every(k => nodes[k].valueAsNumber === 0)
  function show() {
    speaker.setAttribute('aria-pressed', wanted)
    speaker.setAttribute('aria-label', wanted ? 'Mute sound' : 'Enable sound')
    speaker.title = speaker.getAttribute('aria-label') + ' (M)'
    song.textContent = !wanted ? 'Sound off' : silent() ? 'Raise a volume to listen' : title || 'Tuning in…'
    next.disabled = !wanted || !audio
    if (!wanted) soundScene.textContent = 'Sound off'
  }
  function apply(save = false) {
    const levels = {}
    for (const key of sliders) {
      const input = nodes[key]
      levels[key] = input.valueAsNumber / 100
      input.setAttribute('aria-valuetext', input.value + '%')
      nodes[key + 'Pct'].value = input.value + '%'
      saved[key] = input.valueAsNumber
    }
    saved.follow = follow
    focusSound.textContent = follow ? 'Follow zoom' : 'Fixed window'
    focusSound.setAttribute('aria-pressed', follow)
    audio?.levels(levels)
    show()
    if (save) try { localStorage.setItem(KEY, JSON.stringify(saved)) } catch {}
  }
  for (const key of sliders) {
    const value = saved[key]
    if (Number.isFinite(value) && value >= 0 && value <= Number(nodes[key].max)) nodes[key].value = value
    nodes[key].addEventListener('input', () => apply(true))
  }
  focusSound.onclick = () => { follow = !follow; apply(true) }
  apply()

  async function sync() {
    const current = ++revision
    clearTimeout(timer)
    show()
    if (!wanted || document.hidden) {
      audio?.audible(false)
      if (ctx) timer = setTimeout(() => ctx.suspend().catch(() => {}), 300)
      return
    }
    try {
      if (!ctx) {
        ctx = new AudioContext({ latencyHint: 'playback', sampleRate: 32000 })
        // An optional platform hint must never prevent playback.
        try { if (navigator.audioSession) navigator.audioSession.type = 'playback' } catch {}
      }
      const wake = ctx.resume()
      pending ??= recordings(ctx).then(bank => stottSound(ctx, bank, name => { title = name; show() }))
      const [ready] = await Promise.all([pending, wake])
      if (current !== revision) return
      audio = ready
      apply()
      audio.audible(true)
      last = -Infinity
      show()
    } catch (error) {
      if (current !== revision) return
      pending = null
      wanted = false
      ctx?.suspend().catch(() => {})
      show()
      song.textContent = 'Tap the speaker to retry'
      panel(true)
      console.warn(error)
    }
  }
  function turn(on) {
    wanted = on
    if (on && silent()) {
      panel(true)
    }
    sync()
  }
  speaker.onclick = () => turn(!wanted)
  next.onclick = () => audio?.next()
  document.addEventListener('visibilitychange', sync)
  // A seasonal reload may need another gesture to unlock the audio context.
  addEventListener('pointerdown', () => {
    if (wanted && ctx && ctx.state !== 'running') ctx.resume().catch(() => {})
  }, { passive: true })
  return {
    turn, panel, get on() { return wanted }, get open() { return !nodes.mix.hidden },
    get playing() { return { state: ctx?.state ?? 'none', name: title, status: audio?.status() } },
    tick(ms, scene) {
      if (!wanted || !audio || document.hidden || ms - last < 110) return
      last = ms
      const s = parkScene(scene(), follow)
      audio.update(s)
      const label = s.snow > .1 ? 'Snow' : s.rain > .1 ? 'Rain' : s.night ? 'After hours'
        : s.hour < 10 ? 'Morning' : s.hour < 14 ? 'Lunch' : s.hour < 17 ? 'Afternoon' : 'Evening'
      if (soundScene.textContent !== label) soundScene.textContent = label
    },
  }
}
