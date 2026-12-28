// Verifică mișcarea motorului și linkurile directe, fără model:  node tests/motor.mjs
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import {
  BORES, clipLift, CRANK, CYCLE, lift, LINKS, FIT, fit, lobes, moved, OILING, ORDER, phase, REST, RIGID, slider, stroke, TEETH, TIMING, travel,
} from '../tools/web/ui/motor.js';
import { CYCLES, FIRES, IDLE, COUNTS, LEVELS, mix, RATE, spin, split, STEPS, TOP } from '../tools/web/ui/revs.js';
import { decode, encode, numbers, slugs } from '../tools/web/ui/link.js';

const near = (a, b, tol, text) => assert(Math.abs(a - b) <= tol, `${text}: ${a}, așteptat ${b} ± ${tol}`);
const deg = Math.PI / 180;

// cursa și biela, pentru fiecare cilindru
for (let k = 0; k < 5; k++) {
  const w = Array.from({ length: 1440 }, (_, d) => slider(k, d / 2 * deg));
  near(Math.max(...w.map(s => s.wrist)) - Math.min(...w.map(s => s.wrist)), 84, .01, `cursa ${k + 1}`);
  for (const s of w) near(Math.hypot(s.wrist - s.pin[0], s.pin[1]), 149, 1e-9, `biela ${k + 1}`);
}
// pozițiile de repaus sunt cele din src/v13/parts.json
for (const [k, wrist] of [188.6579, 119.8991, 108.6595, 143.6929, 169.0638].entries()) near(slider(k, REST).wrist - CRANK[0], wrist, .001, `bolțul ${k + 1}`);

// ordinea de aprindere: câte un cilindru la 144°
const fired = [];
for (let d = 0; d < 720; d++) for (let k = 0; k < 5; k++) if (phase(k, d * deg + 1e-9) < deg) fired.push([k + 1, d]);
assert.deepEqual(fired, ORDER.map((n, i) => [n, i * 144]));
assert.deepEqual([0, 1, 2, 3, 4].map(k => stroke(k, .01)), ['Ardere', 'Compresie', 'Ardere', 'Admisie', 'Evacuare']);

// supapele: fiecare se deschide o dată pe ciclu, numai la timpul ei, și nu atinge pistonul
let gap = 99;
for (let k = 0; k < 5; k++) for (const kind of ['admisie', 'evacuare']) {
  let top = 0, at;
  for (let d = 0; d < 720; d++) {
    const q = d * deg, h = lift(k, kind, q), c = phase(k, q) / deg;
    if (h > top) { top = h; at = c; }
    if (h > 1) assert(kind === 'admisie' ? c > 330 && c < 600 : c > 120 && c < 390, `${kind} ${k + 1} deschisă la ${c}°`);
    gap = Math.min(gap, 621.8 - h - slider(k, q).wrist - 44.65);
  }
  near(top, 6.7, .01, 'ridicarea');
  near(at, kind === 'admisie' ? 464 : 248.5, 1, 'vârful camei');
}
assert(gap > 0, `supapa atinge pistonul: ${gap}`);
// fazele din manualul 602, lucrarea 05.10-215, la cursa de 2 mm
for (const [kind, a, b] of [['admisie', 371, 557], ['evacuare', 152, 345]]) for (const d of [a, b]) near(lift(0, kind, d * deg), 2, .01, `${kind} la ${d}°`);
// modelele vechi: admisia în față, came la întâmplare; din V59: admisia în spate, came la faza lor, supape deja deschise
fit(BORES[0] - 20, () => 1);
assert.deepEqual([FIT.front, FIT.phased, lobes()[0].x, new Set(lobes().map(l => l.x)).size], [true, false, BORES[0] - 20, 10]);
near(travel(3, 'admisie', REST), lift(3, 'admisie', REST), 1e-9, 'supapa din modelele vechi pleacă închisă');
for (const e of lobes()) near(Math.cos(1 + e.turn(1)), Math.cos(e.at), 1e-9, 'rotirea camei');
fit(BORES[0] + 20, x => { FIT.front = false; return lobes().find(e => e.x === x).at; });
assert.deepEqual([FIT.front, FIT.phased, lobes()[0].x], [false, true, BORES[0] + 20]);
near(travel(3, 'admisie', REST), 0, 1e-9, 'supapa din V59 este deja deschisă');

// lanțurile: se închid, au pas egal și merg odată cu pinioanele
assert.deepEqual([TIMING.links, OILING.links], [LINKS, 52]);
for (const { links, length, step, point, link } of [TIMING, OILING]) {
  near(length / 9.525, links, .35, 'numărul de zale');
  for (let u = 0; u < links; u += .5) {
    const [a, b] = [point(u), point(u + 1)];
    near(Math.hypot(a[0] - b[0], a[1] - b[1]), step, .06, `zala ${u}`);
  }
  near(link(0).c[0], link(links).c[0], 1e-6, 'lanț închis');
}
// siguranțele merg cu bolțul lor
for (const [k, x] of BORES.entries()) for (const s of [-33, 33]) near(clipLift(x + s, 2), slider(k, 2).wrist - slider(k, REST).wrist, 1e-9, 'siguranța');
assert.equal(TEETH[1], 2 * TEETH[0]);

