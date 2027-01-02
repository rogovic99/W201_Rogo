// Împarte modelul pe etape, ca mașina să apară înainte să se descarce tot.
// Prima etapă are toate nodurile și materialele, dar numai formele care se văd din afară, direct sau prin geamuri.
// Celelalte piese au acolo câteva triunghiuri care le păstrează exact gabaritul; forma lor vine în etapele următoare.
const COVER = .998;  // cât din imaginea mașinii trebuie să acopere prima etapă
const CHUNK = .12;   // cât din model intră într-o etapă următoare; bucățile mici nu opresc pagina din mișcare
const SIZE = 520, SCALE = 100;  // imaginea de probă: 1 pixel = 1 cm
const ORDER = ['Motor și răcire', 'Compartiment motor', 'Interior'];  // după ce se zărește, în ordinea în care se caută

const unit = v => v.map(x => x / Math.hypot(...v));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** Piesele în reperul mașinii. Modelul nu are noduri rotite sau scalate. */
function pieces({g, read}) {
  const parent = new Map(), out = [];
  g.nodes.forEach((n, i) => (n.children || []).forEach(c => parent.set(c, i)));
  g.nodes.forEach((n, i) => {
    if (n.mesh === undefined) return;
    let at = [0, 0, 0], group = '';
    for (let k = i; k !== undefined; k = parent.get(k)) {
      const e = g.nodes[k];
      if (e.rotation || e.scale || e.matrix) throw Error('nod rotit sau scalat: ' + e.name);
      if (e.translation) at = at.map((x, c) => x + e.translation[c]);
      group ||= e.extras?.grupa || '';
    }
    let cost = 0;
    const shapes = g.meshes[n.mesh].primitives.map(p => {
      const pos = Float32Array.from(read(p.attributes.POSITION)), index = Uint32Array.from(read(p.indices));
      for (let k = 0; k < pos.length; k++) pos[k] += at[k % 3];
      cost += pos.length * 2 + index.length * .4;  // octeți comprimați, aproximativ
      return {pos, index, clear: g.materials[p.material].alphaMode === 'BLEND'};
    });
    out.push({i, group, cost, shapes, seen: 0});
  });
  return out;
}

/** Numără pixelii în care se vede fiecare piesă, de jur împrejur. Piesele transparente nu acoperă nimic. */
function look(list) {
  const depth = new Float32Array(SIZE * SIZE), owner = new Int32Array(SIZE * SIZE), dirs = [[-1.08, .32, 1.18]];
  for (const up of [.1, .45]) for (let k = 0; k < 8; k++) {
    const a = (k + .25) * Math.PI / 4;
    dirs.push([Math.cos(a) * Math.cos(up), Math.sin(up), Math.sin(a) * Math.cos(up)]);
  }
  for (const d of dirs) {
    const F = unit(d), R = unit(cross([0, 1, 0], F)), U = cross(F, R);
    const draw = ({pos, index}, write) => {
      const n = pos.length / 3, X = new Float32Array(n), Y = new Float32Array(n), Z = new Float32Array(n);
      for (let j = 0; j < n; j++) {
        const x = pos[j * 3], y = pos[j * 3 + 1] - .6, z = pos[j * 3 + 2];
        X[j] = (x * R[0] + y * R[1] + z * R[2]) * SCALE + SIZE / 2;
        Y[j] = (x * U[0] + y * U[1] + z * U[2]) * SCALE + SIZE / 2;
        Z[j] = x * F[0] + y * F[1] + z * F[2];
      }
      let hits = 0;
      for (let t = 0; t < index.length; t += 3) {
        const a = index[t], b = index[t + 1], c = index[t + 2];
        const area = (X[b] - X[a]) * (Y[c] - Y[a]) - (X[c] - X[a]) * (Y[b] - Y[a]);
        if (!area) continue;
        const x0 = Math.max(0, Math.ceil(Math.min(X[a], X[b], X[c]))), x1 = Math.min(SIZE - 1, Math.floor(Math.max(X[a], X[b], X[c])));
        const y0 = Math.max(0, Math.ceil(Math.min(Y[a], Y[b], Y[c]))), y1 = Math.min(SIZE - 1, Math.floor(Math.max(Y[a], Y[b], Y[c])));
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const u = ((X[b] - x) * (Y[c] - y) - (X[c] - x) * (Y[b] - y)) / area, v = ((X[c] - x) * (Y[a] - y) - (X[a] - x) * (Y[c] - y)) / area;
          if (u < 0 || v < 0 || u + v > 1) continue;
          const z = u * Z[a] + v * Z[b] + (1 - u - v) * Z[c], o = y * SIZE + x;
          if (z <= depth[o]) continue;
          if (write < 0) hits++; else { depth[o] = z; owner[o] = write; }
        }
      }
      return hits;
    };
    depth.fill(-1e9);
    owner.fill(-1);
    list.forEach((p, k) => p.shapes.forEach(s => s.clear || draw(s, k)));
    for (const k of owner) if (k >= 0) list[k].seen++;
    for (const p of list) for (const s of p.shapes) if (s.clear) p.seen += draw(s, -1);
  }
}

