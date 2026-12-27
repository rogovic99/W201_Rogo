// Turațiile motorului și trecerea dintr-o buclă în alta. Prima buclă este ralanti.wav, celelalte sunt în turatii.wav, una după alta,
// scoase de tools/turatii.py din turările reale ale unui 190 D.
export const IDLE = 750, TOP = 4600; // rot/min: turația buclei de ralanti și cea a puterii maxime (arhiva Mercedes-Benz, 190 D 2.5)
export const FIRES = 5, CYCLES = 24;
export const RATE = 24000;
export const STEPS = [768, 576, 432, 320, 250, 172, 125]; // eșantioane între două aprinderi, pentru fiecare buclă
export const COUNTS = [FIRES * CYCLES, 248, 332, 448, 576, 836, 1152]; // aprinderi în fiecare buclă
export const LEVELS = STEPS.map(step => RATE * 120 / FIRES / step); // rot/min

/** Buclele, tăiate din cele două înregistrări. */
export function split(idle, revs) {
  let at = 0;
  return STEPS.map((step, l) => l ? revs.subarray(at, at += step * COUNTS[l]) : idle);
}
/** Cât se aude fiecare buclă la `rpm`: cel mult două vecine. */
export function mix(rpm) {
  const r = Math.min(LEVELS.at(-1), Math.max(LEVELS[0], rpm)), l = Math.min(LEVELS.length - 2, LEVELS.findLastIndex(v => v <= r));
  const t = Math.log(r / LEVELS[l]) / Math.log(LEVELS[l + 1] / LEVELS[l]) * Math.PI / 2;
  // între putere constantă (1) și amplitudine constantă (2): bubuitul celor două bucle este aliniat, zgomotul nu
  return LEVELS.map((_, k) => k === l ? Math.cos(t) ** 1.4 : k === l + 1 ? Math.sin(t) ** 1.4 : 0);
}
/** Turația după `dt` secunde de mers spre `target`; ritmul de turare este estimat. */
export function spin(rpm, target, dt) {
  const next = rpm + Math.max(-1800, Math.min(3000, (target - rpm) * 5)) * dt;
  return Math.abs(target - next) < 3 ? target : next;
}
