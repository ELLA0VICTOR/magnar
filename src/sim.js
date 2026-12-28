// Magnar, the rules of a fight. No pictures, no sound, no clock: one call to step() is 1/60 of a second.
// The same button presses always give the same fight, which is what an online version needs.
export const STAGE = 4.1, G = 21, LIFE = 100, LOW = 30, FULL = 100, SLOTS = ['headband', 'robe', 'left sleeve', 'right sleeve', 'left leg wrap', 'right leg wrap'];
// Cloth: what they wear on each part softens the blows there until it has taken as much as it can. Then it tears off, and that part hurts more.
export const PLATE = [16, 26, 13, 13, 15, 15], SOAK = .55;
// start: wind-up, on: frames that can hit, end: recovery. hurt: life lost on bare skin. zone: what it lands on.
// low: hits crouched and standing guards alike, air: thrown in the air. stun: how long they reel. guard: how long a block holds them. pop: how high it lifts them.
// next: what Hit does after it lands, then: what Smash does after it lands, link: how soon after landing the next blow can start.
const M = (o) => ({ on: 3, stop: 5, up: 0, gain: 6, link: 5, ...o });
const kit = (who, o, m) => { const c = k => k + who, d = {
    jab: M({ hurt: 3, zone: [2, 3], start: 7, end: 10, reach: 1.20, push: .9, kick: 1.4, stun: 19, guard: 11, next: 'cross', then: 'smash', clip: c('jab') }),
    cross: M({ hurt: 4, zone: [0], start: 8, end: 13, reach: 1.26, push: 1.6, kick: 1.5, stun: 23, guard: 12, next: 'hook', then: 'up', clip: c('cross') }),
    hook: M({ hurt: 6, zone: [1], start: 10, end: 19, reach: 1.32, push: 2.2, kick: 2.0, stun: 27, guard: 14, stop: 7, next: 'boot', then: 'smash', clip: c('hook') }),
    boot: M({ hurt: 8, zone: [1], start: 12, end: 24, reach: 1.45, push: 2.6, kick: 6.4, stun: 30, guard: 16, stop: 10, down: 1, up: 2.4, gain: 8, clip: c('boot') }),
    smash: M({ hurt: 13, zone: [0], start: 20, on: 4, end: 24, reach: 1.44, push: 3.4, kick: 6.2, stun: 40, guard: 17, stop: 12, breaks: 1, down: 1, up: 2.6, gain: 10, clip: c('smash') }),
    up: M({ hurt: 8, zone: [0, 1], start: 14, on: 4, end: 26, reach: 1.30, push: 2.0, kick: 1.1, stun: 40, guard: 15, stop: 11, takes: 1, down: 1, pop: 1, up: 5.9, gain: 8, next: 'jab', then: 'smash', link: 9, clip: c('up') }),
    low: M({ hurt: 4, zone: [4, 5], start: 9, end: 16, reach: 1.24, push: .8, kick: 1.2, stun: 21, guard: 10, low: 1, then: 'up', clip: 'low' }),
    air: M({ hurt: 7, zone: [0, 1], start: 8, on: 12, end: 6, reach: 1.28, push: 0, kick: 2.6, stun: 26, guard: 13, stop: 7, air: 1, clip: c('air') }),
    fury: M({ hurt: 21, zone: [1], start: 16, on: 6, end: 25, reach: 1.62, push: 6.2, kick: 8.8, stun: 50, guard: 24, stop: 16, breaks: 1, down: 1, fury: 1, up: 3.2, gain: 0, clip: c('fury') }) };
  // life, plate: what they start with. parry: steps a last-moment block has. chip: what a plain block costs. rest, slip: between dashes, and how long a hop back slips past a blow. start: fury at the bell. wind: life that comes back once. balm: how much of the first blow gets through (0: no balm).
  for (const k in m) d[k] = M({ ...d[k], ...m[k] }); return { reach: 0, back: o.speed * .78, letter: who, life: LIFE, plate: PLATE, parry: 7, chip: 1, rest: 34, slip: 7, start: 0, wind: 0, balm: 0, ...o, ...d }; };
