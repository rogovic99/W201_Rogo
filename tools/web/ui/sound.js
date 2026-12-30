// Sunetul motorului. Bucla din ralanti.wav, scrisă de tools/sunet.py, are 24 de cicluri a câte cinci aprinderi, la 750 rot/min.
// La ralanti se aude bucla întreagă, peste el buclele din turatii.wav, din turări reale; la mișcarea lentă, fiecare aprindere aude câte o bătaie tăiată din ea.
import idleURL from './ralanti.wav';
import revsURL from './turatii.wav';
import { CYCLES, FIRES, LEVELS, mix, split } from './revs.js';

export const sound = { on: false, failed() {}, cabin: true, can: typeof AudioContext === 'function' };
let ctx, out, melt, inside, outside, buffer, levels, loading, loop = null;
// în habitaclu, cu cât motorul e mai turat, cu atât bătăile se topesc într-un sunet neted (proprietarul, despre mașina lui); cotele sunt estimate
const smooth = rpm => Math.max(600, 5000 * (750 / Math.max(750, rpm)) ** 1.3);
const LOAD = 1.3; // cât se aude mai tare motorul cât urcă în turație; estimat

function setup() {
  ctx = new AudioContext();
  out = ctx.createGain();
  out.gain.value = 1 / LOAD;
  inside = ctx.createGain();
  outside = ctx.createGain();
  inside.gain.value = +sound.cabin;
  outside.gain.value = +!sound.cabin;
  out.connect(outside).connect(ctx.destination);
  cabin(out).connect(inside).connect(ctx.destination);
}
/** Buclele se aduc la prima pornire a sunetului; dacă nu se poate, la următoarea apăsare se încearcă din nou. */
async function load() {
  const [wav, revs] = await Promise.all([idleURL, revsURL].map(async url => {
    const r = await fetch(url);
    if (!r.ok) throw Error('sunet: ' + r.status);
    return new Uint8Array(await r.arrayBuffer());
  }));
  // antetul WAV scris de tools/sunet.py are 44 de octeți; decodarea aici păstrează lungimea exactă a buclei
  const pcm = f => Float32Array.from(new Int16Array(f.slice(44).buffer), v => v / 32768), rate = new DataView(wav.buffer).getUint32(24, true);
  levels = split(pcm(wav), pcm(revs)).map(data => {
    const b = ctx.createBuffer(1, data.length, rate);
    b.getChannelData(0).set(data);
    return b;
  });
  buffer = levels[0];
}
/**
 * Drumul din compartimentul motor până în habitaclu. Curba urmează diferența măsurată, pe treimi de octavă, între 190 D de afară și
 * trei mașini înregistrate din interior la ralanti (Freesound 437457, 241720 și 89948).
 * Peretele oprește pocnetele, iar huruitul trece.
 */
function cabin(input) {
  let node = input;
  for (const [type, frequency, gain] of [['highpass', 28], ['lowshelf', 80, 8], ['highshelf', 320, -9], ['highshelf', 900, -15], ['lowpass', 5000]]) {
    const f = ctx.createBiquadFilter();
    f.type = type; f.frequency.value = frequency; f.gain.value = gain || 0; f.Q.value = type === 'highpass' ? 0 : -3;
    node = node.connect(f);
    if (type === 'lowpass') melt = f;
  }
  // reflexii scurte, altele în fiecare ureche: sunetul vine din jur, nu dintr-un punct
  const n = Math.round(ctx.sampleRate * .09), ir = ctx.createBuffer(2, n, ctx.sampleRate), room = ctx.createConvolver(), sum = ctx.createGain();
  let seed = 602; // aceleași reflexii la fiecare încărcare
  const noise = () => (seed = Math.imul(seed, 1664525) + 1013904223 | 0) / 2 ** 31;
  for (const c of [0, 1]) {
    const d = ir.getChannelData(c);
    for (let j = 0; j < n; j++) d[j] = noise() * Math.exp(-j / (ctx.sampleRate * .016));
  }
  room.buffer = ir;
  const wet = ctx.createGain();
  wet.gain.value = .5;
  sum.gain.value = .45; // în habitaclu este mult mai liniște decât lângă motor; cât anume este estimat
  node.connect(sum);
  node.connect(room).connect(wet).connect(sum);
  return sum;
}
/** Se aude din habitaclu sau de lângă motor. */
export function listen(v) {
  sound.cabin = v;
  if (!ctx) return;
  inside.gain.setTargetAtTime(+v, ctx.currentTime, .05);
  outside.gain.setTargetAtTime(+!v, ctx.currentTime, .05);
}
/** Se cheamă dintr-o apăsare, altfel browserul ține sunetul oprit. */
export function toggle(on) {
  if (on && !ctx) setup();
  sound.on = on;
  if (on) {
    ctx.resume();
    loading ||= load().catch(e => { console.warn(e); loading = null; if (sound.on) { sound.on = false; sound.failed(); } });
  }
  else quiet();
}
/** O bătaie pentru aprinderea cu numărul `n` în ordinea 1-2-4-5-3. */
export function knock(n) {
  if (!sound.on || !levels) return;
  const slot = buffer.duration / FIRES / CYCLES, t = ctx.currentTime, src = ctx.createBufferSource(), g = ctx.createGain();
  src.buffer = buffer;
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(1, t + .002);
  g.gain.setTargetAtTime(0, t + .024, .014); // se stinge înainte de aprinderea următoare din înregistrare
  src.connect(g).connect(out);
  src.start(t, (Math.floor(Math.random() * (CYCLES - 1)) * FIRES + n) * slot, .1);
}
/** Sunetul continuu la `rpm`, de la ralanti în sus; `pull` cât motorul urcă în turație. Pornește de la partea `at` (0…1) a unui ciclu, ca bătăile să cadă pe aprinderi. */
export function hum(at, rpm, pull) {
  if (!sound.on || !levels) return;
  const t = ctx.currentTime;
  if (loop && loop.pull !== pull) { loop.pull = pull; loop.load.gain.setTargetAtTime(pull ? LOAD : 1, t, .12); }
  if (loop?.rpm === rpm) return;
  const gains = mix(rpm), fresh = !loop;
  if (fresh) {
    const g = ctx.createGain(), load = ctx.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(1, t + .08);
    g.connect(load).connect(out);
    // toate buclele merg împreună, în același punct al ciclului; se schimbă numai cât se aude fiecare
    loop = { g, load, pull: false, layers: levels.map((buffer, l) => {
      const src = ctx.createBufferSource(), gain = ctx.createGain();
      src.buffer = buffer;
      src.loop = true;
      src.connect(gain).connect(g);
      src.start(t, at * 120 / LEVELS[l]);
      return { src, gain };
    }) };
  }
  loop.rpm = rpm;
  melt.frequency.setTargetAtTime(smooth(rpm), t, .05);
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
  melt.frequency.setTargetAtTime(smooth(0), t + .25, .02);
  g.gain.cancelScheduledValues(t);
  g.gain.setTargetAtTime(0, t, .03);
  for (const { src } of layers) src.stop(t + .25);
}
