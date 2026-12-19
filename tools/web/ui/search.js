// Index de căutare: ansambluri, componente, coduri OEM, poziții și subgrupe EPC.
import { catalog, has3D, parts } from './viewer.js';

export const norm = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const squeeze = s => norm(s).replace(/[\s./-]/g, '');

let index;
function make() {
  const items = [], rows = [], groups = [];
  parts().forEach((p, i) => {
    items.push({ kind: 'part', i, label: p.name, note: p.group, n: norm(p.name), x: norm(p.group) });
    p.subs.forEach((s, k) => {
      if (s.whole || s.name === p.name) return;
      items.push({ kind: 'sub', i, k, label: s.name, note: p.name, n: norm(s.name), x: norm(p.name) });
    });
  });
  for (const c of catalog) {
    groups.push({ kind: 'group', id: c.id, label: c.title.slice(4), note: c.id, n: norm(c.title), x: norm(c.id + ' ' + c.group) });
    const seen = new Set();
    for (const [pos, code, name, note] of c.rows) {
      const key = pos + code;
      if (!code || /YYYY/.test(code) || seen.has(key)) continue; // TYYYY… ține loc de cod lipsă
      seen.add(key);
      rows.push({
        kind: 'code', id: c.id, pos, label: code, note: `${name} · ${c.id} poz. ${pos}`,
        d3: !!has3D(c.id + ':' + pos), c: squeeze(code), n: norm(name), x: norm(note),
      });
    }
  }
  index = { items, rows, groups };
}

// 0 începe cu textul căutat, 4 se potrivește doar prin ansamblu sau grupă, 9 deloc
function score(e, words, q) {
  if (!words.every(t => e.n.includes(t) || e.x.includes(t))) return 9;
  if (e.n.startsWith(q)) return 0;
  if (words.every(t => e.n.startsWith(t) || e.n.includes(' ' + t))) return 1;
  if (words.every(t => e.n.includes(t))) return 2;
  return words.some(t => e.n.includes(t)) ? 3 : 4;
}
function best(list, words, q, max) {
  const hit = list.map(e => [score(e, words, q), e]).filter(h => h[0] < 9).sort((a, b) => a[0] - b[0]);
  return { total: hit.length, items: hit.slice(0, max).map(h => h[1]) };
}

/** Rezultatele pe grupe: [{label, total, items}]. */
export function search(text) {
  const q = norm(text).trim();
  if (q.length < 2) return [];
  if (!index) make();
  const words = q.split(/\s+/), code = squeeze(q), out = [];
  const add = (label, { total, items }) => items.length && out.push({ label, total, items });
  const coded = /\d{3}/.test(code) && code.length >= 4
    ? index.rows.filter(r => r.c.includes(code)).sort((a, b) => b.d3 - a.d3) : [];
  add('Coduri OEM', { total: coded.length, items: coded.slice(0, 8) });
  add('Ansambluri', best(index.items.filter(e => e.kind === 'part'), words, q, 6));
  add('Componente', best(index.items.filter(e => e.kind === 'sub'), words, q, 12));
  add('Subgrupe EPC', best(index.groups, words, q, 4));
  if (!coded.length && q.length > 2) add('Poziții în planșe', best(index.rows, words, q, 6));
  return out;
}
