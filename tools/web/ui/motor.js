// Mișcarea motorului OM602.911: calcul pur, fără three.js, verificat de tests/motor.mjs. Milimetri și radiani.
// Reperul este cel din src/v45/engine.py: axul cotit la y 384, z 0, motorul înclinat cu 15° spre dreapta.
// `q` este unghiul arborelui cotit; 0 înseamnă cilindrul 1 la aprindere. Sensul pozitiv duce manetonul din sus spre stânga
// mașinii (+Z): motorul se rotește în sensul acelor de ceasornic, privit din față.
const { sin, cos, asin, atan2, acos, hypot, PI, max } = Math;
export const TAU = 2 * PI, CYCLE = 4 * PI;
const rad = PI / 180, TILT = 15 * rad;

export const CRANK = [384, 0], CAM = [763.5, -8.5], PUMP = [523.475, 135.766]; // (y, z) în reperul motorului drept
export const UP = [cos(TILT), -sin(TILT)];                                // axa cilindrilor, în reperul mașinii
export const REST = 17 * rad;                                             // unghiul în care este modelat motorul (src/v13/geometry.py)
export const ORDER = [1, 2, 4, 5, 3];                                     // ordinea de aprindere, docs/V13.md
const THROW = 42, ROD = 149;
export const BORES = [-1682, -1585, -1488, -1391, -1294];

/** Din reperul motorului drept în cel al mașinii. */
export const body = ([y, z]) => {
  const a = y - CRANK[0];
  return [CRANK[0] + a * cos(TILT) + z * sin(TILT), -a * sin(TILT) + z * cos(TILT)];
};
/** Din reperul mașinii în cel al motorului drept. */
export const upright = ([y, z]) => {
  const a = y - CRANK[0];
  return [CRANK[0] + a * cos(TILT) - z * sin(TILT), a * sin(TILT) + z * cos(TILT)];
};
const turn = (a, y, z) => [y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)];
const mod = (a, n) => ((a % n) + n) % n;
export const phase = (k, q) => mod(q - ORDER.indexOf(k + 1) * 144 * rad, CYCLE); // cilindrul k = 0…4
export const STROKES = ['Ardere', 'Evacuare', 'Admisie', 'Compresie'];
export const stroke = (k, q) => STROKES[Math.min(3, Math.floor(phase(k, q) / PI))];

/** Manetonul, bolțul și înclinarea bielei pentru cilindrul k, în reperul motorului drept. */
export function slider(k, q) {
  const a = phase(k, q), z = THROW * sin(a), y = THROW * cos(a), lean = asin(-z / ROD);
  return { pin: [CRANK[0] + y, z], wrist: CRANK[0] + y + ROD * cos(lean), lean };
}

// ——— supape ———
// Fazele sunt din manualul 602, lucrarea 05.10-215, la cursa de 2 mm: admisia 11° după PMS – 17° după PMI, evacuarea 28° înainte de PMI – 15° înainte
// de PMS. Cursa de 6,7 mm este estimată. Aceleași formule sunt în src/v59/came.py.
const BASE = 15.3, LIFT = 6.7, OPEN = { admisie: [360 + 11, 540 + 17], evacuare: [180 - 28, 360 - 15] };
const PEAK = {}, LOBE = {};
for (const [kind, [a, b]] of Object.entries(OPEN)) {
  const far = (LIFT - 2) / (1 - cos((b - a) / 4 * rad));
  PEAK[kind] = (a + b) / 4 * rad;
  LOBE[kind] = { far, nose: BASE + LIFT - far };
}
/** Ce arată modelul încărcat: până la V58 admisia era în față, camele stăteau la întâmplare și toate supapele erau închise. */
export const FIT = { front: false, phased: true };
const OLD = { far: 13, nose: 9 }; // cama desenată în V13, pentru modelele de până la V58
/** Unghiul camei față de axa cilindrilor, spre stânga; la 180° apasă tachetul. */
const lobe = (k, kind, q) => PI + (q - ORDER.indexOf(k + 1) * 144 * rad) / 2 - PEAK[kind];
export function lift(k, kind, q) {
  const { far, nose } = FIT.phased ? LOBE[kind] : OLD;
  return max(0, -far * cos(lobe(k, kind, q)) + nose - BASE);
}
/** Cât coboară supapa și arcul față de poziția din model. */
export const travel = (k, kind, q) => lift(k, kind, q) - (FIT.phased ? lift(k, kind, REST) : 0);
/** Locul supapei de-a lungul motorului. */
export const seat = (k, kind) => BORES[k] + ((kind === 'admisie') === FIT.front ? -20 : 20);
/** Unde trebuie să fie vârful fiecărei came în poziția din model; `turn` primește vârful desenat și dă rotirea care lipsește. */
export const lobes = () => BORES.flatMap((_, k) => ['admisie', 'evacuare'].map(kind => {
  const at = lobe(k, kind, REST);
  return { k, kind, x: seat(k, kind), at, turn: drawn => mod(at - drawn + PI, TAU) - PI };
}));
/** Citește din model ordinea supapelor și dacă toate camele sunt deja la faza lor. `intake` este x-ul supapei de admisie 1, `tip(x)` unghiul vârfului. */
export function fit(intake, tip) {
  FIT.front = intake < BORES[0];
  FIT.phased = lobes().every(e => Math.abs(e.turn(tip(e.x))) < 3 * rad);
}

