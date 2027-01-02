// Singura legătură dintre interfață și codul 3D (window.__w201, vezi tools/ui.py).
import { useSyncExternalStore } from 'react';
import { clamp, decode, encode, numbers, slugs } from './link.js';
import { setup as frontLight } from './lumina.js';
import { mechanism, motor, onTick, play, setAngle, setup, setView, speed, turnOn, visible } from './motion.js';
import { CYCLE, STROKES, stroke } from './motor.js';
import { IDLE } from './revs.js';
import { listen, sound, toggle } from './sound.js';

const W = window.W201;
export const $ = id => document.getElementById(id);
export const phone = matchMedia('(max-width: 899px)');
const calm = matchMedia('(prefers-reduced-motion: reduce)');

export const vehicle = W.vehicle;
export const catalog = W.catalog;
export const geo = W.geo9;
export const renders = (W.gallery || []).length;
export const subgroup = Object.fromEntries(catalog.map(c => [c.id, c]));
const RO = vehicle.epc_group_ro || {};
export const systemName = g => RO[g] || RO[g.slice(0, 2)] || g.slice(3);
export const FOV = { min: 20, max: 100, start: 32 }; // grade pe verticală; `start` e valoarea din codul compilat
export const LIGHTS = ['Stinse', 'Poziții', 'Fază scurtă', 'Frână', 'Marșarier', 'Avarii'];

let w, ui, cam, controls;
export const parts = () => w.parts;
export const details = () => w.details;

// ——— starea, citită din model ———
let state = { ready: false };
const listeners = new Set();
const auto = { hood: false, xray: false, solo: false }; // pornite de noi ca să se vadă piesa, nu de utilizator
let before = null; // camera dinainte de izolare
let queued = false;

function read() {
  const s = w.section;
  return {
    ready: true, sel: w.sel, sub: w.selSub, system: ui.system, marked: [...w.hl].join() + [...w.hlSub].join(),
    isolated: w.comp.on ? 'sub' : ui.solo ? 'part' : null,
    hidden: [...ui.hidden], groupsOff: Object.keys(ui.groups).filter(g => !ui.groups[g]),
    xray: ui.xray, hood: ui.hoodOpen, explode: Math.round(ui.explode * 100),
    section: s.on, axis: s.axis, cut: s.t, flip: s.flip, cutAt: s.on && Math.round(s.s * 1000),
    fov: Math.round(cam.fov), light: w.lights.mode, studio: w.studio.on, quality: w.gfx.quality, photo: w.gfx.pt.on, samples: w.gfx.pt.max,
    paint: $('paint').value, notice,
    rest: w.rest.left ? { part: Math.max(0, w.rest.part), failed: w.rest.failed } : null,
    motor: motor.on && { view: motor.view, playing: motor.playing, rpm: motor.rpm, target: motor.target, fast: motor.target >= IDLE, sound: sound.on, cabin: sound.cabin, angle: Math.floor(mod(motor.q) * 180 / Math.PI + 1e-6), strokes: [0, 1, 2, 3, 4].map(k => stroke(k, motor.q)) },
  };
}
function emit() {
  if (queued) return;
  queued = true;
  queueMicrotask(() => {
    queued = false;
    const old = state;
    state = read();
    if (state.sel < 0 && !state.system) undoAuto();
    address();
    // un sistem ales în arborele EPC își pune singur camera; o aducem în zona liberă
    if (!ours && state.sel < 0 && state.system && (old.system !== state.system || old.marked !== state.marked)) {
      const list = (w.hl.size ? [...w.hl] : w.hlSub.size ? null : [...(w.sys || [])])?.map(i => [i]);
      if (list?.length) place(list, null);
    }
    listeners.forEach(f => f());
  });
}
export const useViewer = () => useSyncExternalStore(f => (listeners.add(f), () => listeners.delete(f)), () => state);

let ours = false;
const own = f => { ours = true; try { return f(); } finally { emit(); queueMicrotask(() => { ours = false; }); } };

