// Opens the game as if inside Pi Browser, with a pretend Pi in the page. Works with tests/pretend-pi.mjs.
import { open, ready } from './chrome.mjs';
export async function piPhone(name, { url = 'http://localhost:8788/', port = 9720, store = {}, size = [800, 360, 2], x = 0, y = 0 } = {}) {
  const o = await open({ port, x, y, w: 860, h: 480, phone: size, store: { music: false, taught: Object.fromEntries(['move', 'hit', 'launch', 'block', 'smash', 'fury', 'dash', 'low'].map(k => [k, 1])), ...store } }); await o.send('Network.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (Linux; Android 13; Phone) AppleWebKit/537.36 Chrome/140 Mobile Safari/537.36 PiBrowser/1.10' });
  await o.send('Page.addScriptToEvaluateOnNewDocument', { source: `if (location.protocol !== 'about:') globalThis.Pi = { init: async () => {}, authenticate: async (s, f) => ({ accessToken: 'tok-${name}-1-pretend', user: { username: '${name}' } }), createPayment(o, on) { const id = 'pay-${name}-1-' + o.metadata.item.replace('+', '--') + '-' + Date.now() + '_', b = id.slice(-32); globalThis.__pay = o; on.onReadyForServerApproval(id); setTimeout(() => { if (globalThis.__refuse) return on.onCancel(id); on.onReadyForServerCompletion(id, [...b].map(c => c.charCodeAt(0).toString(16).padStart(2, '0')).join('').padEnd(64, '0')); }, 400); } };` });
  await o.go(url); await ready(o); return o;
}