// ——— lanț ———
export const TEETH = [19, 38, 38], LINKS = 126;
const PITCH = 9.525, CENTERS = [CRANK, PUMP, CAM].map(([y, z]) => [z, y]), RADII = TEETH.map(n => PITCH / 2 / sin(PI / n));
const RAIL = [ // șina întinzătorului, de sus în jos: capătul rotunjit, arcul mare, capătul rotunjit; centru (z, y), rază, unghiuri
  [[-48.6607, 634.06783], 60, .7509, .50792], [[-215.16945, 541.38332], 250.56648, .50792, -.39868], [[-25.72491, 461.58142], 45, -.39868, -.81018],
];
/** Un lanț închis din arce [centru (z, y), rază, unghi, rotire] unite prin drepte, parametrizat prin lungime. Începe cu primul arc. */
function contour(arcs, links) {
  const on = (c, r, a) => [c[0] + r * cos(a), c[1] + r * sin(a)];
  const parts = [], first = on(...arcs[0]);
  let length = 0, end = first;
  const line = p => {
    const d = hypot(p[0] - end[0], p[1] - end[1]);
    if (d < .01) return;
    parts.push({ s: length, p: end, d: [(p[0] - end[0]) / d, (p[1] - end[1]) / d] });
    length += d;
  };
  for (const [c, r, from, turn] of arcs) {
    line(on(c, r, from));
    parts.push({ s: length, c, r, from, way: Math.sign(turn) });
    length += Math.abs(turn) * r;
    end = on(c, r, from + turn);
  }
  line(first);
  const step = length / links;
  /** Punctul de la `u` pași de-a lungul lanțului, ca (y, z). */
  const point = u => {
    const s = mod(u * step, length), e = parts.findLast(p => p.s <= s), t = s - e.s;
    if (e.d) return [e.p[1] + e.d[1] * t, e.p[0] + e.d[0] * t];
    const a = e.from + e.way * t / e.r;
    return [e.c[1] + e.r * sin(a), e.c[0] + e.r * cos(a)];
  };
  /** Reperul unui bolț (u întreg) sau al unei eclise (u + 0,5): mijloc și direcție, în reperul motorului drept. */
  const link = u => {
    const a = point(u - .5), b = point(u + .5);
    const c = Math.abs(u - Math.round(u)) < .01 ? point(u) : [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    return { c, a: atan2(b[1] - a[1], b[0] - a[0]) };
  };
  return { links, length, step, point, link };
}
/** Lanțul de distribuție, din src/v56/distributie.py; începe unde coboară de pe șină pe pinionul arborelui. */
export const TIMING = (() => {
  const ang = [0, 1].map(j => {
    const c = CENTERS[j], e = CENTERS[j + 1], dz = e[0] - c[0], dy = e[1] - c[1];
    return atan2(dy, dz) - acos((RADII[j] - RADII[j + 1]) / hypot(dz, dy));
  });
  // Lanțul trece de pe roată pe șină printr-o tangentă interioară, deci unghiul roții este opus celui de pe șină.
  const enter = [RAIL.at(-1)[3] + PI, ...ang], leave = [...ang, RAIL[0][2] + PI];
  return contour([
    ...CENTERS.map((c, j) => [c, RADII[j], enter[j], mod(leave[j] - enter[j], TAU)]),
    ...RAIL.map(([c, r, from, to]) => [c, r, from, to - from]),
  ], LINKS);
})();
/** Lanțul pompei de ulei, din src/v56/ungere.py: arborele cotit, pinionul de 36 de dinți și patina care îl apasă din afară. */
const OIL = [278.15911, 39.52342];
export const OILING = contour([
  [[0, 384], 28.93473, .421075, 2.848341], [[39.52342, 278.15911], 54.64356, -3.013769, 3.713116], [[75.37589, 379.45659], 38, -2.442246, -.278272],
], 52);
export const chainLength = TIMING.length, STEP = TIMING.step, chainPoint = TIMING.point, link = TIMING.link;
/** Pașii parcurși de lanț; desenul se repetă la două zale. */
export const chainShift = dq => -mod(dq * TEETH[0] / TAU, 2);

// ——— piese rigide ———
const spin = (names, centre, ratio) => names.map(name => ({ name, move: dq => ({ a: dq * ratio, from: centre, to: centre }) }));
const BELT = 57.3; // raza de lucru a fuliei arborelui cotit; celelalte raze și axe sunt din src/v45/engine.py
/** Ansamblu → piese mobile. move(dq) dă rotirea în jurul axei X și drumul punctului `from` → `to`, în reperul mașinii. */
export const RIGID = {
  'Motor OM602.911': [
    ...spin(['Arbore cotit', 'Pinion arbore cotit', 'Amortizor vibrații / fulie arbore cotit'], CRANK, 1),
    ...spin(['Arbore cu came', 'Pinion arbore cu came'], body(CAM), .5),
    ...spin(['Pinion pompă injecție', 'Flanșă antrenare', 'Ax pompă'], body(PUMP), .5),
    ...spin(['Fulie pompă de apă', 'Cuplaj vâscos ventilator', 'Ventilator', 'Arbore pompă de apă', 'Rotor pompă de apă', 'Lamă bimetalică'], [509.6, -71.8], BELT / 67.7),
    ...BORES.flatMap((_, k) => {
      const rest = slider(k, REST), n = ` ${k + 1}`;
      const piston = dq => ({ a: 0, from: body([rest.wrist, 0]), to: body([slider(k, REST + dq).wrist, 0]) });
      const rod = dq => { const s = slider(k, REST + dq); return { a: s.lean - rest.lean, from: body(rest.pin), to: body(s.pin) }; };
      const valve = kind => dq => { const h = travel(k, kind, REST + dq); return { a: 0, from: [0, 0], to: [-h * UP[0], -h * UP[1]] }; };
      return [
        ...['Piston', 'Segmenți', 'Bolț piston'].map(t => ({ name: t + n, move: piston })),
        ...['Bielă', 'Capac bielă', 'Cuzineți bielă'].map(t => ({ name: t + n, move: rod })),
        ...['admisie', 'evacuare'].map(kind => ({ name: `Supapă ${kind}${n}`, move: valve(kind) })),
      ];
    }),
  ],
  'Ungerea motorului': spin(['Pinion pompă de ulei cu șurub'], body(OIL), TEETH[0] / 36),
  'Piese mici ale mecanismului motor': [
    ...spin(['Pene disc arbore cotit (2)'], CRANK, 1), ...spin(['Variator avans pompă de injecție'], body(PUMP), .5),
  ],
  'Ambreiaj și volantă': spin(['Volantă cu coroană dințată', 'Disc ambreiaj', 'Placă presiune (mecanism ambreiaj)'], CRANK, 1),
  Alternator: spin(['Fulie și ventilator alternator', 'Rotor cu poli în gheară', 'Ax și inele colectoare'], [395, -193.3], BELT / 32.4),
  'Casetă servodirecție': spin(['Fulie servodirecție', 'Rotor cu palete'], [591.1, 289.2], BELT / 67.7),
};
export const SPRINGS = BORES.flatMap((_, k) => ['admisie', 'evacuare'].map(kind => ({ name: `Arc ${kind} ${k + 1}`, k, kind })));
export const CAMSHAFT = 'Arbore cu came';
const ENGINE = 'Motor OM602.911';
export const CHAINS = [[ENGINE, 'Lanț duplex', TIMING], ['Ungerea motorului', 'Lanț pompă de ulei', OILING]];
/** Siguranțele celor cinci bolțuri sunt într-un singur nod; fiecare urcă și coboară cu pistonul ei. */
export const CLIPS = ['Piese mici ale mecanismului motor', 'Siguranțe bolț piston (10)'];
export const clipLift = (x, q) => {
  const k = BORES.reduce((best, b, j) => Math.abs(b - x) < Math.abs(BORES[best] - x) ? j : best, 0);
  return slider(k, q).wrist - slider(k, REST).wrist;
};
/** Ansambluri care există de la V56 încoace. La un atlas mai vechi, mișcarea merge fără ele. */
export const LATER = ['Ungerea motorului', 'Piese mici ale mecanismului motor', 'Șinele lanțului de distribuție'];
/** Cât din ridicarea supapei face un punct din nodul arcului: ghidul stă, talerul și tachetul merg cu supapa. */
export function springShare(y, r, down = 0) {
  if (r > 16) return 1; // tachetul, singurul cu raza peste 16 mm
  return Math.min(1, max(0, (y - 720.5) / (742.9 - 720.5 - down)));
}
/** Piese fixe care rămân vizibile lângă mecanism. */
export const COMPANIONS = [
  [ENGINE, 'Patine distribuție'], [ENGINE, 'Curea Poly-V'], ['Ungerea motorului', 'Pompă de ulei cu sorb și șuruburi'],
  ['Ungerea motorului', 'Întinzător lanț pompă cu bolț și arc'], ['Ungerea motorului', 'Duze de răcire pistoane (5)'],
  ['Șinele lanțului de distribuție', 'Întinzător hidraulic cu inel de etanșare'],
  ['Șinele lanțului de distribuție', 'Șină chiulasă cu știfturi'], ['Șinele lanțului de distribuție', 'Șină bloc cu știfturi'],
];
/** Carcase arătate transparent în vederea „Transparent”. */
export const CASES = ['Bloc motor', 'Baie de ulei', 'Chiulasă', 'Capac culbutori', 'Carcasă distribuție (capac lanț)'];

/** Aplică o mișcare unui punct (y, z) în reperul mașinii. */
export function moved({ a, from, to }, [y, z]) {
  const [u, v] = turn(a, y - from[0], z - from[1]);
  return [to[0] + u, to[1] + v];
}