/** Nodurile fiecărei etape, ca mulțimi de indici. */
export function plan(model) {
  const list = pieces(model);
  look(list);
  const total = list.reduce((s, p) => s + p.seen, 0), all = list.reduce((s, p) => s + p.cost, 0);
  list.sort((a, b) => b.seen / b.cost - a.seen / a.cost);  // ce se vede cel mai mult pentru cât cântărește
  const first = new Set(), rest = [];
  let seen = 0;
  for (const p of list) {
    if (!total || seen < COVER * total) { first.add(p.i); seen += p.seen; } else rest.push(p);
  }
  const rank = p => p.seen ? -1 : (ORDER.indexOf(p.group) + 1 || ORDER.length + 1);
  rest.sort((a, b) => rank(a) - rank(b) || a.i - b.i);
  const stages = [first];
  let cost = Infinity;
  for (const p of rest) {
    if (cost > CHUNK * all) { stages.push(new Set()); cost = 0; }
    stages.at(-1).add(p.i);
    cost += p.cost;
  }
  return stages;
}

const WIDTH = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4}, BYTES = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4};

/** Trei triunghiuri din vârfurile piesei, care îi ating toate limitele. */
function stand(pos, index) {
  const lo = [0, 0, 0].map(() => index[0]), hi = [...lo], P = j => [pos[j * 3], pos[j * 3 + 1], pos[j * 3 + 2]];
  for (const j of index) for (let c = 0; c < 3; c++) {
    if (pos[j * 3 + c] < pos[lo[c] * 3 + c]) lo[c] = j;
    if (pos[j * 3 + c] > pos[hi[c] * 3 + c]) hi[c] = j;
  }
  const out = [];
  for (let c = 0; c < 3; c++) {
    const a = P(lo[c]), [x, y, z] = P(hi[c]).map((v, k) => v - a[k]);
    let best = 0, third = -1;
    for (const j of index) {
      const u = pos[j * 3] - a[0], v = pos[j * 3 + 1] - a[1], w = pos[j * 3 + 2] - a[2];
      const area = (y * w - z * v) ** 2 + (z * u - x * w) ** 2 + (x * v - y * u) ** 2;
      if (area > best) { best = area; third = j; }
    }
    if (third >= 0) out.push(lo[c], hi[c], third);
  }
  return out;
}

