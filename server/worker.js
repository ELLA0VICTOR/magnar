// Magnar's server. It hands out room codes, puts two phones in a room, and passes their presses along. When a fight that counts is over, it plays it
// again from the presses, so nobody can claim a win that never happened. Accounts, belts and payments are in hall.js.
// Everything here fits Cloudflare's free plan: the game's files are free to serve, and one minute of fighting costs about 100 of the
// 100,000 free requests a day.
import { DurableObject } from 'cloudflare:workers'; import { NAME } from '../src/name.js'; import { ABC } from '../src/online.js'; import { hall, network, code } from './hall.js'; import { piApi } from './pay.js'; import { replay } from './house.js'; import { even } from '../src/gear.js'; export { Hall, Payments } from './hall.js';
const WHO = ['korr', 'sefa', 'kesh', 'vara'];
const ID = /^[\w-]{6,80}$/, TX = /^[a-f0-9]{64}$/i, pay = (env, id) => env.PAYMENTS.get(env.PAYMENTS.idFromName('pay:' + id));
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

// The numbers of the phone test. Only what is on this list is written down, cut to size: no names, no addresses.
const NUMBERS = ['w', 'h', 'dpr', 'cores', 'mem', 'pi', 'ms', 'visit', 'cached', 'kb', 'secs', 'fps', 'low', 'long', 'sharp', 'light', 'asked', 'heap', 'ping', 'high', 'server', 'fixes', 'deepest', 'waits', 'wait', 'sent', 'steps', 'bad', 'odd', 'matched', 'away', 'aways', 'row', 'win', 'seat', 't', 'ended', 'sound', 'turned', 'opened', 'approved', 'signed', 'confirmed', 'tries'];
const clean = o => { const r = {}; if (!o || typeof o !== 'object') return r; for (const k of ['phone', 'model', 'line', 'who', 'foe', 'why']) if (typeof o[k] === 'string') r[k] = o[k].replace(/[^\w .,()+-]/g, '').slice(0, 60); for (const k of NUMBERS) if (Number.isFinite(o[k])) r[k] = Math.round(o[k] * 100) / 100; return r; };
const log = (what, o) => console.log(NAME, what, JSON.stringify(o));

export default {
  async fetch(req, env) {
    const url = new URL(req.url), from = req.headers.get('Origin'), ours = !from || from === url.origin || (env.ALLOWED || '').split(',').includes(from);
    if (url.pathname === '/new') { if (req.method !== 'POST') return json({ error: 'POST only' }, 405); if (!ours) return json({ error: 'not from here' }, 403); return json({ code: code() }); }
    if (url.pathname === '/note') { if (req.method !== 'POST') return json({ error: 'POST only' }, 405); if (!ours) return json({ error: 'not from here' }, 403); const s = await req.text(); let o; try { o = s.length < 1200 ? JSON.parse(s) : null; } catch { } if (!o || !['menu', 'solo', 'cut', 'pay'].includes(o.kind)) return json({ error: 'bad note' }, 400); log(o.kind, clean(o)); return new Response(null, { status: 204 }); }
    if (url.pathname === '/validation-key.txt') return env.VALIDATION_KEY ? new Response(env.VALIDATION_KEY.trim(), { headers: { 'content-type': 'text/plain' } }) : new Response('Not found', { status: 404 });
    if (url.pathname === '/find') { if (req.headers.get('Upgrade') !== 'websocket') return json({ error: 'websocket only' }, 426); if (!ours) return json({ error: 'not from here' }, 403); return hall(env).fetch(req); }
    if (url.pathname.startsWith('/api/')) return ours ? api(req, env, url.pathname.slice(5)) : json({ error: 'not from here' }, 403);
    const m = url.pathname.match(/^\/room\/([A-Z0-9]{5})$/); if (m) {
      if (req.headers.get('Upgrade') !== 'websocket') return json({ error: 'websocket only' }, 426); if (!ours) return json({ error: 'not from here' }, 403); if ([...m[1]].some(c => !ABC.includes(c)) || !WHO.includes(url.searchParams.get('who'))) return json({ error: 'bad room or fighter' }, 400);
      return env.ROOM.get(env.ROOM.idFromName(m[1])).fetch(req);
    }
    return env.ASSETS ? env.ASSETS.fetch(req) : json({ error: 'nothing here' }, 404);
  },
};

