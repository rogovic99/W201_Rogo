// Împarte modelul pe etape, îl comprimă pentru web (meshopt) și verifică rezultatul față de original.
//   node optimize.mjs intrare.glb folder
//   node optimize.mjs intrare.glb folder --verifica   # doar compară fișierele existente
// Scrie în folder 0.glb, 1.glb și așa mai departe (vezi etape.mjs), iar la ieșirea standard un raport JSON. Se oprește cu eroare
// dacă o piesă, un triunghi, un material sau un vârf nu mai corespunde.
import {execFile} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {dirname, join} from 'node:path';
import {promisify} from 'node:util';
import {MeshoptDecoder} from 'meshoptimizer/decoder';
import {build, pack, places, plan} from './etape.mjs';

const [input, folder, mode] = process.argv.slice(2);
const TOL = 5e-5;      // 0,05 mm, abatere maximă de poziție
const ANGLE = 0.5;     // grade, abatere maximă a normalei
const UV = 1 / 8192;   // jumătate de pixel la textura de 4096

await MeshoptDecoder.ready;

const TYPES = {5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array};
const SCALE = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535};
const WIDTH = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4};

function load(path) {
  const file = readFileSync(path), size = file.readUInt32LE(12);
  const g = JSON.parse(file.subarray(20, 20 + size)), bin = file.subarray(28 + size), views = new Map();
  const view = i => {
    if (views.has(i)) return views.get(i);
    const v = g.bufferViews[i], c = v.extensions?.EXT_meshopt_compression;
    let data;
    if (c) {
      data = new Uint8Array(c.count * c.byteStride);
      const from = c.byteOffset || 0;
      MeshoptDecoder.decodeGltfBuffer(data, c.count, c.byteStride, bin.subarray(from, from + c.byteLength), c.mode, c.filter);
    } else data = bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
    views.set(i, data);
    return data;
  };
  const read = i => {
    const a = g.accessors[i], T = TYPES[a.componentType], w = WIDTH[a.type], data = view(a.bufferView);
    const stride = g.bufferViews[a.bufferView].byteStride || w * T.BYTES_PER_ELEMENT;
    const get = {5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32'}[a.componentType];
    const d = new DataView(data.buffer, data.byteOffset + (a.byteOffset || 0)), out = new Float64Array(a.count * w);
    for (let k = 0; k < a.count; k++) for (let c = 0; c < w; c++) {
      const x = d[get](k * stride + c * T.BYTES_PER_ELEMENT, true);
      out[k * w + c] = a.normalized ? Math.max(-1, x / SCALE[a.componentType]) : x;
    }
    return out;
  };
  // piesă|material → primitive; transformarea nodului se compară separat
  const parts = new Map(), nodes = new Map();
  for (const n of g.nodes) {
    if (nodes.has(n.name)) throw Error('nume de nod repetat: ' + n.name);
    nodes.set(n.name, n);
    if (n.mesh === undefined) continue;
    for (const p of g.meshes[n.mesh].primitives) {
      const key = n.name + '|' + g.materials[p.material].name + '#' + p.material;
      if (!parts.has(key)) parts.set(key, []);
      parts.get(key).push(p);
    }
  }
  const points = key => {
    const list = parts.get(key).map(p => Object.fromEntries(
      [['index', p.indices], ...Object.entries(p.attributes)].map(([k, i]) => [k, read(i)])));
    return list;
  };
  return {g, bin, read, nodes, parts, points, size: file.length};
}

const fail = text => { throw Error(text); };
const near = (a, b, where) => {  // JSON egal, cu toleranță la numere
  if (typeof a === 'number' && typeof b === 'number') return Math.abs(a - b) < 1e-3 * Math.max(1, Math.abs(a)) || fail(`${where}: ${a} → ${b}`);
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) near(a[k], b[k], `${where}.${k}`);
    return true;
  }
  return a === b || fail(`${where}: ${JSON.stringify(a)} → ${JSON.stringify(b)}`);
};
const material = m => {
  const p = m.pbrMetallicRoughness || {};
  return {name: m.name, color: p.baseColorFactor || [1, 1, 1, 1], metal: p.metallicFactor ?? 1, rough: p.roughnessFactor ?? 1,
    emissive: m.emissiveFactor || [0, 0, 0], alpha: m.alphaMode || 'OPAQUE', cut: m.alphaMode === 'MASK' ? m.alphaCutoff ?? .5 : 0,
    two: !!m.doubleSided, coat: m.extensions?.KHR_materials_clearcoat?.clearcoatFactor ?? 0,
    coatRough: m.extensions?.KHR_materials_clearcoat?.clearcoatRoughnessFactor ?? 0,
    maps: [p.baseColorTexture, p.metallicRoughnessTexture, m.normalTexture, m.occlusionTexture, m.emissiveTexture].map(t => !!t)};
};
const place = n => ({t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1], m: n.matrix || null, e: n.extras || {}});