export function connect() {
  w = window.__w201; ui = w.ui; cam = w.camera; controls = w.controls;
  Object.defineProperty(ui, 'changed', { value: emit });
  // motorul își citește camele și lanțurile din forme, deci așteaptă modelul întreg, cu piesele la locul lor
  w.rest.all.then(() => { const e = ui.explode; if (e) ui.explode = 0; setup(w); if (e) ui.explode = e; emit(); });
  onTick(emit);
  sound.failed = () => say('Sunetul nu s-a putut descărca');
  ui.dblclick = () => isolate(!state.isolated);
  $('reset').addEventListener('click', () => { auto.hood = auto.xray = false; before = null; shift(0, 0); turnOn(false); emit(); });

  // decalează proiecția, ca piesa să stea în mijlocul zonei neacoperite de panouri
  const proto = Object.getPrototypeOf(cam).updateProjectionMatrix;
  cam.updateProjectionMatrix = function () {
    proto.call(this);
    this.projectionMatrix.elements[8] -= off[0];
    this.projectionMatrix.elements[9] -= off[1];
    this.projectionMatrixInverse.copy(this.projectionMatrix).invert();
  };
  const stop = () => { tween = 0; controls.enableDamping = true; };
  $('car').addEventListener('pointerdown', stop);
  $('car').addEventListener('wheel', stop, { passive: true });
  document.addEventListener('visibilitychange', () => w.gfx.invalidate(0));
  w.gfx.envReady.finally(() => {
    const light = frontLight(w); // lumina din față, numai în Fotorealist
    // codul compilat schimbă clasa butonului #pt la orice pornire sau oprire, și când placa grafică renunță singură
    new MutationObserver(light).observe($('pt'), { attributes: true, attributeFilter: ['class'] });
    light();
    w.gfx.invalidate(0);
  });
  state = read();
  addEventListener('hashchange', () => later(open));
  if (location.hash) { const hash = location.hash; later(() => location.hash === hash && open()); }
}
/** Face `f` când modelul este întreg; dacă între timp se alege altceva, renunță. */
let turn = 0;
function later(f) {
  const own = ++turn, sel = w.sel;
  if (!w.rest.left) return f();
  say('Se încarcă restul pieselor…');
  w.rest.all.then(() => own === turn && w.sel === sel && f());
}
/** Îi lipsește piesei forma, fiindcă nu s-a descărcat încă? */
function absent(i, k) {
  const { obj, subs } = w.parts[i], s = subs[k];
  let found = false;
  if (w.rest.left) (s && !s.whole ? s.obj : obj).traverse(m => { found ||= !!m.userData.wait; });
  return found;
}
export const retry = () => { w.rest(); emit(); };
const hood = v => { w.setHood(!!v); emit(); };

// ——— camera ———
const off = [0, 0];
let tween = 0;
const shift = (x, y) => { off[0] = x; off[1] = y; cam.updateProjectionMatrix(); ui.moved(); };
/** Schimbă câmpul vizual; camera rămâne pe loc. */
const widen = v => { cam.fov = v; cam.updateProjectionMatrix(); ui.moved(); };
const snap = () => ({ t: controls.target.clone(), p: cam.position.clone(), o: [...off] });

function free(sheet) {
  const { width: W0, height: H0 } = $('car').getBoundingClientRect();
  const edge = phone.matches ? { r: 0, t: 104, b: sheet ? 244 : 64 } : { r: sheet ? 352 : 0, t: 52, b: 72 };
  if (motor.on) edge.b += 210; // panoul motorului
  return { W0, H0, w: W0 - edge.r, h: H0 - edge.t - edge.b, o: [-edge.r / W0, (edge.b - edge.t) / H0] };
}
function look(target, dir, dist, o) {
  controls.target.copy(target);
  cam.position.copy(dir).normalize().multiplyScalar(dist).add(target);
  shift(...o);
  controls.update();
  cam.updateMatrixWorld();
}
/** Mută lin camera din `from` în poziția curentă. */
function glide(from) {
  const to = snap();
  if (calm.matches || document.hidden) return;
  const id = ++glide.n, start = performance.now();
  tween = id;
  const a = from.p.clone().sub(from.t), b = to.p.clone().sub(to.t), la = a.length(), lb = b.length();
  a.normalize(); b.normalize();
  if (a.dot(b) < -.95) a.x += .2, a.z += .2;
  controls.enableDamping = false;
  const step = now => {
    if (tween !== id) return;
    const x = Math.min(1, Math.max(0, (now - start) / 480)), e = 1 - (1 - x) ** 3;
    const mix = (p, q) => p + (q - p) * e;
    look(from.t.clone().lerp(to.t, e), a.clone().lerp(b, e), Math.exp(mix(Math.log(la), Math.log(lb))), [0, 1].map(i => mix(from.o[i], to.o[i])));
    if (x < 1) requestAnimationFrame(step);
    else { tween = 0; controls.enableDamping = true; }
  };
  step(start);
}
glide.n = 0;