async function api(req, env, what) {
  if (what === 'config') return json({ test: env.PI_NETWORK !== 'mainnet', sign: !!(env.PI_PAGE || env.PI_NETWORK_API_KEY), pay: !!env.PI_NETWORK_API_KEY, pi: env.PI_PAGE || '' }); if (req.method !== 'POST') return json({ error: 'POST only' }, 405);
  const s = await req.text(); let b; try { b = s.length < 60000 ? JSON.parse(s || '{}') : null; } catch { } if (!b || typeof b !== 'object') return json({ ok: false, why: 'bad' }, 400);
  try {
    if (['me', 'wear', 'buy', 'start', 'end', 'pass', 'board', 'forget'].includes(what)) return json(await hall(env).ask(what, req.headers.get('x-key') || '', b));
    if (what !== 'pi/enter' && !env.PI_NETWORK_API_KEY) return json({ ok: false, why: 'Buying with Pi is not switched on here yet.' }, 503);   // signing in needs no key, only paying does
    // Needs no sign-in: it only finishes a payment that Pi itself confirms, for the person who made it.
    if (what === 'pi/complete') return ID.test(b.id || '') && (!b.txid || TX.test(b.txid)) ? json(await pay(env, b.id).complete(b.id, b.txid)) : json({ ok: false, why: 'bad' }, 400);
    const t = (req.headers.get('authorization') || '').match(/^Bearer ([\w.\-~+/=]{10,2000})$/)?.[1], asked = t && what === 'pi/approve' && ID.test(b.id || '') ? piApi(env).get(b.id).catch(() => null) : null, me = t && await piApi(env).me(t).catch(() => null); if (!me?.uid) return json({ ok: false, why: 'Please sign in with Pi again.' }, 401);   // Pi says who is calling. Nothing the phone says about itself is used.
    if (what === 'pi/enter') return json(await hall(env).enter({ uid: me.uid, username: me.username }, String(b.key || ''))); if (what === 'pi/approve') return ID.test(b.id || '') ? json(await pay(env, b.id).approve(b.id, { uid: me.uid, username: me.username }, await asked)) : json({ ok: false, why: 'bad' }, 400);
  } catch (e) { console.log(NAME, 'step failed', what, e.name, String(e.message).slice(0, 120)); return json({ ok: false, wait: true, why: 'No answer. Please try again.' }, 502); } return json({ error: 'nothing here' }, 404);
}