const A = load(input), name = k => join(folder, k + '.glb');
if (mode !== '--verifica') {
  const tool = join(dirname(createRequire(import.meta.url).resolve('gltfpack/package.json')), 'cli.js');
  const stages = plan(A);
  mkdirSync(folder, {recursive: true});
  // -vpf ține geometria pe nodul numit al piesei; -kn -km -ke -kv păstrează numele, materialele, extras și atributele
  for (let k = 0; k < stages.length; k += 3) await Promise.all(stages.slice(k, k + 3).map(async (nodes, j) => {
    const raw = join(folder, `brut-${k + j}.glb`);
    writeFileSync(raw, build(A, nodes, k + j === 0));
    await promisify(execFile)(process.execPath, [tool, '-i', raw, '-o', name(k + j), '-cc', '-vpf', '-vtf',
      '-vp', '16', '-vt', '16', '-vn', '12', '-kn', '-km', '-ke', '-kv', '-tr']);
    rmSync(raw);
  }));
  // legăturile dintre etape se scriu în fișiere, pentru codul din tools/ui.py
  const first = load(name(0)), wait = [];
  const note = (file, model, extras) => writeFileSync(file, pack({...model.g, asset: {...model.g.asset, extras}}, model.bin));
  for (let k = 1; k < stages.length; k++) {
    const stage = load(name(k)), list = places(first, stage);
    note(name(k), stage, {locuri: list});
    wait.push(...list.map(e => e.slice(2)));
  }
  note(name(0), first, {asteapta: wait});
}
const files = [];
while (existsSync(name(files.length))) files.push(load(name(files.length)));
const B = files[0], home = new Map();  // etapa în care se află forma fiecărui nod
files.forEach((f, k) => { for (const n of f.g.nodes) if (n.mesh !== undefined) home.set(n.name, k); });
const waiting = new Set((B.g.asset.extras?.asteapta || []).map(([m]) => m));
for (const n of B.g.nodes) if (n.mesh !== undefined && waiting.has(n.mesh) !== home.get(n.name) > 0) fail('etapă greșită pentru ' + n.name);
if (A.nodes.size !== B.nodes.size) fail(`noduri ${A.nodes.size} → ${B.nodes.size}`);
for (const [name, n] of A.nodes) {
  const other = B.nodes.get(name) || fail('lipsește nodul ' + name);
  if ((n.mesh === undefined) !== (other.mesh === undefined)) fail('geometria a părăsit nodul ' + name);
  near(place(n), place(other), name);
}
near(A.g.materials.map(material), B.g.materials.map(material), 'materiale');
near((A.g.images || []).map(i => i.uri), (B.g.images || []).map(i => i.uri), 'texturi');
if (A.parts.size !== B.parts.size) fail(`perechi piesă–material ${A.parts.size} → ${B.parts.size}`);