function bounds(list) {
  const box = ui.box(...list[0]);
  for (const t of list.slice(1)) box.union(ui.box(...t));
  return box;
}
/** Pune camera pe piesele din listă, privind din `dir`. */
function place(list, dir, sheet = true) {
  const box = bounds(list);
  if (box.isEmpty()) return;
  const c = box.getCenter(controls.target.clone()), r = box.getSize(controls.target.clone()).length() / 2, f = free(sheet);
  const half = Math.atan(Math.tan(cam.fov * Math.PI / 360) * Math.min(f.w, f.h) / f.H0);
  const d = dir ? cam.position.clone().set(...dir) : cam.position.clone().sub(controls.target);
  look(c, d, Math.min(19, Math.max(r * 1.12 / Math.sin(half), .09)), f.o);
}

// ——— cum ajungem să vedem o piesă ———
const OUTER = new Set(['Caroserie', 'Geamuri', 'Echipamente exterioare', 'Roți']);
const ENGINE = new Set(['Motor și răcire', 'Compartiment motor']);
const FRONT = [-1, 1.35, .9]; // spre motor, cu capota ridicată

/** Stă piesa sub capotă? Include bateria, alternatorul sau blocul ABS, care sunt în alte grupe. */
function underHood(i, k) {
  const g = w.parts[i].group;
  if (ENGINE.has(g) || OUTER.has(g)) return ENGINE.has(g);
  const c = ui.box(i, k).getCenter(cam.position.clone());
  return c.x < -.95 && c.y > .42;
}
/** Direcțiile din care merită privită piesa, în ordinea preferată; null păstrează direcția curentă. */
function directions(i, k) {
  const g = w.parts[i].group;
  if (ENGINE.has(g)) return [FRONT];
  const c = ui.box(i, k).getCenter(cam.position.clone());
  // din afara mașinii spre piesă; mijlocul mașinii e la 0, 0.62, 0
  const v = [c.x * .55, c.y - .62, c.z * 1.3], n = Math.hypot(...v);
  let out = null;
  if (n >= .25) {
    out = [v[0], Math.max(v[1], n * .28), v[2]];
    if (Math.abs(v[2]) > Math.abs(v[0])) out[0] += (c.x < 0 ? -.35 : .35) * n; else out[2] += (c.z < 0 ? -.4 : .4) * n;
  }
  if (OUTER.has(g)) return [out];
  const below = [c.x < 0 ? -.7 : .7, -.8, c.z < 0 ? -.8 : .8];
  if (underHood(i, k)) return [FRONT, [-1, 1.35, -.9], out, below];
  const cabin = [1, .9, .15];
  if (c.x < -.25 && c.y > .5) return [cabin, out, null, below]; // bordul și volanul, dinspre scaune
  return g === 'Interior' ? [null, cabin, out, below] : [out, null, below];
}
/** Se vede piesa? Trimite câteva raze spre vârfuri ale ei. */
function seen(i, k) {
  const rect = $('car').getBoundingClientRect(), meshes = [], part = w.parts[i], s = part.subs[k];
  (s && !s.whole ? s.obj : part.obj).traverse(m => m.isMesh && m.visible && meshes.push(m));
  const v = cam.position.clone(), N = 10;
  let hits = 0;
  for (let n = 0; n < N && hits < 3; n++) {
    const m = meshes[Math.floor(n * meshes.length / N)] || meshes[0], count = m.geometry.attributes.position.count;
    m.getVertexPosition(Math.floor((n * .618 % 1) * count), v).applyMatrix4(m.matrixWorld).project(cam);
    const hit = ui.pick(rect.left + (v.x + 1) / 2 * rect.width, rect.top + (1 - v.y) / 2 * rect.height);
    if (hit && hit.object.userData.part === i && (!s || s.whole || hit.object.userData.sub === k)) hits++;
  }
  return hits >= 3;
}
function undoAuto() {
  if (auto.hood) { auto.hood = false; hood(false); }
  if (auto.xray) { auto.xray = false; ui.xray = false; }
}
const glass = () => { if (!ui.xray) { auto.xray = true; ui.xray = true; } };
/** Aduce piesa în cadru și dă la o parte ce o acoperă: capota, caroseria, iar la nevoie tot restul. */
function reveal(i, k, dirs = directions(i, k)) {
  const { group: g, subs } = w.parts[i], inner = k !== undefined && !subs[k].whole && subs.length > 1;
  const angle = ui.hoodAngle, all = [[i, k]];
  const now = cam.position.clone().sub(controls.target).toArray();
  dirs = dirs.map(d => d || now);
  const bay = underHood(i, k);
  if (bay && !ui.hoodOpen) { auto.hood = true; hood(true); }
  if (!OUTER.has(g) && !bay) glass();
  place(all, dirs[0]);
  if (!inner && (OUTER.has(g) || ENGINE.has(g))) return;
  if (ui.hoodOpen) ui.hoodAngle = 1; // proba se face cu capota deja ridicată
  const found = () => dirs.some((d, n) => { if (n) place(all, d); return seen(i, k); });
  if (!found()) {
    const more = !ui.xray;
    glass();
    if (!more || !found()) { // e înăuntru: o arătăm singură, iar la ieșire ansamblul întreg
      place([[i]], dirs[0]);
      before = snap();
      if (inner) w.comp.set(true); else ui.solo = true;
      auto.solo = true;
      place(all, dirs[0]);
    }
  }
  ui.hoodAngle = angle;
}

