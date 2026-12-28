// The house: who people are, what they own, their belts, their jade and the day's tasks. Plain rules over a small database, so they can be tested without Cloudflare.
import { ITEMS, BELTS, beltOf, fair, even, sale, refuse, bare } from '../src/gear.js'; import { Fight, Shadow, KIT } from '../src/sim.js'; import { unpack } from '../src/net.js';
const DAY = 864e5, SEASON = 28 * DAY, S0 = Date.UTC(2026, 11, 28), START = 1000, ALL = Object.keys(KIT), no = why => ({ ok: false, why }), clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const day = now => Math.floor(now / DAY), season = now => Math.max(0, Math.floor((now - S0) / SEASON)), seasonEnds = now => S0 + (season(now) + 1) * SEASON;
export const PAY = { wild: 12, steady: 20, cold: 32, lost: 5, ranked: 45, rankedLost: 15, shadow: 25, first: 50, streak: 10, task: 40, cap: 400 };   // jade. cap: the most a day of computer fights gives
// Three tasks a day, the same three for everybody. need: how many. of(r): how much of it one fight did.
export const TASKS = [['win', 'Win 2 fights', 2, r => r.win], ['finish', 'Land a finishing move', 1, r => r.finish], ['named', 'Land 3 named combos', 3, r => r.named], ['tear', 'Tear their clothes 4 times', 4, r => r.tore], ['online', 'Fight one real rival', 1, r => r.live], ['long', 'Land a combo of 7 hits', 1, r => +(r.best >= 7)], ['calm', 'Win with half your HP left', 1, r => +(r.win && r.life >= 50)], ['fights', 'Finish 4 fights', 4, () => 1]];
export const tasksOf = now => { const d = day(now), n = TASKS.length, a = d * 7 % n, b = (a + 1 + d % (n - 2)) % n, c = [...Array(n).keys()].map(i => (i + d * 3) % n).find(i => i !== a && i !== b); return [a, b, c].map(i => TASKS[i]); };
// Plays a fight again from the presses. tape: one number for each step and side. Gives back what happened, seen from one seat.
export function replay({ seed, who, gear, tape, mood, seat = 0 }) {
  const F = new Fight(seed, who, gear), B = mood ? new Shadow(1, mood, seed + 3) : null, n = Math.max(...tape.filter(Boolean).map(t => t.length)); let named = [0, 0];
  for (let i = 0; i < n && !F.over; i++) for (const e of F.step(B ? [unpack(tape[0][i] ?? 7), B.think(F)] : tape.map(t => unpack(t[i] ?? 7)))) if (e.type === 'named') named[e.who]++;
  if (!F.over) return null; const see = s => ({ win: +(F.over.win === s), finish: +(F.over.win === s && F.over.move === 'finish'), named: named[s], tore: F.f[1 - s].off, best: F.f[s].best || 0, life: F.f[s].life }); return { win: F.over.win, t: F.over.t, seats: [see(0), see(1)], mine: see(seat) };
}
// What the winner takes from the loser. Beating somebody above you is worth more.
export const stakes = (mine, theirs) => Math.round(clamp(32 * (1 - 1 / (1 + Math.pow(10, (theirs - mine) / 400))), 4, 28));
export const SAME = 4;                // how many fights a day against the same person count for points, so two friends can't push each other up
export const CAP = BELTS[4][1];      // shadows never lift anyone past the first step of the blue belt

