// Everything a fighter can own: what it gives, what it costs you in the fight, and its price. The rules, the picture, the shop and the server all read this one list.
// Every item that changes a fight gives something and takes something, and every one of them can also be won by playing (jade).
// pi: the price in Pi. jade: the price in what you earn by fighting. Prices may still change.
export const HANDS = ['jab', 'cross', 'hook', 'boot', 'smash', 'up', 'fury'];
const each = (d, list, f) => { for (const k of list) { d[k] = { ...d[k] }; f(d[k]); if (d[k].twice) d[k].twice = { ...d[k].twice }; } };
// Every item has three levels. s: how much of the gain it gives (LEVELS). What it costs you stays about the same, so a higher level is a better bargain, never a free one.
export const LEVELS = [.60, .80, 1]; const N = (v, s) => Math.max(1, Math.round(v * s));
export const ITEMS = {
  // ---- weapons and weights: one for each fighter's own style. Nothing here cuts.
  staff: { slot: 'hand', who: 'kesh', name: 'Long staff', gives: 'Hand blows reach much further', takes: 'Every one of them starts later', pi: 12, jade: 900, fit(d, s) { each(d, ['jab', 'cross', 'hook', 'smash', 'fury'], m => { m.reach += .15 * s; m.start += N(3, s); m.end += 4; }); if (d.fury.twice) d.fury.twice.reach += .12 * s; } },
  sticks: { slot: 'hand', who: 'vara', name: 'Twin sticks', gives: 'Hand blows hurt more', takes: 'Fury fills slower', pi: 12, jade: 900, fit(d, s) { each(d, ['cross', 'hook', 'boot', 'smash'], m => { m.hurt += .95 * s; }); each(d, ['jab', 'cross', 'hook', 'boot', 'smash', 'up', 'low', 'air'], m => { m.gain *= .7; m.end += 1; }); } },
  rings: { slot: 'hand', who: 'korr', name: 'Iron rings', gives: 'Smash and hook land heavier', takes: 'He walks and jumps slower', pi: 10, jade: 800, fit(d, s) { each(d, ['smash', 'hook', 'up'], m => { m.hurt += .95 * s; m.guard += 2 * s; }); d.smash.hurt += .9 * s; d.speed *= .95; d.back *= .95; d.jump *= .95; } },
  weights: { slot: 'hand', who: 'sefa', name: 'Ankle weights', gives: 'Her kicks hurt more', takes: 'They come back slower, and she jumps lower', pi: 10, jade: 800, fit(d, s) { each(d, ['hook', 'boot', 'smash', 'up', 'low', 'air'], m => { m.hurt += .80 * s; m.end += 3; }); d.jump *= .94; } },
  // ---- what they wear over the chest
  vest: { slot: 'body', name: 'Padded vest', gives: 'The robe and sleeves soak up a sixth more', takes: 'You move a little slower', pi: 8, jade: 600, fit(d, s) { d.plate = d.plate.map((v, i) => i && i < 4 ? v * (1 + .16 * s) : v); d.speed *= .93; d.back *= .93; } },
  mail: { slot: 'body', name: 'Iron-sewn coat', gives: 'Your chest takes half again as much', takes: 'You walk, dash and jump slower', pi: 12, jade: 900, fit(d, s) { d.plate = d.plate.map((v, i) => i === 1 ? v * (1 + .50 * s) : v); d.speed *= .92; d.back *= .90; d.jump *= .96; } },
  silk: { slot: 'body', name: 'Silk robe', gives: 'You walk faster, both ways', takes: 'It tears much sooner', pi: 8, jade: 600, fit(d, s) { d.plate = d.plate.map((v, i) => i && i < 4 ? v * .8 : v); d.speed *= 1 + .05 * s; d.back *= 1 + .05 * s; } },
  // ---- armour for arms and legs
  bracers: { slot: 'guard', name: 'Iron bracers', gives: 'Your sleeves soak up two fifths more', takes: 'Your jab comes back later', pi: 7, jade: 550, fit(d, s) { d.plate = d.plate.map((v, i) => i === 2 || i === 3 ? v * (1 + .4 * s) : v); each(d, ['jab', 'cross'], m => { m.end += 1; }); } },
  shins: { slot: 'guard', name: 'Shin guards', gives: 'Low kicks hardly bother your legs', takes: 'You jump lower', pi: 7, jade: 550, fit(d, s) { d.plate = d.plate.map((v, i) => i > 3 ? v * (1 + .7 * s) : v); d.jump *= .95; } },
  // ---- skills: two at a time
  wind: { slot: 'skill', name: 'Second wind', gives: 'Once a fight, nearly out, you get HP back', takes: 'You start with 4 HP less', pi: 6, jade: 500, fit(d, s) { d.wind = N(5, s); d.life -= 4; } },
  eye: { slot: 'skill', name: 'Calm eye', gives: 'More time for a last-moment block', takes: 'A plain block costs 2 HP, not 1', pi: 6, jade: 500, fit(d, s) { d.parry += N(4, s); d.chip = 2; } },
  blood: { slot: 'skill', name: 'Hot blood', gives: 'You start with some of your fury', takes: 'Every blow you take hurts a little more', pi: 6, jade: 500, fit(d, s) { d.start += N(25, s); d.tough *= 1.04; } },
  feet: { slot: 'skill', name: 'Light feet', gives: 'A hop back slips past more, and comes again sooner', takes: 'Your leg wraps tear sooner', pi: 6, jade: 500, fit(d, s) { d.slip += N(2, s); d.rest -= N(3, s); d.plate = d.plate.map((v, i) => i > 3 ? v * .5 : v); } },
  // ---- boosts: bought five at a time, one at a time, and each fight uses one up. all: also counts where gear does not, because it changes nothing in the fight.
  balm: { slot: 'boost', pack: 5, part: .75, name: 'Tiger balm', gives: 'The first blow that lands on you hurts a quarter less', takes: 'One is used up each fight', pi: 2, jade: 160, fit(d) { d.balm = .75; } },
  tea: { slot: 'boost', pack: 5, name: 'Ginger tea', gives: 'Your fury fills a little faster', takes: 'One is used up each fight', pi: 2, jade: 160, fit(d) { each(d, ['jab', 'cross', 'hook', 'boot', 'smash', 'up', 'low', 'air'], m => { m.gain *= 1.08; }); } },
  charm: { slot: 'boost', pack: 5, all: 1, name: 'Jade charm', gives: 'The fight pays double jade', takes: 'One is used up each fight', pi: 2, jade: 0, fit() { } },
  oath: { slot: 'boost', pack: 5, all: 1, name: 'Belt oath', gives: 'If you lose a belt fight, you lose half the points', takes: 'One is used up each fight', pi: 3, jade: 300, fit() { } },
  // ---- looks: they change nothing in the fight. cloth: the main colour, trim: the second one.
  ...Object.fromEntries([['snow', 'Snow', '#e4e0d6', '#2b3d63'], ['ink', 'Black ink', '#1d1c22', '#b98d3a'], ['plum', 'Plum', '#54264f', '#d9c39a'], ['river', 'River blue', '#1f4f80', '#e6dfd0'], ['jade', 'Jade', '#1d6a51', '#dfcf9e'], ['ember', 'Ember', '#9c3414', '#231c1f'], ['rose', 'Dust rose', '#a8596a', '#2a2530'], ['sun', 'Harvest', '#b77a16', '#3a2016']].map(([id, name, cloth, trim]) => ['dye-' + id, { slot: 'dye', name, cloth, trim, pi: 3, jade: 250 }])) };
