// Signing in must work before the payment key is in, and the button must be on the home screen everywhere. node tests/nokey.mjs [address of a server with no key]
import { piPhone } from './pi-phone.mjs'; import { open, ready, wait, done } from './chrome.mjs'; import { writeFileSync } from 'node:fs';
const url = process.argv[2] || 'http://localhost:8789/', n = 'nk' + [...Array(4)].map(() => 'abcdefghij'[Math.random() * 10 | 0]).join(''); let bad = 0; const ok = (s, v, x = '') => { console.log(v ? 'ok  ' : 'FAIL', s, x); if (!v) bad++; };
const shot = async (o, f) => writeFileSync('out/' + f, Buffer.from((await o.send('Page.captureScreenshot', { format: 'jpeg', quality: 80 })).data, 'base64')), text = o => o.eval('document.querySelector("#ui").innerText');
await Promise.all([(async () => {
  const o = await open({ port: 9751, w: 860, h: 480, phone: [800, 360, 2], store: { music: false } }); await o.go(url); await ready(o); await o.until('MagnarGame.club.config'); await wait(700);
  ok('ordinary browser: button on home', /Sign in with Pi/.test(await text(o))); await o.press('Sign in with Pi'); await wait(600); const t = await text(o); ok('ordinary browser: told where to go', /pinet\.com in Pi Browser/.test(t)); ok('ordinary browser: Pi not loaded', !await o.eval('!!globalThis.Pi')); await shot(o, 'nokey-chrome.jpg');
})(), (async () => {
  const o = await piPhone(n, { url, port: 9753 }); const c = await o.until('MagnarGame.club.config'); ok('server has no key', await o.eval('MagnarGame.club.config.pay === false && MagnarGame.club.config.sign === true')); await wait(700); ok('Pi Browser: button on home', /Sign in with Pi/.test(await text(o))); await shot(o, 'nokey-home.jpg');
  await o.press('Sign in with Pi'); await o.until('MagnarGame.club.me', 9000); await wait(500); ok('Pi Browser: signed in with no key', (await o.eval('MagnarGame.club.me.name')) === n); await shot(o, 'nokey-in.jpg');
  const why = await o.eval('MagnarGame.club.pay("vest", () => {}).then(() => "paid", e => e.message)'); ok('buying says why', /Buying with Pi is not switched on/.test(why), why); ok('Pi was never asked for money', !await o.eval('!!globalThis.__pay'));
})()]);
await done(); console.log(bad ? bad + ' failed' : 'all good'); process.exit(bad ? 1 : 0);
