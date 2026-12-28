// Puts the game together: one page with the code, the arena, the moves and the letters, and one file each for every fighter, the sounds and the music.
import fs from 'fs'; import { gzipSync } from 'zlib'; import { createHash } from 'crypto'; import { build, transform } from 'esbuild'; import { NAME } from './src/name.js'; const D = 'data/', OUT = process.argv[2] || 'dist/', b64 = b => b.toString('base64'), rd = f => fs.readFileSync(D + f), js = f => JSON.parse(rd(f)), zip = f => b64(gzipSync(rd(f), { level: 9 })); fs.mkdirSync(OUT, { recursive: true });
const r = await build({ entryPoints: ['src/game.js'], bundle: true, minify: true, format: 'iife', write: false, target: 'es2020', legalComments: 'none' }), code = r.outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const pics = ['env0', 'env1', 'env2', 'env3', 'env4', 'env5'], P = ['body', 'body-n', 'body-m', 'gear', 'gear-n', 'gear-m'], music = js('music.json');
const data = { pics: Object.fromEntries(pics.map(n => [n, b64(rd(n + '.webp'))])), moves: zip('moves.bin'), meta: { movesMeta: js('moves.json') }, cuts: js('fx.json'), voice: js('voice.json'), faces: Object.fromEntries(['korr', 'sefa', 'kesh', 'vara'].map(n => [n, b64(rd(`faces/${n}.webp`))])), icons: Object.fromEntries(fs.readdirSync(D + 'icons').filter(f => f.endsWith('.svg')).map(f => [f.slice(0, -4), fs.readFileSync(D + 'icons/' + f, 'utf8').replace(/^[\s\S]*?<svg[^>]*>|<\/svg>\s*$/g, '').replace(/\s*\n\s*/g, '')])), loops: { menu: music.mus_menu, fight: music.mus_fight, last: music.mus_last } }, size = {};
// Every big file carries a mark of its own contents in its name, so a phone can keep it for a year: changed contents get a new name.
const PARTS = OUT + 'parts/', mark = s => createHash('sha256').update(s).digest('hex').slice(0, 10), files = {}; fs.rmSync(PARTS, { recursive: true, force: true }); fs.mkdirSync(PARTS);
const put = (n, v) => { const s = `MAGNAR_PART(${JSON.stringify(n)},${JSON.stringify(v)});`; files[n] = `parts/${n}.${mark(s)}.js`; fs.writeFileSync(OUT + files[n], s); size[n] = (s.length / 1048576).toFixed(2); };
put('court', { bin: zip('court.bin'), pics: Object.fromEntries([['courtp', 'court'], ['far', 'far'], ['floor', 'floor'], ['wet', 'wet']].map(([k, f]) => [k, b64(rd(f + '.webp'))])) }); for (const n of ['korr', 'sefa', 'kesh', 'vara']) put(n, { bin: zip(n + '.bin'), meta: js(n + '.json'), pics: P.map(p => b64(rd(`${n}-${p}.webp`))) }); put('fx', b64(rd('fx.mp3'))); put('voice', b64(rd('voice.mp3'))); for (const n of ['menu', 'fight', 'last']) put(n, b64(rd(`mus_${n}.mp3`)));
data.files = files; data.version = mark(code + files.korr + files.sefa + files.kesh + files.vara);
fs.writeFileSync(OUT + '_headers', "/*\n  Content-Security-Policy: frame-ancestors 'self' https://*.pinet.com https://*.minepi.com\n/parts/*\n  Cache-Control: public, max-age=31536000, immutable\n");
// The privacy and terms pages, with the game's own letters.
fs.mkdirSync(OUT + 'fonts', { recursive: true }); for (const f of fs.readdirSync('pages')) fs.copyFileSync('pages/' + f, OUT + f); for (const n of ['Reggae-One-400', 'Zen-Kaku-Gothic-New-500', 'Zen-Kaku-Gothic-New-700']) fs.copyFileSync(D + `fonts/${n}.woff2`, OUT + `fonts/${n}.woff2`);
fs.writeFileSync(OUT + 'index.html', `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>${NAME}</title>
<meta name="claude:search" content="${NAME}, an early playable version of a 3D one-on-one fighting game. Four original fighters, Korr, Sefa, Kesh and Vara, in a mountain temple at dusk. HP, robes that tear, launches and air combos, dashes, blocking, a fury move and a finishing move. Real recorded sounds and music. Works with thumbs on a phone held sideways and with a keyboard.">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
<style>
${[['Reggae', 400, 'Reggae-One-400'], ['Zen Kaku', 500, 'Zen-Kaku-Gothic-New-500'], ['Zen Kaku', 700, 'Zen-Kaku-Gothic-New-700'], ['Zen Kaku', 900, 'Zen-Kaku-Gothic-New-900']].map(([f, w, n]) => `@font-face{font-family:"${f}";font-weight:${w};src:url(data:font/woff2;base64,${b64(rd(`fonts/${n}.woff2`))}) format("woff2")}`).join('\n')}
${(await transform(fs.readFileSync('src/ui.css', 'utf8'), { loader: 'css', minify: true })).code}
html,body{margin:0;height:100%;overflow:hidden;background:#120e0d;color:#efe5d2;overscroll-behavior:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#stage{position:fixed;left:0;top:0;transform-origin:0 0;touch-action:none;overflow:hidden}
#stage canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
#fps{position:absolute;left:50%;bottom:4px;transform:translateX(-50%);font:13px ui-monospace,monospace;color:#120e0d;background:#efe5d2;padding:1px 6px;pointer-events:none;white-space:nowrap}
#load{position:fixed;inset:0;display:grid;place-content:center;justify-items:center;gap:16px;background:#120e0d;font:400 54px/1 "Reggae",sans-serif}
#load p{margin:0;font:500 17px "Zen Kaku",sans-serif;color:#b9a793}#load div{width:200px;height:5px;background:#3b2e26}#load i{display:block;height:100%;background:#c93a22;transform-origin:0 0;transform:scaleX(0)}
#turn{position:fixed;inset:0;display:grid;place-content:center;justify-items:center;gap:22px;background:#120e0d;font:700 22px/1.3 "Zen Kaku",sans-serif;text-align:center;padding:24px}
#turn button{font:inherit;font-weight:600;font-size:22px;color:#efe5d2;background:#c93a22;border:0;padding:13px 34px}
#oops{position:fixed;left:12px;right:12px;bottom:12px;background:#efe5d2;color:#120e0d;font:15px/1.4 sans-serif;padding:12px;user-select:text;-webkit-user-select:text}
[hidden]{display:none!important}
</style></head><body>
<div id="stage"><canvas id="view"></canvas><canvas id="top" aria-label="${NAME}, a fighting game"></canvas><div id="ui" hidden></div><div id="fps" hidden></div></div>
<div id="load">${NAME}<div><i id="bar"></i></div><p id="slow" hidden>Slow line. Still trying</p></div>
<div id="turn" hidden><svg width="120" height="84" viewBox="0 0 120 84" fill="none" stroke="#efe5d2" stroke-width="2"><rect x="6" y="6" width="40" height="72"/><rect x="42" y="30" width="72" height="40" fill="#120e0d"/><path d="M58 8h18v14m-6-6 6 6 6-6"/></svg><div>Turn your phone sideways to fight.</div><button type="button">Ready</button></div>
<div id="oops" hidden></div>
<script>globalThis.MAGNAR_DATA=${JSON.stringify(data)};</script>
<script>${code}</script>
</body></html>
`); console.log('page', (fs.statSync(OUT + 'index.html').size / 1048576).toFixed(2), 'MB, code', (code.length / 1024).toFixed(0), 'KB; files', JSON.stringify(size), 'all together', (['index.html', ...Object.values(files)].reduce((a, f) => a + fs.statSync(OUT + f).size, 0) / 1048576).toFixed(1), 'MB');
