// The line to the other phone: a room on the server with a code of five signs. It knows nothing about fighting, only who is here,
// when both phones are ready, and how to hand over bytes. The numbers a test needs go to the server's log from here too.
export const ABC = 'ABCDEFGHJKMNPQRTUVWXYZ346789', LEN = 5;   // no letters or numbers that look alike
export const tidy = s => [...String(s).toUpperCase()].filter(c => ABC.includes(c)).slice(0, LEN).join('');

// on: { wait, go, start, press, again, agree, gone, lost, old }
export class Line {
  constructor({ code, who, version, on, pass = '', base = location.origin }) {
    this.on = on; this.code = code; this.me = this.them = this.open = this.done = false; this.server = null;
    const ws = this.ws = new WebSocket(`${base.replace(/^http/, 'ws')}/room/${code}?who=${who}&v=${version}${pass ? '&t=' + pass : ''}`); ws.binaryType = 'arraybuffer';
    ws.onopen = () => { this.open = true; this.knock(); }; ws.onmessage = e => { if (!this.done) this.take(e.data); }; ws.onclose = () => { if (!this.done) { this.close(); on.lost?.(this.open); } };
    this.beat = setInterval(() => this.knock(), 25000); this.late = setTimeout(() => { if (!this.open) ws.onclose(); }, 6000);   // a line nobody speaks on is cut by phone networks
  }
  knock() { if (this.ws.readyState === 1) { this.asked = performance.now(); this.ws.send('ping'); } }
  take(data) {
    // Until they say they are ready for this fight, whatever comes in belongs to the last one.
    if (typeof data !== 'string') { if (this.them) this.on.press?.(data); return; }
    if (data === 'pong') { this.server = Math.round(performance.now() - this.asked); return; } const j = JSON.parse(data);
    if (j.go) { this.me = this.them = false; this.on.go?.(j); } if (j.ready) { this.them = true; this.both(); } if (j.wait) this.on.wait?.(); if (j.again) this.on.again?.(); if ('agree' in j) this.on.agree?.(j.agree); if (j.prize) this.on.prize?.(j.prize); if (j.old) { this.close(); this.on.old?.(); } if (j.gone) { this.close(); this.on.gone?.(); }
  }
  // My fighters are loaded. The fight starts when both phones have said so.
  ready() { this.me = true; this.say({ ready: 1 }); this.both(); }
  both() { if (this.me && this.them) this.on.start?.(); }
  send(b) { if (this.ws.readyState === 1) this.ws.send(b); }
  say(o) { this.send(JSON.stringify(o)); }
  close() { this.done = true; clearInterval(this.beat); clearTimeout(this.late); try { this.ws.close(); } catch { } }
}

// What kind of phone this is, for the test's table. No name, no address: four random signs tell two phones apart.
export async function phone(keep) {
  let id = keep.get('phone', ''); if (!/^[A-Z0-9]{4}$/.test(id)) { id = Array.from({ length: 4 }, () => ABC[Math.random() * ABC.length | 0]).join(''); keep.set('phone', id); }
  const n = navigator, o = { phone: id, w: innerWidth, h: innerHeight, dpr: devicePixelRatio, cores: n.hardwareConcurrency, mem: n.deviceMemory, line: n.connection?.type || n.connection?.effectiveType || '', pi: /PiBrowser/i.test(n.userAgent) ? 1 : 0 };
  try { const h = await n.userAgentData.getHighEntropyValues(['model', 'platformVersion']); o.model = `${h.model || 'computer'}, ${n.userAgentData.platform} ${h.platformVersion}`; } catch { } o.model = o.model || (n.userAgent.match(/\(([^)]*)\)/)?.[1] || '').slice(0, 60); return o;
}
// Some networks lose every tenth new connection. Asking again costs nothing and nobody notices.
export async function ask(url, o, tries = 4) { for (let n = 1; ; n++) try { return await fetch(url, { ...o, signal: AbortSignal.timeout?.(6000) }); } catch (e) { if (n >= tries) throw e; } }
export const note = o => { ask('note', { method: 'POST', body: JSON.stringify(o), keepalive: true }).catch(() => { }); };
