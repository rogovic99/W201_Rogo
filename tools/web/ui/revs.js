// Turațiile de peste ralanti, făcute în pagină din bătăile buclei de ralanti. Nu există o înregistrare a motorului la aceste turații.
// O buclă doar accelerată de șase ori ar suna subțire. Aici bătăile își păstrează timbrul și cad mai des, ca aprinderile adevărate,
// în șapte bucle la turații apropiate; sound.js trece dintr-una în alta și le potrivește viteza.
export const IDLE = 750, TOP = 4600; // rot/min: turația buclei de ralanti și cea a puterii maxime (arhiva Mercedes-Benz, 190 D 2.5)
export const FIRES = 5, CYCLES = 24;
const RATE = 24000, SLOT = 768, SECONDS = 4;
const STEPS = [768, 576, 432, 320, 236, 172, 125]; // eșantioane între două aprinderi, pentru fiecare buclă
export const LEVELS = STEPS.map(step => RATE * 120 / FIRES / step); // rot/min
const PEAK = .7; // vârful unei bucle; două bucle vecine, suprapuse cu putere constantă, nu trec de 1

/** Numere pseudoaleatoare cu același șir la fiecare încărcare. */
const dice = seed => () => (seed = Math.imul(seed ^ seed >>> 15, 2246822519) + 0x9e3779b9 | 0, (seed >>> 0) / 2 ** 32);
const rms = x => Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length);

/** Bătaia `n` din ralanti, citită cu viteza `speed` și stinsă după `size` eșantioane. */
function grain(idle, n, speed, size) {
  const g = new Float32Array(size), rise = 48;
  for (let j = 0; j < size; j++) {
    const at = n * SLOT + j * speed, a = Math.floor(at), f = at - a;
    const fade = Math.min(1, j / rise) * Math.min(1, 2 * (1 - j / size));
    g[j] = (idle[a % idle.length] * (1 - f) + idle[(a + 1) % idle.length] * f) * Math.sin(fade * Math.PI / 2);
  }
  const mean = g.reduce((s, v) => s + v, 0) / size;
  return g.map(v => v - mean);
}
/** Bucla pentru treapta `l`, cu număr întreg de cicluri. Treapta 0 este chiar ralantiul. */
export function level(idle, l) {
  if (!l) return idle;
  const step = STEPS[l], up = l / (STEPS.length - 1), count = FIRES * Math.round(SECONDS * RATE / step / FIRES);
  const speed = 1 + .2 * up, size = Math.min(Math.floor(SLOT / speed), Math.round(step * 1.5 + 240));
  const grains = Array.from({ length: FIRES * CYCLES }, (_, n) => grain(idle, n, speed, size));
  // cu turația, aprinderile seamănă tot mai mult între ele, iar bătăile separate se leagă într-un ton; fiecare cilindru păstrează
  // puțin din sunetul lui, de unde vine mârâitul unui motor cu cinci cilindri
  const same = .2 + .3 * up, own = .25 * up, roll = dice(602 + l), out = new Float32Array(count * step);
  let last = -1;
  for (let n = 0; n < count; n++) {
    let pick;
    do pick = Math.floor(roll() * grains.length); while (pick === last);
    last = pick;
    for (let j = 0; j < size; j++) out[(n * step + j) % out.length] += grains[pick][j] * (1 - same - own) + grains[0][j] * same + grains[1 + n % FIRES][j] * own;
  }
  // motorul turat se aude mai tare; vârfurile sunt rotunjite, ca să nu trecem de PEAK
  const drive = rms(idle) * (1 + .5 * up) / rms(out);
  return out.map(v => PEAK * Math.tanh(v * drive / PEAK));
}
/** Cât se aude fiecare buclă la `rpm`: cel mult două vecine, cu putere constantă. */
export function mix(rpm) {
  const r = Math.min(LEVELS.at(-1), Math.max(LEVELS[0], rpm)), l = Math.min(LEVELS.length - 2, LEVELS.findLastIndex(v => v <= r));
  const t = Math.log(r / LEVELS[l]) / Math.log(LEVELS[l + 1] / LEVELS[l]) * Math.PI / 2;
  return LEVELS.map((_, k) => k === l ? Math.cos(t) : k === l + 1 ? Math.sin(t) : 0);
}
/** Turația după `dt` secunde de mers spre `target`; ritmul de turare este estimat. */
export function spin(rpm, target, dt) {
  const next = rpm + Math.max(-1800, Math.min(3000, (target - rpm) * 5)) * dt;
  return Math.abs(target - next) < 3 ? target : next;
}
