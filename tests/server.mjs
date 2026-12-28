// Pretend phones fight through a real server, on this computer or online.
// Run: node tests/server.mjs http://localhost:8787 [pairs, 3] [extra distance each way in ms, 60]
import { Fight, Shadow } from '../src/sim.js'; import { Duel } from '../src/net.js';
const base = (process.argv[2] || 'http://localhost:8787').replace(/\/$/, ''), pairs = +process.argv[3] || 3, LINE = +(process.argv[4] ?? 60), WS = globalThis.WebSocket || (await import('ws')).WebSocket;
const lag = (f, ms) => (...a) => setTimeout(() => f(...a), ms), W = ['korr', 'sefa', 'kesh', 'vara'], made = async () => (await (await fetch(base + '/new', { method: 'POST' })).json()).code;
// A connection the network loses on the way is dialled again, like the game does, and counted. What the server answers is never asked twice.
let redials = 0; const fetch = async (u, o) => { for (let n = 0; ; n++) try { return await globalThis.fetch(u, o); } catch (e) { if (n > 3) throw e; redials++; } };
const dial = async (path, set) => { for (let n = 0; ; n++) { const s = new WS(base.replace(/^http/, 'ws') + path); s.binaryType = 'arraybuffer'; set(s); if (await new Promise(r => { s.onopen = () => r(true); s.onerror = () => r(false); })) return s; if (n > 3) throw new Error('no line to the server'); redials++; } };
const answer = async path => { const { request } = await import(base.startsWith('https') ? 'node:https' : 'node:http'); for (let n = 0; ; n++) { const r = await new Promise(r => { const q = request(base + path, { headers: { Connection: 'Upgrade', Upgrade: 'websocket', 'Sec-WebSocket-Version': 13, 'Sec-WebSocket-Key': 'dGhlIHNhbXBsZSBub25jZQ==' }, timeout: 8000 }); q.on('upgrade', (m, s) => { s.destroy(); r(101); }); q.on('response', m => { m.resume(); r(m.statusCode); }); q.on('timeout', () => q.destroy(new Error('late'))); q.on('error', () => r(0)); q.end(); }); if (r || n > 3) return r; redials++; } };
function phone(code, who, bot, quitAt) {
  const o = { code }; let s;
  o.done = new Promise((ok, no) => {
    const end = why => { clearInterval(o.clock); o.why = why; ok(o); }; setTimeout(() => no(new Error('a fight took too long')), 150000); const take = lag(({ data }) => {
      if (typeof data !== 'string') { if (o.d && !o.d.hear(data)) o.refused = (o.refused || 0) + 1; return; } const j = JSON.parse(data);
      if (j.go) {
        o.F = new Fight(j.seed, j.who); const B = new Shadow(j.seat, bot, j.seed + j.seat); o.d = new Duel({ F: o.F, seat: j.seat, send: b => lag(() => s.readyState === 1 && s.send(b), LINE)() }); let next = performance.now() + 500, held = null, said = false;
        o.clock = setInterval(() => {
          let n = 0; while (performance.now() >= next && n++ < 4) { next += 1000 / 60 / o.d.pace; const i = B.think(o.F); if (held) for (const k of 'LHJF') i[k] = i[k] || held[k]; held = o.d.tick(i) ? null : i; }
          if (quitAt && o.d.at > quitAt) { s.close(); end('quit'); } if (o.d.final && !said) { said = true; s.send(JSON.stringify({ end: { ...o.d.final, info: { phone: 'TEST', ping: o.d.ping } } })); }
        }, 5);
      } if ('agree' in j) end(j.agree ? 'agree' : 'DISAGREE'); if (j.gone) end('gone');
    }, LINE); o.up = dial('/room/' + code + '?who=' + who, x => { s = o.s = x; x.onmessage = take; }).then(() => { s.onerror = () => no(new Error('the connection broke')); }, no);
  }); return o;
}
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'FAIL', what, more); };
ok('GET /new is refused', (await fetch(base + '/new')).status === 405); ok('a room without a live line is refused', (await fetch(base + '/room/ABCDE?who=korr')).status === 426); ok('another website is refused', (await fetch(base + '/new', { method: 'POST', headers: { Origin: 'https://example.com' } })).status === 403);
{ const page = await fetch(base + '/'); ok('the game page is served', page.status === 200 && (await page.text()).includes('MAGNAR_DATA')); }
const list = []; for (let i = 0; i < pairs; i++) { const c = await made(), a = phone(c, W[i % 4], 'steady'); await a.up; list.push([a, phone(c, W[(i + 1 + (i >> 2)) % 4], 'steady')]); }
if (list[0]) { await Promise.all(list[0].map(p => p.up)); const said = await answer('/room/' + list[0][0].code + '?who=vara'); ok('a third phone is refused', said === 409, 'the server said ' + said); }
for (const [a, b] of list) { await Promise.all([a.done, b.done]); const st = a.d.stats; ok('fight ' + a.code, a.why === 'agree' && b.why === 'agree' && !a.d.bad && !b.d.bad && a.d.final.sum === b.d.final.sum && a.d.final.sum > 1 && a.F.over.win === b.F.over.win && a.d.matched >= a.d.at / 60 - 3 && !a.refused && !b.refused, `check number ${a.d.final.sum} on both, ${a.d.matched} checks on the way, ping ${Math.round(a.d.ping)} ms, corrected ${(st.back / (a.d.at / 60)).toFixed(1)} times a second, deepest ${st.deepest} steps, waited ${st.stalls} steps, ${Math.round(st.sent / (a.d.at / 3600))} messages a minute`); a.s.close(); b.s.close(); }
{ const c = await made(), a = phone(c, 'korr', 'steady', 300); await a.up; const b = phone(c, 'vara', 'steady'); await Promise.all([a.done, b.done]); ok('the other phone is told when one leaves', b.why === 'gone'); b.s.close(); }
// plain talk with a room: what it says to two phones that do not fight
const talk = async (c, q = '') => { const o = { heard: [] }; o.s = await dial('/room/' + c + '?who=korr' + q, x => { x.onmessage = e => o.heard.push(typeof e.data === 'string' ? e.data : 'bytes'); }); o.until = async (t, ms = 5000) => { for (const end = Date.now() + ms; Date.now() < end;) { if (o.heard.some(h => h.includes(t))) return true; await new Promise(r => setTimeout(r, 20)); } return false; }; return o; };
{ const c = await made(), a = await talk(c, '&v=1'), b = await talk(c, '&v=1'); ok('both are told to go', await a.until('"go"') && await b.until('"go"')); a.s.send('{"ready":1}'); ok('ready is passed on', await b.until('"ready"')); a.heard.length = b.heard.length = 0; a.s.send('{"again":1}'); ok('fight again is passed on', await b.until('"again"')); b.s.send('{"again":1}'); ok('and starts a new fight', await a.until('"go"') && await b.until('"go"')); const t = performance.now(); a.s.send('ping'); ok('the server answers a knock', await a.until('pong'), Math.round(performance.now() - t) + ' ms'); a.s.close(); b.s.close(); }
{ const c = await made(), a = await talk(c, '&v=1'), b = await talk(c, '&v=2'); ok('two different copies of the game do not fight', await a.until('"old"') && await b.until('"old"') && !a.heard.some(h => h.includes('"go"'))); a.s.close(); b.s.close(); }
{ const send = (body, h = {}) => fetch(base + '/note', { method: 'POST', body, headers: h }).then(r => r.status); ok('numbers are taken, rubbish and strangers are not', await send('{"kind":"menu","phone":"TEST","ms":1}') === 204 && await send('{"kind":"x"}') === 400 && await send('nonsense') === 400 && await send('{"kind":"menu"}', { Origin: 'https://example.com' }) === 403); }
{ const html = await (await fetch(base + '/')).text(), f = html.match(/parts\/korr\.[0-9a-f]+\.js/)?.[0], r = await fetch(base + '/' + f); await r.arrayBuffer(); ok('fighter files are kept for a year', /max-age=31536000/.test(r.headers.get('cache-control') || ''), r.headers.get('cache-control')); }
if (redials) console.log('connections the network lost and that were dialled again:', redials); console.log(bad ? bad + ' FAILED' : 'all good'); process.exit(bad ? 1 : 0);
