// Reduce triunghiurile unui grup de materiale pentru tools/iphone.py. Citește și scrie blocuri binare simple.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const { MeshoptSimplifier: S } = createRequire(new URL('./web/package.json', import.meta.url))('meshoptimizer');
await S.ready;
const [dir, error] = process.argv.slice(2);
const list = JSON.parse(readFileSync(`${dir}/lista.json`));
const out = [];
for (const { name, vertices, indices } of list) {
  const read = (key, Type) => { const b = readFileSync(`${dir}/${name}.${key}`); return new Type(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
  const pos = read('v', Float32Array), attr = read('a', Float32Array), idx = read('f', Uint32Array);
  if (pos.length !== vertices * 3 || idx.length !== indices) throw new Error(name);
  // normalele și UV-ul intră în eroare, ca muchiile și texturile să rămână la locul lor; abaterea este în metri
  const [result, e] = S.simplifyWithAttributes(idx, pos, 3, attr, 5, [.0015, .0015, .0015, .001, .001], null, 0, Number(error), ['ErrorAbsolute']);
  writeFileSync(`${dir}/${name}.r`, new Uint8Array(result.buffer, result.byteOffset, result.byteLength));
  out.push({ name, before: indices / 3, after: result.length / 3, error: e });
}
writeFileSync(`${dir}/rezultat.json`, JSON.stringify(out));
