// Two phones, one fight.
//
// Each phone runs the whole fight itself. Only thumbs travel: a step of the fight is two bytes. My own presses take effect
// after a few steps (DELAY), which hides most of the distance. Their presses are guessed ("still doing what they last did")
// until they arrive. When a guess was wrong, the fight goes back to that step, plays forward again with the truth, and only
// the corrected picture is shown. The rules use nothing but + - * / and whole-number tricks, so two phones that get the same
// presses always end up in exactly the same fight. check() proves that while people play.
export const DELAY = 3, WINDOW = 14, BEAT = 4, GAP = 2, TAIL = 30;   // TAIL: how long after the end the final check number is taken

const clamp = (v, a, b) => v < a ? a : v > b ? b : v, KEYS = ['L', 'H', 'J', 'F', 'B', 'down'];
export const pack = i => { let v = Math.round(clamp(i.x || 0, -1, 1) * 7) + 7; KEYS.forEach((k, n) => { if (i[k]) v |= 16 << n; }); return v | (i.D > 0 ? 1024 : i.D < 0 ? 2048 : 0); };
export const unpack = v => { const o = { x: ((v & 15) - 7) / 7 }; KEYS.forEach((k, n) => { o[k] = v & 16 << n ? 1 : 0; }); o.D = v & 1024 ? 1 : v & 2048 ? -1 : 0; return o; };
const spots = F => F.f.map(p => ({ x: p.x, y: p.y }));
const HELD = 15 | 256 | 512, EMPTY = 7;   // walking, blocking and pulling down are guessed to go on; a tap is never guessed

// The whole state of a fight, copied and put back. The move tables (kit) never change, so they are shared.
const copy = v => { if (v === null || typeof v !== 'object') return v; if (Array.isArray(v)) return v.map(copy); const o = {}; for (const k in v) o[k] = k === 'kit' ? v[k] : copy(v[k]); return o; };
export const save = F => { const o = {}; for (const k of Object.keys(F)) if (k !== 'events') o[k] = copy(F[k]); return o; };
export const load = (F, s) => { for (const k of Object.keys(F)) if (k !== 'events' && !(k in s)) delete F[k]; for (const k in s) F[k] = copy(s[k]); };
export function check(F) {
  let h = 2166136261; const eat = v => { if (v === null || v === undefined) v = -1; if (typeof v === 'number') { const b = new Float64Array([v]), w = new Uint32Array(b.buffer); for (const x of w) { h ^= x; h = Math.imul(h, 16777619); } } else if (typeof v === 'string') { for (let i = 0; i < v.length; i++) { h ^= v.charCodeAt(i); h = Math.imul(h, 16777619); } } else if (typeof v === 'boolean') eat(v ? 1 : 0); else for (const k of Object.keys(v).sort()) if (k !== 'kit' && k !== 'events') { eat(k); eat(v[k]); } };
  eat(F.seed); eat(F.t); eat(F.stop); eat(F.daze); eat(F.over); for (const p of F.f) eat(p); return h >>> 0;
}

// What lasts on screen (cloth tearing, the end) is only shown once it is certain. Everything else shows at once.
const same = (a, b) => a.type === b.type && a.who === b.who && a.by === b.by && a.move === b.move && a.slot === b.slot;
const lasting = e => e.type === 'dazed' || e.type === 'finish' || e.type === 'end' || e.type === 'time' || e.type === 'hit' && (e.off || e.last);

