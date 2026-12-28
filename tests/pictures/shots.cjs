// real pictures from the finished page: one fighter does a named combo with real presses, kept at chosen steps
const { open } = require('./play.cjs'); (async () => {
  const [,, duo, keys, name, frames = '60', touch = '0', w = 960, h = 440, gone = ''] = process.argv, [me, foe] = duo.split(','), p = await open({ w: +w, h: +h, touch: touch === '1', dpr: 2, store: { me, foe, taught: { move: 1, hit: 1, block: 1, smash: 1, fury: 1, low: 1, launch: 1, dash: 1 } } }), G = p.G;
  p.quiet(true); G.start(); p.step(200); const F = G.F, a = F.f[0], b = F.f[1]; a.x = -1.0; b.x = .35; b.life = 71; a.life = 83; a.fury = +(process.env.FURY || 62); b.fury = 38; b.st = 'idle'; b.n = 0; if (gone) JSON.parse(gone).forEach((v, i) => { if (v !== null) b.plate[i] = v; }); if (process.env.MINE) JSON.parse(process.env.MINE).forEach((v, i) => { if (v !== null) { a.plate[i] = v; if (!v) G.view.act[0].hide[i + 1] = 1; } });
  let i = 0, at = 0, last = 'none', done = -1; const list = keys.match(/d?[LHFJ]/g), want = frames.split(',').map(Number); const B = process.env.BOT; for (let t = 0; t <= Math.max(...want); t++) {
    b.wait = 30; const mv = a.st === 'attack' ? a.move : a.st, l = a.landed; if (i < list.length && (i === 0 || l > done && t > at + 5)) { const k = list[i]; done = l; at = t; if (k[0] === 'd') G.pad.y = 1; G.pad[k.slice(-1)] = 1; i++; }
    if (want.includes(t)) { p.quiet(false); p.step(1); p.shot(name + '-' + t); p.quiet(true); } else p.step(1); G.pad.y = 0; }
  console.log('landed', a.landed, 'best', a.best, p.errors.slice(0, 2)); process.exit(0); })();
