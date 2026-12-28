// One object holds everybody's account and brings rivals together. Another kind handles one payment each.
import { DurableObject } from 'cloudflare:workers'; import { House } from './house.js'; import { Till, piApi, chainApi } from './pay.js'; import { even } from '../src/gear.js'; import { ABC, LEN } from '../src/online.js'; import { KIT } from '../src/sim.js';
export const network = env => env.PI_NETWORK === 'mainnet' ? 'Pi Network' : 'Pi Testnet', hall = env => env.HALL.get(env.HALL.idFromName('all'));
export const code = () => [...crypto.getRandomValues(new Uint8Array(LEN * 4))].filter(v => v < 252).slice(0, LEN).map(v => ABC[v % 28]).join('');
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''), hash = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('magnar:' + s))), no = why => ({ ok: false, why }), isKey = k => /^[a-f0-9]{32}$/.test(k || '');
export class Hall extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.house = new House((q, ...v) => ctx.storage.sql.exec(q, ...v).toArray()); this.tickets = new Map(); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); }
  async who(key) { return isKey(key) ? this.house.who(await hash(key)) : null; }
  // After Pi has said who it is, the phone gets a key of its own, so Pi is not asked again at every step.
  async enter(me, key) { const p = this.house.enter(me); if (!p) return no('Pi gave no name'); if (isKey(key) && this.house.who(await hash(key))?.name === p.name) return { key, ...this.house.card(p) }; const fresh = hex(crypto.getRandomValues(new Uint8Array(16))); this.house.device(await hash(fresh), p.name); if (!await this.ctx.storage.getAlarm()) await this.ctx.storage.setAlarm(Date.now() + 864e5); return { key: fresh, ...this.house.card(p) }; }
  async ask(what, key, b) {
    const p = await this.who(key), h = this.house; if (what === 'board') return h.board(b.mode, p); if (!p) return no('signin');
    if (what === 'me') return h.card(p); if (what === 'wear') return h.wear(p, String(b.who), b.gear || {}); if (what === 'buy') return h.buy(p, String(b.item)); if (what === 'start') return h.start(p, { who: String(b.who), foe: String(b.foe), mood: String(b.mood) }); if (what === 'forget') return h.forget(p);
    if (what === 'end') { const t = tape(b.tape); return t ? h.end(p, b.id, t) : no('bad'); }
    if (what === 'pass') return { ok: true, pass: this.ticket(p, String(b.who), b.gear === false ? 'friend-even' : 'friend', String(b.code || '')) }; return no('what');
  }
  // A ticket lets one person into one room, once. The room trusts it, never the phone.
  ticket(p, who, mode, room) { const id = hex(crypto.getRandomValues(new Uint8Array(12))), g = this.house.gearOf(p, who); if (this.tickets.size > 500) this.tickets.clear(); this.tickets.set(id, { at: Date.now(), room, card: { name: p.username, who, mode, pts: p[mode] || 0, belt: g.belt, gear: mode === 'even' || mode === 'friend-even' ? even(g) : g } }); return id; }
  use(id, room) { const t = this.tickets.get(id); this.tickets.delete(id); return t && Date.now() - t.at < 60000 && t.room === room ? t.card : null; }
  result(o) { return this.house.result(o); }
  mayPay(name, item) { return this.house.mayPay(name, item); }
  paid(o) { return this.house.paid(o); }
  // ---- Looking for a rival. One line per person while they look, and nothing else.
  async fetch() { const [a, b] = Object.values(new WebSocketPair()); this.ctx.acceptWebSocket(b); return new Response(null, { status: 101, webSocket: a }); }
  async webSocketMessage(ws, msg) {
    let o; try { o = typeof msg === 'string' && msg.length < 400 ? JSON.parse(msg) : null; } catch { } const say = (w, x) => { try { w.send(JSON.stringify(x)); } catch { } }, bye = (w, x) => { w.serializeAttachment(null); say(w, x); try { w.close(1000); } catch { } }; if (!o) return ws.close(1008);
    const was = ws.deserializeAttachment(); if (o.shadow && was) { const p = this.house.get(was.name); return bye(ws, p ? { shadow: this.house.shadow(p, was.who, was.mode) } : { error: 'signin' }); }
    const p = await this.who(o.key); if (!p) return bye(ws, { error: 'signin' }); const mode = o.mode === 'even' ? 'even' : 'open', who = Object.hasOwn(KIT, o.who || '') ? o.who : 'korr', me = { name: p.name, who, mode, pts: p[mode] };
    const rival = this.ctx.getWebSockets().filter(w => w !== ws && w.readyState === 1).map(w => [w, w.deserializeAttachment()]).filter(([, a]) => a && a.mode === mode && a.name !== p.name).sort((a, b) => Math.abs(a[1].pts - me.pts) - Math.abs(b[1].pts - me.pts))[0];
    if (!rival) { ws.serializeAttachment(me); return say(ws, { looking: 1 }); } const room = code(), q = this.house.get(rival[1].name); if (!q) return; bye(rival[0], { room, pass: this.ticket(q, rival[1].who, mode, room) }); bye(ws, { room, pass: this.ticket(p, who, mode, room) });
  }
  async webSocketClose(ws) { ws.serializeAttachment(null); }
  async alarm() { this.house.clean(); this.house.roll(); await this.ctx.storage.setAlarm(Date.now() + 864e5); }
}
// The presses of a whole fight: two bytes for the press, one for how many steps it lasted.
export function tape(s) { if (typeof s !== 'string' || s.length > 40000 || !/^[A-Za-z0-9+/=]*$/.test(s)) return null; let b; try { b = Uint8Array.from(atob(s), c => c.charCodeAt(0)); } catch { return null; } if (!b.length || b.length % 3) return null; const out = []; for (let i = 0; i < b.length; i += 3) { const v = b[i] << 8 | b[i + 1]; if ((v & 15) > 14 || v > 4095) return null; for (let k = 0; k <= b[i + 2]; k++) out.push(v); if (out.length > 9000) return null; } return out; }
// One object per payment, named "pay:<id>".
export class Payments extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.till = new Till({ store: ctx.storage, pi: piApi(env), chain: chainApi(env.CHAIN), network: network(env), mayPay: (n, i) => hall(env).mayPay(n, i), paid: o => hall(env).paid(o) }); }
  approve(id, me, seen) { return this.till.approve(id, me, seen); }
  complete(id, txid) { return this.till.complete(id, txid); }
}
