// What a fighter carries: Kesh's long staff, Vara's tonfa, Korr's iron rings, Sefa's ankle weights. Made here from plain turned shapes and drawn
// with the same light as the body. Rings, tonfa and weights ride on one bone. The staff and
// the two sticks have bones of their own, so they swing, spin and flip out like things that are held, not like parts of an arm.
import * as T from 'three'; import { solids, near } from './solid.js';
const V3 = T.Vector3, Q = T.Quaternion, Y = new V3(0, 1, 0), WOOD = 10, IRON = 11, HIDE = 12, LONG = 1.62, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
// Collects turned shapes. profile: [along, radius] from A towards B; bulge(angle): makes it uneven around.
class Shape {
  constructor() { this.P = []; this.N = []; this.G = []; this.U = []; this.BI = []; this.S = []; this.I = []; }
  turn(A, dir, profile, bone, slot, seg = 10, bulge = null, wide = 1) {
    const d = dir.clone().normalize(), a = new V3(Math.abs(d.y) < .9 ? 0 : 1, Math.abs(d.y) < .9 ? 1 : 0, 0).cross(d).normalize(), b = d.clone().cross(a), at = this.P.length / 3, pt = (i, k) => { const t = k / seg * Math.PI * 2, r = profile[i][1] * (bulge ? bulge(t) : 1); return A.clone().addScaledVector(d, profile[i][0]).addScaledVector(a, Math.cos(t) * r * wide).addScaledVector(b, Math.sin(t) * r); };
    for (let i = 0; i < profile.length; i++) for (let k = 0; k <= seg; k++) { const p = pt(i, k), du = pt(i, k + .1).sub(pt(i, k - .1)), i0 = Math.max(0, i - 1), i1 = Math.min(profile.length - 1, i + 1), dv = pt(i1, k).sub(pt(i0, k)); if (du.lengthSq() < 1e-14) du.copy(b); const n = du.clone().cross(dv).normalize(), out = p.clone().sub(A).addScaledVector(d, -profile[i][0]); if (n.dot(out) < 0) n.negate(); if (n.lengthSq() < .5) n.copy(d).multiplyScalar(i ? 1 : -1); du.normalize(); this.P.push(p.x, p.y, p.z); this.N.push(n.x, n.y, n.z); this.G.push(du.x, du.y, du.z, 1); this.U.push(k / seg, profile[i][0]); this.BI.push(bone); this.S.push(slot); }
    for (let i = 0; i + 1 < profile.length; i++) for (let k = 0; k < seg; k++) { const q = at + i * (seg + 1) + k, r = q + seg + 1; const p = i => new V3(this.P[i * 3], this.P[i * 3 + 1], this.P[i * 3 + 2]), o = p(q), f = p(q + 1).sub(o).cross(p(r).sub(o)), m = new V3(this.N[q * 3] + this.N[r * 3 + 3], this.N[q * 3 + 1] + this.N[r * 3 + 4], this.N[q * 3 + 2] + this.N[r * 3 + 5]); if (f.lengthSq() < 1e-16) f.copy(p(r + 1).sub(o)).cross(p(r).sub(o)); if (f.dot(m) > 0) this.I.push(q, q + 1, r, q + 1, r + 1, r); else this.I.push(q, r, q + 1, q + 1, r, r + 1); } return this;
  }
  geo() { const g = new T.BufferGeometry(), n = this.BI.length, f = (k, a, s) => g.setAttribute(k, new T.BufferAttribute(new Float32Array(a), s)), bi = new Float32Array(n * 4), bw = new Float32Array(n * 4); this.BI.forEach((b, i) => { bi[i * 4] = b; bw[i * 4] = 1; }); f('position', this.P, 3); f('normal', this.N, 3); f('tangent', this.G, 4); f('uv', this.U, 2); f('slot', this.S, 1); f('bi', bi, 4); f('bw', bw, 4); g.setIndex(this.I); return g; }
}
// How thick the limb is between two bones, clothes and all, t of the way down.
function thick(F, from, to, t, slot) {
  const b = F.bi, A = F.H[b[from]], d = F.H[b[to]].clone().sub(A), L = d.length(), R = [], q = new V3(); d.normalize();
  for (const m of F.meshes.slice(0, 2)) { const p = m.geometry.attributes.position, s = m.geometry.attributes.slot; for (let i = 0; i < p.count; i++) { if (s.getX(i) && s.getX(i) !== slot) continue; q.fromBufferAttribute(p, i).sub(A); const h = q.dot(d); if (Math.abs(h - t * L) > .012) continue; const r = q.addScaledVector(d, -h).length(); if (r < .12) R.push(r); } } R.sort((x, y) => x - y); return R.length ? R[R.length * .93 | 0] : .05;
}
// How a stick sits in a fist at rest: where the fist is, which way the arm and the handle go, how far the long part is from the fist and how long it is.
function hold(F, S) {
  F.holds = F.holds || {}; if (F.holds[S]) return F.holds[S]; const b = F.bi, A = F.H[b['foreA' + S]], W = F.H[b['hand' + S]], K = F.tip['hand' + S], d = W.clone().sub(A), L = d.length(); d.normalize(); const at = W.clone().lerp(K, .62), low = new V3(0, -1, -.35).addScaledVector(d, -new V3(0, -1, -.35).dot(d)).normalize(), rad = Math.max(...[.3, .5, .7, .9].map(t => thick(F, 'foreA' + S, 'hand' + S, t, S === 'L' ? 3 : 4))) + .018;
  const up = low.clone().negate(), z = new V3().crossVectors(d, up), q = new Q().setFromRotationMatrix(new T.Matrix4().makeBasis(d, up, z)); return F.holds[S] = { at, q, rad, back: L * 1.12, bone: b['foreB' + S] };
}
const MAKE = {
  rings(F) { const s = new Shape(); for (const [S, slot] of [['L', 3], ['R', 4]]) { const b = F.bi, A = F.H[b['foreA' + S]], E = F.H[b['hand' + S]], d = E.clone().sub(A), L = d.length(); [.40, .50, .60, .70, .80].forEach((t, i) => { const r = thick(F, 'foreA' + S, 'hand' + S, t, slot) + .010, w = .0085, pr = []; for (let k = 0; k <= 8; k++) { const a = k / 8 * Math.PI * 2; pr.push([Math.cos(a) * w * 1.15, r + Math.sin(a) * w]); } s.turn(A.clone().addScaledVector(d, t), d, pr, b[(t < .5 ? 'foreA' : 'foreB') + S], IRON, 20); }); } return s.geo(); },
  weights(F) { const s = new Shape(); for (const [S, slot] of [['L', 5], ['R', 6]]) { const b = F.bi, A = F.H[b['shin' + S]], d = F.H[b['foot' + S]].clone().sub(A), L = d.length(), at = t => A.clone().addScaledVector(d, t), r = Math.max(thick(F, 'shin' + S, 'foot' + S, .74, slot), thick(F, 'shin' + S, 'foot' + S, .86, slot)) + .004, h = .100, id = b['shin' + S];
    s.turn(at(.70), d, [[0, r], [.003, r + .010], [.014, r + .017], [h / 2, r + .018], [h - .014, r + .017], [h - .003, r + .010], [h, r]], id, HIDE, 48, t => 1 + .13 * Math.pow(Math.abs(Math.sin(t * 4)), .4) - .07); for (const y of [.024, h - .035]) s.turn(at(.70), d, [[y, r + .015], [y + .002, r + .024], [y + .009, r + .024], [y + .011, r + .015]], id, IRON, 32); } return s.geo(); },
  // Made in the fist's own space: the origin is the middle of the fist, the handle stands along Y, the long part lies along X. Forward along the arm is +X.
  sticks(F) { const s = new Shape(), X = new V3(1, 0, 0); for (const [S, id] of [['L', F.n], ['R', F.n + 1]]) { const h = hold(F, S), r = .0165, c = new V3(0, -h.rad, 0), back = h.back; s.turn(c.clone().addScaledVector(X, -back), X, [[0, 0], [.002, r * .8], [.012, r], [back * .5, r * 1.05], [back - .02, r], [back + .10, r], [back + .108, r * .8], [back + .11, 0]], id, WOOD, 12); for (const y of [.03, back + .062]) s.turn(c.clone().addScaledVector(X, -back), X, [[y, r], [y + .002, r + .004], [y + .022, r + .004], [y + .024, r]], id, IRON, 12);
    s.turn(c, Y, [[0, r * .95], [h.rad + .02, r * .85], [h.rad + .045, r * 1.2], [h.rad + .06, r * 1.1], [h.rad + .062, 0]], id, WOOD, 10); } return s.geo(); },
  staff(F) { const s = new Shape(), O = new V3(), id = F.n, r = .0150; s.turn(O, Y, [[0, 0], [.001, r * .9], [.01, r * 1.05], [LONG * .5, r * 1.18], [LONG - .01, r * 1.05], [LONG - .001, r * .9], [LONG, 0]], id, WOOD, 12); for (const y of [.012, LONG - .082]) s.turn(O, Y, [[y, r], [y + .002, r + .005], [y + .068, r + .005], [y + .07, r]], id, IRON, 14); s.turn(O, Y, [[LONG * .5 - .13, r], [LONG * .5 - .125, r * 1.18 + .003], [LONG * .5 + .125, r * 1.18 + .003], [LONG * .5 + .13, r]], id, HIDE, 14); return s.geo(); } };
