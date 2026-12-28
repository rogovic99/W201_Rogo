// Leagă calculul din motor.js de piesele modelului: poziții, arcuri, came, lanț și ce se vede în fiecare vedere.
import {
  BORES, body, CAM, CAMSHAFT, CASES, CHAINS, chainShift, CLIPS, clipLift, COMPANIONS, CRANK, CYCLE, FIT, fit, LATER, lift, lobes, moved, PUMP, REST,
  RIGID, seat, SPRINGS, springShare, travel, UP, upright,
} from './motor.js';
import { IDLE, spin } from './revs.js';
import { hum, knock, quiet } from './sound.js';

const ENGINE = 'Motor OM602.911';
const mm = 1000, rad = Math.PI / 180;
let w, ui, parts, engine = -1, rigid = [], shown = new Set(), cases = new Set(), soft = null, faded = [];

export const motor = { ready: false, on: false, playing: false, view: 'mecanism', rpm: 30, target: 30, q: REST }; // `rpm` se duce treptat spre `target`

/** Găsește piesele. Rămâne indisponibil dacă modelul nu are motorul înclinat din V45 sau dacă lipsește o piesă. */
export function setup(w201) {
  w = w201; ui = w.ui; parts = w.parts;
  engine = parts.findIndex(p => p.name === ENGINE);
  const find = (i, name) => parts[i].subs.findIndex(s => s.name === name && !s.whole);
  const lost = [];
  /** Un nod dintr-un ansamblu, [ansamblu, piesă]; `null` dacă lipsește. */
  const node = ([name, sub]) => {
    const i = parts.findIndex(p => p.name === name), k = i < 0 ? -1 : find(i, sub);
    if (k < 0) { if (i >= 0 || !LATER.includes(name)) lost.push(name + ': ' + sub); return null; }
    return [i, k];
  };
  for (const [name, list] of Object.entries(RIGID)) {
    for (const e of list) {
      const at = node([name, e.name]);
      if (!at) continue;
      const [i, k] = at;
      const { obj } = parts[i].subs[k];
      rigid.push({ i, k, move: e.move, q0: obj.quaternion.clone() });
      shown.add(i + ':' + k);
    }
  }
  if (engine >= 0) {
    for (const s of SPRINGS) { s.sub = find(engine, s.name); if (s.sub < 0) lost.push(s.name); else shown.add(engine + ':' + s.sub); }
    for (const e of [...CHAINS, CLIPS, ...COMPANIONS]) { const at = node(e); if (at) shown.add(at.join(':')); }
    for (const n of CASES) { const k = find(engine, n); if (k < 0) lost.push(n); else cases.add(engine + ':' + k); }
  }
  if (!lost.length) {
    for (const [name, c] of [['Pinion arbore cotit', CRANK], ['Pinion arbore cu came', CAM], ['Pinion pompă injecție', PUMP]]) {
      const p = ui.box(engine, find(engine, name)).getCenter(w.camera.position.clone()), [y, z] = body(c);
      if (Math.hypot(p.y * mm - y, p.z * mm - z) > 3) lost.push(name + ': altă axă');
    }
  }
  if (!lost.length) {
    const tips = lobeTips(parts[engine].subs[find(engine, CAMSHAFT)]);
    fit(ui.box(engine, find(engine, 'Supapă admisie 1')).getCenter(w.camera.position.clone()).x * mm, x => tips.get(Math.round(x)) ?? 1e3);
  }
  motor.ready = !lost.length;
  if (lost.length) console.info('Motorul nu poate fi pus în mișcare:', lost.join(', '));
  Object.defineProperty(ui, 'posed', { value: n => motor.on && place(parts.indexOf(n)) });
  Object.defineProperty(ui, 'veil', { value: veil });
}

/** Unghiul vârfului fiecărei came, în reperul motorului drept, după x-ul ei. Vârful este mijlocul punctelor celor mai depărtate de ax. */
function lobeTips(s) {
  const o = s.obj, all = [];
  o.updateWorldMatrix(true, true);
  for (const m of meshes(o)) {
    const pos = m.geometry.attributes.position, v = m.position.clone();
    for (let j = 0; j < pos.count; j++) {
      v.fromBufferAttribute(pos, j).applyMatrix4(m.matrixWorld);
      const [y, z] = upright([v.y * mm, v.z * mm]), r = Math.hypot(y - CAM[0], z - CAM[1]);
      if (r > 17) all.push([v.x * mm, y - CAM[0], z - CAM[1], r]);
    }
  }
  const out = new Map();
  for (const x of BORES.flatMap(x => [x - 20, x + 20])) {
    const own = all.filter(p => Math.abs(p[0] - x) < 10), top = Math.max(...own.map(p => p[3]));
    let a = 0, b = 0;
    for (const p of own) if (p[3] > top - .3) { a += p[1] / p[3]; b += p[2] / p[3]; }
    if (own.length) out.set(x, Math.atan2(b, a));
  }
  return out;
}