export class Duel {
  // F: a fresh Fight, the same on both phones. seat: 0 or 1. send(bytes): to the other phone. clock(): milliseconds.
  constructor({ F, seat, send, clock = () => performance.now(), delay = DELAY }) {
    Object.assign(this, { F, seat, send, clock, delay }); this.at = 0; this.mine = new Map(); this.theirs = new Map(); this.used = new Map(); this.snaps = new Map(); this.shown = new Map();
    this.got = delay - 1; this.sure = -1; this.out = []; this.next = delay; this.quiet = 0; this.wrong = Infinity; this.last = EMPTY; this.waited = 0; this.lead = 0; this.ping = null; this.peerAt = 0; this.peerT = 0; this.peerSeen = 0; this.bad = null; this.sums = new Map(); this.said = new Map();
    this.final = null; this.slid = null; this.was = spots(F);   // final: who won, when, and the check number, once both phones are sure. slid: how far a correction moved each body. was: where they stood before this step
    this.stats = { back: 0, steps: 0, deepest: 0, stalls: 0, sent: 0 }; for (let i = 0; i < delay; i++) { this.mine.set(i, EMPTY); this.theirs.set(i, EMPTY); }
  }
  // How much slower my clock should run so both phones stay level. 1 is normal speed.
  get pace() { return this.lead > 1 ? 1 - Math.min(.12, (this.lead - 1) * .025) : 1; }
  // One step of the fight with my thumbs. Gives back what happened, or null if we must wait for the other phone.
  tick(input) {
    if (this.at - this.got > WINDOW) { this.waited++; this.stats.stalls++; this.flush(true); return null; } this.waited = 0;
    const put = this.at + this.delay, v = pack(input); if (!this.mine.has(put)) { this.mine.set(put, v); this.out.push(v); this.quiet++; const before = this.mine.get(put - 1); this.fresh = this.fresh || v !== before || (v & ~HELD) !== 0; } this.flush();
    const old = spots(this.F), fixed = this.wrong < this.at, events = this.catchUp(); this.was = spots(this.F); this.slid = fixed ? this.was.map((p, i) => ({ x: old[i].x - p.x, y: old[i].y - p.y })) : null; this.snaps.set(this.at, save(this.F)); events.push(...this.play(this.at)); this.at++; this.settle(events); return events;
  }
  guess(f) { const v = this.theirs.get(f); return v !== undefined ? v : this.last & HELD; }
  play(f, again) {
    const me = this.mine.get(f) ?? EMPTY, foe = this.guess(f), pair = this.seat ? [foe, me] : [me, foe]; this.used.set(f, foe); this.stats.steps++; const now = this.F.step(pair.map(unpack)).map(e => ({ ...e })), old = this.shown.get(f) || [], list = [], out = [];
    for (const e of now) {
      const keep = { e, soft: false, hard: false }, near = [f, f - 1, f + 1, f - 2, f + 2, f - 3, f + 3].map(n => (n === f ? old : this.shown.get(n) || []).find(o => !o.taken && same(o.e, e))).find(Boolean); if (near) { near.taken = true; keep.soft = near.soft; keep.hard = near.hard; }
      if (!keep.soft && !(lasting(e) && e.type !== 'hit')) { keep.soft = true; out.push(e.type === 'hit' && lasting(e) ? { ...e, off: false, guess: true } : e); } list.push(keep);
    } for (const l of this.shown.values()) for (const o of l) o.taken = false; this.shown.set(f, list); return out;
  }
  catchUp() {
    if (this.wrong >= this.at) { this.wrong = Infinity; return []; } const from = this.wrong, deep = this.at - from, out = []; this.wrong = Infinity; this.stats.back++; this.stats.deepest = Math.max(this.stats.deepest, deep); load(this.F, this.snaps.get(from));
    for (let f = from; f < this.at; f++) { if (f > from) this.snaps.set(f, save(this.F)); out.push(...this.play(f, true)); } return out;
  }
  // Steps for which both phones' presses are known can never change again.
  settle(events) {
    const till = Math.min(this.got, this.at - 1); for (let f = this.sure + 1; f <= till; f++) {
      for (const o of this.shown.get(f) || []) if (lasting(o.e) && !o.hard) { o.hard = true; events.push(o.e.type === 'hit' ? { ...o.e, type: 'broke' } : o.e); }
      const s = f + 1 === this.at ? this.F : this.snaps.get(f + 1); if (f % 60 === 59) this.sum(f + 1, s);
      if (!this.final && s.over && s.t === s.over.t + TAIL) this.final = { win: s.over.win, t: s.over.t, sum: check(s) };
    } if (till > this.sure) { this.sure = till; for (const m of [this.shown, this.used, this.theirs, this.mine, this.snaps]) for (const k of m.keys()) if (k < till - 4) m.delete(k); }
  }
  // Everything lasting that was not shown yet, for when the other phone is gone for good.
  rest() { const out = []; for (const l of this.shown.values()) for (const o of l) if (lasting(o.e) && !o.hard) { o.hard = true; out.push(o.e.type === 'hit' ? { ...o.e, type: 'broke' } : o.e); } return out; }
  sum(f, s) { const n = check(s); this.tried = (this.tried || 0) + 1; this.sums.set(f, n); const b = new DataView(new ArrayBuffer(9)); b.setUint8(0, 2); b.setUint32(1, f); b.setUint32(5, n); this.post(b.buffer); this.compare(f); }
  compare(f) { if (this.sums.has(f) && this.said.has(f)) { if (this.sums.get(f) !== this.said.get(f) && !this.bad) this.bad = f; this.sums.delete(f); this.said.delete(f); this.matched = (this.matched || 0) + 1; } }
  post(b) { this.stats.sent++; this.send(b); }
  // A press goes out at once (at most every GAP steps). With nothing new, a beat every few steps lets the other phone be sure.
  flush(force) {
    if (!this.out.length && !force) return; if (force ? this.clock() - (this.sentAt || 0) < 200 : !(this.fresh && this.quiet >= GAP || this.quiet >= BEAT)) return; const n = this.out.length, b = new DataView(new ArrayBuffer(18 + n * 2)), t = this.clock() >>> 0;
    b.setUint8(0, 1); b.setUint8(1, n); b.setUint32(2, this.next); b.setUint32(6, this.at); b.setUint32(10, t); b.setUint32(14, this.peerT ? this.peerT + Math.min(5000, t - this.peerSeen) >>> 0 : 0); this.out.forEach((v, i) => b.setUint16(18 + i * 2, v)); this.next += n; this.out = []; this.quiet = 0; this.fresh = false; this.sentAt = this.clock(); this.post(b.buffer);
  }
  // Bytes from the other phone. Anything odd is dropped: they could be sending rubbish on purpose.
  hear(buf) {
    const b = new DataView(buf), kind = b.byteLength && b.getUint8(0); if (kind === 2 && b.byteLength === 9) { const f = b.getUint32(1); if (f < this.at + 600) { this.said.set(f, b.getUint32(5)); this.compare(f); } return true; } if (kind !== 1 || b.byteLength < 18) return false; const n = b.getUint8(1), from = b.getUint32(2); if (b.byteLength !== 18 + n * 2 || from !== this.got + 1 || from + n > this.at + 600) return false;
    for (let i = 0; i < n; i++) { const v = b.getUint16(18 + i * 2), f = from + i; if ((v & 15) > 14 || v > 4095) return false; this.theirs.set(f, v); this.last = v; if (f < this.at && this.used.get(f) !== v) this.wrong = Math.min(this.wrong, f); this.got = f; }
    const now = this.clock() >>> 0, back = b.getUint32(14); this.peerAt = b.getUint32(6); this.peerT = b.getUint32(10); this.peerSeen = now; if (back) { const p = now - back; if (p >= 0 && p < 5000) this.ping = this.ping === null ? p : this.ping * .9 + p * .1; }
    const ahead = this.at - (this.peerAt + (this.ping ?? 0) / 2 / (1000 / 60)); this.lead = this.lead * .92 + ahead * .08; return true;
  }
}