// ---- the staff in a fight. Every line: pitch and swing of the tip in degrees (0 points at the rival, 90 straight up, 170 back over the head; swing: out to the side), where the
// front hand is, measured from the chest (forward, up, to the side of the front hand), how far behind it the other hand holds (0: one hand only), how much sticks out in front.
const GUARD = [24, 0, .34, -.12, -.17, .46, .62], BLOCK = [82, 0, .36, .10, -.02, .50, .70], KICK = [112, 0, .04, .02, .36, 0, .72], HURT = [48, 0, .22, -.10, -.18, .42, .66];
// A blow: from -1 (it starts) to 0 (it lands) to 1 (it is over).
const SWING = {
  jab: [[-1, GUARD], [-.42, [8, 0, .14, -.10, -.18, .58, .46]], [0, [2, 0, .50, .00, -.13, .34, 1.0]], [.25, [2, 0, .48, .00, -.13, .34, .95]], [1, GUARD]],
  cross: [[-1, GUARD], [-.40, [132, 0, .14, .20, -.10, .44, .90]], [0, [8, 0, .42, .06, -.10, .44, .95]], [.28, [-34, 0, .38, -.10, -.12, .44, .80]], [1, GUARD]],
  hook: [[-1, GUARD], [-.40, [14, 104, .26, .02, .14, .42, .92]], [0, [2, 4, .42, .00, -.04, .44, .95]], [.32, [-6, -66, .38, -.04, -.14, .42, .85]], [1, GUARD]],
  smash: [[-1, GUARD], [-.36, [166, 0, .10, .50, -.04, .36, 1.05]], [0, [16, 0, .44, .14, -.06, .42, 1.0]], [.18, [-44, 0, .42, -.20, -.08, .44, .95]], [.45, [-46, 0, .42, -.22, -.08, .44, .95]], [1, GUARD]],
  fury: [[-1, [384, 0, .34, -.12, -.17, .46, .62]], [-.68, [250, 0, .34, .06, .30, 0, .81]], [-.34, [160, 0, .12, .48, .02, .36, 1.0]], [0, [12, 0, .44, .10, -.06, .42, 1.0]], [.2, [-30, 0, .42, -.12, -.10, .44, .9]], [1, GUARD]] };
