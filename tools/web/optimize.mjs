// Comprimă modelul pentru web (meshopt) și verifică rezultatul față de original.
//   node optimize.mjs intrare.glb ieșire.glb
//   node optimize.mjs intrare.glb ieșire.glb --verifica   # doar compară fișierele existente
// Scrie un raport JSON la ieșirea standard. Se oprește cu eroare dacă o piesă,
// un triunghi, un material sau un vârf nu mai corespunde.
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {dirname, join} from 'node:path';
import {MeshoptDecoder} from 'meshoptimizer/decoder';

const [input, output, mode] = process.argv.slice(2);
const TOL = 5e-5;      // 0,05 mm, abatere maximă de poziție
const ANGLE = 0.5;     // grade, abatere maximă a normalei
const UV = 1 / 8192;   // jumătate de pixel la textura de 4096

const pack = join(dirname(createRequire(import.meta.url).resolve('gltfpack/package.json')), 'cli.js');
// -vpf ține geometria pe nodul numit al piesei; -kn -km -ke -kv păstrează numele, materialele, extras și atributele
if (mode !== '--verifica') execFileSync(process.execPath, [pack, '-i', input, '-o', output, '-cc', '-vpf', '-vtf',
  '-vp', '16', '-vt', '16', '-vn', '12', '-kn', '-km', '-ke', '-kv', '-tr'], {stdio: ['ignore', 'ignore', 'inherit']});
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
  return {g, nodes, parts, points, size: file.length};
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

const A = load(input), B = load(output);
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
let triangles = 0, vertices = 0, worst = 0, angle = 0, uv = 0, color = 0;
for (const key of A.parts.keys()) {
  if (!B.parts.has(key)) fail('lipsește ' + key);
  const a = A.points(key), b = B.points(key), sum = list => list.reduce((s, p) => s + p.index.length / 3, 0);
  if (sum(a) !== sum(b)) fail(`${key}: ${sum(a)} → ${sum(b)} triunghiuri`);
  triangles += sum(b);
  // tabel spațial cu vârfurile noi
  const total = b.reduce((s, p) => s + p.POSITION.length / 3, 0), mask = 2 ** Math.ceil(Math.log2(total + 1)) * 2 - 1;
  const head = new Int32Array(mask + 1).fill(-1), next = new Int32Array(total), prim = new Int32Array(total), local = new Int32Array(total);
  let id = 0;
  b.forEach((p, k) => { for (let i = 0; i < p.POSITION.length / 3; i++, id++) {
    const h = cell(...[0, 1, 2].map(c => Math.floor(p.POSITION[i * 3 + c] / TOL))) & mask;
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
          const d = Math.hypot(q.POSITION[j * 3] - P[0], q.POSITION[j * 3 + 1] - P[1], q.POSITION[j * 3 + 2] - P[2]);
          if (d > TOL) continue;
          let turn = 0, du = 0, dc = 0;
          if (p.NORMAL) {
            const u = p.NORMAL.subarray(i * 3, i * 3 + 3), v = q.NORMAL.subarray(j * 3, j * 3 + 3), l = Math.hypot(...u) * Math.hypot(...v);
            if (l > 0) turn = 2 * Math.asin(Math.min(1, Math.hypot(...[0, 1, 2].map(c => u[c] / Math.hypot(...u) - v[c] / Math.hypot(...v))) / 2)) * 180 / Math.PI;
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
  inainte: A.size, dupa: B.size};
console.log(JSON.stringify(report));
if (angle > ANGLE) fail(`normale abătute cu ${angle.toFixed(2)}°`);
if (uv > UV) fail(`coordonate de textură abătute cu ${uv}`);
if (color > 1 / 128) fail(`culori abătute cu ${color}`);
