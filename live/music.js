// The Stott programme. Keep the two existing masters at their original URLs.
export const titles = {
  stone: 'Warm Stone', eleven: 'After Eleven', jazz3: '3 (jazz)', jazz2: '2 (jazz)',
  moon: 'Moon Unit', waiting: 'Waiting Around', still: 'Still Life', wet: 'Wetlands',
}
export const playlists = {
  morning: ['jazz3', 'stone', 'jazz2'],
  day: ['stone', 'jazz3', 'moon', 'jazz2'],
  dusk: ['moon', 'eleven', 'jazz2'],
  night: ['eleven', 'waiting', 'still'],
  wet: ['wet', 'eleven', 'waiting'],
  snow: ['still', 'stone', 'wet'],
}

const originals = { stone: 'music/warm-stone.mp3', eleven: 'music/after-eleven.mp3' }
export const effects = [
  'wind', 'leaves', 'birds', 'rain', 'sill', 'plaza', 'hushed', 'tables',
  'heel', 'crunch', 'glass0', 'glass1', ...Array.from({ length: 9 }, (_, i) => 'car' + i),
]

// Fetch effects on the first gesture. Only decode a whole score when cued.
export async function recordings(ctx, offline = false) {
  async function load(key) {
    const url = new URL(originals[key] ?? 'audio/' + key + '.mp3', import.meta.url)
    const response = await fetch(url)
    if (!response.ok) throw Error('Cannot load ' + url.pathname)
    return ctx.decodeAudioData(await response.arrayBuffer())
  }
  const keys = offline ? [...effects, ...Object.keys(titles)] : effects
  const clips = await Promise.allSettled(keys.map(load))
  const bank = { load }
  clips.forEach((clip, i) => {
    if (clip.status === 'fulfilled') bank[keys[i]] = clip.value
    else console.warn(clip.reason)
  })
  if (!effects.some(key => bank[key])) throw Error('Street recordings unavailable')
  return bank
}
