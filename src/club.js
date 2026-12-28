// The phone's side of accounts: signing in with Pi, the shop, belts, and handing in finished fights. The server decides everything; this only asks.
// Pi is called only inside Pi Browser, and only after a tap. Anywhere else the game plays the same, without an account.
import { sale } from './gear.js';
export const inPi = /PiBrowser/i.test(navigator.userAgent), wait = ms => new Promise(ok => setTimeout(ok, ms));
const later = (p, ms, why) => Promise.race([p, wait(ms).then(() => { throw new Error(why); })]);
export class Club {
  constructor(keep, on) { this.keep = keep; this.on = on; this.me = null; this.key = keep.get('key', ''); this.token = ''; this.config = null; this.paying = new Map(); this.coming = this.took = null; }
  async ask(what, body = {}, auth, most = 12000) { for (let n = 1; ; n++) try { const r = await fetch('api/' + what, { method: 'POST', headers: { 'x-key': this.key, ...(auth ? { authorization: 'Bearer ' + auth } : {}) }, body: JSON.stringify(body), signal: AbortSignal.timeout?.(most) }), j = await r.json(); if (j.why === 'signin' && this.key) { this.key = ''; this.keep.set('key', ''); this.me = null; this.on(); } return j; } catch { if (n >= 3) return { ok: false, why: 'offline' }; await wait(500 * n); } }
  take(r) { const c = r?.card || r; if (c?.ok && c.name) { this.me = c; this.on(); } return r; }
  async setup() { for (let n = 1; !this.config && n < 4; n++) { this.config = await fetch('api/config', { signal: AbortSignal.timeout?.(8000) }).then(r => r.ok ? r.json() : null).catch(() => null); if (!this.config && n < 3) await wait(600 * n); } return this.config; }
  async load() { await this.setup(); if (this.key) this.take(await this.ask('me')); this.on(); }
  script() { return globalThis.Pi ? Promise.resolve() : new Promise((yes, no) => { const s = document.createElement('script'); s.src = 'https://sdk.minepi.com/pi-sdk.js'; s.onload = yes; s.onerror = () => no(new Error('Pi did not load')); document.head.append(s); }); }
  enter() { return this.coming ||= this.sign().finally(() => { this.coming = null; }); }
  // Somebody who has signed in before opens the shop: Pi is made ready then, so that paying does not have to wait for it.
  warm() { if (inPi && this.key && this.config?.pay && !this.token) this.enter().catch(() => { }); }
  async sign() {
    if (!inPi) throw new Error(this.config?.pi ? `Open ${this.config.pi.replace('https://', '')} in Pi Browser to sign in.` : 'Open Magnar in Pi Browser to sign in.'); if (!await this.setup()) throw new Error('No line to the server. Try again.'); if (!this.config.sign) throw new Error('Pi sign-in is not switched on here yet.'); await this.script(); if (!this.started) { await globalThis.Pi.init({ version: '2.0', sandbox: false }); this.started = true; }
    // A payment that was sent but never finished is finished here, before anything else.
    this.token = (await later(globalThis.Pi.authenticate(['username', 'payments'], p => { if (p?.transaction?.txid) this.settle(p.identifier, p.transaction.txid); }), 120000, 'Pi sign-in did not finish')).accessToken; const r = await this.ask('pi/enter', { key: this.key }, this.token); if (!r.ok) throw new Error(r.why === 'offline' ? 'No line to the server. Try again.' : r.why); this.key = r.key; this.keep.set('key', r.key); this.take(r); return r;
  }
  // Asks until Pi and the public chain both confirm the payment. Safe to repeat: a payment counts once.
  settle(id, txid) { if (!this.paying.has(id)) this.paying.set(id, (async () => { let r; for (let i = 0; i < 20; i++) { r = await this.ask('pi/complete', { id, txid }, '', 45000); if (this.took) this.took.tries = i + 1; if (!r.wait && r.why !== 'offline') break; await wait([500, 800, 1200][i] || 2200); } if (r.wait || r.why === 'offline') this.paying.delete(id); if (r.ok) this.take(await this.ask('me')); return r; })()); return this.paying.get(id); }
  async pay(item, step) {
    if (!(await this.setup())?.pay) throw new Error('Buying with Pi is not switched on here yet.'); const t0 = performance.now(), took = this.took = {}, mark = k => { took[k] ??= Math.round(performance.now() - t0) / 1000; }; if (!this.token) await this.enter(); mark('opened'); step('Opening Pi'); let refused = '', over = false;
    try { return await new Promise((yes, no) => globalThis.Pi.createPayment({ amount: sale(item).pi, memo: 'Magnar: ' + sale(item).name, metadata: { kind: 'magnar-item', item } }, {
      onReadyForServerApproval: id => this.ask('pi/approve', { id }, this.token, 45000).then(r => { mark('approved'); if (r.ok) { if (!over) step('Confirm it in Pi'); } else { refused = r.why; no(new Error(r.why)); } }), onReadyForServerCompletion: (id, txid) => { mark('signed'); if (!over) step('Checking the payment'); this.settle(id, txid).then(r => { mark('confirmed'); yes(r); }, no); }, onCancel: () => no(new Error('cancelled')), onError: e => no(e || new Error('Pi gave no reason')) })); } catch (e) { throw refused ? new Error(refused) : e; } finally { over = true; }
  }
  out() { this.key = this.token = ''; this.keep.set('key', ''); this.me = null; this.on(); }
  // Looks for a rival. on: { room(code, pass), shadow(bout), fail(why) }. Gives back a way to stop.
  find(who, mode, on) {
    let done = false; const ws = new WebSocket(location.origin.replace(/^http/, 'ws') + '/find'), end = f => { if (done) return; done = true; clearTimeout(t); f?.(); try { ws.close(); } catch { } }, t = setTimeout(() => { try { ws.send(JSON.stringify({ shadow: 1 })); } catch { } }, 10000);
    ws.onopen = () => ws.send(JSON.stringify({ key: this.key, who, mode })); ws.onmessage = e => { const j = JSON.parse(e.data); if (j.room) end(() => on.room(j.room, j.pass)); else if (j.shadow?.ok) end(() => on.shadow(j.shadow)); else if (j.error || j.shadow) end(() => on.fail('Please sign in again.')); }; ws.onclose = () => end(() => on.fail('The line dropped. Try again.')); return () => end();
  }
}
// The presses of a fight, made small: the press, and for how many steps it lasted.
export function roll(tape) { const o = []; for (let i = 0; i < tape.length;) { let n = 1; while (n < 256 && i + n < tape.length && tape[i + n] === tape[i]) n++; o.push(tape[i] >> 8, tape[i] & 255, n - 1); i += n; } let s = ''; for (const b of o) s += String.fromCharCode(b); return btoa(s); }