export class House {
  // sql(query, ...values): gives back the rows
  constructor(sql, now = () => Date.now(), rnd = n => crypto.getRandomValues(new Uint32Array(n))) {
    this.sql = sql; this.now = now; this.rnd = rnd;
    for (const q of ['CREATE TABLE IF NOT EXISTS person (name TEXT PRIMARY KEY, open INTEGER, even INTEGER, played INTEGER, json TEXT)', 'CREATE INDEX IF NOT EXISTS byopen ON person (open DESC)', 'CREATE INDEX IF NOT EXISTS byeven ON person (even DESC)', 'CREATE TABLE IF NOT EXISTS device (hash TEXT PRIMARY KEY, name TEXT, at INTEGER)', 'CREATE TABLE IF NOT EXISTS bout (id TEXT PRIMARY KEY, name TEXT, at INTEGER, json TEXT)', 'CREATE TABLE IF NOT EXISTS paid (id TEXT PRIMARY KEY, name TEXT, item TEXT, pi REAL, at INTEGER)', 'CREATE TABLE IF NOT EXISTS done (id TEXT PRIMARY KEY, at INTEGER)', 'CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v INTEGER)']) sql(q); this.roll();
  }
  // The first call of a new season moves everybody on the board, also those who have not come back yet.
  roll() { const s = season(this.now()), was = this.sql('SELECT v FROM meta WHERE k = ?', 'season')[0]?.v; if (was === s) return; if (was !== undefined) for (const r of this.sql('SELECT name FROM person')) { const p = this.get(r.name); if (p.moved) { delete p.moved; this.put(p); } } this.sql('INSERT OR REPLACE INTO meta VALUES (?, ?)', 'season', s); }
  id() { return [...this.rnd(4)].map(v => v.toString(16).padStart(8, '0')).join(''); }
  get(name) { const r = name && this.sql('SELECT json, open, even, played FROM person WHERE name = ?', String(name).toLowerCase())[0]; if (!r) return null; const p = { ...JSON.parse(r.json), open: r.open, even: r.even, played: r.played }; p.lv = p.lv || {}; p.boosts = p.boosts || {}; return this.turn(p); }
  put(p) { const { open, even: ev, played, ...rest } = p; this.sql('INSERT OR REPLACE INTO person VALUES (?, ?, ?, ?, ?)', p.name, open, ev, played, JSON.stringify(rest)); return p; }
  // A new day brings new tasks. A new season brings everybody halfway back to the start.
  turn(p) {
    const now = this.now(), d = day(now), s = season(now); if (p.season !== s) { const b = beltOf(Math.max(p.open, p.even)); p.last = { season: p.season, belt: b }; if (p.played) p.jade += b * 60; for (const k of ['open', 'even']) p[k] = Math.round(START + (p[k] - START) * Math.pow(.5, s - p.season)); p.season = s; p.moved = true; }
    if (p.day !== d) { p.streak = p.won === d - 1 ? p.streak : p.won === d ? p.streak : 0; p.day = d; p.did = {}; p.got = 0; p.solos = 0; p.met = {}; } return p;
  }
  // Pi has already said who this is.
  enter({ uid, username }) { const name = String(username || '').toLowerCase(); if (!/^[\w.-]{1,40}$/.test(name)) return null; let p = this.get(name); if (!p) p = { name, username, uids: [], jade: 0, open: START, even: START, played: 0, wins: 0, season: season(this.now()), day: day(this.now()), won: 0, streak: 0, did: {}, got: 0, solos: 0, owned: [], lv: {}, boosts: {}, gear: {} }; if (!p.uids.includes(uid)) p.uids = [...p.uids, uid].slice(-5); p.username = username; return this.put(p); }
  device(hash, name) { this.sql('INSERT OR REPLACE INTO device VALUES (?, ?, ?)', hash, name, this.now()); this.sql('DELETE FROM device WHERE name = ? AND hash NOT IN (SELECT hash FROM device WHERE name = ? ORDER BY at DESC LIMIT 5)', name, name); }
  who(hash) { const d = this.sql('SELECT name FROM device WHERE hash = ?', hash)[0]; return d ? this.get(d.name) : null; }
  forget(p) { for (const [t, k] of [['person', 'name'], ['device', 'name'], ['bout', 'name']]) this.sql(`DELETE FROM ${t} WHERE ${k} = ?`, p.name); return { ok: true }; }
  belt(p) { return beltOf(Math.max(p.open, p.even)); }
  // What a person may know about themselves.
  card(p) { const now = this.now(); return { ok: true, name: p.username, jade: p.jade, open: p.open, even: p.even, belt: this.belt(p), wins: p.wins, played: p.played, streak: p.streak, wonToday: p.won === day(now), owned: p.owned, lv: p.lv, boosts: p.boosts, gear: Object.fromEntries(ALL.map(w => [w, this.gearOf(p, w)])), tasks: tasksOf(now).map(([id, text, need]) => ({ id, text, need, did: Math.min(need, p.did[id] || 0) })), ends: seasonEnds(now), season: season(now) + 1, last: p.last || null, place: { open: this.place(p, 'open'), even: this.place(p, 'even') } }; }
  gearOf(p, who) { return { ...fair(who, p.gear[who], p), belt: this.belt(p) }; }
  place(p, mode) { return p.played ? 1 + this.sql(`SELECT COUNT(*) AS n FROM person WHERE played > 0 AND ${mode} > ?`, p[mode])[0].n : 0; }
  wear(p, who, g) { if (!ALL.includes(who)) return no('who'); const { belt, lv, ...f } = fair(who, g, p); p.gear[who] = f; this.put(p); return this.card(p); }
  // Bought with jade: what you earn by fighting.
  buy(p, sku) { const S = sale(sku), why = refuse(sku, p); if (why) return no(why); if (!S.jade) return no('pi'); if (p.jade < S.jade) return no('jade'); p.jade -= S.jade; this.give(p, S); this.put(p); return this.card(p); }
  // Hands over an item, a level or a pack.
  give(p, S) { if (S.kind === 'boost') p.boosts[S.id] = Math.min(999, (p.boosts[S.id] || 0) + ITEMS[S.id].pack); else if (S.kind === 'level') p.lv[S.id] = Math.max(p.lv[S.id] || 1, S.level); else if (!p.owned.includes(S.id)) p.owned.push(S.id); }
  mayPay(name, sku) { const p = this.get(name), why = p && refuse(sku, p); return !p ? 'Please sign in first' : { gone: 'This is not for sale', owned: 'You already own this', first: 'Buy the item first', order: 'Buy the level before it first' }[why] || ''; }
  // Called once Pi and the public chain both say it is paid. The same payment never counts twice.
  paid({ id, username, item, pi }) { const p = this.get(username); if (!p) return no('nobody'); if (this.sql('SELECT id FROM paid WHERE id = ?', id)[0]) return { ok: true, item }; this.sql('INSERT INTO paid VALUES (?, ?, ?, ?, ?)', id, p.name, item, pi, this.now()); const S = sale(item); if (S) { if (refuse(item, p) === 'owned') p.jade += S.jade; else this.give(p, S); } this.put(p); return { ok: true, item }; }
  // ---- Fights against the computer. The seed comes from here, and the presses come back to be played again.
  start(p, { who, foe, mood }) { if (!ALL.includes(who) || !ALL.includes(foe) || !Object.hasOwn(PAY, mood) || !['wild', 'steady', 'cold'].includes(mood)) return no('bad'); return this.open(p, { who: [who, foe], mood, kind: 'solo', gear: [this.gearOf(p, who), { belt: { wild: 1, steady: 3, cold: 7 }[mood] }] }); }
  open(p, b) {
    // Walking out of a fight against a shadow is a loss, like walking out on a person.
    for (const r of this.sql('SELECT json FROM bout WHERE name = ?', p.name)) { const o = JSON.parse(r.json); if (o.kind === 'shadow') { p[o.mode] = Math.max(START - 100, p[o.mode] - Math.round(stakes(o.theirs, p[o.mode]) / 2)); p.played++; this.put(p); } }
    this.sql('DELETE FROM bout WHERE name = ?', p.name); const id = this.id(), seed = (this.rnd(1)[0] >>> 2) + 1; this.sql('INSERT INTO bout VALUES (?, ?, ?, ?)', id, p.name, this.now(), JSON.stringify({ ...b, seed })); return { ok: true, id, seed, ...b }; }
  // Nobody of your strength is here: a real player's fighter, gear and belt, played by the computer. It says so on the screen.
  shadow(p, who, mode) {
    const near = this.sql(`SELECT name FROM person WHERE played > 0 AND name != ? ORDER BY ABS(${mode} - ?) LIMIT 8`, p.name, p[mode]), n = this.rnd(3), f = near.length ? this.get(near[n[0] % near.length].name) : null, foe = f?.main && ALL.includes(f.main) ? f.main : ALL[n[1] % 4], b = f ? this.belt(f) : this.belt(p), g = f ? this.gearOf(f, foe) : { belt: b }, mood = b < 2 ? 'wild' : b < 4 ? 'steady' : 'cold', mine = this.gearOf(p, who);
    return this.open(p, { who: [who, foe], mood, kind: 'shadow', mode, foe: f ? f.username : '', theirs: f ? f[mode] : p[mode], gear: mode === 'even' ? [even(mine), even(g)] : [mine, g] });
  }
  end(p, id, tape) {
    const r = this.sql('SELECT at, json FROM bout WHERE id = ? AND name = ?', String(id), p.name)[0]; if (!r) return no('gone'); this.sql('DELETE FROM bout WHERE id = ?', String(id)); const b = JSON.parse(r.json), o = replay({ ...b, tape: [tape, null] }); if (!o) return no('unfinished'); if (this.now() - r.at < o.t / 60 * 900) return no('too fast');
    const me = { ...o.mine, live: 0 }, out = { ok: true, win: me.win, pts: 0, jade: 0, notes: [] }, used = this.use(p, b.gear[0]); let jade = 0;
    if (b.kind === 'shadow') { const was = p[b.mode], s = stakes(...(me.win ? [was, b.theirs] : [b.theirs, was])); let d = me.win ? Math.round(s / 2) : -Math.round(s / 2 * (used === 'oath' ? .5 : 1)); if (me.win) d = clamp(CAP - was, 0, d); else if (used === 'oath') out.notes.push('Belt oath: half the points lost'); p[b.mode] = Math.max(START - 100, was + d); out.pts = p[b.mode] - was; out.mode = b.mode; jade = me.win ? PAY.shadow : PAY.lost; } else jade = me.win ? PAY[b.mood] : PAY.lost;
    jade = Math.min(jade, Math.max(0, PAY.cap - p.got)); p.got += jade; if (used === 'charm' && jade) { out.notes.push(`Jade charm: ${jade} more jade`); jade *= 2; } p.solos++; p.main = b.who[0]; this.earn(p, me, jade, out); this.put(p); return { ...out, card: this.card(p) };
  }
  // The boost this fight was fought with is used up. Gives back what it did.
  use(p, g, who) { const id = g?.boost; if (!id || !(p.boosts[id] > 0)) return ''; if (--p.boosts[id] <= 0) { delete p.boosts[id]; for (const w in p.gear) if (p.gear[w].boost === id) p.gear[w].boost = ''; } return id; }
  // Jade for the fight, for the first win of the day, and for the tasks.
  earn(p, me, jade, out) {
    const now = this.now(), d = day(now); p.played++; if (me.win) { p.wins++; if (p.won !== d) { p.streak = p.won === d - 1 ? p.streak + 1 : 1; p.won = d; const b = PAY.first + PAY.streak * Math.min(6, p.streak - 1); jade += b; out.notes.push(p.streak > 1 ? `First win today, ${p.streak} days in a row: ${b} jade` : `First win today: ${b} jade`); } }
    for (const [id, text, need, of] of tasksOf(now)) { const was = p.did[id] || 0, k = was + of(me); if (was < need && k >= need) { jade += PAY.task; out.notes.push(`${text}: ${PAY.task} jade`); } p.did[id] = k; } p.jade += jade; out.jade = jade;
  }
  // A fight between two real people is over. seats: names in order. win: 0 or 1. see: what each of them did.
  result({ id, mode, names, who, win, see, gear }) {
    if (this.sql('SELECT id FROM done WHERE id = ?', id)[0]) return null; this.sql('INSERT INTO done VALUES (?, ?)', id, this.now()); const P = names.map(n => n && this.get(n)), out = [null, null], ranked = mode === 'open' || mode === 'even', met = P[0] && P[1] ? (P[0].met = P[0].met || {})[P[1].name] || 0 : 0; if (ranked && P[0] && P[1]) { P[0].met[P[1].name] = (P[1].met = P[1].met || {})[P[0].name] = met + 1; }
    const s = ranked && P[0] && P[1] && met < SAME ? stakes(P[win][mode], P[1 - win][mode]) : 0;
    P.forEach((p, i) => { if (!p) return; const me = { ...see[i], win: +(i === win), live: 1 }, o = out[i] = { ok: true, win: me.win, pts: 0, jade: 0, mode, notes: [] }, used = this.use(p, gear?.[i]); if (s) { const was = p[mode], half = !me.win && used === 'oath'; if (half) o.notes.push('Belt oath: half the points lost'); p[mode] = Math.max(START - 100, was + (me.win ? s : half ? -Math.ceil(s / 2) : -s)); o.pts = p[mode] - was; } p.main = who[i]; let j = ranked ? me.win ? PAY.ranked : PAY.rankedLost : me.win ? PAY.wild : PAY.lost; if (!ranked) { j = Math.min(j, Math.max(0, PAY.cap - p.got)); p.got += j; } if (used === 'charm' && j) { o.notes.push(`Jade charm: ${j} more jade`); j *= 2; } this.earn(p, me, j, o); this.put(p); });
    out.forEach((o, i) => { if (o) o.card = this.card(P[i]); }); return out;
  }
  board(mode, p) { this.roll(); const m = mode === 'even' ? 'even' : 'open', rows = this.sql(`SELECT name, ${m} AS pts, json FROM person WHERE played > 0 ORDER BY ${m} DESC, name LIMIT 100`).map((r, i) => { const j = JSON.parse(r.json); return { place: i + 1, name: j.username, pts: r.pts, belt: beltOf(r.pts), who: j.main || '', wins: j.wins }; }); return { ok: true, mode: m, rows, me: p && p.played ? { place: this.place(p, m), name: p.username, pts: p[m], belt: beltOf(p[m]) } : null, ends: seasonEnds(this.now()) }; }
  clean() { this.sql('DELETE FROM bout WHERE at < ?', this.now() - DAY); this.sql('DELETE FROM done WHERE at < ?', this.now() - 2 * DAY); }
}
export const known = id => !!sale(id);
