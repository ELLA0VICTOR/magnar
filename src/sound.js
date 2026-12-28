// Real recordings only: punches, kicks, bone, cloth, breath, crowd and music. Sources and licences are in CREDITS.md.
// All short sounds sit one after another on a single strip; `cuts` says where each one starts and how long it lasts.
const BEAT = 60 / 129.33, BAR = BEAT * 4, VOICE = { korr: ['big', .94, 1], kesh: ['mask', 1, 1], sefa: ['fem', 1.05, .9], vara: ['fem', .93, .95] };
export class Sound {
  constructor() { this.vol = { music: .8, fx: 1, voice: 1 }; this.c = null; this.raw = {}; this.buf = {}; this.last = {}; this.cuts = null; this.loops = null; this.want = null; this.quiet = 0; this.spoke = [0, 0, 0]; this.x = 0; }
  // files arrive one by one while the menu is already up
  feed(name, bytes) { this.raw[name] = bytes; this.open(name); }
  open(name) { if (!this.c || !this.raw[name]) return; const b = this.raw[name]; this.raw[name] = null; const ok = d => { this.buf[name] = d; if (name === 'fx') this.line(d); if (this.want) this.tune(this.want, true); }, no = () => { this.bad = name; }; try { const p = this.c.decodeAudioData(b, ok, no); p?.catch?.(() => { }); } catch { no(); } }
  // a click at the very start of the strip shows how far this phone's decoder has shifted everything
  line(d) { const a = d.getChannelData(0), n = d.sampleRate * .2 | 0; let i = 0; while (i < n && Math.abs(a[i]) < .25) i++; this.off = i < n ? i / d.sampleRate - .02 : 0; this.crowd(); }
  wake() {
    if (this.c) { if (this.c.state === 'suspended' || this.c.state === 'interrupted') this.c.resume(); return; }
    try {
      const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.c = new C({ latencyHint: 'interactive' }), g = v => { const q = c.createGain(); q.gain.value = v; return q; };
      const press = c.createDynamicsCompressor(); press.threshold.value = -9; press.ratio.value = 6; press.attack.value = .003; press.release.value = .14; press.connect(c.destination);
      this.hits = g(this.vol.fx); this.hits.connect(press); this.song = g(this.vol.music); this.song.connect(press); this.duck = g(1); this.duck.connect(this.song); this.voice = g(this.vol.voice * 1.15); this.voice.connect(press);
      // the hollow of the ship: a short, dark echo made from the size of the place, not a recording
      const n = c.sampleRate, e = c.createBuffer(2, n * .9 | 0, n); for (let k = 0; k < 2; k++) { const q = e.getChannelData(k); let l = 0; for (let i = 0; i < q.length; i++) { const t = i / n; l += (Math.random() * 2 - 1 - l) * .30; q[i] = l * Math.exp(-t * 6.5) * (t < .014 ? 0 : 1); } } const conv = c.createConvolver(); conv.buffer = e; this.wet = g(.55); this.wet.connect(conv); conv.connect(this.hits); { const w = g(.32); this.voice.connect(w); w.connect(conv); }
      for (const k in this.raw) this.open(k); if (c.state === 'suspended') c.resume();
    } catch { this.c = null; }
  }
  set(kind, v) { this.vol[kind] = v; if (this.c) { const g = { fx: this.hits, music: this.song, voice: this.voice }[kind]; g.gain.setTargetAtTime(v * (kind === 'voice' ? 1.15 : 1), this.c.currentTime, .04); } }
  ready() { return this.vol.fx > 0 && this.c && this.c.state === 'running' && this.buf.fx && this.cuts; }
  // The announcer: one line after another, and a new one cuts off the last. Gives back false when there is nothing to say it with.
  speak(names, at = 0) {
    if (!(this.vol.voice > 0) || !this.c || this.c.state !== 'running' || !this.buf.voice || !this.lines) return false; for (const s of this.said || []) try { s.stop(); } catch { } this.said = []; let t = this.c.currentTime + at;
    for (const n of names) { const L = this.lines[n]; if (!L) continue; const s = this.c.createBufferSource(); s.buffer = this.buf.voice; s.connect(this.voice); s.start(t, Math.max(0, L[0] - .03 + (this.off || 0)), L[1] + .10); this.said.push(s); t += L[1] + .12; } this.dip(.38, .8); return true;
  }
  // key: which sound, v: loudness, o: { rate, at, wet, pick }
  cut(key, v = 1, o = {}) {
    if (!this.ready()) return; const L = this.cuts[key]; if (!L) return; let i = o.pick ?? Math.random() * L.length | 0; if (o.pick === undefined && L.length > 1 && i === this.last[key]) i = (i + 1) % L.length; this.last[key] = i; const [a, len] = L[i], c = this.c, t = c.currentTime + (o.at || 0), rate = (o.rate || 1) * (o.true ? 1 : .96 + Math.random() * .08), s = c.createBufferSource(), g = c.createGain(); s.buffer = this.buf.fx; s.playbackRate.value = rate; g.gain.value = v; s.connect(g);
    let end = g; if (c.createStereoPanner && this.x) { const p = c.createStereoPanner(); p.pan.value = Math.max(-.45, Math.min(.45, this.x * .11)); g.connect(p); end = p; } end.connect(this.hits); if (o.wet) { const w = c.createGain(); w.gain.value = o.wet; g.connect(w); w.connect(this.wet); } s.start(t, Math.max(0, a + this.off), len); return s;
  }
  crowd() { if (this.bed || !this.cuts?._bed) return; const c = this.c, [a, len] = this.cuts._bed[0], s = c.createBufferSource(), g = this.bed = c.createGain(); s.buffer = this.buf.fx; s.loop = true; s.loopStart = a + this.off; s.loopEnd = a + this.off + len; g.gain.value = 0; s.connect(g); g.connect(this.hits); s.start(0, s.loopStart); }
  say(who, kind, v, at = 0) { const [set, rate, k] = VOICE[who] || VOICE.korr; this.cut(set + '_' + kind, v * k, { rate, at, wet: .10 }); }
  dip(v, back = .5) { if (!this.c) return; const g = this.duck.gain, t = this.c.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(v, t, .012); g.setTargetAtTime(this.level || 1, t + .10, back); }
  // ---- music. 'menu', 'fight' (starts just before the drop), 'last' (when somebody is nearly done), null
  tune(name, again) {
    if (this.want === name && !again && this.now === name) return; this.want = name; const c = this.c; if (!c) return; if (this.now === name && this.src) return; const b = name && this.buf[name], L = name && this.loops?.[name]; if (name && (!b || !L)) { if (name === 'last') return; return; }
    const t0 = c.currentTime + .03; let at = t0, from = L ? L.start : 0; const old = this.src; if (name === 'last' && this.now === 'fight' && this.began !== undefined) { const p = (t0 - this.began) % BAR; at = t0 + (BAR - p) % BAR; } if (name === 'fight') from = Math.max(0, L.start - (this.lead ?? BAR * 2));
    if (old) { const g = old.g.gain; g.cancelScheduledValues(t0); g.setValueAtTime(g.value, at); g.linearRampToValueAtTime(0, at + (name === 'last' ? .12 : .7)); try { old.s.stop(at + 1); } catch { } this.src = null; } this.now = name; if (!name) return;
    const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopStart = L.start; s.loopEnd = L.end; g.gain.setValueAtTime(name === 'last' ? 1 : 0, at); g.gain.linearRampToValueAtTime(1, at + (name === 'last' ? .02 : .25)); s.connect(g); g.connect(this.duck); s.start(at, from); this.src = { s, g }; this.began = at + (L.start - from);
  }
  // level of the music under everything else: full in the menu, a little back in the fight
  hush(v) { this.level = v; if (this.c) this.duck.gain.setTargetAtTime(v, this.c.currentTime, .25); }
  tick(cheer, fighting) { if (!this.c || !this.bed) return; const v = this.ready() ? .10 + cheer * .42 : 0; if (Math.abs(v - (this.bedV ?? -1)) > .015) { this.bedV = v; this.bed.gain.setTargetAtTime(v, this.c.currentTime, .15); } }
  gasp(kind, v) { const t = performance.now(); if (t < this.quiet) return; this.quiet = t + 3200; this.cut(kind, v, { true: 1 }); }
  play(e, who, by) {
    if (!this.ready()) return; const big = e.heavy || e.fury || e.last; this.x = e.x ?? 0;
    switch (e.type) {
      case 'swing': { const h = ['smash', 'up', 'fury', 'boot', 'finish'].includes(e.move); h ? this.cut('swoosh', .62, { at: .10, rate: e.move === 'smash' ? .92 : 1.04 }) : this.cut('swing', .48, { at: .02 }); if (h ? Math.random() < .75 : Math.random() < .28) this.say(who, 'att', h ? .55 : .34, h ? .08 : 0); break; }
      case 'hit': { const plate = e.slot !== undefined && e.slot !== null, kick = /boot|low|air|foot/.test(e.move) || e.kick, up = e.move === 'up' || e.pop, last = e.last;
        if (last || e.fury) { this.cut('brutal', 1, { wet: .5 }); this.cut('bone', .75, { at: .03 }); } else if (big || up || e.slam) this.cut('smash', 1, { wet: .28 }); else this.cut(kick ? 'kick' : e.move === 'jab' ? 'jab' : 'punch', e.move === 'hook' ? 1 : .9, { wet: .10 });
        if (e.combo > 3 && !plate && !last) this.cut('bone', .35, { at: .02 });
        if (e.off) this.cut('rip', .95, { wet: .3 });
        if (Math.random() < (big ? .92 : .42)) this.say(who, 'hurt', big ? .72 : .42, .05); if (big || e.off) this.dip(big ? .42 : .62); if (last || e.fury || e.combo > 4) this.gasp(Math.random() < .5 ? 'ooh' : 'cheer', .55); break; }
      case 'broke': if (e.off) { this.cut('rip', .95, { wet: .3 }); this.dip(.62); } break;
      case 'block': this.cut('block', e.heavy ? .95 : .75); break; case 'read': this.cut('block', .9); this.cut('parry', .4, { rate: 1.1 }); break;
      case 'parry': this.cut('parry', .95, { wet: .4 }); this.dip(.5); break; case 'clash': this.cut('clash', .9, { wet: .4 }); this.cut('punch', .7); this.dip(.5); break; case 'crush': this.cut('block', .9, { rate: .8 }); this.cut('smash', .55, { rate: .9 }); break;
      case 'drop': this.cut('clatter', Math.min(.35, e.v * 3.5), { rate: 1.05 }); break;
      case 'dash': this.cut('swing', .40, { rate: .84 }); this.cut('step', .4); break; case 'jump': this.cut('swing', .28, { rate: .8 }); this.cut('step', .3); break; case 'step': this.cut('step', .16); break; case 'rustle': this.cut('swing', .22, { rate: .62, wet: .3 }); break; case 'whoosh': this.cut('swoosh', .55, { rate: .9 }); break; case 'thud': this.cut('fall', .8, { wet: .25 }); break; case 'tick': this.cut('parry', .30, { rate: 1.35, wet: .5 }); break; case 'hush': this.dip(.15, 1.4); break;
      case 'land': e.hard ? this.cut('fall', .8, { wet: .2 }) : this.cut('land', .4); break; case 'slam': this.cut('fall', 1, { rate: .88, wet: .35 }); this.cut('smash', .8, { rate: .82 }); this.gasp('ooh', .5); this.dip(.4); break; case 'wall': this.cut('wall', .9, { wet: .4 }); break;
      case 'fury': this.cut('rise', .8, { true: 1 }); this.say(who, 'att', .9); this.cut('drum', .7, { rate: .9 }); this.dip(.35, .7); break; case 'named': this.gasp('cheer', .45); break;
      case 'dazed': this.cut('gong', .7, { wet: .4, true: 1 }); this.gasp('ooh', .6); this.dip(.25, 1.2); break; case 'finish': this.cut('rise', .9, { true: 1 }); this.say(who, 'att', .9); this.dip(.2, 2); break;
      case 'end': this.say(who, 'die', .85, .06); this.cut('gong', .8, { at: .10, wet: .5, true: 1 }); this.quiet = 0; setTimeout(() => this.gasp('cheer', .8), 500); this.dip(.25, 1.5); break;
      case 'time': this.cut('gong', .8, { wet: .4, true: 1 }); break; case 'drum': this.cut('drum', .8, { wet: .3 }); break; case 'ready': this.speak(['ready']) || this.cut('say_prepare_yourself', .8, { true: 1, wet: .3 }); break; case 'go': this.speak(['fight']) || this.cut('say_fight', 1, { true: 1, wet: .35 }); this.cut('drum', .9, { rate: .85, wet: .3 }); break;
      case 'tap': this.cut('tap', .5); break; case 'win': this.cut('gong', .45, { true: 1, wet: .4, rate: 1.3 }); break;
    }
  }
}
