// How thick every part of a body is, measured on its own mesh, and where those parts are right now. Used to keep two bodies out of each other.
import * as T from 'three';
const V3 = T.Vector3;
// name, from bone, to bone (or a tip), what it belongs to
export const PARTS = [['head', 'head', '^head'], ['trunk', 'neck', 'spine2'], ['belly', 'spine2', 'hips'], ['shoulders', 'armAL', 'armAR'], ['hips', 'thighL', 'thighR'],
  ...['L', 'R'].flatMap(s => [['arm' + s, 'armA' + s, 'foreA' + s], ['fore' + s, 'foreA' + s, 'hand' + s], ['hand' + s, 'hand' + s, '*hand' + s], ['thigh' + s, 'thigh' + s, 'shin' + s], ['shin' + s, 'shin' + s, 'foot' + s], ['foot' + s, 'foot' + s, '*foot' + s]])];
const HOME = b => b.startsWith('armB') ? 'armA' + b.slice(-1) : b.startsWith('foreB') ? 'foreA' + b.slice(-1) : b.startsWith('toe') ? 'foot' + b.slice(-1) : b;
const near = (p, A, B, out) => { const x = B.x - A.x, y = B.y - A.y, z = B.z - A.z, t = Math.max(0, Math.min(1, ((p.x - A.x) * x + (p.y - A.y) * y + (p.z - A.z) * z) / (x * x + y * y + z * z || 1e-9))); return out.set(A.x + x * t, A.y + y * t, A.z + z * t); };
// The parts at rest: both ends in rest space, the bone they ride on, and how thick.
export function measure(F) {
  const H = n => F.H[F.bi[n]].clone(), rows = PARTS.map(([name, a, b]) => { const A = H(a), B = b === '^head' ? null : b[0] === '*' ? F.tip[b.slice(1)].clone() : H(b); return { name, A, B, ia: F.bi[a], ib: b[0] === '*' || b === '^head' ? F.bi[a] : F.bi[b], own: a }; }), g = F.meshes[0].geometry, P = g.attributes.position, bi = g.attributes.bi, bw = g.attributes.bw, ids = F.meta.bones.map(b => HOME(b[0])), v = new V3(), q = new V3();
  { const r = rows[0], e = F.meta.eye, top = F.meta.points.headtop; const R = (top[1] - e[1]) * .62 + .02; r.A = new V3(0, e[1] + .035 * F.k, e[2] - .105 * F.k); r.B = new V3(0, e[1] - .055 * F.k, e[2] - .080 * F.k); }
  const got = rows.map(() => []); for (let i = 0; i < P.count; i++) { if (bw.getX(i) < .7) continue; const n = ids[bi.getX(i)]; v.fromBufferAttribute(P, i); rows.forEach((r, k) => { const mine = r.name === 'trunk' ? n === 'chest' || n === 'spine2' : r.name === 'belly' ? n === 'spine1' || n === 'hips' || n === 'spine2' : r.name === 'shoulders' ? n === 'clavL' || n === 'clavR' : r.name === 'hips' ? n === 'hips' : r.own === n; if (mine) got[k].push(r.name === 'trunk' || r.name === 'belly' ? Math.abs(v.z - near(v, r.A, r.B, q).z) : v.distanceTo(near(v, r.A, r.B, q))); }); }
  rows.forEach((r, k) => { const a = got[k].sort((x, y) => x - y); r.r = a.length ? a[a.length * (r.name === 'head' ? .60 : r.name === 'shoulders' || r.name === 'hips' ? .5 : .80) | 0] : .05; }); if (F.name === 'kesh') { const e = F.meta.eye, top = F.meta.points.headtop[1]; for (let n = 0; n < 8; n++) { const a = n * Math.PI / 4, x = Math.sin(a), z = Math.cos(a); rows.push({ name: 'hat', A: new V3(x * .05, top + .025, e[2] - .080 + z * .05), B: new V3(x * .225, top - .050, e[2] - .080 + z * .225), ia: F.bi.head, ib: F.bi.head, own: 'head', r: .028 }); } } return rows;     // the straw hat is wide and flat: only hands keep out of it
}
// Where they are now, on the court.
export function solids(F) { const M = F.parts = F.parts || measure(F), g = F.gq, out = F.solidNow = F.solidNow || M.map(r => ({ name: r.name, r: r.r, A: new V3(), B: new V3() })), put = (p, i, o) => { o.copy(p).sub(F.H[i]).applyQuaternion(F.wq[i]).add(F.wp[i]).applyQuaternion(g); o.x += F.gx; o.y += F.gy; o.z += F.gz || 0; }; M.forEach((r, k) => { put(r.A, r.ia, out[k].A); put(r.B, r.ib, out[k].B); }); return out; }
export { near };
const Q = T.Quaternion, clamp = (v, a, b) => v < a ? a : v > b ? b : v, d1 = new V3(), d2 = new V3(), r0 = new V3(), pa = new V3(), pb = new V3(), nn = new V3();
// The two nearest points of two bars, in pa and pb. Returns how far apart they are.
export function gap(A, B, C, D) {
  d1.subVectors(B, A); d2.subVectors(D, C); r0.subVectors(A, C); const a = d1.dot(d1), e = d2.dot(d2), f = d2.dot(r0); let s, t; if (a < 1e-9 && e < 1e-9) s = t = 0; else if (a < 1e-9) { s = 0; t = clamp(f / e, 0, 1); } else { const c = d1.dot(r0); if (e < 1e-9) { t = 0; s = clamp(-c / a, 0, 1); } else { const b = d1.dot(d2), k = a * e - b * b; s = k > 1e-9 ? clamp((b * f - c * e) / k, 0, 1) : .5; t = (b * s + f) / e; if (t < 0) { t = 0; s = clamp(-c / a, 0, 1); } else if (t > 1) { t = 1; s = clamp((b - c) / a, 0, 1); } } }
  pa.copy(A).addScaledVector(d1, s); pb.copy(C).addScaledVector(d2, t); return pa.distanceTo(pb);
}
const CORE = /^(head|trunk|belly|hips|thigh|shin|foot|arm)/, LOW = new Set(['down', 'ko', 'rise']), low = a => LOW.has(a.now?.st) || a.now?.part?.role === 'b';
// Trunks, heads and legs: the two bodies are moved apart, sideways where that is shorter. Who lies on the floor gives way, two who stand share it. Only the picture moves: the rules know nothing of it.
export function apart(a, b, dt) {
  for (const f of [a, b]) { f.off = f.off || new V3(); const k = Math.pow(f.met ? .995 : .965, dt), x = f.off.x, z = f.off.z; f.off.multiplyScalar(k); f.gx += f.off.x - x; f.gz = (f.gz || 0) + f.off.z - z; } if (dt <= 0) return; const la = low(a), lb = low(b), wa = la === lb ? .5 : la ? 1 : 0; let left = (la || lb ? .13 : .075) * Math.max(1, dt); a.met = b.met = 0;
  const hot = f => { const n = f.now; if (n?.part) return ''; const p = n?.p, c = n?.st === 'attack' ? f.limbs[p.kit[p.move].clip] : ''; return c || ''; }, ha = hot(a), hb = hot(b);
  for (let it = 0; it < 7 && left > .001; it++) {
    const A = solids(a), B = solids(b); let deep = .012, nx = 0, nz = 0; for (const p of A) { if (!CORE.test(p.name) || p.name === ha) continue; for (const q of B) { if (!CORE.test(q.name) || q.name === hb || p.name[0] === 'a' && q.name[0] === 'a') continue; const R = (p.r + q.r) * .94, d = R - gap(p.A, p.B, q.A, q.B); if (d > deep) { deep = d; nn.subVectors(pa, pb); const l = nn.length() || 1; nx = nn.x / l; nz = nn.z / l; } } } if (deep <= .012) break;
    const h = Math.hypot(nx, nz); if (h < .45) { const s = a.side = a.side || (Math.abs(nz) > .05 ? Math.sign(nz) : a.gx * 7 % 1 > .5 ? 1 : -1); nz = s; nx *= .3; } const l = Math.hypot(nx, nz) || 1, go = Math.min(left, deep / Math.max(.5, h)); left -= go; a.met = b.met = 1; nx = nx / l * go; nz = nz / l * go;
    a.off.x += nx * wa; a.off.z += nz * wa; a.gx += nx * wa; a.gz += nz * wa; const wb = 1 - wa; b.off.x -= nx * wb; b.off.z -= nz * wb; b.gx -= nx * wb; b.gz -= nz * wb;
  }
  if (a.off.lengthSq() + b.off.lengthSq() < .0004) a.side = 0;
}
// Arms: they swing round the other body from the shoulder instead of going into it.
export function arms(a, b, share = 1) {
  const n = a.now, clip = n?.st === 'attack' ? a.limbs[n.p.kit[n.p.move].clip] : '', gi = a.gq.clone().invert(), q = new Q(), v = new V3(), w = new V3(), c = new V3();
  for (const s of 'LR') { const ids = ['armA', 'armB', 'foreA', 'foreB', 'hand'].map(k => a.bi[k + s]), S = a.wp[ids[0]]; for (let it = 0; it < 3; it++) {
    const A = solids(a), B = solids(b), hot = clip === 'hand' + s; let deep = hot ? .035 : .010, hit = 0; for (const p of A) { if (p.name !== 'fore' + s && p.name !== 'hand' + s && p.name !== 'arm' + s) continue; for (const o of B) { const d = (p.r + o.r) * .93 - gap(p.A, p.B, o.A, o.B); if (d > deep) { deep = d; hit = 1; nn.subVectors(pa, pb); if (nn.lengthSq() < 1e-8) nn.set(-Math.sign(b.gx - a.gx) || 1, .2, 0); nn.normalize(); c.copy(pa); w.copy(nn); } } } if (!hit) break;
    c.x -= a.gx; c.y -= a.gy; c.z -= a.gz || 0; c.applyQuaternion(gi); w.applyQuaternion(gi); v.copy(c).sub(S); const L = v.length(); if (L < .10) break; if (v.dot(w) < -.55 * L) { a.reach('hand' + s, a.tipAt('hand' + s, new V3()).addScaledVector(w, deep * share), 1); continue; }   // straight in: the elbow bends instead
    const u = v.clone().addScaledVector(w, deep * share); q.setFromUnitVectors(v.normalize(), u.normalize()); const ang = 2 * Math.acos(Math.min(1, Math.abs(q.w))); if (ang > .5) q.slerp(new Q(), 1 - .5 / ang); a.turn(ids, S.clone(), q);
  } }
}
