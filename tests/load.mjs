// Verifică tools/web/load.js cu o rețea simulată: tăcere, fișier tăiat, cădere și reluare, versiune înlocuită.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';

const swap = (s, a, b) => { assert.equal(s.split(a).length, 2, a); return s.replace(a, b); };
let code = readFileSync(new URL('../tools/web/load.js', import.meta.url), 'utf8');
code = swap(code, 'STALL = 20000', 'STALL = 60');
code = swap(code, 'WAIT = [1000, 2000, 4000, 8000, 8000]', 'WAIT = [1, 1, 1, 1, 1]');
code = swap(code, 'START = 60000', 'START = 1');

const glb = new Uint8Array(50000).map((_, i) => i * i >> 3), packed = deflateSync(glb), third = Math.ceil(packed.length / 3);
const server = Object.fromEntries([0, 1, 2].map(i => [`model/${i}.bin`, packed.subarray(i * third, (i + 1) * third)]));
server['model/a.jpg'] = new Uint8Array(700);
const list = names => names.map(n => [n, server[n].length]);

// `net(nume, încercarea)` întoarce: undefined = bine, 'tace', 'taiat', 'cade' sau un cod HTTP
async function run(net, { onButton, slow = 0 } = {}) {
  const asked = {}, seen = [], element = () => ({ textContent: '' });
  const classes = new Set(), failed = [];
  const box = { ...element(), isConnected: true,
    classList: { add: c => classes.add(c), remove: c => classes.delete(c), contains: c => classes.has(c) },
    replaceChildren(...list) {
      const button = list.find(e => e.onclick);
      seen.push(list[0].textContent);
      if (button) setTimeout(() => { onButton(button, asked); button.onclick(); });
    } };
  const window = { __w201fail: e => failed.push(e) };
  const document = { getElementById: () => box, createElement: element };
  let reloaded = 0;
  const location = { reload: () => reloaded++ };
  const fetch = async (name, { signal }) => {
    const what = net(name, asked[name] = (asked[name] || 0) + 1), raw = server[name];
    if (what === 'cade') throw TypeError('rețea');
    if (typeof what === 'number') return { ok: false, status: what };
    const body = new ReadableStream({ async start(c) {
      signal.addEventListener('abort', () => c.error(signal.reason));
      const step = Math.ceil(raw.length / 5);
      for (let i = 0; i < raw.length; i += step) {
        if (what && i) { if (what === 'taiat') c.close(); return; }
        if (slow) await new Promise(r => setTimeout(r, slow));
        c.enqueue(raw.subarray(i, i + step));
      }
      c.close();
    } });
    return { ok: true, status: 200, body };
  };
  new Function('window', 'document', 'location', 'fetch', 'requestAnimationFrame', code)(window, document, location, fetch, f => setTimeout(f));
  const data = { model: list(['model/0.bin', 'model/1.bin', 'model/2.bin']), imgs: list(['model/a.jpg']) };
  const done = window.__w201load(data);
  return { done, data, asked, seen, failed, reloads: () => reloaded };
}
const same = async r => assert.deepEqual(new Uint8Array(await r.done), glb);

let r = await run(() => {});
await same(r);
assert.ok(Object.values(r.asked).every(n => n === 1));
assert.match(r.data.imgs[0], /^blob:/);

// fiecare cincime vine sub limita de tăcere, dar totul durează mai mult decât ea: nu este o eroare
r = await run(() => {}, { slow: 40 });
await same(r);
assert.ok(Object.values(r.asked).every(n => n === 1), 'o descărcare lentă nu trebuie oprită');

for (const kind of ['tace', 'taiat', 'cade', 503]) {
  r = await run((name, k) => name === 'model/1.bin' && k < 3 ? kind : undefined);
  await same(r);
  assert.deepEqual([r.asked['model/0.bin'], r.asked['model/1.bin']], [1, 3], `${kind}: se cere din nou numai bucata pierdută`);
}

// rețea căzută de tot, apoi butonul: ce s-a descărcat se păstrează
let up = false, label;
r = await run(name => name === 'model/2.bin' && !up ? 'cade' : undefined, { onButton: b => { label = b.textContent; up = true; } });
await same(r);
assert.equal(label, 'Încearcă din nou');
assert.deepEqual([r.asked['model/0.bin'], r.asked['model/2.bin']], [1, 7]);

// altă versiune publicată între timp
r = await run(name => name === 'model/0.bin' ? 404 : undefined, { onButton: b => { label = b.textContent; } });
await new Promise(ok => setTimeout(ok, 50));
assert.deepEqual([label, r.reloads(), r.asked['model/0.bin']], ['Reîncarcă pagina', 1, 1]);
console.log('încărcare OK • lentă, tăcută, tăiată, căzută și reluată, versiune înlocuită');
