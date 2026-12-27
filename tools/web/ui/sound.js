// Sunetul motorului. Bucla din ralanti.wav, scrisă de tools/sunet.py, are 24 de cicluri a câte cinci aprinderi, la 750 rot/min.
// La ralanti se aude bucla întreagă, peste el buclele din revs.js, făcute din aceleași bătăi; la mișcarea lentă, fiecare aprindere aude câte o bătaie tăiată din ea.
import wav from './ralanti.wav';
import { CYCLES, FIRES, level, LEVELS, mix } from './revs.js';

export const sound = { on: false, can: typeof AudioContext === 'function' };
let ctx, out, buffer, levels, loop = null;

function setup() {
  ctx = new AudioContext();
  out = ctx.createGain();
  out.connect(ctx.destination);
  // antetul WAV scris de tools/sunet.py are 44 de octeți; decodarea aici păstrează lungimea exactă a buclei
  const pcm = new Int16Array(wav.slice(44).buffer), rate = new DataView(wav.buffer, wav.byteOffset).getUint32(24, true);
  const idle = Float32Array.from(pcm, v => v / 32768);
  levels = LEVELS.map((_, l) => {
    const data = level(idle, l), b = ctx.createBuffer(1, data.length, rate);
    b.getChannelData(0).set(data);
    return b;
  });
  buffer = levels[0];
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
/** Sunetul continuu la `rpm`, de la ralanti în sus. Pornește de la partea `at` (0…1) a unui ciclu, ca bătăile să cadă pe aprinderi. */
export function hum(at, rpm) {
  if (!sound.on || loop?.rpm === rpm) return;
  const t = ctx.currentTime, gains = mix(rpm), fresh = !loop;
  if (fresh) {
    const g = ctx.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(1, t + .08);
    g.connect(out);
    // toate buclele merg împreună, în același punct al ciclului; se schimbă numai cât se aude fiecare
    loop = { g, layers: levels.map((buffer, l) => {
      const src = ctx.createBufferSource(), gain = ctx.createGain();
      src.buffer = buffer;
      src.loop = true;
      src.connect(gain).connect(g);
      src.start(t, at * 120 / LEVELS[l]);
      return { src, gain };
    }) };
  }
  loop.rpm = rpm;
  loop.layers.forEach(({ src, gain }, l) => {
    for (const [param, v] of [[src.playbackRate, rpm / LEVELS[l]], [gain.gain, gains[l]]]) {
      if (fresh) param.setValueAtTime(v, t); else param.setTargetAtTime(v, t, .02);
    }
  });
}
export function quiet() {
  if (!loop) return;
  const { layers, g } = loop, t = ctx.currentTime;
  loop = null;
  g.gain.cancelScheduledValues(t);
  g.gain.setTargetAtTime(0, t, .03);
  for (const { src } of layers) src.stop(t + .25);
}