export class Room extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.pace = new Map(); this.tape = [[], []]; ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); }
  say(ws, o) { try { ws.send(JSON.stringify(o)); } catch { } }
  all() { return this.ctx.getWebSockets().map(ws => [ws, ws.deserializeAttachment()]).filter(([, a]) => a && !a.left); }
  other(ws) { const me = ws.deserializeAttachment(); return this.all().find(([, a]) => a.seat !== me.seat)?.[0]; }
  note(ws, o) { ws.serializeAttachment({ ...ws.deserializeAttachment(), ...o }); }
  async fetch(req) {
    const url = new URL(req.url), q = url.searchParams, pass = q.get('t'), card = pass ? await hall(this.env).use(pass, url.pathname.slice(6)) : null; if (pass && !card) return json({ error: 'no ticket' }, 403); const there = this.all().map(([, a]) => a), taken = there.map(a => a.seat); if (taken.length > 1) return json({ error: 'full' }, 409); const ranks = m => m === 'open' || m === 'even'; if (there[0] && ranks(there[0].mode) !== ranks(card?.mode)) return json({ error: 'not yours' }, 403); const [mine, theirs] = Object.values(new WebSocketPair()), seat = taken.includes(0) ? 1 : 0;
    this.ctx.acceptWebSocket(theirs); theirs.serializeAttachment({ seat, who: card?.who || q.get('who'), name: card?.name || '', mode: card?.mode || 'friend', gear: card?.gear || { belt: null }, pts: card?.pts || 0, v: (q.get('v') || '').slice(0, 12), again: false, end: null }); if (taken.length) this.begin(); else this.say(theirs, { wait: 1 }); return new Response(null, { status: 101, webSocket: mine });
  }
  begin() { const both = this.all().sort((a, b) => a[1].seat - b[1].seat); if (both.length < 2) return; const [a, b] = both; if (a[1].v && b[1].v && a[1].v !== b[1].v) { for (const [ws] of both) this.say(ws, { old: 1 }); return; }   // two copies of the rules would never agree
    const seed = crypto.getRandomValues(new Uint32Array(1))[0] >>> 1 || 1, who = both.map(([, a]) => a.who), names = both.map(([, a]) => a.name), mode = both.some(([, a]) => a.mode === 'friend-even') ? 'friend-even' : a[1].mode, gear = both.map(([, a]) => mode === 'friend-even' ? even(a.gear) : a.gear); this.tape = [[], []]; this.bout = { id: crypto.randomUUID(), seed, who, names, mode, gear, on: false, over: false }; for (const [ws, a] of both) { this.note(ws, { again: false, end: null }); this.say(ws, { go: 1, seat: a.seat, seed, who, gear, names, mode, pts: both.map(([, a]) => a.pts) }); } }
  // A phone may send 40 messages a second at most, with a little saved up for a burst.
  fair(ws) { const t = Date.now(), p = this.pace.get(ws) || { n: 80, t }; p.n = Math.min(80, p.n + (t - p.t) * .04) - 1; p.t = t; this.pace.set(ws, p); return p.n > 0; }
  async webSocketMessage(ws, msg) {
    if (!this.fair(ws)) { ws.close(1008, 'too many messages'); return; }
    if (typeof msg !== 'string') { if (msg.byteLength > 120) { ws.close(1009, 'too big'); return; } this.keep(ws, msg); try { this.other(ws)?.send(msg); } catch { } return; }
    let o; try { o = msg.length < 1200 ? JSON.parse(msg) : null; } catch { } if (!o || typeof o !== 'object') return;
    { const m = ws.deserializeAttachment().mode; if (o.who && WHO.includes(o.who) && m !== 'open' && m !== 'even' && o.who !== ws.deserializeAttachment().who) this.note(ws, { who: o.who, gear: { belt: ws.deserializeAttachment().gear.belt } }); if (o.again && (m === 'open' || m === 'even')) return; }
    if (o.again) { this.note(ws, { again: true }); const foe = this.other(ws); if (foe) { if (foe.deserializeAttachment().again) this.begin(); else this.say(foe, { again: 1 }); } }
    if (o.ready) { if (this.bout) this.bout.on = true; const foe = this.other(ws); if (foe) this.say(foe, { ready: 1 }); }
    if (o.end) { const { win, t, sum } = o.end; if (![0, 1].includes(win) || !Number.isInteger(t) || !Number.isInteger(sum)) return; const mine = ws.deserializeAttachment(); if (mine.end) return; this.note(ws, { end: [win, t, sum].join() }); log('phone', { ...clean(o.end.info), seat: mine.seat, who: mine.who, win, t, sum }); const foe = this.other(ws), theirs = foe?.deserializeAttachment().end; if (theirs) { const agree = theirs === [win, t, sum].join(); this.say(ws, { agree }); this.say(foe, { agree }); log('fight', { agree, win, t, sums: [theirs.split(',')[2], String(sum)] }); await this.settle(agree ? win : -1); } }
  }
  // Every press goes on a tape as it passes, in order: which step it belongs to is written in the message.
  keep(ws, msg) { try { const b = new DataView(msg); if (b.getUint8(0) !== 1) return; const n = b.getUint8(1), from = b.getUint32(2), t = this.tape[ws.deserializeAttachment().seat]; if (!t.length) t.push(7, 7, 7); if (from !== t.length || b.byteLength !== 18 + n * 2 || t.length > 9000) return; for (let i = 0; i < n; i++) t.push(b.getUint16(18 + i * 2)); } catch { } }
  // The fight is over. The tape is played again, and that decides. quit: the seat that walked out, which loses.
  async settle(win, quit = -1) {
    const o = this.bout; if (!o || o.over || !o.on || !o.names.some(Boolean)) return; o.over = true; const t0 = Date.now(), r = replay({ seed: o.seed, who: o.who, gear: o.gear, tape: this.tape }), none = { win: 0, finish: 0, named: 0, tore: 0, best: 0, life: 0 }; if (quit < 0 && !r) { log('odd', { why: 'tape' }); if (win < 0) return; } if (r && quit < 0 && win >= 0 && r.win !== win) log('odd', { why: 'phones' });
    const w = r ? r.win : quit >= 0 ? 1 - quit : win, out = await hall(this.env).result({ id: o.id, mode: o.mode, names: o.names, who: o.who, win: w, see: r ? r.seats : [none, none], gear: o.gear }); log('settled', { win: w, ms: Date.now() - t0 }); if (out) for (const [ws, a] of this.ctx.getWebSockets().map(ws => [ws, ws.deserializeAttachment()])) if (out[a.seat]) this.say(ws, { prize: out[a.seat] });
  }
  async webSocketClose(ws) { await this.leave(ws); }
  async webSocketError(ws) { await this.leave(ws); }
  async leave(ws) { const a = ws.deserializeAttachment(); if (a?.left) return; this.note(ws, { left: true }); this.pace.delete(ws); const foe = this.all().find(([, b]) => b.seat !== a.seat)?.[0]; if (foe) { if (a.who && !a.end) log('left', { seat: a.seat }); if (!a.end && this.bout?.on) await this.settle(-1, a.seat); this.say(foe, { gone: 1 }); } try { ws.close(1000); } catch { } }
}
