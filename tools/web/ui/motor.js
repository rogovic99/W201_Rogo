// Mișcarea motorului OM602.911: calcul pur, fără three.js, verificat de tests/motor.mjs. Milimetri și radiani.
// Reperul este cel din src/v45/engine.py: axul cotit la y 384, z 0, motorul înclinat cu 15° spre dreapta.
// `q` este unghiul arborelui cotit; 0 înseamnă cilindrul 1 la aprindere. Sensul pozitiv duce manetonul din sus spre stânga
// mașinii (+Z): motorul se rotește în sensul acelor de ceasornic, privit din față.
const { sin, cos, asin, atan2, acos, hypot, PI, max } = Math;
export const TAU = 2 * PI, CYCLE = 4 * PI;
const rad = PI / 180, TILT = 15 * rad;

export const CRANK = [384, 0], CAM = [763.5, -8.5], PUMP = [511, 139.6]; // (y, z) în reperul motorului drept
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
// Vârfurile camelor sunt puse la 104° după PMS (admisie) și 111,5° înainte de PMS (evacuare). Valorile sunt estimate, nu dintr-un manual.
const PEAK = { admisie: (360 + 104) / 2 * rad, evacuare: (360 - 111.5) / 2 * rad };
const LOBE = { base: 15.3, far: 13, nose: 9 }; // cama din V13: cerc de 15 mm, vârf de 9 mm la 13 mm, plus jocul de 0,3 mm
/** Unghiul camei față de axa cilindrilor, spre stânga; la 180° apasă tachetul. */
const lobe = (k, kind, q) => PI + (q - ORDER.indexOf(k + 1) * 144 * rad) / 2 - PEAK[kind];
export const lift = (k, kind, q) => max(0, -LOBE.far * cos(lobe(k, kind, q)) + LOBE.nose - LOBE.base);
/** Cu cât se rotește fiecare camă: în V13 au fost puse la întâmplare, ridicate de pe tacheți. */
export const LOBES = BORES.flatMap((x, k) => ['admisie', 'evacuare'].map((kind, n) => {
  const s = n ? -1 : 1, drawn = (mod(k * 72 + s * 49, 160) - 80) * rad;
  return { x: x - 20 * s, turn: lobe(k, kind, REST) - drawn };
}));

// ——— lanț ———
export const TEETH = [19, 38, 38], LINKS = 122;
const PITCH = 9.525, CENTERS = [CRANK, PUMP, CAM].map(([y, z]) => [z, y]), RADII = TEETH.map(n => PITCH / 2 / sin(PI / n));
/** Conturul lanțului din src/v45/drive.py: arce și drepte, parametrizat prin lungime, în planul (z, y). */
const PATH = (() => {
  const ang = CENTERS.map((c, j) => {
    const e = CENTERS[(j + 1) % 3], dz = e[0] - c[0], dy = e[1] - c[1];
    return atan2(dy, dz) - acos((RADII[j] - RADII[(j + 1) % 3]) / hypot(dz, dy));
  });
  const parts = [];
  let s = 0;
  CENTERS.forEach((c, j) => {
    const from = ang[(j + 2) % 3], arc = mod(ang[j] - from, TAU), r = RADII[j], n = (j + 1) % 3;
    parts.push({ s, c, r, from, length: arc * r });
    s += arc * r;
    const p = [c[0] + r * cos(ang[j]), c[1] + r * sin(ang[j])];
    const e = [CENTERS[n][0] + RADII[n] * cos(ang[j]), CENTERS[n][1] + RADII[n] * sin(ang[j])];
    const length = hypot(e[0] - p[0], e[1] - p[1]);
    parts.push({ s, p, d: [(e[0] - p[0]) / length, (e[1] - p[1]) / length], length });
    s += length;
  });
  return { parts, length: s };
})();
export const chainLength = PATH.length;
export const STEP = PATH.length / LINKS;
/** Punctul de la `u` pași de-a lungul lanțului, ca (y, z). */
export function chainPoint(u) {
  const s = mod(u * STEP, PATH.length), e = PATH.parts.findLast(p => p.s <= s), t = s - e.s;
  if (e.d) return [e.p[1] + e.d[1] * t, e.p[0] + e.d[0] * t];
  const a = e.from + t / e.r;
  return [e.c[1] + e.r * sin(a), e.c[0] + e.r * cos(a)];
}
/** Reperul unui bolț (u întreg) sau al unei eclise (u + 0,5): mijloc și direcție, în reperul motorului drept. */
export function link(u) {
  const a = chainPoint(u - .5), b = chainPoint(u + .5);
  const c = Math.abs(u - Math.round(u)) < .01 ? chainPoint(u) : [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  return { c, a: atan2(b[1] - a[1], b[0] - a[0]) };
}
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
      // în model toate supapele sunt închise, deci ridicarea se măsoară de la zero
      const valve = kind => dq => { const h = lift(k, kind, REST + dq); return { a: 0, from: [0, 0], to: [-h * UP[0], -h * UP[1]] }; };
      return [
        ...['Piston', 'Segmenți', 'Bolț piston'].map(t => ({ name: t + n, move: piston })),
        ...['Bielă', 'Capac bielă', 'Cuzineți bielă'].map(t => ({ name: t + n, move: rod })),
        ...['admisie', 'evacuare'].map(kind => ({ name: `Supapă ${kind}${n}`, move: valve(kind) })),
      ];
    }),
  ],
  'Ambreiaj și volantă': spin(['Volantă cu coroană dințată', 'Disc ambreiaj', 'Placă presiune (mecanism ambreiaj)'], CRANK, 1),
  Alternator: spin(['Fulie și ventilator alternator', 'Rotor cu poli în gheară', 'Ax și inele colectoare'], [395, -193.3], BELT / 32.4),
  'Casetă servodirecție': spin(['Fulie servodirecție', 'Rotor cu palete'], [591.1, 289.2], BELT / 67.7),
};
export const SPRINGS = BORES.flatMap((_, k) => ['admisie', 'evacuare'].map(kind => ({ name: `Arc ${kind} ${k + 1}`, k, kind })));
export const CHAIN = 'Lanț duplex', CAMSHAFT = 'Arbore cu came';
/** Cât din ridicarea supapei face un punct din nodul arcului: ghidul stă, talerul și tachetul merg cu supapa. */
export function springShare(y, r) {
  if (r > 16) return 1; // tachetul, singurul cu raza peste 16 mm
  return Math.min(1, max(0, (y - 720.5) / (742.9 - 720.5)));
}
/** Piese fixe care rămân vizibile lângă mecanism. */
export const COMPANIONS = ['Patine distribuție', 'Curea Poly-V'];
/** Carcase arătate transparent în vederea „Transparent”. */
export const CASES = ['Bloc motor', 'Baie de ulei', 'Chiulasă', 'Capac culbutori', 'Carcasă distribuție (capac lanț)'];

/** Aplică o mișcare unui punct (y, z) în reperul mașinii. */
export function moved({ a, from, to }, [y, z]) {
  const [u, v] = turn(a, y - from[0], z - from[1]);
  return [to[0] + u, to[1] + v];
}