// ——— acțiuni ———
/** Alege o piesă din listă sau din căutare și duce camera la ea. */
export const go = (i, k) => absent(i, k) ? later(() => show3D(i, k)) : (turn++, show3D(i, k));
const show3D = (i, k) => own(() => {
  const from = snap(), lone = w.comp.on || ui.solo, iso = lone && !auto.solo; // izolarea aleasă de utilizator se păstrează
  if (lone) w.comp.set(false);
  auto.solo = false;
  undoAuto();
  ui.hidden.delete(i);
  ui.groups[w.parts[i].group] = true;
  if (!visible(i, k)) setView('masina');
  if (ui.system && !w.sys?.has(i)) ui.leaveSystem();
  w.select(i, k);
  if (iso || ui.system) { if (iso) apply(); place([[i, k]], directions(i, k)[0]); } else reveal(i, k);
  glide(from);
});
/** Alege o componentă din fișa deschisă, fără să miște camera. */
export const choose = (i, k) => own(() => { const iso = w.comp.on; w.select(i, k); if (iso && k !== undefined) apply(); });

function apply() {
  auto.solo = false;
  const s = w.selSub, p = w.parts[w.sel];
  if (s !== undefined && !p.subs[s].whole) w.comp.set(true); else { w.comp.set(false); ui.solo = true; }
}
export const isolate = on => own(() => {
  if (w.sel < 0) return;
  const from = snap();
  if (on) {
    if (!w.comp.on && !ui.solo) before = from;
    apply();
    place([[w.sel, w.comp.on ? w.selSub : undefined]], null);
  } else {
    w.comp.set(false);
    if (before) { look(before.t, before.p.clone().sub(before.t), before.p.distanceTo(before.t), before.o); before = null; }
  }
  glide(from);
});
export const zoom = () => own(() => {
  if (w.sel < 0) return;
  const from = snap();
  // întâi din direcția curentă
  if (w.comp.on || ui.solo || ui.system) place([[w.sel, w.selSub]], null);
  else reveal(w.sel, w.selSub, [null, ...directions(w.sel, w.selSub)]);
  glide(from);
});
export const clear = () => own(() => w.select(-1));
export const hide = () => own(() => { const i = w.sel; if (i < 0) return; w.comp.set(false); ui.hidden.add(i); w.select(-1); });
export const toggleHidden = i => own(() => { ui.hidden.delete(i) || ui.hidden.add(i); ui.refresh(); });
export const showHidden = () => own(() => { ui.hidden.clear(); for (const g in ui.groups) ui.groups[g] = true; ui.refresh(); });
export const toggleGroup = g => own(() => { ui.groups[g] = ui.groups[g] === false; ui.refresh(); });
export const leaveSystem = () => own(() => { w.select(-1); ui.leaveSystem(); });
export const reset = () => own(() => { const from = snap(); widen(FOV.start); $('reset').click(); glide(from); });
/** Pe telefon, ridică imaginea deasupra listei deschise; `part` e partea de ecran acoperită. */
export function lift(part) {
  if (w.sel >= 0 || ui.system) return;
  const from = snap();
  shift(0, part);
  glide(from);
}
/** Un pas înapoi: izolarea, selecția, apoi sistemul EPC. */
export function back() {
  if (state.isolated) isolate(false);
  else if (state.sel >= 0) clear();
  else if (state.system) leaveSystem();
  else return false;
  return true;
}