export const KIT = {
  korr: kit('K', { name: 'Korr', speed: 2.55, jump: 6.5, tough: .84, width: .55 }, { jab: { hurt: 4 }, cross: { start: 9, hurt: 5 }, hook: { start: 12, end: 21, hurt: 8, reach: 1.38 }, boot: { start: 13, hurt: 9 }, smash: { start: 22, hurt: 15, kick: 6.8 }, up: { start: 16, hurt: 9 }, fury: { start: 18, hurt: 23, zone: [1], reach: 1.60, kick: 4.4, up: 4.0 } }),
  sefa: kit('S', { name: 'Sefa', speed: 3.10, jump: 7.2, tough: 1.03, width: .47 }, { jab: { start: 6, end: 9 }, cross: { start: 7, end: 12 }, hook: { start: 11, reach: 1.42 }, boot: { start: 13, reach: 1.52 }, smash: { start: 19, reach: 1.52, hurt: 12 }, up: { start: 13, reach: 1.44, hurt: 7 }, fury: { start: 18, on: 7, zone: [0] }, air: { start: 7, on: 13, reach: 1.34 } }),
  kesh: kit('M', { name: 'Kesh', speed: 2.75, jump: 6.8, tough: 1.0, width: .49 }, { jab: { reach: 1.24, zone: [1] }, cross: { reach: 1.30 }, hook: { zone: [0], reach: 1.24, start: 10 }, boot: { zone: [1], reach: 1.42 }, smash: { start: 21, zone: [1], reach: 1.40 }, up: { start: 14, reach: 1.42 }, fury: { start: 24, hurt: 14, twice: { at: 9, hurt: 8, zone: [1], reach: 1.6 }, reach: 1.75 } }),
  vara: kit('V', { name: 'Vara', speed: 2.95, jump: 7.0, tough: 1.03, width: .49 }, { jab: { zone: [2, 3], start: 7, reach: 1.24 }, cross: { zone: [1], start: 8, reach: 1.30, hurt: 5 }, hook: { zone: [0], start: 11, reach: 1.36, hurt: 7 }, boot: { zone: [0], start: 10, reach: 1.40 }, smash: { start: 20, zone: [1], reach: 1.46 }, up: { start: 15 }, fury: { start: 17, on: 7, zone: [0], hurt: 21, reach: 1.70 } }) };
// Named combos: what you press, and what the crowd calls it.
export const NAMED = {
  korr: { LLLL: 'Falling rock', LLHLH: 'Split the stone', LLLH: 'Rolling thunder', 'dHLLH': 'Rockslide' },
  sefa: { LLLL: 'White water', LLHLH: 'High tide', LLLH: 'Crosscurrent', 'dHLLH': 'Undertow' },
  kesh: { LLLL: 'Slow breath', LLHLH: 'Open palm', LLLH: 'Paper cut', 'dHLLH': 'Still water' },
  vara: { LLLL: 'Four claws', LLHLH: 'Red tail', LLLH: 'White tooth', 'dHLLH': 'First snow' } };
