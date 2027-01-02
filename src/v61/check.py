"""Controale pe atlasul V61 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V61.html'), Atlas(BASE/'W201_V60.html')
with (OUT/'Geometrie_V61.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V60.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1355 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V61'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V60."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    return a == b


# Fiecare piesă își păstrează locul și numele în listă și în fișe.
assert {i for i, n in enumerate(new.g['nodes']) if 'mesh' in n} == set(rows)
kids = {n['name']: n['children'] for n in new.g['nodes'] if 'children' in n}
for part in new.data['registry']:
    cards = new.data['geo9'][part['name']]
    ids = kids.get(part['name'])
    if ids and len(ids) == len(part['subs']):
        assert [s['name'] for s in part['subs']] == [rows[i][3] for i in ids] and len(cards) == len(ids), part['name']
        for i, card in zip(ids, cards):
            assert not card or len(card) < 4 or not card[3] or card[3] == rows[i][5], i
assert len(kids['Motor OM602.911']) == 147 == len(next(p for p in new.data['registry'] if p['name'] == 'Motor OM602.911')['subs'])

# 1. Toate nodurile: indici valizi, valori finite, inventar corect; nodurile neatinse sunt identice.
total = 0
for i, node in enumerate(new.g['nodes']):
    if 'mesh' not in node:
        continue
    count = 0
    if i in changed:
        for p in new.parts(i):
            v, n, f, c, t = new.data_of(p)
            assert t is None or np.isfinite(t).all(), i
            assert t is not None or 'baseColorTexture' not in new.g['materials'][p['material']]['pbrMetallicRoughness'], ('textură fără UV', i, p['material'])
            a, b, d = v[f].transpose(1, 0, 2)
            assert np.all(np.linalg.norm(np.cross(b-a, d-a), axis=1) > 0), i
            assert len(f) and f.min() >= 0 and f.max() < len(v) and np.isfinite(v).all() and np.isfinite(n).all(), i
            assert np.allclose(np.linalg.norm(n, axis=1), 1, atol=.02), i
            a = new.g['accessors'][p['attributes']['POSITION']]
            assert np.allclose(a['min'], v.min(0)/1000, atol=1e-6) and np.allclose(a['max'], v.max(0)/1000, atol=1e-6), i
            count += len(f)
        assert np.allclose(np.ptp(points(new, i), axis=0)[[0, 2, 1]], [float(x) for x in rows[i][8:11]], atol=.02), i
    else:
        assert same(i), i
        assert len(new.parts(i)) == len(old.parts(i)), i
        for p, q in zip(new.parts(i), old.parts(i)):
            assert p['material'] == q['material'] and p['attributes'].keys() == q['attributes'].keys(), i
            # Indicii au aceleași valori; numai lățimea lor scade de la 32 la 16 biți.
            assert np.array_equal(new.read(p['indices']), old.read(q['indices'])), i
            for a, b in [(p['attributes'][k], q['attributes'][k]) for k in p['attributes']]:
                x, y = new.read(a), old.read(b)
                assert x.dtype == y.dtype and np.array_equal(x, y), i
            count += new.g['accessors'][p['indices']]['count']//3
    assert count == int(rows[i][11]), i
    total += count
for i in changed:
    assert same(i) and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V60')

rows61 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 61]
assert len(rows61) == len(changed) and {r[5] for r in rows61} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V60; indici pe 32 de biți numai unde sunt necesari.
assert new.g['materials'] == old.g['materials']
for i, node in enumerate(new.g['nodes']):
    for p in new.parts(i) if 'mesh' in node else ():
        wide = new.g['accessors'][p['indices']]['componentType'] == 5125
        assert wide == (new.g['accessors'][p['attributes']['POSITION']]['count'] >= 65536), i


def odd(atlas, p):
    """Muchii cu număr impar de fețe; zero la o suprafață închisă."""
    v, _, f, *_ = atlas.data_of(p)
    pairs = cKDTree(v).query_pairs(.012, output_type='ndarray')          # după rotirea motorului, vârfurile comune diferă la a patra zecimală
    k = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(v), len(v))), directed=False)[1][f]
    k = k[(k != np.roll(k, 1, 1)).all(1)]
    edge = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
    return (np.unique(np.sort(edge, axis=1), axis=0, return_counts=True)[1] % 2).sum()


# Ce era închis rămâne închis; flanșa și adezivul sunt solide închise.
for i in sorted(changed):
    n, m = (sum(odd(x, p) for p in x.parts(i)[:len(old.parts(i))]) for x in (new, old))
    assert n <= m+9, (i, n, m)
assert all(odd(new, p) == 0 for p in new.parts(929)[len(old.parts(929)):])


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def index(name):
    return next(k for k, m in enumerate(new.g['materials']) if m['name'] == name)


def gap(i, j, step=3, reach=25):
    """Distanța minimă dintre două piese, cu fețele eșantionate la `step` mm în zona comună; peste `reach` întoarce `reach`."""
    a, b = tris(new, i), tris(new, j)
    lo, hi = (np.maximum(a.min((0, 1)), b.min((0, 1)))-reach, np.minimum(a.max((0, 1)), b.max((0, 1)))+reach)
    clouds = []
    for t in (a, b):
        t = t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)]
        if not len(t):
            return reach
        edge = np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1)
        count, out = np.maximum(np.ceil(edge/step), 1).astype(int), []
        for n in np.unique(count):
            u, v = np.meshgrid(np.arange(n+1), np.arange(n+1), indexing='ij')
            m = u+v <= n
            q = np.einsum('wj,tjk->twk', np.c_[u[m], v[m], n-u[m]-v[m]]/n, t[count == n]).reshape(-1, 3)
            out.append(q[((q >= lo) & (q <= hi)).all(1)])
        out = np.vstack(out)
        clouds.append(out[np.unique((out*2).round().astype(np.int64)@[1, 1 << 20, 1 << 40], return_index=True)[1]] if len(out) else out)
    if not all(map(len, clouds)):
        return reach
    return min(reach, cKDTree(clouds[0]).query(clouds[1], distance_upper_bound=reach, workers=-1)[0].min())

# 3. Legăturile și distanțele cerute în versiunile trecute rămân valabile pentru piesele schimbate, plus cele ale pieselor noi.
TOUCH, CLEAR = [], []
for path in sorted(BASE.parent.parent.glob('v*/check.py')):
    if path.parent.name == 'v61':
        continue
    for n in ast.walk(ast.parse(path.read_text(encoding='utf8'))):
        target = getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None)
        if getattr(target, 'id', '') in ('TOUCH', 'CLEAR') and isinstance(n.value, ast.List):
            for e in n.value.elts:
                try:
                    t = ast.literal_eval(e)
                except ValueError:
                    continue
                if all(isinstance(q, int) for q in t[:2]) and set(t[:2]) & changed and set(t[:2]) <= set(rows):
                    (TOUCH if target.id == 'TOUCH' else CLEAR).append(t)
known = len(TOUCH)+len(CLEAR)
FL = (929, len(old.parts(929)))                              # numai flanșa și adezivul
TOUCH += [(FL, 912), (131, 134), (131, 132)]
CLEAR += [(FL, j, .5) for j in (203, 342, 348, 448, 830, 833, 834, 1010, 1228, 1526, 1527, 1528, 1529, 1530)]
CLEAR += [(131, j, 2.) for j in (420, 1103, 1104, 1113, 1191)]+[(132, j, 2.) for j in (134, 1103, 1113)]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in (t[:2] for t in TOUCH) if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, '\n'.join(map(str, wrong))
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe, dintre care', known, 'din versiunile trecute')

# 4. Panoul din spate nu mai are dopuri, iar celelalte au rămas neatinse.
q, w = points(new, 1473), points(old, 1473)
rear = lambda p: (p[:, 0] > 2050) & (p[:, 1] > 585)
assert rear(w).sum() > 100 and not rear(q).any() and len(np.unique(w[~rear(w)], axis=0)) == len(np.unique(q, axis=0))
assert np.allclose(np.sort(np.unique(np.abs(w[rear(w)][:, 2]).round(-2))), [500, 600]) or np.ptp(np.abs(w[rear(w)][:, 2])) < 30
print('OK • panoul din spate fără dopuri')


# 5. De sus și din față, între pernă și spătar nu se mai vede podeaua.
def section(atlas, i, z):
    t = tris(atlas, i)
    t = t[(t[:, :, 2].min(1) < z) & (t[:, :, 2].max(1) > z)]
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        u, v = t[:, a], t[:, b]
        m = (u[:, 2]-z)*(v[:, 2]-z) < 0
        out.append((u+(v-u)*((z-u[:, 2])/np.where(m, v[:, 2]-u[:, 2], 1))[:, None])[m])
    return np.vstack(out)[:, :2]


def slit(atlas, z):
    """Cât intră perna sub spătar pe orizontală (+) sau cât de lat este golul (−), și rostul pe verticală."""
    cushion, back = section(atlas, 131, z), section(atlas, 134, z)
    low = back[back[:, 1] < back[:, 1].min()+40]
    return cushion[:, 0].max()-low[:, 0].min(), low[:, 1].min()-cushion[cushion[:, 0] > cushion[:, 0].max()-15][:, 1].max()


for z in range(-541, 542, 20):
    a, b = slit(new, z), slit(old, z)
    assert (a[0] > 1 and a[1] < 9) if abs(z) < 210 else (a[0] > b[0]-.5 and a[1] < b[1]+.5), (z, a, b)
assert min(slit(old, z)[0] for z in range(-541, 542, 20)) < -50
a = points(new, 131)
assert max(cKDTree(a).query(a*[1, 1, -1])[0]) < 3
print('OK • rostul banchetei')

# 6. Flanșa umple locul dintre traversă și geam pe toată lățimea bordului, fără să treacă prin geam.
import flansa
for z in range(-580, 581, 20):
    if 295 < abs(z) < 365:
        continue
    near = section(new, FL, z+.3)
    g = flansa.edge(abs(z))
    assert near[:, 1].min() < 851.5 and g[1]-6 < near[:, 1].max() < g[1]+22, (z, near[:, 1].max(), g)
print('OK • flanșa parbrizului')

# Adezivul rămâne sub geam.
for z in range(-580, 581, 20):
    if 295 < abs(z) < 365:
        continue
    glass, glue = section(new, 912, z+.3), section(new, (929, len(new.parts(929))-1), z+.3)
    glass = glass[glass[:, 1] < 990]
    glass = glass[np.argsort(glass[:, 0])]
    over = (glue[:, 1]-np.interp(glue[:, 0], glass[:, 0], glass[:, 1])).max()
    assert -5 < over < 1, (z, over)
print('OK • adezivul sub geam')