// ——— vederi ———
export const ANGLES = [['3/4', [-1.08, .32, 1.18]], ['Față', [-1, .12, 0]], ['Lateral', [0, .05, 1]], ['Spate', [1, .12, 0]], ['Sus', [0, 1, 1e-4]], ['Dedesubt', [0, -1, 1e-4]]];
export const angle = dir => own(() => {
  const from = snap(), sheet = w.sel >= 0 || !!ui.system;
  if (state.isolated) place([[w.sel, w.comp.on ? w.selSub : undefined]], dir);
  else {
    if (dir === ANGLES[0][1]) ui.home(); else ui.frame(dir);
    shift(...free(sheet).o);
    cam.updateMatrixWorld();
  }
  glide(from);
});
const at = (hoodOpen, pos, target) => () => own(() => {
  const from = snap();
  w.select(-1);
  ui.leaveSystem();
  undoAuto();
  before = null;
  if (hoodOpen !== ui.hoodOpen) { hood(hoodOpen); auto.hood = false; }
  const t = cam.position.clone().set(...target), p = cam.position.clone().set(...pos).sub(t);
  look(t, p, p.length(), [0, 0]);
  glide(from);
});
export const PLACES = [
  ['Motor', at(true, [-2.95, 2.4, .42], [-1.53, .68, 0])],
  ['Admisie', at(true, [-1.3, 1.5, 1.45], [-1.5, .68, .28])],
  ['Interior', at(false, [.079, 1.183, .143], [-.663, .795, .175])],
];
export const detail = n => own(() => {
  const from = snap();
  w.jumpTo(n); // resetează singur restul
  auto.xray = ui.xray;
  auto.hood = ui.hoodOpen;
  shift(...free(true).o);
  glide(from);
});

// ——— EPC ———
export const openEPC = (id, pos) => w.openEPC(id, '', pos);
export const showSystem = g => own(() => { w.select(-1); w.showSystem(g); place([...w.sys].map(i => [i]), null); });
export const has3D = key => w.posIdx[key];
export const goPosition = key => own(() => { const from = snap(); w.focusPos(key); place(w.posIdx[key], null); glide(from); });

// ——— afișare ———
export const set = {
  hood: v => { auto.hood = false; hood(v); },
  xray: v => own(() => { auto.xray = false; ui.xray = v; }),
  explode: v => own(() => { ui.explode = v / 100; }),
  fov: v => own(() => widen(v)),
  light: n => own(() => w.lights.set(n)),
  studio: v => own(() => w.studio.set(v)),
  paint: v => own(() => ui.paint(v ?? ui.defaultPaint)),
  quality: v => own(() => w.gfx.setQuality(v ? 'high' : 'normal')),
  photo: v => later(() => own(() => w.gfx.pt.set(v))),
  samples: v => own(() => { $('ptmax').value = v; $('ptmax').onchange({ target: { value: v } }); }),
  section: v => own(() => w.section.toggle(v)),
  cut: v => own(() => w.section.set(v)),
};
export const canPhoto = () => !$('pt').disabled;