// ——— forme care se schimbă ———
const meshes = o => { const out = []; o.traverse(m => m.isMesh && out.push(m)); return out; };
/** Trece vârfurile unui nod în reperul ansamblului, ca vectori simpli, ca să poată fi mutate unul câte unul. */
function bake(s) {
  const o = s.obj;
  o.updateWorldMatrix(true, true);
  const toGroup = o.parent.matrixWorld.clone().invert(), out = [];
  for (const m of meshes(o)) {
    const g = m.geometry, old = g.attributes.position, n = old.count, M = toGroup.clone().multiply(m.matrixWorld);
    const v = m.position.clone(), p = new Float32Array(n * 3), off = o.position.clone().sub(s.base);
    for (let j = 0; j < n; j++) { v.fromBufferAttribute(old, j).applyMatrix4(M).sub(off).toArray(p, j * 3); }
    g.setAttribute('position', new g.index.constructor(p, 3));
    g.computeBoundingSphere();
    out.push({ m, p, rest: p.slice(), n });
  }
  // de acum nodul stă în originea ansamblului; doar dezasamblarea îl mai mută
  o.traverse(c => { c.position.set(0, 0, 0); c.quaternion.identity(); c.scale.set(1, 1, 1); });
  s.base.set(0, 0, 0);
  return out;
}
/** Piesele legate prin muchii comune: fiecare vârf primește numărul grupului său. */
function islands(index, n) {
  const up = Uint32Array.from({ length: n }, (_, j) => j);
  const root = a => { while (up[a] !== a) a = up[a] = up[up[a]]; return a; };
  for (let t = 0; t < index.count; t += 3) {
    const a = root(index.getX(t));
    up[root(index.getX(t + 1))] = a;
    up[root(index.getX(t + 2))] = a;
  }
  return up.map((_, j) => root(j));
}

function soften() {
  const subs = parts[engine].subs, sub = (name, part = ENGINE) => parts.find(p => p.name === part)?.subs.find(s => s.name === name && !s.whole);
  soft = { lobes: [], springs: [], clips: [], chains: [] };
  // camele: cât merge motorul, fiecare este rotită pe loc, ca să apese supapa la momentul ei
  const tips = lobeTips(sub(CAMSHAFT)), places = lobes().map(l => ({ ...l, a: l.turn(tips.get(l.x)) }));
  for (const { m, p, n } of bake(sub(CAMSHAFT))) {
    const N = m.geometry.attributes.normal, c = body(CAM);
    let far = 0;
    for (let j = 0; j < n; j++) far = Math.max(far, Math.hypot(p[j * 3 + 1] * mm - c[0], p[j * 3 + 2] * mm - c[1]));
    if (far < 17 || FIT.phased) continue; // din V59, camele sunt desenate la faza lor
    const rest = [p.slice(), N.array.slice()];
    for (let j = 0; j < n; j++) {
      const x = p[j * 3] * mm, e = places.find(l => Math.abs(l.x - x) < 10);
      if (!e) continue;
      const [y, z] = moved({ a: e.a, from: c, to: c }, [p[j * 3 + 1] * mm, p[j * 3 + 2] * mm]);
      p[j * 3 + 1] = y / mm; p[j * 3 + 2] = z / mm;
      const [a, b] = moved({ a: e.a, from: [0, 0], to: [0, 0] }, [N.getY(j), N.getZ(j)]);
      N.setY(j, a); N.setZ(j, b);
    }
    soft.lobes.push({ g: m.geometry, rest, run: [p.slice(), N.array.slice()] });
  }
  for (const s of SPRINGS) {
    const x = seat(s.k, s.kind);
    for (const e of bake(subs[s.sub])) {
      const move = [];
      for (let j = 0; j < e.n; j++) {
        const [y, z] = upright([e.p[j * 3 + 1] * mm, e.p[j * 3 + 2] * mm]);
        const share = springShare(y, Math.hypot(e.p[j * 3] * mm - x, z - CAM[1]), FIT.phased ? lift(s.k, s.kind, REST) : 0);
        if (share) move.push([j * 3, share]);
      }
      if (move.length) soft.springs.push({ ...e, ...s, move });
    }
  }
  const clips = sub(CLIPS[1], CLIPS[0]);
  if (clips) soft.clips = bake(clips);
  for (const [part, name, loop] of CHAINS) if (sub(name, part)) soft.chains.push({ loop, meshes: hang(bake(sub(name, part)), loop) });
}
/** Leagă vârfurile unui lanț de zalele lui. */
function hang(meshes, loop) {
  const frames = Array.from({ length: loop.links * 2 }, (_, j) => loop.link(j / 2));
  return meshes.map(e => {
    const N = e.m.geometry.attributes.normal, own = islands(e.m.geometry.index, e.n), sums = new Map();
    const flat = new Float32Array(e.n * 4);
    for (let j = 0; j < e.n; j++) {
      const [y, z] = upright([e.p[j * 3 + 1] * mm, e.p[j * 3 + 2] * mm]);
      const [a, b] = upright([N.getY(j) + CRANK[0], N.getZ(j)]);
      flat.set([y, z, a - CRANK[0], b], j * 4);
      const s = sums.get(own[j]) || sums.set(own[j], { lo: [1e9, 1e9], hi: [-1e9, -1e9] }).get(own[j]);
      s.lo = [Math.min(s.lo[0], y), Math.min(s.lo[1], z)];
      s.hi = [Math.max(s.hi[0], y), Math.max(s.hi[1], z)];
    }
    for (const s of sums.values()) {
      const y = (s.lo[0] + s.hi[0]) / 2, z = (s.lo[1] + s.hi[1]) / 2;
      let best = 1e9;
      frames.forEach((f, u) => { const d = Math.hypot(f.c[0] - y, f.c[1] - z); if (d < best) { best = d; s.u = u; } });
    }
    const at = new Uint16Array(e.n);
    for (let j = 0; j < e.n; j++) {
      const u = at[j] = sums.get(own[j]).u, f = frames[u], [y, z, a, b] = flat.subarray(j * 4, j * 4 + 4);
      const c = Math.cos(f.a), s = Math.sin(f.a), dy = y - f.c[0], dz = z - f.c[1];
      flat.set([dy * c + dz * s, dz * c - dy * s, a * c + b * s, b * c - a * s], j * 4); // în reperul zalei
    }
    return { ...e, N, at, flat };
  });
}