/** Fișierul GLB necomprimat al unei etape. Prima păstrează tot arborele; celelalte au numai nodurile lor. */
export function build({g, bin, read}, nodes, first) {
  const out = {...g, accessors: [], bufferViews: [], meshes: []}, blobs = [], done = new Map();
  let length = 0;
  const add = (a, count, pick, target) => {
    const size = WIDTH[a.type] * BYTES[a.componentType], view = g.bufferViews[a.bufferView], stride = target === 34963 ? size : Math.ceil(size / 4) * 4;
    const from = (view.byteOffset || 0) + (a.byteOffset || 0), step = view.byteStride || size, data = Buffer.alloc(Math.ceil(count * stride / 4) * 4);
    for (let j = 0; j < count; j++) bin.copy(data, j * stride, from + pick(j) * step, from + pick(j) * step + size);
    out.bufferViews.push({buffer: 0, byteOffset: length, byteLength: data.length, target, ...(stride !== size && {byteStride: stride})});
    blobs.push(data);
    length += data.length;
    const {bufferView, byteOffset, min, max, ...kept} = a;
    return out.accessors.push({...kept, count, bufferView: out.bufferViews.length - 1, ...(min && {min, max})}) - 1;
  };
  const whole = (i, target) => done.get(i) ?? done.set(i, add(g.accessors[i], g.accessors[i].count, j => j, target)).get(i);
  const mesh = (m, full) => out.meshes.push({...m, primitives: m.primitives.map(p => {
    if (full) return {...p, indices: whole(p.indices, 34963), attributes: Object.fromEntries(Object.entries(p.attributes).map(([k, i]) => [k, whole(i, 34962)]))};
    const pos = read(p.attributes.POSITION), keep = stand(pos, read(p.indices)), ends = f => [0, 1, 2].map(c => Math.fround(keep.reduce((s, j) => f(s, pos[j * 3 + c]), f === Math.min ? Infinity : -Infinity)));
    const attributes = Object.fromEntries(Object.entries(p.attributes).map(([k, i]) => [k, add(g.accessors[i], keep.length, j => keep[j], 34962)]));
    Object.assign(out.accessors[attributes.POSITION], {min: ends(Math.min), max: ends(Math.max)});
    const order = Buffer.from(Uint16Array.from(keep, (_, j) => j).buffer), data = Buffer.alloc(Math.ceil(order.length / 4) * 4);
    order.copy(data);
    out.bufferViews.push({buffer: 0, byteOffset: length, byteLength: data.length, target: 34963});
    blobs.push(data);
    length += data.length;
    out.accessors.push({bufferView: out.bufferViews.length - 1, componentType: 5123, count: keep.length, type: 'SCALAR'});
    return {...p, indices: out.accessors.length - 1, attributes};
  })}) - 1;
  if (first) out.nodes = g.nodes.map((n, i) => n.mesh === undefined ? n : {...n, mesh: mesh(g.meshes[n.mesh], nodes.has(i))});
  else {
    out.nodes = [...nodes].map(i => ({name: g.nodes[i].name, mesh: mesh(g.meshes[g.nodes[i].mesh], true)}));
    out.scenes = [{nodes: out.nodes.map((_, i) => i)}];
    out.scene = 0;
  }
  out.buffers = [{byteLength: length}];
  return pack(out, Buffer.concat(blobs));
}

export function pack(json, bin) {
  let text = Buffer.from(JSON.stringify(json));
  text = Buffer.concat([text, Buffer.alloc(-text.length & 3, 32)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.write('glTF');
  [2, 28 + text.length + bin.length, text.length, 0x4e4f534a].forEach((v, i) => head.writeUInt32LE(v, 4 + i * 4));
  mid.writeUInt32LE(bin.length, 0);
  mid.writeUInt32LE(0x004e4942, 4);
  return Buffer.concat([head, text, mid, bin]);
}

/** Leagă formele unei etape de locurile lor din prima: același nod, material și gabarit. Întoarce [plasă, primitivă, plasă în prima, primitivă în prima]. */
export function places(first, stage) {
  const slots = ({g}, n) => g.meshes[n.mesh].primitives.map((p, k) => {
    const {min, max} = g.accessors[p.attributes.POSITION];
    return {at: [n.mesh, k], key: g.materials[p.material].name + '|' + Object.keys(p.attributes).sort(), box: [...min, ...max]};
  });
  const out = [];
  for (const n of stage.g.nodes) {
    if (n.mesh === undefined) continue;
    const free = slots(first, first.nodes.get(n.name)), own = slots(stage, n);
    if (free.length !== own.length) throw Error(`${n.name}: ${free.length} locuri pentru ${own.length} forme`);
    for (const s of own) {
      const gap = f => f.key === s.key ? Math.max(...f.box.map((x, k) => Math.abs(x - s.box[k]))) : Infinity;
      const best = free.reduce((a, b) => gap(b) < gap(a) ? b : a);
      if (gap(best) > 1e-4) throw Error(`${n.name}: gabaritul păstrat diferă cu ${gap(best) * 1000} mm`);
      free.splice(free.indexOf(best), 1);
      out.push([...s.at, ...best.at]);
    }
  }
  return out;
}
