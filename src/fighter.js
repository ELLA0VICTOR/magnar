// One fighter on screen: loads the light mesh, moves the bones, and draws skin, cloth and metal with one hand-written shader.
import * as T from 'three';
import { Carry } from './arms.js'; import { ITEMS, BELTS } from './gear.js';
const V3 = T.Vector3, Q = T.Quaternion, MASK = 13;
// Who has a cloth mask to put on, and who wears it unless told otherwise.
export const MASKS = { sefa: 1, vara: 1, kesh: 0 };
export const SLOTS = ['head', 'chest', 'armL', 'armR', 'legL', 'legR', 'belt', 'plain', 'skirt'];   // belt: the sash, coloured by rank. plain: eyes, teeth and hair, which no dye touches. skirt: the lower robe. 10, 11, 12: wood, iron and hide of what they carry
// The two cloth colours each of them comes in. A dye finds these in the picture and puts its own in their place.
const CLOTH = { korr: ['#cfc6b4', '#870e12'], sefa: ['#cd8216', '#1a2444'], kesh: ['#1c1c20', '#ba8428'], vara: ['#165e50', '#262a2e'] }, col = h => new T.Color().setStyle(h, T.LinearSRGBColorSpace);
export const LIGHT = { sun: new V3(-.52, .66, .62).normalize(), sunCol: new T.Color(3.35, 2.90, 2.45), sky: new T.Color(.44, .56, .80), ground: new T.Color(.36, .32, .33), rim: new T.Color(3.3, 1.60, .62), rim2: new T.Color(1.15, 2.0, 3.2) };
const COMMON = `
precision highp float;`;
const VERT = (n) => `
attribute vec4 tangent; attribute vec4 bi; attribute vec4 bw; attribute float slot;
#ifdef FACE
attribute vec3 f0; attribute vec3 f1; attribute vec3 f2; attribute vec4 f3; attribute vec4 f4; attribute vec4 f5; attribute vec4 f6; uniform vec3 face; uniform vec4 face2;
#endif
uniform vec4 eyeAt; uniform vec2 look;
uniform vec4 B[${n * 3}]; uniform float hide[8]; uniform mat4 shadowM; uniform float only, mirror, vest, masked, guard; uniform vec3 limbA, limbB; varying float vAlong;
varying vec2 vUv; varying vec3 vN, vT, vB, vW, vRest; varying vec4 vS; varying float vSlot;
void row(float i, out vec4 a, out vec4 b, out vec4 c) { int k = int(i + .5) * 3; a = B[k]; b = B[k + 1]; c = B[k + 2]; }
void main() {
  vec3 p = position; if (vest > .5 && (vest < 1.5 || vest > 2.5) && abs(slot - 2.) < .5) p += normal * .009;
  // iron on the forearms (guard 1) or the shins (guard 2): how far along the bone this point is, and only what lies close to it
  vAlong = -1.; if (guard > .5 && slot > 2.5 && slot < 6.5 && (guard < 1.5) == (slot < 4.5)) { vec3 q = vec3(abs(p.x), p.yz) - limbA, d = limbB - limbA; float t = dot(q, d) / dot(d, d), r = length(q - d * t); if (r < (guard < 1.5 ? .085 : .125)) { vAlong = t; if (t > .10 && t < .93) p += normal * .005; } }
#ifdef FACE
  p += f0 * face.x + f1 * face.y + f2 * face.z + (f3.xyz * face2.x + f4.xyz * face2.y + f5.xyz * face2.z + f6.xyz * face2.w) * .000125;
#else
  if (abs(slot - 8.) < .5) { vec3 c = vec3(p.x < 0. ? -eyeAt.x : eyeAt.x, eyeAt.yz), d = p - c; if (dot(d, d) < eyeAt.w) { float a = cos(look.y), b = sin(look.y), e = cos(look.x), g = sin(look.x); d = vec3(d.x, d.y * a + d.z * b, d.z * a - d.y * b); d = vec3(d.x * e + d.z * g, d.y, d.z * e - d.x * g); p = c + d; } }   // the eyes turn in their sockets
#endif
  vec4 a0, a1, a2, r0, r1, r2; row(bi.x, a0, a1, a2); r0 = a0 * bw.x; r1 = a1 * bw.x; r2 = a2 * bw.x;
  row(bi.y, a0, a1, a2); r0 += a0 * bw.y; r1 += a1 * bw.y; r2 += a2 * bw.y;
  row(bi.z, a0, a1, a2); r0 += a0 * bw.z; r1 += a1 * bw.z; r2 += a2 * bw.z;
  row(bi.w, a0, a1, a2); r0 += a0 * bw.w; r1 += a1 * bw.w; r2 += a2 * bw.w;
  vec4 h = vec4(p, 1.); vec3 w = vec3(dot(r0, h), dot(r1, h), dot(r2, h));
  vN = vec3(dot(r0.xyz, normal), dot(r1.xyz, normal), dot(r2.xyz, normal)); vT = vec3(dot(r0.xyz, tangent.xyz), dot(r1.xyz, tangent.xyz), dot(r2.xyz, tangent.xyz)); vB = cross(vN, vT) * tangent.w;
  int s = int(slot + .5); float gone = 0.; for (int i = 0; i < 8; i++) if (i == s) gone = hide[i];
  if (s == 13) gone = masked > .5 ? hide[1] : 1.;     // the mask goes when the headband is torn off
  if (only >= 0.) gone = abs(slot - only) < .5 ? 0. : 1.;
  vUv = uv; vRest = p; vSlot = slot; vec4 wp = modelMatrix * vec4(w, 1.); if (mirror > .5) wp.y = -wp.y; vW = wp.xyz; vN = mat3(modelMatrix) * vN; vT = mat3(modelMatrix) * vT; vB = mat3(modelMatrix) * vB; vS = shadowM * wp;
  vec4 vp = viewMatrix * wp; gl_Position = projectionMatrix * vp;
#ifndef SHADOW
  // Loose cloth is drawn a little nearer than it is, so a bent leg never shows through the robe, nor the robe through the sash.
  if (s == 7 || s == 9) { vp.z += s == 7 ? .075 : .045; vec4 np = projectionMatrix * vp; gl_Position.z = np.z / np.w * gl_Position.w; }
#endif
  if (gone > .5) gl_Position = vec4(2., 2., 2., 1.);
}`;
const FRAG = `
uniform sampler2D map, nmap, mmap, noise, shadow; uniform samplerCube env; uniform vec3 sun, sunCol, sky, ground, rim, rim2, camera; uniform vec4 wound[8]; uniform vec3 flash; uniform float body, blood, shadowOn, crack[8], lit, sweat, opacity, power, vest; varying float vAlong; uniform vec4 belt, dyeA; uniform vec3 dyeB, clothA, clothB;
varying vec2 vUv; varying vec3 vN, vT, vB, vW, vRest; varying vec4 vS; varying float vSlot;
float depth(vec2 u) { vec4 c = texture2D(shadow, u); return dot(c, vec4(1., 1. / 255., 1. / 65025., 1. / 16581375.)); }
float shade(float ndl) {
  if (shadowOn < .5) return 1.; vec3 s = vS.xyz * .5 + .5; if (s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1.) return 1.; float z = s.z - .0022 - .004 * (1. - ndl), t = 1. / 1024., r = 0.;
  r += step(z, depth(s.xy + vec2(-.8, -.4) * t)); r += step(z, depth(s.xy + vec2(.7, -.7) * t)); r += step(z, depth(s.xy + vec2(-.5, .8) * t)); r += step(z, depth(s.xy + vec2(.9, .5) * t)); r += step(z, depth(s.xy)); return r * .2;
}
vec3 tone(vec3 c) { c *= .86; return clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0., 1.); }
void main() {
  vec3 al = texture2D(map, vUv).rgb; al *= al * (.31 * al + .69); vec3 m = texture2D(mmap, vUv).rgb; float ao = m.r, ro = m.g, sk = m.b * body, gl = smoothstep(.86, .97, m.b) * (1. - body), me = min(m.b / .8, 1.) * (1. - gl) * (1. - body);
  vec3 nt = texture2D(nmap, vUv).xyz * 2. - 1.;
  if (body < .5) {
    if (vSlot > 9.5 && vSlot < 12.5) { vec3 q = texture2D(noise, vUv * vec2(2., 1.1)).rgb, e = texture2D(noise, vUv * vec2(1., 6.)).rgb; nt = vec3((q.r - .5) * .25, (e.g - .5) * .12, 1.); ao = 1.; gl = 0.; if (vSlot < 10.5) { float w = smoothstep(.3, .7, fract(q.r * 3. + vUv.x * 2.)); al = mix(vec3(.060, .022, .008), vec3(.140, .055, .020), w) * (.75 + .5 * e.b); ro = .50 + .15 * e.r; me = 0.; } else if (vSlot < 11.5) { al = vec3(.17, .165, .17) * (.55 + .8 * q.g); ro = .30 + .30 * q.b; me = 1.; } else { al = vec3(.020, .012, .009) * (.7 + .7 * q.g); ro = .74; me = 0.; } }
    else if (vSlot > 6.5 && vSlot < 7.5) { if (belt.a > 0.) al = belt.rgb * clamp(dot(al, vec3(.3, .59, .11)) * belt.a, .35, 1.5); }
    else if ((vSlot < 6.5 || vSlot > 8.5) && dyeA.a > .5) { vec3 g = sqrt(al); float a = distance(g, clothA), b = distance(g, clothB), l = dot(g, vec3(.3, .59, .11)); float wa = smoothstep(.30, .17, a) * step(a, b), wb = smoothstep(.30, .17, b) * step(b, a); al = mix(al, dyeA.rgb * pow(clamp(1. + (l - dot(clothA, vec3(.3, .59, .11))) * 1.6, .45, 1.35), 2.), wa); al = mix(al, dyeB * pow(clamp(1. + (l - dot(clothB, vec3(.3, .59, .11))) * 1.6, .45, 1.35), 2.), wb); }
    if (vest > .5 && vSlot > 1.5 && vSlot < 2.5) { if (vest < 1.5) { vec2 u = mat2(.707, .707, -.707, .707) * vUv * 34., f = abs(fract(u) - .5) * 2.; float s = min(1. - f.x, 1. - f.y), k = smoothstep(.0, .22, s); vec2 d = (fract(u) - .5) * (1. - k * .8); nt.xy += mat2(.707, -.707, .707, .707) * d * 1.3; ao *= mix(.55, 1., k); al *= mix(.62, 1., k); } else if (vest < 2.5) { ro = clamp(ro - .34, .22, 1.); al *= 1.12; } else { vec2 u = vUv * 62.; u.x += .5 * step(1., mod(u.y, 2.)); vec2 f = fract(u) - .5; float d = length(f), k = smoothstep(.27, .20, d), e = smoothstep(.40, .28, d); al = mix(al * (1. - .45 * e), vec3(.30, .28, .26), k); me = mix(me, 1., k); ro = mix(ro, .34, k); nt.xy += f * k * 2.4; ao *= 1. - .35 * e * (1. - k); } }
    if (vAlong > .10 && vAlong < .93) { float u = (vAlong - .10) / .83 * 5., f = fract(u), seam = smoothstep(.0, .07, f) * smoothstep(1., .90, f), cord = smoothstep(.20, .13, abs(f - .5)) * step(.62, fract(vUv.x * 21.)); vec3 q = texture2D(noise, vUv * 6.).rgb; al = mix(vec3(.018, .014, .013), vec3(.15, .145, .15) * (.6 + .7 * q.g), seam); al = mix(al, vec3(.30, .035, .022), cord * .9); me = seam * (1. - cord); ro = mix(.8, .32 + .22 * q.b, me); ao = mix(.5, 1., seam); gl = 0.; nt = vec3((q.r - .5) * .18, (.5 - f) * .7 * seam, 1.); }
  }
  // fine grain up close: pores on skin, weave and scuffs on cloth, leather and metal. It fades by itself with distance.
  vec2 u1 = mat2(.819, .574, -.574, .819) * vUv, u2 = mat2(.454, .891, -.891, .454) * vUv; vec3 gr = texture2D(noise, u1 * mix(46., 30., body)).rgb - .5, g2 = texture2D(noise, u2 * mix(17., 11., body)).rgb - .5; float soft = smoothstep(.12, .55, ro), weave = 1. - .72 * smoothstep(.68, .80, ro) * (1. - body); gr *= weave; g2 *= weave; nt.xy += (gr.rg * mix(mix(.55, .22, me), .34 * sk, body) + g2.rg * mix(.22, .10, body)) * mix(.25, 1., soft); ro += gr.b * mix(.30, .22, body) + g2.b * .22 * (1. - body); al *= 1. + gr.b * mix(.34, .16, body) + g2.g * mix(.20, .12, body); float back = gl_FrontFacing ? 1. : -1.; vec3 N = normalize(normalize(vT) * nt.x + normalize(vB) * nt.y + normalize(vN) * nt.z) * back, V = normalize(camera - vW);
  vec3 nz = texture2D(noise, vUv * 5.).rgb;
  // blood: soaks outward from where the blow landed and runs down
  float bl = 0.; vec3 q = vRest + (texture2D(noise, vRest.xy * 2.3 + vRest.z).rgb - .5) * .11;
  for (int i = 0; i < 8; i++) { vec4 w = wound[i]; if (w.w <= 0.) continue; vec3 d = q - w.xyz; float down = max(-d.y, 0.); d.y = d.y > 0. ? d.y : d.y * .42; d.x *= 1. + down * 3.; float r = length(d) / w.w; bl = max(bl, smoothstep(1., .55, r + (nz.r - .5) * .55)); }
  bl *= blood * (1. - me * .35); al = mix(al, vec3(.20, .008, .010) * (.6 + nz.g * .8), bl * .93); ro = mix(ro, .20, bl); sk *= 1. - bl; me *= 1. - bl * .8; gl *= 1. - bl * .7;
  // damaged plates darken along jagged lines
  float cr = 0.; for (int i = 0; i < 8; i++) if (abs(vSlot - float(i)) < .5) cr = crack[i]; if (cr > 0. && body < .5) { vec3 e = texture2D(noise, vUv * 2.7).rgb; float l = smoothstep(.016, .004, abs(e.b - .5)) + smoothstep(.010, .003, abs(e.r - .47)); l = min(l, 1.) * cr; al *= 1. - .80 * l; ro = mix(ro, .9, l); me *= 1. - l; }
  ro = clamp(ro - sweat * sk * .16, .08, 1.);
  float ndl = dot(N, sun), sh = shade(max(ndl, 0.)); vec3 dif = vec3(max(ndl, 0.)) * sh; vec3 sss = clamp((vec3(ndl) + vec3(.42, .16, .10)) / vec3(1.42, 1.16, 1.10), 0., 1.); dif = mix(dif, sss * sss * mix(vec3(.34, .10, .06), vec3(1.), sh), sk);
  vec3 H = normalize(sun + V); float nh = max(dot(N, H), 0.), nv = max(dot(N, V), .02), vh = max(dot(V, H), 0.), a = ro * ro, a2 = a * a, dn = nh * nh * (a2 - 1.) + 1.; float D = a2 / (3.1416 * dn * dn), G = .25 / mix(max(ndl, .05) * nv, 1., .5 * a + .2); vec3 f0 = mix(vec3(.04), al, me); vec3 F = f0 + (1. - f0) * pow(1. - vh, 5.);
  vec3 amb = mix(ground, sky, N.y * .5 + .5) * ao * (.45 + .55 * ao) * 1.12; float fl = max(dot(N, normalize(vec3(V.x * .55, .42, V.z))), 0.); amb += vec3(.44, .43, .50) * fl * ao * (.4 + .6 * ao); vec3 da = al * (1. - me);
  vec3 c = da * (dif * sunCol / 3.1416 + amb * .92) + F * min(D * G, mix(9., 3.2, me)) * max(ndl, 0.) * sh * sunCol;
  vec3 R = reflect(-V, N); vec3 ev = textureCube(env, vec3(-R.x, R.y, R.z), ro * 6.5 + 3.2 * clamp(.15 - R.y, 0., .8)).rgb; ev = mix(vec3(dot(ev, vec3(.33))), ev, .55); ev *= ev * 1.75; vec4 kb = ro * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a4 = min(kb.x * kb.x, exp2(-9.28 * nv)) * kb.x + kb.y; vec2 AB = vec2(-1.04, 1.04) * a4 + kb.zw; c += ev * (f0 * AB.x + AB.y) * mix(ao, 1., .35 * me) * (1.15 + me * .9);
  float fr = pow(1. - nv, 3.2) * (1. - .92 * smoothstep(.93, .985, m.g)); c += (rim * max(dot(N, normalize(vec3(.75, .25, -.62))), 0.) + rim2 * max(dot(N, normalize(vec3(-.85, .15, -.5))), 0.)) * fr * (.25 + .75 * ao) * (.07 + al * 1.5) * .95;
  c += al * gl * (1.6 + 5.5 * power); c += flash * lit * (.05 + 1.1 * fr) * (.25 + al); gl_FragColor = vec4(pow(tone(c), vec3(.4545)), opacity);
}`;
// the fighter seen in the wet deck: plain light, only as strong as the floor under it is wet
const MIRROR = `precision highp float; uniform sampler2D map, floorp, noise; uniform vec3 sun, sunCol, sky, camera; uniform vec4 belt; varying vec2 vUv; varying vec3 vN, vW; varying float vSlot;
void main() { vec3 al = texture2D(map, vUv).rgb; al *= al; if (vSlot > 9.5 && vSlot < 12.5) al = vSlot < 10.5 ? vec3(.17, .07, .03) : vec3(.2); else if (vSlot > 6.5 && vSlot < 7.5 && belt.a > 0.) al = belt.rgb; vec3 N = normalize(vN), V = normalize(vW - camera), f = camera + (vW - camera) * camera.y / (camera.y - vW.y); vec2 u = vec2((f.x + 10.) / 20., (8. - f.z) / 19.2); float wet = texture2D(floorp, u).r, n = texture2D(noise, f.xz * 5.).r; float fr = .10 + .90 * pow(1. - max(-V.y, 0.), 3.4), a = mix(.05, .95, smoothstep(.1, .8, wet + (n - .5) * .5)) * fr * exp(vW.y * .75);
  vec3 c = al * (max(dot(N, sun), 0.) * sunCol * .32 + sky * .7); c = pow(c / (1. + c), vec3(.4545)); gl_FragColor = vec4(c * a, a); }`;
