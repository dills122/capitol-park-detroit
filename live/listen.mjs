// Hears the live painting without speakers: records some seconds at chosen moments, says how loud they are and whether anything clicks, and can keep them as .wav files and pictures of the sound.
// node listen.mjs out-folder seconds name:season:sky:hour:cx:cy:h ...   (h: height seen, 1 = everything)
import { open } from './chrome.mjs'; import { serve } from './serve.mjs'; import { writeFileSync, mkdirSync } from 'node:fs'; import { deflateSync } from 'node:zlib'
const [out, long, ...jobs] = process.argv.slice(2), s = await serve(), RATE = 44100; mkdirSync(out, { recursive: true })
const db = (v) => (20 * Math.log10(Math.max(v, 1e-6))).toFixed(1)
export const look = (x, y, rate, file) => { // time to the right, pitch upward (100 Hz to 12 kHz), brighter is louder
  const W = 1100, H = 300, n = 2048, hop = Math.floor((x.length - n) / W), px = Buffer.alloc(H * (W * 3 + 1)), win = Float64Array.from({ length: n }, (_, i) => .5 - .5 * Math.cos(2 * Math.PI * i / n)); for (let c = 0; c < W; c++) { const re = new Float64Array(n), im = new Float64Array(n); for (let i = 0; i < n; i++) re[i] = (x[c * hop + i] + y[c * hop + i]) * win[i]; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) [re[i], re[j]] = [re[j], re[i]] } for (let l = 2; l <= n; l <<= 1) { const a = -2 * Math.PI / l; for (let i = 0; i < n; i += l) for (let k = 0; k < l / 2; k++) { const u = Math.cos(a * k), v = Math.sin(a * k), p = i + k, q = p + l / 2, r = re[q] * u - im[q] * v, m = re[q] * v + im[q] * u; re[q] = re[p] - r; im[q] = im[p] - m; re[p] += r; im[p] += m } }
    for (let r = 0; r < H; r++) { const f = 100 * 120 ** (r / H), k = f * n / rate, i = Math.floor(k), v = Math.hypot(re[i], im[i]) * (1 - k + i) + Math.hypot(re[i + 1], im[i + 1]) * (k - i), g = Math.max(0, Math.min(1, (20 * Math.log10(v + 1e-6) + 55) / 80)), o = (H - 1 - r) * (W * 3 + 1) + 1 + c * 3; px[o] = 255 * Math.min(1, g * 1.7); px[o + 1] = 255 * g * g; px[o + 2] = 255 * (.25 * g + .75 * g ** 4) } }
  const crc = (b) => { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c >>> 1 ^ (c & 1 ? 0xedb88320 : 0) } return ~c >>> 0 }, part = (t, d) => { const h = Buffer.alloc(8), e = Buffer.alloc(4); h.writeUInt32BE(d.length); h.write(t, 4); e.writeUInt32BE(crc(Buffer.concat([h.subarray(4), d]))); return Buffer.concat([h, d, e]) }, ih = Buffer.alloc(13); ih.writeUInt32BE(W); ih.writeUInt32BE(H, 4); ih.set([8, 2, 0, 0, 0], 8); writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), part('IHDR', ih), part('IDAT', deflateSync(px)), part('IEND', Buffer.alloc(0))])) }
