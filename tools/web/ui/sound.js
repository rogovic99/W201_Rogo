// Sunetul motorului. Bucla din ralanti.wav, scrisă de tools/sunet.py, are 24 de cicluri a câte cinci aprinderi, la 750 rot/min.
// La ralanti se aude bucla întreagă; la mișcarea lentă, fiecare aprindere aude câte o bătaie tăiată din ea.
import wav from './ralanti.wav';

export const IDLE = 750; // rot/min, turația buclei
const FIRES = 5, CYCLES = 24;
export const sound = { on: false, can: typeof AudioContext === 'function' };
let ctx, out, buffer, loop = null;

function setup() {
  ctx = new AudioContext();
  out = ctx.createGain();
  out.connect(ctx.destination);
  // antetul WAV scris de tools/sunet.py are 44 de octeți; decodarea aici păstrează lungimea exactă a buclei
  const pcm = new Int16Array(wav.slice(44).buffer), rate = new DataView(wav.buffer, wav.byteOffset).getUint32(24, true);
  buffer = ctx.createBuffer(1, pcm.length, rate);
  buffer.getChannelData(0).set(Float32Array.from(pcm, v => v / 32768));
}
/** Se cheamă dintr-o apăsare, altfel browserul ține sunetul oprit. */
export function toggle(on) {
  if (on && !ctx) setup();
  sound.on = on;
  if (on) ctx.resume();
  else quiet();
}
/** O bătaie pentru aprinderea cu numărul `n` în ordinea 1-2-4-5-3. */
export function knock(n) {
  if (!sound.on) return;
  const slot = buffer.duration / FIRES / CYCLES, t = ctx.currentTime, src = ctx.createBufferSource(), g = ctx.createGain();
  src.buffer = buffer;
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(1, t + .002);
  g.gain.setTargetAtTime(0, t + .024, .014); // se stinge înainte de aprinderea următoare din înregistrare
  src.connect(g).connect(out);
  src.start(t, (Math.floor(Math.random() * (CYCLES - 1)) * FIRES + n) * slot, .1);
}
/** Pornește bucla de la partea `at` (0…1) a unui ciclu, ca bătăile să cadă pe aprinderi. */
export function hum(at) {
  if (!sound.on || loop) return;
  const src = ctx.createBufferSource(), g = ctx.createGain(), t = ctx.currentTime;
  src.buffer = buffer;
  src.loop = true;
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(1, t + .08);
  src.connect(g).connect(out);
  src.start(t, at * buffer.duration / CYCLES);
  loop = { src, g };
}
export function quiet() {
  if (!loop) return;
  const { src, g } = loop, t = ctx.currentTime;
  loop = null;
  g.gain.cancelScheduledValues(t);
  g.gain.setTargetAtTime(0, t, .03);
  src.stop(t + .25);
}
