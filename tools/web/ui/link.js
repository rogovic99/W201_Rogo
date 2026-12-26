// Linkuri directe: #piesa=motor-om602-911/piston-1 sau o vedere întreagă. Doar text, fără model; verificat de tests/motor.mjs.
export const slug = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

/** Nume unice, în ordine: la repetare se adaugă -2, -3… */
export function slugs(names) {
  const seen = new Map(), used = new Set();
  return names.map(name => {
    const base = slug(name) || 'piesa';
    let n = seen.get(base) || 0, out;
    do out = ++n > 1 ? `${base}-${n}` : base; while (used.has(out));
    seen.set(base, n);
    used.add(out);
    return out;
  });
}

const plain = s => encodeURIComponent(s).replace(/%2F/g, '/').replace(/%2C/g, ',').replace(/%3A/g, ':');
/** {piesa: 'a/b', izolat: true, camera: [1, 2]} → "piesa=a/b&izolat&camera=1,2"; valorile goale lipsesc. */
export const encode = o => Object.entries(o).filter(([, v]) => v !== undefined && v !== null && v !== false && v !== '' && !(Array.isArray(v) && !v.length))
  .map(([k, v]) => v === true ? k : `${k}=${plain(Array.isArray(v) ? v.join(',') : String(v))}`).join('&');

export function decode(hash) {
  const out = {};
  for (const item of hash.replace(/^#/, '').split('&')) {
    const [k, ...v] = item.split('=');
    if (!k) continue;
    try { out[k] = v.length ? decodeURIComponent(v.join('=')) : true; } catch { /* text stricat: câmpul se ignoră */ }
  }
  return out;
}
/** Exact `n` numere finite sau nimic. */
export function numbers(text, n) {
  const v = typeof text === 'string' ? text.split(',').map(t => t.trim() === '' ? NaN : +t) : [];
  return v.length === n && v.every(Number.isFinite) ? v : null;
}
export const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