export const MAXSKILLS = 2, IDS = Object.keys(ITEMS), SLOTS = ['hand', 'body', 'guard', 'dye', 'boost'], TOP = LEVELS.length, bare = () => ({ hand: '', body: '', guard: '', dye: '', boost: '', skill: [], lv: {} });
export const levelled = id => Object.hasOwn(ITEMS, id) && ITEMS[id].slot !== 'dye' && ITEMS[id].slot !== 'boost';
// What can be bought: 'staff' is the staff, 'staff+2' its second level, 'balm' five pots of balm. Gives back nothing for anything else.
export function sale(sku) {
  const [id, n, more] = String(sku).split('+'), it = Object.hasOwn(ITEMS, id) && ITEMS[id]; if (!it || more !== undefined) return null; if (n === undefined) return { sku: id, id, kind: it.pack ? 'boost' : 'item', level: 1, name: it.pack ? `${it.name}, ${it.pack} fights` : it.name, pi: it.pi, jade: it.jade };
  const L = +n; if (!levelled(id) || !/^[23]$/.test(n)) return null; const k = L === 2 ? .5 : .75; return { sku: id + '+' + L, id, kind: 'level', level: L, name: `${it.name}, level ${L}`, pi: Math.round(it.pi * k * 2) / 2, jade: Math.round(it.jade * k / 10) * 10 };
}
// Why somebody can't buy it, or nothing. has: { owned, lv }.
export const refuse = (sku, has) => { const S = sale(sku); return !S ? 'gone' : S.kind === 'item' ? has.owned.includes(S.id) ? 'owned' : '' : S.kind === 'level' ? !has.owned.includes(S.id) ? 'first' : (has.lv?.[S.id] || 1) >= S.level ? 'owned' : (has.lv?.[S.id] || 1) < S.level - 1 ? 'order' : '' : ''; };
// What a phone says it wears is checked here: only known items, in their own place, for this fighter. has: only what this person has: { owned, lv, boosts }.
export function fair(who, g, has) {
  const o = { ...bare(), belt: Math.max(0, Math.min(7, g?.belt | 0)), ...(g?.mask === 'on' || g?.mask === 'off' ? { mask: g.mask } : {}) }, ok = (id, slot) => typeof id === 'string' && Object.hasOwn(ITEMS, id) && ITEMS[id].slot === slot && (!ITEMS[id].who || ITEMS[id].who === who) && (!has || (slot === 'boost' ? has.boosts?.[id] > 0 : has.owned.includes(id)));
  for (const k of SLOTS) if (ok(g?.[k], k)) o[k] = g[k]; for (const id of Array.isArray(g?.skill) ? g.skill : []) if (ok(id, 'skill') && !o.skill.includes(id) && o.skill.length < MAXSKILLS) o.skill.push(id);
  for (const id of [o.hand, o.body, o.guard, ...o.skill]) if (id) { const L = Math.max(1, Math.min(TOP, (has ? has.lv?.[id] : g.lv?.[id]) | 0)); if (L > 1) o.lv[id] = L; } return o;
}
// Everything off that changes a fight. Colours, the belt and the boosts that change nothing stay.
export const even = g => ({ ...bare(), dye: g?.dye || '', boost: ITEMS[g?.boost]?.all ? g.boost : '', belt: g?.belt || 0, ...(g?.mask ? { mask: g.mask } : {}) });
// The fighter's numbers with the gear on. No gear gives back the very same numbers.
export function dress(kit, g) { if (!g) return kit; const ids = [g.hand, g.body, g.guard, g.boost, ...(g.skill || [])].filter(id => id && !ITEMS[id].all); if (!ids.length) return kit; const d = { ...kit }; for (const id of ids) ITEMS[id].fit(d, LEVELS[(g.lv?.[id] || 1) - 1]); return d; }

// ---- Belts. The points decide the belt; only the server changes them.
export const BELTS = [['White', 0, '#e9e4d8'], ['Yellow', 1040, '#d8a21c'], ['Orange', 1100, '#cf5f16'], ['Green', 1170, '#2f7a3a'], ['Blue', 1250, '#24549c'], ['Brown', 1340, '#6b4426'], ['Red', 1440, '#a81d1d'], ['Black', 1560, '#17161a']];
export const beltOf = pts => { let b = 0; BELTS.forEach((x, i) => { if (pts >= x[1]) b = i; }); return b; };