const CODE = { jab: 'L', cross: 'L', hook: 'L', boot: 'L', smash: 'H', up: 'H', low: 'd', air: 'A', fury: 'F' };
import { FINISH, CUT } from './show.js'; import { dress } from './gear.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sign = Math.sign;
export class Fight {
  constructor(seed = 1, who = ['korr', 'kesh'], gear = []) {
    this.seed = seed >>> 0 || 1; this.t = 0; this.stop = 0; this.over = null; this.daze = -1; this.show = -1; this.events = []; this.late = 60 * 70; this.clock = 60 * 99;
    const kits = who.map((k, i) => dress(KIT[k], gear[i])); this.f = who.map((k, i) => ({ i, kit: kits[i], who: k, x: i ? 1.35 : -1.35, y: 0, vx: 0, vy: 0, face: i ? -1 : 1, st: 'idle', n: 0, move: null, hit: false, ground: true, life: kits[i].life, wind: kits[i].wind, balm: kits[i].balm, plate: kits[i].plate.slice(), log: '', routes: [], sum: 0, dash: 0, rest: 0, fury: kits[i].start, held: 0, stun: 0, safe: 0, chip: 0, combo: 0, taken: 0, chain: 0, stale: [], tired: 0, hold: 0, edge: 0, off: 0, landed: 0, blocked: 0, worst: 0, parry: 0, buf: { L: 0, H: 0, J: 0, F: 0, D: 0 } }));
  }
  rnd() { let t = this.seed += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  say(type, o) { this.events.push({ type, t: this.t, ...o }); }
  step(inputs) {
    this.events.length = 0; this.t++;
    for (const p of this.f) { const i = inputs[p.i] || {}; for (const k of 'LHJFD') p.buf[k] = i[k] ? k === 'L' || k === 'H' ? 12 : 8 : Math.max(0, p.buf[k] - (this.stop ? 0 : 1)); if (i.D) p.way = i.D; if (i.L || i.H) p.dn = i.down ? 1 : 0; }
    if (this.stop > 0) { this.stop--; return this.events; }
    for (const p of this.f) this.act(p, inputs[p.i] || {}); for (const p of this.f) this.body(p); this.apart(); if (!this.over) this.strike();
    if (!this.over && this.daze < 0 && this.t >= this.clock) { const [a, b] = this.f, w = a.life >= b.life ? 0 : 1; this.over = { win: w, t: this.t, move: 'time' }; this.say('time', { who: 1 - w }); } return this.events;
  }
  go(p, st, move = null) { p.open = 0; p.chase = false; p.st = st; p.n = 0; p.move = move; p.hit = false; p.hold = 0; }
  mv(p) { return p.kit[p.move]; }
  busy(p) { return p.st === 'attack' || p.st === 'hurt' || p.st === 'down' || p.st === 'rise' || p.st === 'guarded' || p.st === 'ko' || p.st === 'land' || p.st === 'dazed' || p.st === 'doomed' || p.st === 'finish'; }
  act(p, i) {
    if (p.tired) p.tired--; if (p.hold) { p.hold--; if (p.n) p.vx *= .8; if (p.n >= 3) return; } p.n++; if (p.safe) p.safe--; if (p.edge) p.edge--; if (p.parry) p.parry--; if (p.rest) p.rest--; const foe = this.f[1 - p.i], b = p.buf, x = clamp(i.x || 0, -1, 1);
    if (p.st !== 'hurt' && p.st !== 'down') { p.combo = 0; p.sum = 0; }
    if (this.over) { if (p.st === 'finish') return this.last(p, foe); if (p.st === 'dazed' || p.st === 'doomed') return; if (p.st === 'attack' && p.n > this.mv(p).start + this.mv(p).on + this.mv(p).end || p.st === 'hurt' || p.st === 'guarded' || p.st === 'block') this.go(p, 'idle'); if (p.ground) p.vx *= .82; if (p.st !== 'ko' && p.st !== 'attack' && p.st !== 'down') p.st = p.ground ? 'idle' : 'air'; return; }
    if (p.st === 'ko' || p.st === 'doomed') return;
    if (p.st === 'dazed') { p.vx *= .85; if (p.n > 190) { this.over = { win: foe.i, t: this.t, move: 'drop' }; this.go(p, 'ko'); p.bounced = 1; this.say('end', { who: p.i, by: foe.i, move: 'drop', dir: -p.face, x: p.x, y: 1 }); } return; }
    if (p.st === 'finish') return this.last(p, foe);
    if (this.daze === foe.i && b.F && p.ground && !this.busy(p) && Math.abs(foe.x - p.x) < 3) { b.F = 0; this.go(p, 'finish'); this.show = p.i; p.vx = foe.vx = 0; this.go(foe, 'doomed'); p.face = sign(foe.x - p.x) || p.face; foe.face = -p.face; this.stop = 16; this.say('finish', { who: p.i, x: p.x }); return; }
    if (p.st === 'down') { if (p.ground) p.vx *= .86; if (p.n > 34 && p.ground && !p.floor) p.floor = p.n; if (p.floor && p.n > p.floor + 14) { p.floor = 0; p.slammed = 0; p.taken = 0; this.go(p, 'rise'); p.safe = 56; } return; }
    if (p.st === 'rise') { p.vx = 0; if (p.n >= 44) { this.go(p, 'idle'); p.safe = 14; } return; }
    if (p.st === 'hurt') { if (p.n >= p.stun && p.ground) { this.go(p, 'idle'); } return; }
    if (p.st === 'guarded') { if (p.n >= p.stun) this.go(p, i.B ? 'block' : 'idle'); return; }
    if (p.st === 'land') { p.vx *= .8; if (p.n >= (p.lag || 4)) { p.lag = 0; this.go(p, 'idle'); } return; }
    if (p.st === 'attack') {
      const m = this.mv(p); if (p.n === 1 && p.ground) p.vx *= .3; if (p.n === m.start - 2 && m.push) p.vx = p.face * m.push; if (p.ground) p.vx *= p.n < m.start - 2 ? .8 : .86;
      // Once a string is landing, the next blow steps in after them, so a combo doesn't fall apart just because the first blow landed at arm's length.
      if (p.chase && p.ground && p.n > 1 && p.n <= m.start) { const gap = (foe.x - p.x) * p.face - (foe.ground ? 1.02 : 1.16); if (gap > 0) p.vx = p.face * Math.max(p.vx * p.face, Math.min(6.4, gap * 11)); }
      // The next blow of a string only comes if the last one touched them. What follows depends on the button: Hit goes on, Smash ends it or throws them up.
      if (p.hit && p.n >= m.start + (p.link || 1) + m.link) { const to = b.L ? m.next : b.H ? foe.ground || m.pop ? m.then : 'smash' : null; if (to) { b.L = b.H = 0; this.go(p, 'attack', to); p.chase = foe.st === 'hurt' || foe.st === 'down' && !foe.ground; if (to === 'smash') p.n = 7; this.say('swing', { who: p.i, move: to, quick: 1 }); return; } }
      if (m.twice && p.n === m.twice.at && !this.safe(foe) && Math.abs(foe.x - p.x) < m.twice.reach && foe.y < 1.1) { this.land(p, foe, M({ ...m, ...m.twice, twice: null, down: 0, breaks: 0, fury: 0, takes: 0, kick: 1.6, stun: 40, stop: 7, gain: 0 })); p.hit = false; if (p.st !== 'attack') return; }
      if (p.hit && b.F && p.fury >= FULL && !m.fury && p.n >= m.start + m.on) { b.F = 0; this.furyOn(p); return; }
      if (m.air) { if (p.ground && p.n > 2) { const flat = !p.hit; this.go(p, 'land'); p.lag = flat ? 15 : 7; } return; } if (p.n >= m.start + m.on + m.end) this.go(p, 'idle'); return;
    }
    if (p.ground && Math.abs(foe.x - p.x) > .12) p.face = sign(foe.x - p.x);
    if (!p.ground) { p.vx = clamp(p.vx + x * .10, -p.kit.speed * 1.25, p.kit.speed * 1.25); if (b.L || b.H) { b.H0 = b.H > b.L; b.L = b.H = 0; p.face = sign(foe.x - p.x) || p.face; p.spike = b.H0; this.go(p, 'attack', 'air'); this.wind(p); this.say('swing', { who: p.i, move: 'air' }); } else p.st = 'air'; return; }
    if (b.F && p.fury >= FULL) { b.F = 0; this.furyOn(p); return; }
    if (i.B) { if (p.st !== 'block') { this.go(p, 'block'); p.parry = p.edge ? 0 : p.kit.parry; p.edge = 40; } p.vx *= .7; return; } else if (p.st === 'block') this.go(p, 'idle');
    if (b.J) { b.J = 0; p.vy = p.kit.jump; p.vx = x * p.kit.speed * .95; p.ground = false; this.go(p, 'air'); this.say('jump', { who: p.i, x: p.x }); return; }
    if (b.H) { b.H = b.L = 0; const k = p.dn ? 'up' : 'smash'; this.go(p, 'attack', k); this.wind(p); this.say('swing', { who: p.i, move: k, hold: p.hold }); return; }
    if (b.L) { b.L = 0; this.go(p, 'attack', p.dn ? 'low' : p.st === 'dash' && p.dash > 0 && p.n > 3 ? 'hook' : 'jab'); this.say('swing', { who: p.i, move: p.move }); return; }
    // A quick double tap: a burst forward, or a hop back that slips past one blow.
    if (b.D && !p.rest) { b.D = 0; const f = p.way * p.face > 0; this.go(p, 'dash'); p.dash = f ? 1 : -1; p.vx = p.way * (f ? p.kit.speed * 2.25 : p.kit.speed * 2.0); p.rest = p.kit.rest; if (!f) p.safe = p.kit.slip; this.say('dash', { who: p.i, x: p.x, dir: p.way }); return; }
    if (p.st === 'dash') { p.vx *= .925; if (p.n >= 13) this.go(p, 'idle'); return; }
    const top = x * p.face >= 0 ? p.kit.speed : p.kit.back; p.vx += clamp(x * top - p.vx, -.45, .45); const w = Math.abs(p.vx) > .35 ? 'walk' : 'idle'; if (p.st !== w) this.go(p, w);
  }
  // The finishing move runs by itself, step by step, from the script in show.js. Here only the blows count; the bodies are moved by the picture.
  last(p, foe) {
    const S = FINISH[p.who]; p.vx = foe.vx = 0; if (p.n === CUT) p.at = clamp(foe.x, -1.7, 1.7);
    const h = S.hits.find(h => h.n === p.n); if (S.hits.some(h => h.n === p.n + 9)) this.say('swing', { who: p.i, move: 'finish' });
    if (h) {
      const end = !!h.last, ev = { who: foe.i, by: p.i, zone: h.zone, slot: undefined, dmg: h.dmg, off: false, last: end, heavy: h.dmg > 12, soft: !!h.soft, fury: end, move: 'finish', combo: 1, dir: p.face, x: p.at, y: 1.2 };
      this.stop = h.stop; foe.zone = h.zone; this.say('hit', ev); if (end) { this.over = { win: p.i, t: this.t, move: 'finish', perfect: p.life >= p.kit.life, rest: S.len - h.n }; this.go(foe, 'ko'); foe.bounced = 1; foe.x = clamp(p.at + p.face * S.ends[1], -STAGE, STAGE); this.say('end', ev); }
    }
    if (p.n >= S.len) { p.x = clamp(p.at + p.face * S.ends[0], -STAGE, STAGE); this.go(p, 'idle'); }
  }
  wind(p) { p.hold = p.tired > 0 ? Math.min(20, 6 + p.tired / 14 | 0) : 0; p.tired = Math.min(260, p.tired + 120); }
  furyOn(p) { p.fury = 0; this.go(p, 'attack', 'fury'); p.safe = 12; this.stop = 34; this.say('fury', { who: p.i, x: p.x }); }
  body(p) {
    if (!p.ground) p.vy -= G / 60; p.x += p.vx / 60; p.y += p.vy / 60; if (p.st === 'hurt' || p.st === 'guarded') p.vx *= p.ground ? .88 : .99;
    if (p.y <= 0 && p.vy <= 0) { if (!p.ground) { this.say('land', { who: p.i, v: -p.vy, x: p.x, hard: p.st === 'down' || p.st === 'ko' }); if ((p.st === 'down' || p.st === 'ko') && p.vy < -2.6 && !p.bounced) { p.bounced = 1; p.vy *= p.slammed ? -.42 : -.28; p.y = .001; if (p.slammed) this.say('slam', { who: p.i, x: p.x }); return; } if (p.st === 'air') this.go(p, 'land'); } p.y = 0; p.vy = 0; p.ground = true; } else p.ground = p.y <= 0;
    if (Math.abs(p.x) > STAGE) { p.x = sign(p.x) * STAGE; if (p.st === 'down' && Math.abs(p.vx) > 3) { this.say('wall', { x: p.x, y: p.y, who: p.i }); p.vx *= -.35; } else p.vx = 0; }
  }
  apart() {
    if (this.show >= 0) return;
    const [a, b] = this.f; if (a.st === 'down' || b.st === 'down' || a.st === 'ko' || b.st === 'ko' || a.st === 'rise' || b.st === 'rise') return; const d = b.x - a.x, gap = a.kit.width + b.kit.width - Math.abs(d); if (gap > 0 && Math.abs(a.y - b.y) < 1.5) { const s = (sign(d) || 1) * gap / 2; a.x = clamp(a.x - s, -STAGE, STAGE); b.x = clamp(b.x + s, -STAGE, STAGE); const e = a.kit.width + b.kit.width - Math.abs(b.x - a.x); if (e > .001) { if (Math.abs(a.x) >= STAGE) b.x += (sign(d) || 1) * e; else a.x -= (sign(d) || 1) * e; } }
  }
  live(p) { const m = p.st === 'attack' && !p.open && this.mv(p); return m && p.n >= m.start && p.n < m.start + m.on; }
  reaches(p, foe) { const m = this.mv(p), d = (foe.x - p.x) * p.face; if (d < -.2 || d > m.reach + foe.kit.width * .5) return false; if (m.air) return Math.abs(foe.y - p.y) < 1.6; if (m.low) return foe.y < .35; return foe.y < (m.breaks ? 1.45 : 1.25) || m.fury; }
  strike() {
    const [a, b] = this.f, on = p => this.live(p) && !p.hit && !this.safe(this.f[1 - p.i]) && this.reaches(p, this.f[1 - p.i]), A = on(a), B = on(b);
    if (A && B && !this.mv(a).fury && !this.mv(b).fury && !!this.mv(a).breaks === !!this.mv(b).breaks) { for (const p of this.f) { p.hit = true; this.go(p, 'guarded'); p.stun = 14; p.vx = -p.face * 3.2; } this.stop = 8; this.say('clash', { x: (a.x + b.x) / 2, y: 1.35 }); return; }
    if (A && !(B && this.mv(b).breaks && !this.mv(a).breaks)) this.land(a, b); else if (B) this.land(b, a);
  }
  safe(p) { return p.safe > 0 || p.st === 'rise' || p.st === 'ko' || p.st === 'down' && (p.ground || p.taken >= 4 || p.slammed); }
  land(p, foe, sub) {
    const m = sub || (p.move === 'air' && p.spike ? M({ ...this.mv(p), hurt: 9, down: 1, slam: 1, stop: 9, kick: 3.2 }) : this.mv(p)), dir = sign(foe.x - p.x) || p.face, dazed = foe.st === 'dazed', at = { x: foe.x - dir * .18, y: foe.y + [1.62, 1.22, 1.3, 1.3, .45, .45][m.zone[0]] }; p.hit = true;
    // Blocking: stops everything but the big one. A block raised at the last moment throws them open.
    if (foe.st === 'block' || foe.st === 'guarded' && foe.held) {
      if (foe.parry > 0 && !m.fury) { this.go(p, 'guarded'); p.stun = 30; p.held = 0; p.vx = -dir * 1.6; foe.fury = Math.min(FULL, foe.fury + 14); this.go(foe, 'block'); this.stop = 10; this.say('parry', { who: foe.i, ...at }); return; }
      if (!m.breaks) { const chip = foe.kit.chip; foe.life = Math.max(1, foe.life - chip); foe.blocked++; this.go(foe, 'guarded'); foe.held = 1; foe.stun = m.guard; foe.vx = dir * .45; p.vx = 0; p.fury = Math.min(FULL, p.fury + 1); foe.fury = Math.min(FULL, foe.fury + 4); this.stop = 4; if (!m.air) p.n = Math.max(p.n, m.start + m.on); p.blockedAt = this.t; p.hit = false; p.open = 1; p.n = m.start + m.on - 11; this.say('block', { who: foe.i, by: p.i, ...at, heavy: m.hurt > 7 }); return; }
      this.say('crush', { who: foe.i, ...at });
    }
    p.link = p.n - m.start; if (!foe.combo) { if (p.log.length > 1) { p.routes.push(p.log); if (p.routes.length > 3) p.routes.shift(); } p.log = ''; foe.sum = 0; } p.log += p.move === 'up' && p.log === '' ? 'dH' : CODE[p.move] || '';
    // The same string for the third time in a row: they have read it and catch the second blow. Mix them up.
    if (foe.combo && foe.ground && foe.st === 'hurt' && !m.fury && p.routes.length > 1 && p.routes.slice(-2).every(q => q.startsWith(p.log))) { p.routes = []; foe.life = Math.max(1, foe.life - 1); foe.blocked++; this.go(foe, 'guarded'); foe.held = 1; foe.stun = 7; foe.vx = dir * 1.2; p.vx = -dir * 1.6; foe.fury = Math.min(FULL, foe.fury + 10); this.stop = 7; p.hit = false; p.open = 1; p.n = m.start + m.on - 8; p.log = ''; this.say('read', { who: foe.i, by: p.i, ...at }); return; }
     const counter = foe.st === 'attack' && foe.n < this.mv(foe).start + this.mv(foe).on, late = this.t > this.late;
    // The same blow over and over loses its sting.
    const same = p.stale.filter(s => s === p.move).length; p.stale.push(p.move); if (p.stale.length > 6) p.stale.shift(); const worn = m.fury ? 1 : Math.max(.45, 1 - same * .11);
    foe.combo++; const scale = Math.max(.35, 1 - (foe.combo - 1) * .08), raw = m.hurt * 1.12 * worn * scale * foe.kit.tough * (counter ? 1.3 : 1) * (late ? 1.4 : 1) * (p.life <= LOW ? 1.15 : 1) * (foe.balm || 1); if (foe.balm) { foe.balm = 0; this.say('balm', { who: foe.i, ...at }); }
    let slot = m.zone.find(s => foe.plate[s] > 0); let dmg = raw, off = false; if (slot !== undefined) { const eat = raw * SOAK; dmg = raw - eat; foe.plate[slot] -= eat * 1.9 + (m.breaks ? 3 : 0); if (foe.plate[slot] <= 0) { foe.plate[slot] = 0; foe.off++; off = true; } }
    dmg = Math.max(1, Math.round(dmg)); foe.life = Math.max(0, foe.life - dmg); foe.worst = Math.max(foe.worst, p.life - foe.life); p.landed++; foe.sum += dmg; if (foe.wind && foe.life > 0 && foe.life <= 14) { foe.life += foe.wind; foe.wind = 0; this.say('wind', { who: foe.i, x: foe.x, y: 1.2 }); } p.best = Math.max(p.best || 0, foe.combo); p.fury = Math.min(FULL, p.fury + m.gain * worn); foe.fury = Math.min(FULL, foe.fury + dmg * 1.3); foe.held = 0; foe.face = -dir;
    const ev = { who: foe.i, by: p.i, slot, zone: m.zone[0], dmg, off, sum: foe.sum, pop: !!m.pop, slam: !!m.slam || !foe.ground && !!m.breaks, counter, heavy: !!m.breaks, fury: !!m.fury, move: p.move, combo: foe.combo, dir, ...at };
    if (foe.life <= 0 && !dazed && !m.fury && foe.y < .3 && foe.st !== 'down' && p.ground) { this.daze = foe.i; this.go(foe, 'dazed'); foe.y = 0; foe.vy = 0; foe.ground = true; foe.vx = dir * 2.2; foe.zone = m.zone[0]; foe.safe = 48; this.stop = 24; this.say('hit', ev); this.say('dazed', ev); return; }
    if (foe.life <= 0) { this.over = { win: p.i, t: this.t, move: p.move, perfect: p.life >= p.kit.life }; this.go(foe, 'ko'); foe.bounced = 0; foe.vx = dir * (m.fury ? 5.6 : 3.4); foe.vy = m.fury ? 4.4 : 3.2; foe.ground = false; this.stop = 13; this.say('hit', ev); this.say('end', ev); return; }
    const flying = !foe.ground, falls = m.down || flying || foe.combo > 9; foe.vx = dir * (flying && !m.down ? 1.0 : m.kick);
    // In the air every extra blow lifts them a little less, so a juggle always comes to an end. A Smash up there drives them into the ground.
    if (falls) { this.go(foe, 'down'); foe.floor = 0; foe.bounced = 0; foe.taken = flying ? foe.taken + 1 : 0; foe.popped = !!m.pop || flying && !m.down; foe.vy = flying && (m.breaks || m.slam) ? -5.5 : flying ? Math.max(1.2, 4.3 - foe.taken * .85) : Math.max(2.2, m.up || 2.2); if (flying && (m.breaks || m.slam)) foe.slammed = 1; foe.ground = false; } else { this.go(foe, 'hurt'); foe.zone = m.zone[0]; foe.stun = m.stun + (counter ? 5 : 0); foe.taken = 0; } this.stop = m.stop + (off ? 4 : 0) + (counter ? 2 : 0); this.say('hit', ev); const nm = NAMED[p.who][p.log]; if (nm) this.say('named', { who: p.i, name: nm, hits: foe.combo, sum: foe.sum });
  }
}
// A computer fighter. It sees you a little late, like a person, and its mood decides how it fights.
export const MOODS = {
  wild:    { react: 25, go: .52, heavy: .30, block: .16, punish: .05, low: .22, jump: .16, space: 1.9, slip: .40, adapt: 1.0, fury: .012, combo: .38, dash: .004 },
  steady:  { react: 19, go: .54, heavy: .26, block: .42, punish: .24, low: .26, jump: .12, space: 1.9, slip: .20, adapt: .85,  fury: .04, combo: .60, dash: .008 },
  cold:    { react: 13, go: .52, heavy: .22, block: .72, punish: .75, low: .30, jump: .10, space: 2.0, slip: .05, adapt: 1,   fury: .10, combo: .84, dash: .012 },
};
export class Shadow {
  constructor(i, mood, seed = 7) { this.i = i; this.m = typeof mood === 'string' ? MOODS[mood] : mood; this.seen = []; this.wait = 20; this.plan = 'space'; this.dir = 0; this.r = new Fight(seed); this.guard = 0; this.lights = 0; this.heavies = 0; this.airs = 0; this.last = -1; this.turn = 0; this.flee = 0; }
  think(F) {
    const m = this.m, me = F.f[this.i], foe = F.f[1 - this.i], rnd = () => this.r.rnd(), out = { x: 0 }; this.seen.push({ x: foe.x, y: foe.y, st: foe.st, move: foe.move, n: foe.n, vx: foe.vx, t: F.t }); if (this.seen.length > m.react) this.seen.shift(); if (F.over || F.stop) return out; if (F.daze === this.i) return out; if (F.daze >= 0) { const d = F.f[F.daze].x - me.x; if (Math.abs(d) > 1.5) out.x = sign(d); else if (F.f[F.daze].n > 45 && this.r.rnd() < .04 + this.m.fury) out.F = 1; else if (F.f[F.daze].n > 60 && this.r.rnd() < .02) out.L = 1; return out; }
    const s = this.seen[0], d = foe.x - me.x, far = Math.abs(d), to = sign(d) || 1, near = far < 1.75, rL = me.kit.jab.reach + foe.kit.width * .5 - .03, rH = me.kit.smash.reach + foe.kit.width * .5 + .25; this.lights *= .998; this.heavies *= .998; this.airs *= .998;
    const id = s.st === 'attack' ? s.t - s.n : -1; if (id >= 0 && id !== this.last) { this.last = id; if (s.move === 'jab' || s.move === 'cross' || s.move === 'hook' || s.move === 'low') this.lights++; if (s.move === 'smash') this.heavies++; if (s.move === 'air') this.airs++; const heavy = s.move === 'smash' || s.move === 'fury', spam = clamp((this.lights - 3) * .24, 0, .62) * m.adapt;
      // Notices an attack: guards the quick ones, steps away from or jumps the big ones.
      if (near || heavy && far < 2.3) { if (s.move === 'air') { if (rnd() < m.block + clamp((this.airs - 1.5) * .2, 0, .5) * m.adapt) this.guard = 20; } else if (heavy) { if (rnd() < m.block * .8 + clamp((this.heavies - 1.5) * .3, 0, .7) * m.adapt) { this.guard = 0; this.flee = 15; this.hop = rnd() < .15; } } else if (rnd() < m.block + spam) this.guard = 16 + rnd() * 14 | 0; } }
    if (me.st === 'hurt') this.stung = true; if (me.st === 'attack') this.struck = true; if (F.busy(me)) { if (me.st === 'attack' && me.hit) { const k = F.mv(me), id = F.t - me.n; if (this.link !== id) { this.link = id; const up = !foe.ground, q = rnd(); this.want = rnd() > m.combo ? '' : me.fury >= FULL && rnd() < m.fury * 6 ? 'F' : !k.next ? '' : me.move === 'up' ? q < .75 ? 'L' : 'H' : up ? q < .6 ? 'H' : 'L' : me.move === 'jab' ? q < .84 ? 'L' : 'H' : q < .58 ? 'L' : 'H'; this.beat = 3 + rnd() * 5 | 0; } if (this.want && --this.beat <= 0) { out[this.want] = 1; this.beat = 5; } } if (me.st === 'guarded') { this.was = 'guarded'; if (this.guard > 0) out.B = 1; } return out; }
    // Against somebody who only mashes: guard after every exchange, and let them come.
    if (this.struck && me.st !== 'attack') { this.struck = false; if (this.lights > 2.5 && near && rnd() < m.adapt * m.block * 1.2) this.guard = 18; }
    if (this.stung) { this.stung = false; if (this.lights > 3 && rnd() < m.adapt * .85) this.guard = 20; }
    if (this.flee > 0) { if (this.flee === 15 && rnd() < m.dash * 45) { out.D = -to; } this.flee--; out.x = -to; if (this.hop) { out.J = 1; this.hop = false; } if (!this.flee) this.turn = 20; return out; }
    if (this.guard > 0) { this.guard--; if (me.st === 'block' && this.was === 'guarded') { this.guard = 0; this.turn = 16; } else { out.B = 1; if (this.guard === 0) this.turn = 10; this.was = me.st; return out; } } this.was = me.st;
    // My turn after a block: they are open for a moment.
    if (this.turn > 0) { this.turn--; if (far > rL - .1) out.x = to; if (far < rL && rnd() < .06 + m.punish * .8) { this.turn = 0; if (me.fury >= FULL && rnd() < .5) out.F = 1; else out[foe.n < 5 && rnd() < .15 ? 'H' : 'L'] = 1; return out; } if (far < 2.2 && far > rL + .15 && m.punish > .5 && this.turn > 10 && rnd() < .5) out.D = to; return out; }
    if ((foe.st === 'land' && foe.lag > 8 || foe.st === 'attack' && foe.n > F.mv(foe).start + F.mv(foe).on + 2) && far < 1.7 && rnd() < m.punish * .16) { if (me.fury >= FULL && rnd() < .4) out.F = 1; else out[far > rL || rnd() < .3 ? 'H' : 'L'] = 1; return out; }
    if (me.fury >= FULL && far < 1.7 && foe.st !== 'block' && rnd() < m.fury) { out.F = 1; return out; }
    if (s.st === 'air' && far < 2.2 && me.ground && s.n > 3 && this.sawAir !== s.t - s.n) { this.sawAir = s.t - s.n; if (rnd() < .12 + m.block * .7 + clamp((this.airs - 1) * .2, 0, .5) * m.adapt) { if (rnd() < .5) this.guard = 24; else this.flee = 14; } }
    if (s.st === 'block' && far < 1.6 && rnd() < .05 + .06 * m.punish) { out.H = 1; return out; }
    if (foe.st === 'down' || foe.st === 'rise') { out.x = far > 2.1 ? to * .7 : far < 1.6 ? -to * .8 : 0; return out; }
    if (--this.wait <= 0) { this.wait = 12 + rnd() * 26 | 0; this.plan = rnd() < m.slip ? 'idle' : rnd() < m.go ? 'hit' : 'space'; if (this.plan === 'hit' && this.lights > 4 && far > 1.35 && far < 2.4 && rnd() < m.block * .8) this.plan = 'space'; this.dir = rnd() < .5 ? 1 : -1; }
    if (this.plan === 'hit') { const h = rnd() < m.heavy; if (far > (h ? rH - .2 : rL - .02)) { out.x = to; if (far > 2.2 && rnd() < m.dash * 4) out.D = to; if (far < 2.6 && far > 1.7 && rnd() < m.jump * .05) out.J = 1; } else if (!me.ground) { if (me.vy < 1.5 && rnd() < .3) out.L = 1; } else if (rnd() < .22) { if (h) out.H = 1; else { out.L = 1; out.down = rnd() < m.low; } this.wait = Math.min(this.wait, 10); if (rnd() < .5) this.plan = 'space'; } return out; }
    if (!me.ground) { if (me.vy < 1 && far < 1.6 && rnd() < .3) out.L = 1; return out; }
    if (this.plan === 'space') { const wall = Math.abs(me.x) > STAGE - .7; out.x = wall && far < 1.8 ? (rnd() < .02 ? (out.J = 1, to) : to * .6) : far < m.space - .35 ? -to : far > m.space + .6 ? to * .8 : this.dir * .5; }
    return out;
  }
}
