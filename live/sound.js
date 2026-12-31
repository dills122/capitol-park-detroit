// Two SDK mixes share the Stott's ceiling and short façade reflections.
// Isolate La Lanterna so its fader cannot turn up footsteps or traffic.
import { createSound, soundFrame } from './kit/page/sound/adaptive.js'
import { titles, playlists } from './music.js'

export function stottSound(ctx, bank, announce, phaseSeed = Date.now()) {
  const gain = (dest, value = 1) => {
    const g = ctx.createGain()
    g.gain.value = value
    g.connect(dest)
    return g
  }
  const limit = ctx.createDynamicsCompressor()
  limit.threshold.value = -10
  limit.ratio.value = 12
  limit.attack.value = .003
  limit.knee.value = 6
  limit.release.value = .24
  const ceiling = ctx.createWaveShaper()
  ceiling.curve = Float32Array.from({ length: 8193 }, (_, i) => {
    const x = i / 4096 - 1, a = Math.abs(x)
    return Math.sign(x) * (a < .54 ? a : .54 + .3 * Math.tanh((a - .54) / .3))
  })
  limit.connect(ceiling).connect(ctx.destination)
  const master = gain(limit, 0), outside = gain(master), music = gain(master, .78)
  const low = ctx.createBiquadFilter(), high = ctx.createBiquadFilter(), space = gain(master)
  low.type = 'highpass'
  low.frequency.value = 280
  high.frequency.value = 2450
  outside.connect(low).connect(high)
  for (const [seconds, x, amount] of [[.041, -.71, .094], [.072, .56, .072], [.107, -.18, .039]]) {
    const delay = ctx.createDelay(.15), pan = ctx.createStereoPanner()
    delay.delayTime.value = seconds
    pan.pan.value = x
    high.connect(delay).connect(pan).connect(gain(space, amount))
  }

  const { tables, glass0, glass1, ...streetBank } = bank
  const options = { distant: true, phaseSeed, outputs: { street: outside, music } }
  const street = createSound(ctx, streetBank, announce, {
    ...options, titles, playlists, passGain: .83, passRate: .95, passGap: 2.4,
  })
  const dining = createSound(ctx, { tables, glass0, glass1 }, undefined, options)
  let prior, people = 1
  return {
    levels({ music, street: city, tables, trafficTrim, peopleTrim, weatherTrim }) {
      people = peopleTrim
      street.levels(music, city)
      // Two separate voice beds can fill at once at lunch. Leave the same
      // headroom for the music as at the other Stott window.
      street.trims(trafficTrim, .66 * peopleTrim, weatherTrim)
      dining.levels(0, .6 * tables)
      dining.trims(1, peopleTrim, 1)
    },
    next: () => street.next(),
    audible(on) {
      master.gain.setTargetAtTime(on ? 1 : 0, ctx.currentTime, on ? .34 : .034)
    },
    update(scene) {
      const { diners, people: walkers, cars, ...world } = scene
      // The day clock can jump independently of the clock driving footsteps.
      if (prior && Math.abs((world.dateKey + world.hour - prior.dateKey - prior.hour) * 3600 -
          (world.seconds - prior.seconds) * world.speed) > 5) {
        street.reset()
        dining.reset()
      }
      prior = scene
      if (world.speed > 1) world.seconds = (world.dateKey + world.hour) * 3600
      const hush = 1 - .45 * world.snow - .16 * world.winter
      space.gain.setTargetAtTime(hush * (1 + .16 * world.wet), ctx.currentTime, .8)
      const frame = soundFrame({ ...world, diners })
      const events = []
      const slot = Math.floor(world.seconds / 19)
      if (frame.activity.diners >= 2 && world.seconds - slot * 19 < 1.2) {
        events.push({ id: 'plate/' + slot, key: 'glass' + (slot & 1), x: frame.tablePan,
          volume: .22 * people * frame.tableLevel, group: 'terrace', gap: 17 })
      }
      dining.update({ ...world, diners, events })
      street.update({ ...world, people: walkers, cars })
    },
    status() {
      const s = street.status(), patio = dining.status()
      return { ...s, activity: { ...s.activity, diners: patio.activity?.diners, dining: patio.activity?.dining },
        tables: patio.tables, tableEvents: patio.count }
    },
  }
}