const cell = (x, y, z) => (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) >>> 0;
const same = key => key.slice(0, key.lastIndexOf('#'));  // numerotarea materialelor diferă între etape; numele sunt unice
const shapes = files.map(f => new Map([...f.parts.keys()].map(k => [same(k), k])));
let triangles = 0, vertices = 0, worst = 0, angle = 0, uv = 0, color = 0;
for (const key of A.parts.keys()) {
  if (!B.parts.has(key)) fail('lipsește ' + key);
  const k = home.get(key.split('|')[0]), at = files[k];
  const a = A.points(key), b = at.points(shapes[k].get(same(key)) || fail('lipsește forma ' + key)), sum = list => list.reduce((s, p) => s + p.index.length / 3, 0);
  if (sum(a) !== sum(b)) fail(`${key}: ${sum(a)} → ${sum(b)} triunghiuri`);
  triangles += sum(b);
  // tabel spațial cu vârfurile noi
  const total = b.reduce((s, p) => s + p.POSITION.length / 3, 0), mask = 2 ** Math.ceil(Math.log2(total + 1)) * 2 - 1;
  const head = new Int32Array(mask + 1).fill(-1), next = new Int32Array(total), prim = new Int32Array(total), local = new Int32Array(total);
  let id = 0;
  b.forEach((p, k) => { for (let i = 0; i < p.POSITION.length / 3; i++, id++) {
    const h = cell(Math.floor(p.POSITION[i * 3] / TOL), Math.floor(p.POSITION[i * 3 + 1] / TOL), Math.floor(p.POSITION[i * 3 + 2] / TOL)) & mask;
    prim[id] = k; local[id] = i; next[id] = head[h]; head[h] = id;
  }});
  for (const p of a) {
    const used = new Uint8Array(p.POSITION.length / 3);
    for (const i of p.index) {
      if (used[i]) continue;
      used[i] = 1; vertices++;
      const P = [p.POSITION[i * 3], p.POSITION[i * 3 + 1], p.POSITION[i * 3 + 2]], C = P.map(x => Math.floor(x / TOL));
      let best = Infinity, found = null;
      for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) for (let z = -1; z < 2; z++)
        for (let e = head[cell(C[0] + x, C[1] + y, C[2] + z) & mask]; e >= 0; e = next[e]) {
          const q = b[prim[e]], j = local[e];
          const dx = q.POSITION[j * 3] - P[0], dy = q.POSITION[j * 3 + 1] - P[1], dz = q.POSITION[j * 3 + 2] - P[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz);
          if (d > TOL) continue;
          let turn = 0, du = 0, dc = 0;
          if (p.NORMAL) {
            const N = p.NORMAL, M = q.NORMAL, a = i * 3, b = j * 3;
            const u = Math.sqrt(N[a] ** 2 + N[a + 1] ** 2 + N[a + 2] ** 2), v = Math.sqrt(M[b] ** 2 + M[b + 1] ** 2 + M[b + 2] ** 2);
            if (u * v > 0) turn = 2 * Math.asin(Math.min(1, Math.sqrt((N[a] / u - M[b] / v) ** 2 + (N[a + 1] / u - M[b + 1] / v) ** 2 + (N[a + 2] / u - M[b + 2] / v) ** 2) / 2)) * 180 / Math.PI;
          }
          for (const t of ['TEXCOORD_0', 'TEXCOORD_1']) if (p[t]) for (let c = 0; c < 2; c++) du = Math.max(du, Math.abs(p[t][i * 2 + c] - q[t][j * 2 + c]));
          if (p.COLOR_0) { const w = p.COLOR_0.length / (p.POSITION.length / 3), w2 = q.COLOR_0.length / (q.POSITION.length / 3);
            for (let c = 0; c < 3; c++) dc = Math.max(dc, Math.abs(p.COLOR_0[i * w + c] - q.COLOR_0[j * w2 + c])); }
          const score = d / TOL + turn / ANGLE + du / UV + dc * 128;
          if (score < best) { best = score; found = [d, turn, du, dc]; }
        }
      if (!found) fail(`${key}: un vârf s-a mutat cu peste ${TOL * 1000} mm`);
      worst = Math.max(worst, found[0]); angle = Math.max(angle, found[1]); uv = Math.max(uv, found[2]); color = Math.max(color, found[3]);
    }
  }
}
const report = {noduri: B.nodes.size, piese: [...B.nodes.values()].filter(n => n.mesh !== undefined).length, triunghiuri: triangles,
  varfuri: vertices, abatere_mm: +(worst * 1000).toFixed(4), normala_grade: +angle.toFixed(3), uv: +uv.toFixed(6), culoare: +color.toFixed(4),
  inainte: A.size, dupa: files.map(f => f.size)};
console.log(JSON.stringify(report));
if (angle > ANGLE) fail(`normale abătute cu ${angle.toFixed(2)}°`);
if (uv > UV) fail(`coordonate de textură abătute cu ${uv}`);
if (color > 1 / 128) fail(`culori abătute cu ${color}`);
