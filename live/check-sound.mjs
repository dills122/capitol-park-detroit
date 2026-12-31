// Check the actual speaker output in a muted browser, including each fader in isolation.
import assert from 'node:assert/strict'
import { open } from './chrome.mjs'
import { serve } from './serve.mjs'

const server = await serve()
let page
try {
  page = await open(server.url + '/?date=2026-07-15&at=12.5&sky=clear&t=9756', {
    width: 960, height: 640, ready: 'window.ready',
  })
  const { run, send } = page
  const key = async () => {
    for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: 'm', code: 'KeyM' })
  }
  assert.equal(await run('tuned.ears.playing.state'), 'none')
  assert.equal(await run("performance.getEntriesByType('resource').filter(r => r.name.endsWith('.mp3')).length"), 0)
  await run(`{
    const connect = AudioNode.prototype.connect
    AudioNode.prototype.connect = function(dest, ...rest) {
      if (dest instanceof AudioDestinationNode) {
        window.meter = this.context.createAnalyser()
        meter.fftSize = 8192
        connect.call(this, meter)
        AudioNode.prototype.connect = connect
      }
      return connect.call(this, dest, ...rest)
    }
  }`)
  await key()
  const started = await run(`(async () => {
    for (let n = 0; n < 200; n++) {
      if (tuned.ears.playing.status?.track) return tuned.ears.playing
      await new Promise(resolve => setTimeout(resolve, 100))
    }
    return tuned.ears.playing
  })()`)
  assert.equal(started.state, 'running')
  assert.equal(started.status?.track, 'stone')
  assert.ok(started.status.activity.diners > 3)
  for (const id of ['music', 'street', 'tables']) {
    const db = await run(`(async () => {
      for (const key of ['music', 'street', 'tables']) {
        const slider = document.getElementById(key)
        slider.value = key === '${id}' ? slider.defaultValue : 0
        slider.dispatchEvent(new Event('input', { bubbles: true }))
      }
      const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
      await delay(1800)
      const data = new Float32Array(meter.fftSize)
      let sum = 0
      for (let i = 0; i < 14; i++) {
        await delay(100)
        meter.getFloatTimeDomainData(data)
        for (const x of data) sum += x * x
      }
      return 10 * Math.log10(1e-15 + sum / (14 * data.length))
    })()`)
    console.log(id, db.toFixed(1), 'dBFS')
    assert.ok(db > -55 && db < -10, id + ' outside the expected range at lunch')
  }
  await key()
  await run('new Promise(resolve => setTimeout(resolve, 700))')
  assert.equal(await run('tuned.ears.playing.state'), 'suspended')
} finally {
  await page?.close()
  server.close()
}
