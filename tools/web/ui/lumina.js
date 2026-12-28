// Lumina din față a studioului, numai în Fotorealist (punctul 46 din docs/GRESELI.md).
// Pentru scoatere: șterge fișierul și rândurile cu frontLight și MutationObserver din viewer.js.
const AIM = [-Math.cos(.22), Math.sin(.22)]; // spre botul mașinii (−X), cu 12,6° deasupra orizontului
const EDGE = [.82, .92]; // cosinusul unghiului față de axă: marginea și miezul petei de lumină
const POWER = 3; // aceeași unitate ca harta studioului, a cărei medie este aproape 1

const read16 = x => { const e = x >> 10 & 31, m = x & 1023; return e ? 2 ** (e - 15) * (1 + m / 1024) : 2 ** -14 * m / 1024; };
function write16(x) {
  const e = Math.floor(Math.log2(x));
  if (!(e >= -14)) return Math.round(Math.max(0, x) * 2 ** 24);
  return e > 15 ? 31743 : Math.min(31743, (e + 15 << 10) + Math.round((x / 2 ** e - 1) * 1024));
}

/** Aceeași hartă de lumină (jumătăți de float, dreptunghiulară), cu o pată largă în fața mașinii. */
export function withFront({ data, width, height }) {
  const out = data.slice();
  for (let r = 0; r < height; r++) {
    const up = ((r + .5) / height - .5) * Math.PI;
    for (let c = 0; c < width; c++) {
      const x = Math.cos(up) * Math.cos(((c + .5) / width - .5) * 2 * Math.PI);
      const t = Math.min(1, Math.max(0, (x * AIM[0] + Math.sin(up) * AIM[1] - EDGE[0]) / (EDGE[1] - EDGE[0])));
      if (t) for (let j = (r * width + c) * 4, k = 0; k < 3; k++) out[j + k] = write16(read16(data[j + k]) + POWER * t * t * (3 - 2 * t));
    }
  }
  return out;
}

/** Pune harta cu lumina din față când pornește Fotorealist și pe cea veche când se oprește. */
export function setup(w) {
  const scene = w.gfx.sun.parent, plain = scene.environment;
  if (!w.gfx.hdri.ok || !plain?.image?.data) return () => {};
  let lit = null;
  return () => {
    const on = w.gfx.pt.on;
    if (on && !lit) {
      const { width, height } = plain.image;
      lit = new plain.constructor(withFront(plain.image), width, height, plain.format, plain.type);
      for (const k of ['mapping', 'colorSpace', 'minFilter', 'magFilter', 'generateMipmaps', 'wrapS']) lit[k] = plain[k];
      lit.needsUpdate = true;
    }
    const next = on ? lit : plain;
    if (scene.environment === next) return;
    scene.environment = next;
    w.gfx.pt.tracer?.updateEnvironment();
    w.gfx.invalidate(2);
  };
}
