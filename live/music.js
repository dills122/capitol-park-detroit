// The music in the room you look out from: two pieces, one after the other, with a while of nothing but the park between them.
const PIECES = [['music/warm-stone.mp3', 'Warm Stone'], ['music/after-eleven.mp3', 'After Eleven']]
export class Music {
  /** out: where to play; say: told the name of what plays, '' in between */
  constructor(ctx, out, say = () => {}) { this.ctx = ctx; this.out = out; this.say = say; this.which = -1; this.due = 0; this.kept = [] }
  #get(i) { return this.kept[i] ??= fetch(PIECES[i][0]).then((r) => { if (!r.ok) throw new Error(PIECES[i][0] + ' is missing'); return r.arrayBuffer() }).then((b) => this.ctx.decodeAudioData(b)).catch((e) => { this.kept[i] = null; throw e }) }
  async cue(i) { const { ctx } = this, turn = this.turn = {}; this.which = i; this.due = Infinity; if (this.now) { const { g, s } = this.now; g.gain.setTargetAtTime(0, ctx.currentTime, .16); s.stop(ctx.currentTime + 1); this.now = null }
    let b; try { b = await this.#get(i) } catch { if (this.turn === turn) { this.due = ctx.currentTime + 60; this.say('') } return } if (this.turn !== turn) return
    const g = ctx.createGain(), s = ctx.createBufferSource(), t = ctx.currentTime; g.gain.value = 0; g.gain.setTargetAtTime(1, t, .6); g.connect(this.out); s.buffer = b; s.connect(g); s.start(t); this.now = { g, s, end: t + b.duration }; this.due = t + b.duration + 34 + 26 * Math.random(); this.say(PIECES[i][1]) }
  next() { return this.cue(1 - Math.max(0, this.which)) }
  /** ask often. dark: 0 by day, 1 at night, which decides what comes first */
  tick(dark) { const t = this.ctx.currentTime; if (this.now && t >= this.now.end) { this.now = null; this.say('') } if (t >= this.due) this.cue(this.which < 0 ? +(dark >= .5) : 1 - this.which) }
}