// în poziția din model, doar supapele deschise se mută
for (const e of Object.values(RIGID).flat().filter(e => !e.name.startsWith('Supapă'))) {
  const p = moved(e.move(0), [500, 20]);
  near(Math.hypot(p[0] - 500, p[1] - 20), 0, 1e-9, e.name);
}
// după un ciclu complet, piesele motorului sunt iar la locul lor
for (const e of RIGID['Motor OM602.911'].filter(e => !/^Supapă|apă|ventilator|Ventilator|bimetalică/.test(e.name))) {
  const p = moved(e.move(CYCLE), [500, 20]);
  near(Math.hypot(p[0] - 500, p[1] - 20), 0, 1e-6, e.name);
}

// bucla de ralanti: mono, 24 kHz, 24 de cicluri a câte cinci aprinderi la 750 rot/min
const wav = readFileSync(new URL('../tools/web/ui/ralanti.wav', import.meta.url));
assert.deepEqual([wav.readUInt16LE(22), wav.readUInt32LE(24), wav.toString('latin1', 36, 40), wav.length - 44], [1, 24000, 'data', 24 * 5 * 768 * 2]);

// turațiile de peste ralanti: bucle întregi din turatii.wav, fără salt la capăt, fără vârfuri tăiate și tot mai tari
assert.deepEqual([IDLE, LEVELS[0], FIRES * CYCLES], [750, 750, 120]);
assert(LEVELS.at(-1) >= TOP && LEVELS.every((r, l) => !l || r / LEVELS[l - 1] > 1.2 && r / LEVELS[l - 1] < 1.5), 'treptele de turație');
const file = readFileSync(new URL('../tools/web/ui/turatii.wav', import.meta.url));
assert.deepEqual([file.readUInt16LE(22), file.readUInt32LE(24), file.toString('latin1', 36, 40)], [1, RATE, 'data']);
const pcm = f => Float32Array.from({ length: (f.length - 44) / 2 }, (_, j) => f.readInt16LE(44 + j * 2) / 32768), idle = pcm(wav), revs = pcm(file);
assert.equal(revs.length, STEPS.reduce((s, step, l) => s + (l && step * COUNTS[l]), 0), 'lungimea turatii.wav');
const loops = split(idle, revs), loud = x => Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length);
for (const [l, x] of loops.entries()) {
  const step = STEPS[l];
  let jump = 0, peak = 0;
  for (let j = 1; j < x.length; j++) { jump = Math.max(jump, Math.abs(x[j] - x[j - 1])); peak = Math.max(peak, Math.abs(x[j])); }
  assert(peak <= (l ? .7 : .81) && x.every(Number.isFinite), `vârful la ${LEVELS[l]}: ${peak}`);
  assert(Math.abs(x[0] - x.at(-1)) <= jump, `salt la capătul buclei ${LEVELS[l]}`);
  if (l > 1) assert(loud(x) > loud(loops[l - 1]), `volumul la ${LEVELS[l]}`);
  // ritmul aprinderilor se aude: energia de pe armonicele lui, față de cea de lângă ele
  const at = f => { let a = 0, b = 0; for (let j = 0; j < x.length; j++) { const w = 2 * Math.PI * f * j / x.length; a += x[j] * Math.cos(w); b += x[j] * Math.sin(w); } return a * a + b * b; };
  const fires = x.length / step, sum = shift => [1, 2, 3, 4, 5, 6].reduce((s, h) => s + at(h * fires + shift), 0);
  if (l) assert(sum(0) > 10 * (sum(-.37 * fires) + sum(.37 * fires)) / 2, `aprinderile la ${LEVELS[l]}`);
}
for (let r = 700; r < 5000; r += 7) {
  const g = mix(r);
  near(g.reduce((s, v) => s + v * v, 0), .88, .13, `volumul la ${r}`);
  assert(g.filter(v => v > 1e-9).length <= 2);
}
assert.deepEqual(mix(IDLE), [1, 0, 0, 0, 0, 0, 0]);
// turarea ajunge la țintă, fără să o depășească, și la cadre rare
for (const dt of [1 / 120, 1 / 60, .1]) for (const [from, to] of [[IDLE, TOP], [TOP, IDLE], [1500, 1550]]) {
  let r = from, time = 0;
  while (r !== to && time < 6) { const next = spin(r, to, dt); assert((to - from) * (to - next) >= 0 && (to - from) * (next - r) > 0, `turarea ${from}–${to}`); r = next; time += dt; }
  assert(r === to && time < 4.5, `turarea ${from}–${to}: ${time} s`);
}

// linkuri
assert.deepEqual(slugs(['Far stânga', 'Far stânga', 'Far stânga 2', 'Ușă față', '']), ['far-stanga', 'far-stanga-2', 'far-stanga-2-2', 'usa-fata', 'piesa']);
const o = { piesa: 'motor-om602-911/piston-1', izolat: true, camera: [1, -2, 3, 4, 5, 6], fov: false, sistem: '01 A&B=ț', ascunse: [] };
assert.equal(encode({ piesa: 'a/b', izolat: true }), 'piesa=a/b&izolat');
const back = decode('#' + encode(o));
assert.deepEqual(Object.keys(back), ['piesa', 'izolat', 'camera', 'sistem']);
assert.equal(back.sistem, o.sistem);
assert.deepEqual(numbers(back.camera, 6), o.camera);
for (const bad of ['1,2', '1,2,3,4,5,x', '1,2,3,4,5,', 'Infinity,1,1,1,1,1', true, undefined]) assert.equal(numbers(bad, 6), null);
assert.deepEqual(decode('#piesa=%E0%A4%A'), {});
console.log(`motor OK • cursă 84 mm • ${LINKS} de zale • ${gap.toFixed(2)} mm între supapă și piston • linkuri OK`);