const DEG = Math.PI / 180, smooth = t => t * t * (3 - 2 * t), keyed = (K, u) => { let i = 0; while (i + 2 < K.length && u > K[i + 1][0]) i++; const [a, A] = K[i], [b, B] = K[i + 1]; let t = clamp((u - a) / (b - a), 0, 1); t = b === 0 ? t * t * (1.6 - .6 * t) : smooth(t); return A.map((v, k) => v + (B[k] - v) * t); };
const MILL = 58;     // steps a twirl takes
export class Carry {
  constructor(F, id) { this.id = id; this.geo = MAKE[id](F); this.P = new V3(); this.D = new V3(0, 1, 0); this.over = .7; this.key = ''; this.mill = -1; this.next = 200; this.turnL = this.turnR = 0; }
  reset() { this.key = ''; this.mill = -1; this.next = 160 + Math.random() * 160; this.turnL = this.turnR = 0; this.fade = 1; }
  // How much further than the fist a blow lands: the body keeps that much more distance.
  out(clip, F) { const k = clip.slice(0, -1); if (this.id === 'staff') return SWING[k] ? .44 * F.k : 0; if (this.id === 'sticks') return k === 'cross' || k === 'hook' || k === 'smash' ? .20 * F.k : 0; return 0; }
  place(F, dt) { if (this.id === 'staff') this.staff(F, dt); else if (this.id === 'sticks') this.sticks(F, dt); }
  put(F, id, q, P) { const m = new T.Matrix4().makeRotationFromQuaternion(q).elements, B = F.B, i = id * 12; for (let r = 0; r < 3; r++) { B[i + r * 4] = m[r]; B[i + r * 4 + 1] = m[4 + r]; B[i + r * 4 + 2] = m[8 + r]; B[i + r * 4 + 3] = P.getComponent(r); } }
  staff(F, dt) {
    const N = F.now, st = N?.st || 'idle', part = N?.part, b = F.bi, k = F.k, grip = s => F.wp[b['hand' + s]].clone().lerp(F.tipAt('hand' + s, new V3()), .62), v = st === 'attack' ? N.p.kit[N.p.move] : null, limb = v && F.limbs[v.clip], kind = v ? v.clip.slice(0, -1) : '', chest = F.wp[b.chest], t = F.time;
    const loose = st === 'down' || st === 'ko' || st === 'rise' || st === 'dazed' || st === 'doomed', slung = !!part && part.id[0] === 'F', ease = !v && !loose && !slung && (F.scene || part || !N?.foe || F.easy > .55) && st !== 'block' && st !== 'guarded' && st !== 'hurt', s = limb === 'handL' && SWING[kind] ? 'L' : 'R', side = s === 'R' ? 1 : -1;
    // Twirls: now and then while there is room, when they walk on, after the bow, and when the fight is won.
    { const clip = part && N.act?.clip, ask = clip === 'breath' && this.was !== 'breath' || F.scene === 'win' && this.was !== 'win' || part && part.id[0] === 'G' && N.act.i === 1 && this.was !== 'G1'; this.was = clip === 'breath' ? 'breath' : F.scene === 'win' ? 'win' : part && part.id[0] === 'G' ? 'G' + N.act.i : ''; if (!ease) this.mill = -1; else if (this.mill >= 0) { this.mill += dt; if (this.mill >= MILL) { this.mill = -1; this.next = 300 + Math.random() * 260; } } else if (ask || !part && (this.next -= dt) < 0) this.mill = 0; }
    const mill = this.mill >= 0, key = slung ? 'back' : loose ? 'loose' : mill ? 'mill' : ease ? 'ease' : v ? kind + s + N.p.move : st === 'block' || st === 'guarded' ? 'block' : st === 'hurt' ? 'hurt' : 'guard'; let P, D, over, far = 0, two = false, aim = 0;
    if (key !== this.key) { this.fade = this.key ? 0 : 1; this.P0 = this.P.clone().sub(chest); this.D0 = this.D.clone(); this.over0 = this.over; if (loose) this.local = this.D.clone().applyQuaternion(F.wq[b.handR].clone().invert()); this.key = key; } this.fade = Math.min(1, this.fade + dt / (v ? 5 : loose || slung ? 6 : 11));
    if (slung) { const c = F.wq[b.chest]; P = new V3(-.02, -.02, -.165 * k).applyQuaternion(c).add(chest); D = new V3(-.52, .85, 0).applyQuaternion(c); over = .66; }
    else if (loose) { P = grip('R'); D = (this.local || this.D).clone().applyQuaternion(F.wq[b.handR]); over = .7; const y0 = P.y - D.y * (LONG - over), y1 = P.y + D.y * over; if (Math.min(y0, y1) < .02) { D.y = D.y > 0 ? Math.min(D.y, (P.y - .02) / (LONG - over)) : Math.max(D.y, -(P.y - .02) / over); } }
    else if (mill) { const u = this.mill / MILL, a = 720 * DEG * smooth(u); P = chest.clone().add(new V3(.44 * k, (-.02 + .05 * Math.sin(u * Math.PI)) * k, .10 * k)); D = new V3(.10, Math.cos(a), Math.sin(a)); over = LONG / 2; }
    else if (ease) { const go = clamp(Math.abs(F.pace || 0), 0, 1), w = Math.sin(t * .023), y = Math.sin(t * .031 + 1); P = chest.clone().add(new V3((.24 + .03 * w) * k, (-.20 + .015 * y) * k, (.27 + .015 * w) * k)); D = new V3(.05 - .05 * w - .10 * go * Math.sin((F.phase || 0) * 6.283), 1, .06 + .035 * y); over = LONG - clamp(P.y - .02, .3, 1.5) / D.clone().normalize().y; }
    else {
      const n = N.n; let K = v ? SWING[kind] ? keyed(SWING[kind], n < v.start ? (n - v.start) / v.start : clamp((n - v.start) / (v.on + v.end), 0, 1)) : KICK : key === 'block' ? BLOCK : key === 'hurt' ? HURT : GUARD; if (key === 'guard') K = [K[0] + 5 * Math.sin(t * .047) + 2.5 * Math.sin(t * .11), K[1] + 6 * Math.cos(t * .039), K[2] + .015 * Math.sin(t * .05), K[3] + .015 * Math.cos(t * .043), K[4], K[5], K[6] + .03 * Math.sin(t * .029)];
      let [a, w, x, y, z, f, o] = K; a *= DEG; w *= DEG * side; P = chest.clone().add(new V3(x * k, y * k, z * side * k)); far = f * k; two = f > .05; over = o * k;
      if (v && SWING[kind] && F.rival) { const e = n < v.start ? smooth(clamp((n - v.start + 5) / 5, 0, 1)) : smooth(clamp(1 - (n - v.start - 3) / 5, 0, 1)), gap = Math.abs(N.foe.x - N.p.x); aim = e; if (e > 0 && gap < v.reach + .6) { const zone = N.p.hitZone ?? v.zone[0], S = this.near(F), q = S.find(r => r.name === ['head', 'trunk', 'foreL', 'foreR', 'shinL', 'shinR'][zone]) || S[1], T1 = q.A.clone().lerp(q.B, .45), d = T1.sub(P), L = d.length(); const a1 = Math.atan2(d.y, Math.hypot(d.x, d.z)), w1 = Math.atan2(d.z, d.x); a += (a1 - a) * e; w += (w1 - w) * e; over += (clamp(L - q.r, .20, 1.22) - over) * e; } }
      D = new V3(Math.cos(a) * Math.cos(w), Math.sin(a), Math.cos(a) * Math.sin(w));
    }
    D.normalize(); if (this.fade < 1) { const e = smooth(this.fade); P.lerp(this.P0.clone().add(chest), 1 - e); D.lerp(this.D0, 1 - e); if (D.lengthSq() < .05) D.set(0, 1, .3); D.normalize(); over += (this.over0 - over) * (1 - e); }
    if (!slung && !loose) { const g = grip(s), to = F.tipAt('hand' + s, new V3()).add(P.clone().sub(g)); F.reach('hand' + s, to, 1, two || v ? new V3(-.35, -1, .45 * side) : undefined); P = grip(s); }
    if (ease && !mill && this.fade >= 1) over = LONG - clamp(P.y - .02, .3, 1.5) / D.y;
    // It stops at the other body, and at the floor.
    if (!slung && !loose && F.rival && N.foe) { const S = this.near(F), q = new V3(), c = new V3(); for (let i = 3; i <= 24; i++) { const l = over * i / 24; q.copy(P).addScaledVector(D, l); let inside = false; for (const r of S) if (q.distanceTo(near(q, r.A, r.B, c)) < r.r * .92) { inside = true; break; } if (inside) { over = Math.max(.12, over * (i - 1) / 24); break; } } }
    if (!slung && !ease) { const butt = P.y - D.y * (LONG - over); if (butt < .02 && D.y > .05) over = Math.min(1.4, LONG - (P.y - .02) / D.y); const tip = P.y + D.y * over; if (tip < .02 && D.y < -.05) over = Math.max(.12, (.02 - P.y) / D.y); }
    if (two) { const o = s === 'R' ? 'L' : 'R'; for (let i = 0; i < 3; i++) { const want = P.clone().addScaledVector(D, -Math.min(far, LONG - over - .06)), g = grip(o); F.reach('hand' + o, F.tipAt('hand' + o, new V3()).add(want.clone().sub(g)), smooth(this.fade), new V3(-.5, -.8, -.6 * side)); if (this.fade < 1 || grip(o).distanceTo(want) < .03) break; far *= .78; } }
    this.P.copy(P); this.D.copy(D); this.over = over; this.put(F, F.n, new Q().setFromUnitVectors(Y, D), P.clone().addScaledVector(D, over - LONG));
  }
  // The other body's parts, in this one's own space.
  near(F) { const g = F.gq.clone().invert(), f = p => { const v = p.clone(); v.x -= F.gx; v.y -= F.gy; v.z -= F.gz || 0; return v.applyQuaternion(g); }; return solids(F.rival).map(r => ({ name: r.name, r: r.r, A: f(r.A), B: f(r.B) })); }
  sticks(F, dt) {
    const N = F.now, st = N?.st || 'idle', v = st === 'attack' ? N.p.kit[N.p.move] : null, limb = v && F.limbs[v.clip], kind = v ? v.clip.slice(0, -1) : '', both = kind === 'smash', free = !v && (st === 'idle' || st === 'walk' || st === 'show' || F.scene);
    // Now and then one of them spins in the hand.
    if (free) { if (this.mill >= 0) { this.mill += dt; if (this.mill > 34) { this.mill = -1; this.next = (F.easy > .5 ? 110 : 210) + Math.random() * 190; this.odd = !this.odd; } } else if ((this.next -= dt) < 0) this.mill = 0; } else this.mill = -1;
    for (const [S, id] of [['L', F.n], ['R', F.n + 1]]) {
      const h = hold(F, S), sg = S === 'L' ? 1 : -1; let to = .10 * Math.sin(F.time * .05 + sg), now = this['turn' + S], fast = .25;
      if (v && limb && (limb === 'hand' + S || both)) { const flip = kind === 'cross' || kind === 'hook' || both, u = N.n < v.start ? (N.n - v.start) / v.start : clamp((N.n - v.start) / (v.on + v.end), 0, 1); fast = 1; if (flip) to = u <= 0 ? Math.PI * (both ? 3 : 1) * smooth(clamp((u + .85) / .85, 0, 1)) : u < .25 ? Math.PI * (both ? 3 : 1) : Math.PI * ((both ? 3 : 1) + smooth((u - .25) / .75)); else to = u < 0 ? 0 : Math.PI * 2 * smooth(clamp((u - .15) / .8, 0, 1)); }
      else if (this.mill >= 0 && (S === 'L') === !!this.odd) { fast = 1; to = Math.PI * 4 * smooth(this.mill / 34); }
      if (fast < 1) { const T2 = Math.PI * 2; now -= T2 * Math.round((now - to) / T2); now += (to - now) * (1 - Math.pow(1 - fast, dt)); } else now = to; this['turn' + S] = now;
      const B = h.bone, q = F.wq[B].clone().multiply(h.q).multiply(new Q().setFromAxisAngle(Y, now * sg)), P = h.at.clone().sub(F.H[B]).applyQuaternion(F.wq[B]).add(F.wp[B]); this.put(F, id, q, P);
    }
  }
}