try { await Promise.all(jobs.map(async (j) => { const [name, season, sky, hour, cx = .8889, cy = .5, h = 1] = j.split(':'), p = await open(`${s.url}/?still=1&season=${season}&sky=${sky}&w=320&h=180&fine=3`, { width: 640, height: 360, ready: 'window.ready', wait: 60000 })
  try { const raw = await p.run(`(async()=>{
    const { stottSound } = await import('./sound.js'), { recordings } = await import('./music.js')
    const { parkScene } = await import('./park-sound.js'), { SEASONS } = await import('./season.js')
    const { wall } = await import('./clock.js'), { ASPECT } = await import('./stage.js')
    const long = ${long}, rate = ${RATE}, ctx = new OfflineAudioContext(2, rate * long, rate)
    const season = ${JSON.stringify(season)}, day = ${Number(process.env.DAY ?? 0)}, H = ${Number(hour)}
    const start = wall(SEASONS[season].day), h = ${Number(h)}, w = h * ASPECT
    const view = { x: ${Number(cx)} - w / 2, y: ${Number(cy)} - h / 2, w, h }
    const sound = stottSound(ctx, await recordings(ctx, true), undefined, 4321)
    sound.levels({ music: .3, street: .2, tables: .2, peopleTrim: 1, trafficTrim: 1, weatherTrim: 1 })
    sound.audible(true)
    function at(t) {
      const speed = day ? day * 3600 / long : 1, all = start + H + t * speed / 3600
      const seconds = 1022 + (H - 20) * 3600 + t
      const cars = api.draw(seconds, {}, false, true, all)
      sound.update(parkScene({ stage: api.stage, aspect: ASPECT, season, view, cars,
        ...api.cast.streetLife, seconds, all, moving: true, speed }, true))
    }
    at(0)
    for (let t = .128; t < long - .004; t += .128) ctx.suspend(t).then(() => { at(t); ctx.resume() })
    const b=await ctx.startRendering(),i=new Int16Array(b.length*2);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let k=0;k<d.length;k++)i[k*2+c]=Math.max(-1,Math.min(1,d[k]))*32767}let o='';const u=new Uint8Array(i.buffer);for(let k=0;k<u.length;k+=32768)o+=String.fromCharCode(...u.subarray(k,k+32768));return btoa(o)})()`)
    const pcm = Buffer.from(raw, 'base64'), a = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length / 2), L = Float32Array.from({ length: a.length / 2 }, (_, i) => a[i * 2] / 32768), R = Float32Array.from({ length: a.length / 2 }, (_, i) => a[i * 2 + 1] / 32768), skip = RATE * 4, parts = []; let top = 0, clicks = 0
    for (let i = skip; i + RATE <= L.length; i += RATE) { let q = 0; for (let k = 0; k < RATE; k++) q += L[i + k] ** 2 + R[i + k] ** 2; parts.push(Math.sqrt(q / RATE / 2)) } for (const x of [L, R]) for (let i = skip; i < x.length; i++) top = Math.max(top, Math.abs(x[i]))
    // a click: one step far bigger than anything around it
    for (const x of [L, R]) for (let i = skip; i < x.length - 512; i += 256) { let most = 0, sum = 0; for (let k = 1; k < 512; k++) { const v = Math.abs(x[i + k] - x[i + k - 1]); sum += v; most = Math.max(most, v) } if (most > .02 && most > 14 * sum / 511) clicks++ }
    const w = Buffer.alloc(44); w.write('RIFF'); w.writeUInt32LE(36 + pcm.length, 4); w.write('WAVEfmt ', 8); w.writeUInt32LE(16, 16); w.writeUInt16LE(1, 20); w.writeUInt16LE(2, 22); w.writeUInt32LE(RATE, 24); w.writeUInt32LE(RATE * 4, 28); w.writeUInt16LE(4, 32); w.writeUInt16LE(16, 34); w.write('data', 36); w.writeUInt32LE(pcm.length, 40); writeFileSync(`${out}/${name}.wav`, Buffer.concat([w, pcm])); look(L.subarray(skip), R.subarray(skip), RATE, `${out}/${name}.png`)
    let jump = 0; for (let i = 1; i < parts.length; i++) jump = Math.max(jump, Math.abs(20 * Math.log10(parts[i] / parts[i - 1]))); console.log(name.padEnd(16), 'loudness', db(Math.sqrt(parts.reduce((a, b) => a + b * b, 0) / parts.length)), 'dB, quietest second', db(Math.min(...parts)), 'loudest', db(Math.max(...parts)), '| peak', db(top), '| biggest change in a second', jump.toFixed(1), 'dB | clicks', clicks); for (const x of p.problems) console.log('problem:', name, x.slice(0, 400)) } finally { await p.close() } })) } finally { s.close() }