// ——— export ———
export const openRenders = () => w.openGallery(0);
export const savePNG = () => $('png').click();
export const saveGLB = kind => { if (w.rest.left) say('Exportul pornește când sosesc toate piesele'); return w.exportGLB(kind); };
export const resize = () => ui.resize();

// ——— modificări pe versiuni, din tabelul dimensiunilor ———
export function changes() {
  const out = new Map();
  w.parts.forEach((p, i) => (geo[p.name] || []).forEach((v, k) => {
    if (!v[3]) return;
    const version = v[4] || 9, list = out.get(version) || out.set(version, []).get(version);
    list.push({ i, k: p.subs.length > 1 ? k : undefined, name: p.subs.length > 1 ? p.subs[k].name : p.name, of: v[5] || p.name });
  }));
  return [...out].sort((a, b) => b[0] - a[0]);
}

// ——— motorul în mișcare ———
const mod = q => ((q % CYCLE) + CYCLE) % CYCLE;
export { STROKES };
export const canRun = () => motor.ready;
export const canHear = sound.can;
let slow = motor.target;
/** Arată mecanismul, transparent sau în mașină, și pune camera pe el. */
export const run = {
  start: (view = 'mecanism') => own(() => {
    const from = snap();
    w.select(-1);
    ui.leaveSystem();
    turnOn(true);
    show(view);
    play(!calm.matches);
    glide(from);
  }),
  stop: () => own(() => { undoAuto(); turnOn(false); }),
  view: v => own(() => { const from = snap(); show(v); glide(from); }),
  play: v => own(() => play(v)),
  speed: v => own(() => speed(v)),
  /** O turație aleasă din butoane; 0 readuce mișcarea lentă, la viteza de dinainte. */
  gear: v => own(() => { if (motor.target < IDLE) slow = motor.target; speed(v || slow); if (v) play(true); }),
  sound: v => own(() => { toggle(v); if (v) play(true); }),
  listen: v => own(() => listen(v === 'habitaclu')),
  angle: v => own(() => { play(false); setAngle(v * Math.PI / 180); }),
};
function show(view) {
  undoAuto();
  setView(view);
  if (view === 'masina') {
    if (!ui.hoodOpen) { hood(true); auto.hood = true; }
    look(cam.position.clone().set(-1.53, .68, 0), cam.position.clone().set(-1.42, 1.72, .42), 2.27, [0, 0]);
  } else place(mechanism(), [-.75, .45, 1], false);
}

// ——— linkuri directe ———
let names, linked = '', notice = '', hush;
const table = () => names ||= { parts: slugs(w.parts.map(p => p.name)), subs: w.parts.map(p => slugs(p.subs.map(s => s.name))) };
const partSlug = (i, k) => table().parts[i] + (k === undefined || w.parts[i].subs[k].whole || w.parts[i].subs.length < 2 ? '' : '/' + table().subs[i][k]);
const picked = () => state.sel < 0 ? {} : { piesa: partSlug(state.sel, state.sub), izolat: !!state.isolated && !auto.solo };