const TILT = Math.atan2(-UP[1], UP[0]);
function flex() {
  if (soft.on !== motor.on) {
    soft.on = motor.on;
    for (const { g, rest, run } of soft.lobes) ['position', 'normal'].forEach((name, j) => {
      g.attributes[name].array.set((motor.on ? run : rest)[j]);
      g.attributes[name].needsUpdate = true;
    });
  }
  for (const s of soft.springs) {
    const h = motor.on ? travel(s.k, s.kind, motor.q) / mm : 0;
    if (s.h === h) continue;
    s.h = h;
    for (const [j, share] of s.move) {
      s.p[j + 1] = s.rest[j + 1] - h * share * UP[0];
      s.p[j + 2] = s.rest[j + 2] - h * share * UP[1];
    }
    s.m.geometry.attributes.position.needsUpdate = true;
  }
  for (const s of soft.clips) {
    for (let j = 0; j < s.n * 3; j += 3) {
      const h = clipLift(s.rest[j] * mm, motor.q) / mm;
      s.p[j + 1] = s.rest[j + 1] + h * UP[0];
      s.p[j + 2] = s.rest[j + 2] + h * UP[1];
    }
    s.m.geometry.attributes.position.needsUpdate = true;
  }
  const shift = chainShift(motor.q - REST);
  for (const { loop, meshes } of soft.chains) run(loop, meshes, shift);
}
function run(loop, meshes, shift) {
  // zala → reperul mașinii: rotire și mijloc
  const F = Array.from({ length: loop.links * 2 }, (_, u) => { const f = loop.link(u / 2 + shift), a = f.a - TILT; return [Math.cos(a), Math.sin(a), ...body(f.c)]; });
  for (const { m, p, n, N, at, flat } of meshes) {
    const q = N.array;
    for (let j = 0, i = 0, k = 0; j < n; j++, i += 3, k += 4) {
      const [c, s, y, z] = F[at[j]];
      p[i + 1] = (y + flat[k] * c - flat[k + 1] * s) / mm;
      p[i + 2] = (z + flat[k] * s + flat[k + 1] * c) / mm;
      q[i + 1] = flat[k + 2] * c - flat[k + 3] * s;
      q[i + 2] = flat[k + 2] * s + flat[k + 3] * c;
    }
    m.geometry.attributes.position.needsUpdate = N.needsUpdate = true;
  }
}