const SHFRAG = `void main() { float z = gl_FragCoord.z; vec4 e = fract(z * vec4(1., 255., 65025., 16581375.)); e -= e.yzww * vec4(1. / 255., 1. / 255., 1. / 255., 0.); gl_FragColor = e; }`;
export function readMesh(buf, meta) {
  // joins all the meshes of one picture sheet into one, and remembers where each armour piece starts
  const make = (list, face) => {
    let n = 0, t = 0; for (const m of list) { n += m.n; t += m.tri; } const P = new Float32Array(n * 3), N = new Int8Array(n * 4), Tg = new Int8Array(n * 4), U = new Uint16Array(n * 2), BI = new Uint8Array(n * 4), BW = new Uint8Array(n * 4), S = new Uint8Array(n), I = new (n > 65535 ? Uint32Array : Uint16Array)(t * 3), M = face ? [0, 1, 2].map(() => new Int16Array(n * 3)) : null, range = {}; let vo = 0, io = 0;
    for (const m of list) {
      let o = m.at; const pad = x => x + (4 - x % 4) % 4, take = (C, k) => { const a = new C(buf, o, k); o += pad(k * C.BYTES_PER_ELEMENT); return a; };
      const p = take(Int16Array, m.n * 3); for (let i = 0; i < p.length; i++) P[vo * 3 + i] = p[i] / 8000; N.set(take(Int8Array, m.n * 4), vo * 4); Tg.set(take(Int8Array, m.n * 4), vo * 4); U.set(take(Uint16Array, m.n * 2), vo * 2); BI.set(take(Uint8Array, m.n * 4), vo * 4); BW.set(take(Uint8Array, m.n * 4), vo * 4);
      const ix = take(Uint16Array, m.tri * 3); for (let i = 0; i < ix.length; i++) I[io + i] = ix[i] + vo; for (let i = 0; i < ix.length; i += 3) { const A = ix[i] * 3, B = ix[i + 1] * 3, C = ix[i + 2] * 3, a1 = p[B] - p[A], a2 = p[B + 1] - p[A + 1], a3 = p[B + 2] - p[A + 2], b1 = p[C] - p[A], b2 = p[C + 1] - p[A + 1], b3 = p[C + 2] - p[A + 2], j = vo * 4, k = q => N[j + ix[i] * 4 + q] + N[j + ix[i + 1] * 4 + q] + N[j + ix[i + 2] * 4 + q]; if ((a2 * b3 - a3 * b2) * k(0) + (a3 * b1 - a1 * b3) * k(1) + (a1 * b2 - a2 * b1) * k(2) < 0) { I[io + i + 1] = ix[i + 2] + vo; I[io + i + 2] = ix[i + 1] + vo; } }   // some belts, hair and feathers came inside out
      const s = m.slot === 'mask' ? MASK : m.slot ? SLOTS.indexOf(m.slot) + 1 : 0; S.fill(s, vo, vo + m.n); range[s] = [io, ix.length, vo, m.n]; if (m.face && M) { const q = take(Int16Array, m.n * 9); for (let i = 0; i < m.n; i++) for (let k = 0; k < 3; k++) for (let c = 0; c < 3; c++) M[k][(vo + i) * 3 + c] = q[i * 9 + k * 3 + c]; } vo += m.n; io += ix.length;
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true)); g.setAttribute('tangent', new T.BufferAttribute(Tg, 4, true)); g.setAttribute('uv', new T.BufferAttribute(U, 2, true)); g.setAttribute('bi', new T.BufferAttribute(BI, 4)); g.setAttribute('bw', new T.BufferAttribute(BW, 4, true)); g.setAttribute('slot', new T.BufferAttribute(S, 1)); if (M) M.forEach((a, k) => { const f = new Float32Array(a.length); for (let i = 0; i < a.length; i++) f[i] = a[i] / 8000; g.setAttribute('f' + k, new T.BufferAttribute(f, 3)); }); if (M) { const k4 = meta.more, m0 = list.find(m => m.face); for (let k = 0; k < 4; k++) { const f = new Int16Array(n * 4); if (k4) { const q = new Int16Array(buf, k4.at, m0.n * 12); for (let i = 0; i < m0.n; i++) for (let c = 0; c < 3; c++) f[i * 4 + c] = q[i * 12 + k * 3 + c]; } g.setAttribute('f' + (k + 3), new T.BufferAttribute(f, 4)); } } g.setIndex(new T.BufferAttribute(I, 1)); g.range = range; return g;
  };
  return { body: make(meta.meshes.filter(m => m.atlas === 'body'), true), gear: make(meta.meshes.filter(m => m.atlas === 'gear'), false) };
}
export class Moves {
  constructor(buf, meta) { this.m = meta; this.J = meta.joints; this.w = 3 + this.J.length * 4; this.c = {}; for (const k in meta.clips) { const c = meta.clips[k]; this.c[k] = { n: c.n, hit: c.hit, d: new Int16Array(buf, c.at, c.n * this.w) }; } }
  // reads a clip at a point in its own pictures (t) into pose {p, q[]}
  read(k, t, out, loop) {
    const c = this.c[k], n = c.n; if (loop) { const L = n - 1; t = ((t % L) + L) % L; } else t = Math.max(0, Math.min(n - 1.001, t)); const i = Math.floor(t), f = t - i, a = i * this.w, b = Math.min(n - 1, i + 1) * this.w, d = c.d; let w2 = 0, a2 = 0;
    if (loop) { const L = n - 1, m = 6; if (t > L - m) { w2 = (t - (L - m)) / m; a2 = 0; } }      // melts the end of a loop into its start
    for (let j = 0; j < 3; j++) out.p[j] = (d[a + j] * (1 - f) + d[b + j] * f) / 4000; if (loop) { out.p[0] *= 0; out.p[2] *= 0; }
    for (let j = 0; j < this.J.length; j++) { const o = 3 + j * 4; let x = d[a + o] * (1 - f) + d[b + o] * f, y = d[a + o + 1] * (1 - f) + d[b + o + 1] * f, z = d[a + o + 2] * (1 - f) + d[b + o + 2] * f, w = d[a + o + 3] * (1 - f) + d[b + o + 3] * f; if (w2) { const s = (x * d[o] + y * d[o + 1] + z * d[o + 2] + w * d[o + 3]) < 0 ? -1 : 1; x = x * (1 - w2) + s * w2 * d[o]; y = y * (1 - w2) + s * w2 * d[o + 1]; z = z * (1 - w2) + s * w2 * d[o + 2]; w = w * (1 - w2) + s * w2 * d[o + 3]; } const l = 1 / Math.hypot(x, y, z, w); const q = out.q[j]; q[0] = x * l; q[1] = y * l; q[2] = z * l; q[3] = w * l; }
    if (w2) out.p[1] = out.p[1] * (1 - w2) + w2 * d[1] / 4000; return out;
  }
  blank() { return { p: [0, 1, 0], q: this.J.map(() => [0, 0, 0, 1]) }; }
}
export const mix = (a, b, t, out) => { for (let i = 0; i < 3; i++) out.p[i] = a.p[i] * (1 - t) + b.p[i] * t; for (let j = 0; j < a.q.length; j++) { const A = a.q[j], B = b.q[j], s = (A[0] * B[0] + A[1] * B[1] + A[2] * B[2] + A[3] * B[3]) < 0 ? -t : t, x = A[0] * (1 - t) + B[0] * s, y = A[1] * (1 - t) + B[1] * s, z = A[2] * (1 - t) + B[2] * s, w = A[3] * (1 - t) + B[3] * s, l = 1 / Math.hypot(x, y, z, w), o = out.q[j]; o[0] = x * l; o[1] = y * l; o[2] = z * l; o[3] = w * l; } return out; };
export class Fighter {
  constructor(data, tex, moves, shared) {
    const { meta, geo } = data; this.meta = meta; this.moves = moves; this.name = meta.name; const n = this.n = meta.bones.length; this.bi = Object.fromEntries(meta.bones.map((b, i) => [b[0], i])); this.par = meta.bones.map(b => b[1]); this.H = meta.bones.map(b => new V3(b[2], b[3], b[4])); this.loc = this.H.map((h, i) => this.par[i] < 0 ? new V3() : h.clone().sub(this.H[this.par[i]]));
    this.q = this.H.map(() => new Q()); this.wq = this.H.map(() => new Q()); this.wp = this.H.map(() => new V3()); this.map = moves.J.map(j => this.bi[j]); this.scale = this.H[this.bi.thighL].y - this.H[this.bi.footL].y; this.k = this.scale / moves.m.scale;
    this.B = new Float32Array((n + 2) * 12); this.g = new T.Group(); this.wounds = [0, 1, 2, 3, 4, 5, 6, 7].map(() => new T.Vector4(0, 0, 0, 0)); this.wi = 0;
    const U = part => ({ B: { value: this.B }, hide: { value: this.hide = this.hide || [0, 0, 0, 0, 0, 0, 0, 0] }, crack: { value: this.crack = this.crack || [0, 0, 0, 0, 0, 0, 0, 0] }, only: { value: -1 }, mirror: { value: 0 }, vest: this.vest = this.vest || { value: 0 }, masked: this.masked = this.masked || { value: 0 }, guard: this.iron = this.iron || { value: 0 }, limbA: this.limbA = this.limbA || { value: new V3() }, limbB: this.limbB = this.limbB || { value: new V3() }, belt: this.belt = this.belt || { value: new T.Vector4(0, 0, 0, 0) }, dyeA: this.dyeA = this.dyeA || { value: new T.Vector4(0, 0, 0, 0) }, dyeB: this.dyeB = this.dyeB || { value: new T.Color() }, clothA: { value: col(CLOTH[meta.name][0]) }, clothB: { value: col(CLOTH[meta.name][1]) }, face: { value: this.face = this.face || new V3() }, face2: { value: this.face2 = this.face2 || new T.Vector4(0, 0, 0, 0) }, look: { value: this.look2 = this.look2 || new T.Vector2(0, 0) }, eyeAt: { value: this.eyeAt = this.eyeAt || ball(geo.gear, meta.eye) }, map: { value: tex[part] }, nmap: { value: tex[part + '-n'] }, mmap: { value: tex[part + '-m'] }, body: { value: part === 'body' ? 1 : 0 }, wound: { value: this.wounds }, flash: this.flash = this.flash || { value: new T.Color(1, 1, 1) }, lit: this.lit = this.lit || { value: 0 }, sweat: this.sweat = this.sweat || { value: .3 }, power: this.power = this.power || { value: 0 }, opacity: { value: 1 }, ...shared });
    const mk = (part, face) => new T.ShaderMaterial({ uniforms: U(part), vertexShader: VERT(n + 2), fragmentShader: FRAG, defines: face ? { FACE: 1 } : {}, side: part === 'gear' ? T.DoubleSide : T.FrontSide });
    this.mats = [mk('body', true), mk('gear', false)]; this.meshes = [geo.body, geo.gear].map((g, i) => { const m = new T.Mesh(g, this.mats[i]); m.frustumCulled = false; this.g.add(m); return m; }); this.shMats = this.mats.map((m, i) => new T.ShaderMaterial({ uniforms: m.uniforms, vertexShader: VERT(n + 2), fragmentShader: SHFRAG, defines: i ? { SHADOW: 1 } : { FACE: 1, SHADOW: 1 }, side: T.DoubleSide }));
    if (shared.floorp) { this.mir = [geo.body, geo.gear].map((g, i) => { const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { ...this.mats[i].uniforms, mirror: { value: 1 } }, vertexShader: VERT(n + 2), fragmentShader: MIRROR, side: i ? T.DoubleSide : T.BackSide, defines: i ? {} : { FACE: 1 }, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendEquation: T.AddEquation })); m.frustumCulled = false; m.renderOrder = -4; this.g.add(m); return m; }); }
    this.pose = moves.blank(); this.ch = this.chains();
  }
  // Puts gear on: the colour of the belt, a dye, a vest or silk, and what they carry. No gear puts everything back.
  wear(g) {
    const lin = h => { const c = col(h), f = v => v * v * (.31 * v + .69) * .74; return c.setRGB(f(c.r), f(c.g), f(c.b)); }, id = g?.hand || ''; this.masked.value = this.name in MASKS && (g?.mask ? g.mask === 'on' : MASKS[this.name]) ? 1 : 0; this.vest.value = g?.body === 'vest' ? 1 : g?.body === 'silk' ? 2 : g?.body === 'mail' ? 3 : 0; { const k = this.iron.value = g?.guard === 'bracers' ? 1 : g?.guard === 'shins' ? 2 : 0; if (k) for (const [u, n] of [[this.limbA, k === 1 ? 'foreAL' : 'shinL'], [this.limbB, k === 1 ? 'handL' : 'footL']]) { const h = this.H[this.bi[n]]; u.value.set(Math.abs(h.x), h.y, h.z); } } const d = g?.dye && ITEMS[g.dye]; if (d) { const a = lin(d.cloth); this.dyeA.value.set(a.r, a.g, a.b, 1); this.dyeB.value.copy(lin(d.trim)); } else this.dyeA.value.w = 0;
    if (g && g.belt !== undefined && g.belt !== null) { const c = lin(BELTS[g.belt][2]); this.belt.value.set(c.r, c.g, c.b, SASH[this.name]); } else this.belt.value.w = 0;
    if ((this.carry?.id || '') !== id) { if (this.carry) for (const l of [this.meshes, this.mir]) { const m = l?.pop(); if (m) this.g.remove(m); } this.carry = null; if (id) { this.kept = this.kept || {}; const c = this.carry = this.kept[id] = this.kept[id] || new Carry(this, id), put = (mat, o) => { const m = new T.Mesh(c.geo, mat); m.frustumCulled = false; m.renderOrder = o; this.g.add(m); return m; }; this.meshes.push(put(this.mats[1], 1)); this.mir?.push(put(this.mir[1].material, -4)); } } this.carry?.reset();
  }
  chains() { const mk = names => { names = names.filter(x => this.bi[x] !== undefined); return names.length ? { ids: names.map(x => this.bi[x]) } : null; }, f = k => mk([1, 2, 3].map(i => 'flap' + k + i)); return { F: f('F'), B: f('B'), L: f('L'), R: f('R'), H: mk(['braid1', 'braid2', 'braid3', 'braid4']) }; }
  // Puts a pose on the bones. The split arm bones share the twist so wrists don't pinch.
  set(pose, extra) {
    const q = this.q; for (let j = 0; j < this.map.length; j++) q[this.map[j]].fromArray(pose.q[j]); const b = this.bi; for (const s of 'LR') { this.split(b['armA' + s], b['armB' + s], 'arm', s); this.split2(b['foreA' + s], b['foreB' + s], b['hand' + s], s); }
    if (extra) extra(this); this.root = this.root || new V3(); this.root.set(pose.p[0], pose.p[1], pose.p[2]).multiplyScalar(this.k);
  }
  split(a, b) { this.q[b].identity(); const ax = this.loc[b].clone().normalize(), t = twist(this.q[a], ax); const h = new Q().slerp(t, .5); this.q[a].multiply(h.clone().invert()); this.q[b].copy(h); }
  split2(a, b, hand) { const ax = this.loc[b].clone().normalize(), t = twist(this.q[hand], ax), h = new Q().slerp(t, .75); this.q[b].copy(h); this.q[hand].premultiply(h.invert()); }
  solve(x, y, face, yaw = 0) {      // face: 1 looks right, -1 looks left. Everything is worked out looking right, then turned.
    const f = new Q().setFromAxisAngle(UP, (face > 0 ? 0 : Math.PI) + yaw); this.gq = f; this.gx = x; this.gy = y;
    for (let i = 0; i < this.n; i++) { const p = this.par[i]; if (p < 0) { this.wq[i].copy(this.q[i]); this.wp[i].copy(this.root); } else { this.wq[i].copy(this.wq[p]).multiply(this.q[i]); this.wp[i].copy(this.loc[i]).applyQuaternion(this.wq[p]).add(this.wp[p]); } }
  }
  upload() { this.carry?.place(this, this.now?.dt ?? 0); this.bones(this.B, this.H, 1, this.n);
    this.g.position.set(this.gx, this.gy, this.gz || 0); this.g.quaternion.copy(this.gq); }
  // where every bone is, as three rows of numbers.
  bones(B, HH, k1, n) { for (let i = 0; i < n; i++) { const Q0 = this.wq[i], P = this.wp[i], H = HH[i], x = Q0.x, y = Q0.y, z = Q0.z, w = Q0.w, o = i * 12; const r = [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]; for (let k = 0; k < 3; k++) { B[o + k * 4] = r[k * 3] * k1; B[o + k * 4 + 1] = r[k * 3 + 1] * k1; B[o + k * 4 + 2] = r[k * 3 + 2] * k1; B[o + k * 4 + 3] = P.getComponent(k) - (r[k * 3] * H.x + r[k * 3 + 1] * H.y + r[k * 3 + 2] * H.z) * k1; } } }
  at(name, out = new V3(), tip) { const i = this.bi[name]; out.copy(this.wp[i]); if (tip) out.add(tip.clone().sub(this.H[i]).applyQuaternion(this.wq[i])); return out.applyQuaternion(this.gq).add(new V3(this.gx, this.gy, this.gz || 0)); }
}
// where an eyeball is and how big, from its own points
function ball(g, e) { const p = g.attributes.position, s = g.attributes.slot; let r = 9; for (let i = 0; i < p.count; i++) if (s.getX(i) === 8) r = Math.min(r, Math.hypot(Math.abs(p.getX(i)) - e[0], p.getY(i) - e[1], p.getZ(i) - e[2])); return new T.Vector4(e[0], e[1], e[2], r < .03 ? r * r * 1.10 : 0); }
const UP = new V3(0, 1, 0), SASH = { korr: 1 / .014, sefa: 1 / .021, kesh: 1 / .040, vara: 1 / .105 };   // one over how bright each sash is in its picture
export function twist(q, ax) { const d = q.x * ax.x + q.y * ax.y + q.z * ax.z, t = new Q(ax.x * d, ax.y * d, ax.z * d, q.w); const l = t.length(); if (l < 1e-6) return new Q(); t.normalize(); if (t.w < 0) t.set(-t.x, -t.y, -t.z, -t.w); return t; }