/** Bara de adrese urmează piesa aleasă; o vedere deschisă din link rămâne până la prima alegere. */
function address() {
  const now = encode(picked());
  if (now === linked) return;
  linked = now;
  try { history.replaceState(null, '', now ? '#' + now : location.pathname + location.search); } catch { /* pagină deschisă într-un cadru fără istoric */ }
}
function view() {
  const c = [cam.position, controls.target].flatMap(v => v.toArray().map(x => Math.round(x * 1000)));
  return {
    ...picked(), sistem: state.system, camera: c, fov: state.fov !== FOV.start && state.fov,
    transparent: state.xray, capota: state.hood, dezasamblare: state.explode || false,
    sectiune: state.section && [state.axis, Math.round(state.cut * 100), +state.flip],
    ascunse: state.hidden.map(i => table().parts[i]), grupe: state.groupsOff.map(g => slugs([g])[0]),
    lumini: state.light || false, vopsea: state.paint !== ui.defaultPaint && state.paint.slice(1),
    motor: state.motor && [state.motor.view, state.motor.angle],
  };
}
function say(text) {
  notice = text;
  emit();
  clearTimeout(hush);
  hush = setTimeout(() => { notice = ''; emit(); }, 4000);
}
async function copy(data) {
  const url = location.href.split('#')[0] + '#' + encode(data);
  if (phone.matches && navigator.share) {
    try { await navigator.share({ title: document.title, url }); return; } catch (e) { if (e.name === 'AbortError') return; }
  }
  let done = false;
  try { await navigator.clipboard.writeText(url); done = true; } catch {
    const box = Object.assign(document.createElement('textarea'), { value: url });
    document.body.append(box);
    box.select();
    done = document.execCommand('copy');
    box.remove();
  }
  say(done ? 'Link copiat' : 'Browserul nu a permis copierea linkului');
}
export const copyPart = () => copy(picked());
export const copyView = () => copy(view());

function open() {
  const o = decode(location.hash);
  if (!o.piesa && !o.camera && !o.sistem) return;
  let lost = false, i = -1, k;
  if (o.piesa) {
    const [a, b] = String(o.piesa).split('/');
    i = table().parts.indexOf(a);
    if (i >= 0 && b) { k = table().subs[i].indexOf(b); if (k < 0) { k = undefined; lost = true; } }
    lost ||= i < 0;
  }
  const c = numbers(o.camera, 6), apart = c && Math.hypot(c[0] - c[3], c[1] - c[4], c[2] - c[5]);
  own(() => {
    $('reset').click();
    widen(FOV.start);
    if (c || o.sistem) {
      const off = String(o.ascunse || '').split(','), groups = String(o.grupe || '').split(',');
      table().parts.forEach((s, n) => off.includes(s) && ui.hidden.add(n));
      for (const g of new Set(w.parts.map(p => p.group))) if (groups.includes(slugs([g])[0])) ui.groups[g] = false;
      if (o.sistem && catalog.some(g => g.group === o.sistem)) w.showSystem(o.sistem);
      if (o.transparent) ui.xray = true;
      if (o.capota) hood(true);
      const n = (key, lo, hi) => { const v = numbers(o[key], 1); return v && clamp(v[0], lo, hi); };
      if (n('dezasamblare', 0, 100)) ui.explode = n('dezasamblare', 0, 100) / 100;
      if (n('lumini', 0, LIGHTS.length - 1)) w.lights.set(Math.round(n('lumini', 0, LIGHTS.length - 1)));
      if (/^[0-9a-f]{6}$/i.test(o.vopsea)) ui.paint('#' + o.vopsea);
      if (n('fov', FOV.min, FOV.max)) widen(n('fov', FOV.min, FOV.max));
      const [mode, angle] = String(o.motor || '').split(',');
      if (['mecanism', 'transparent', 'masina'].includes(mode) && motor.ready) {
        turnOn(true);
        setView(mode);
        setAngle(clamp(+angle || 0, 0, 719) * Math.PI / 180);
      }
      if (i >= 0) { w.select(i, k); if (o.izolat) apply(); }
      const [axis, cut, flip] = String(o.sectiune || '').split(',');
      if (['x', 'y', 'z'].includes(axis)) { w.section.toggle(true); w.section.set({ axis, t: clamp(+cut || 0, 0, 100) / 100, flip: flip === '1' }); }
      ui.refresh();
      if (apart > 1) {
        const [p, t] = [c.slice(0, 3), c.slice(3)].map(v => cam.position.clone().set(...v.map(x => clamp(x, -2e4, 2e4) / 1000)));
        look(t, p.sub(t), clamp(apart / 1000, .045, 19), free(i >= 0 || !!ui.system).o);
      }
    } else if (i >= 0) {
      go(i, k);
      if (o.izolat) isolate(true);
    }
    state = read();
    linked = encode(picked());
  });
  if (lost) say('Piesa din link nu există în această versiune');
}