const STILL = { a: 0, from: [0, 0], to: [0, 0] };
/** Așază piesele rigide ale unui ansamblu, după ce codul compilat le-a pus la locul lor de repaus. */
function place(i) {
  const dq = motor.q - REST;
  for (const r of rigid) {
    if (r.i !== i) continue;
    const s = parts[i].subs[r.k], m = motor.on ? r.move(dq) : STILL, [y, z] = moved(m, [s.base.y * mm, s.base.z * mm]);
    s.obj.position.set(s.base.x, y / mm, z / mm).addScaledVector(s.off, ui.explode);
    s.obj.quaternion.set(Math.sin(m.a / 2), 0, 0, Math.cos(m.a / 2)).multiply(r.q0);
  }
}
const owners = () => new Set(rigid.map(r => r.i));

function pose() {
  owners().forEach(place);
  if (soft) flex();
  ui.stir();
}

/** Ascunde sau estompează ce nu se mișcă. Rulează după fiecare reîmprospătare a modelului. */
function veil() {
  for (const m of faded) m.visible = true;
  faded = [];
  if (!motor.on || motor.view === 'masina' || w.comp.on || ui.solo) return;
  parts.forEach((p, i) => {
    if (i !== engine && ![...shown].some(key => key.startsWith(i + ':'))) { p.obj.visible = false; return; }
    p.obj.traverse(m => {
      if (!m.isMesh) return;
      const key = i + ':' + m.userData.sub;
      if (shown.has(key)) return;
      if (motor.view === 'transparent' && cases.has(key)) {
        // un material desenat întâi opac își ignoră opacitatea până la recompilare
        if (!m.material.userData.glass) { m.material.userData.glass = true; m.material.needsUpdate = true; }
        m.material.transparent = true; m.material.opacity = Math.min(.13, m.material.opacity); m.material.depthWrite = false; m.castShadow = false;
      } else if (m.visible) { m.visible = false; faded.push(m); }
    });
  });
}
/** Se vede piesa în vederea aleasă? */
export const visible = (i, k) => !motor.on || motor.view === 'masina'
  || (k === undefined || parts[i].subs[k]?.whole ? i === engine : shown.has(i + ':' + k) || motor.view === 'transparent' && cases.has(i + ':' + k));
export const mechanism = () => [...shown].map(key => key.split(':').map(Number)).filter(([i]) => i === engine);

// ——— pornire, oprire, ritm ———
const FIRE = CYCLE / BORES.length; // între două aprinderi
let last = 0, told = 0, tell = () => {};
export const onTick = f => { tell = f; };
function step(now) {
  if (!motor.playing) return;
  const dt = Math.min(.1, (now - last) / 1000);
  last = now;
  const fire = Math.floor(motor.q / FIRE);
  motor.rpm = spin(motor.rpm, motor.target, dt);
  // peste ralanti, imaginea accelerează mai puțin decât sunetul: la turația adevărată, pistoanele ar părea că stau sau că merg invers
  const seen = Math.min(motor.rpm, IDLE + (motor.rpm - IDLE) * .12);
  motor.q += dt * seen * 6 * rad; // fără întoarcere la zero, ca fuliile curelei să nu sară
  if (motor.rpm >= IDLE) hum(motor.q / CYCLE % 1, motor.rpm, motor.target > motor.rpm);
  else {
    quiet();
    const next = Math.floor(motor.q / FIRE);
    if (next > fire) knock(next % BORES.length);
  }
  pose();
  if (now - told > 90) { told = now; tell(); }
  requestAnimationFrame(step);
}
export function play(on) {
  if (on === motor.playing || on && !motor.on) return;
  motor.playing = on;
  if (on) { last = performance.now(); requestAnimationFrame(step); } else quiet();
}
/** Alege turația. De la ralanti în sus, motorul se turează treptat; mișcarea lentă începe pe loc. */
export function speed(rpm) {
  motor.target = rpm;
  if (!motor.playing || rpm < IDLE) motor.rpm = rpm;
  else motor.rpm = Math.max(IDLE, motor.rpm);
}
/** Mută motorul la unghiul `q`, 0…720°, în ciclul curent. */
export function setAngle(q) { motor.q = Math.floor(motor.q / CYCLE) * CYCLE + q; pose(); }
export function turnOn(on) {
  if (on === motor.on || on && !motor.ready) return;
  if (on && !soft) {
    soften();
    for (const r of rigid) if (parts[r.i].subs[r.k].name === CAMSHAFT) r.q0.identity();
  }
  play(false);
  motor.on = on;
  motor.q = REST;
  pose(); // la oprire, readuce fiecare piesă exact ca în model
  ui.refresh();
}
// într-o filă ascunsă mișcarea stă pe loc, deci tace și motorul; la revenire, pasul următor îl pornește iar
document.addEventListener('visibilitychange', () => document.hidden && quiet());
export function setView(view) { motor.view = view; ui.refresh(); }
