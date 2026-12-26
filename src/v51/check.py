"""Controale pe atlasul V51 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
import noduri
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V51.html'), Atlas(BASE/'W201_V50.html')
with (OUT/'Geometrie_V51.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V50.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
NEW = set(noduri.NEW)
assert len(rows) == 1274 and set(rows) == set(before) | NEW and not NEW & set(before) and NEW <= changed
assert {i for i, r in rows.items() if r[-1] == 'V51'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V50."""
    return new.g['nodes'][i] == old.g['nodes'][i]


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
for i in changed-NEW:
    assert same(i) and rows[i][:5] == before[i][:5], i
for i, title, group, label, pos, name, sub in noduri.names():
    assert new.g['nodes'][i]['name'] == name and rows[i][1:5] == [group, title, label, ', '.join(pos)], i
assert len(new.g['nodes']) == len(old.g['nodes'])+len(NEW)+3 and new.g['nodes'][:len(old.g['nodes'])] == old.g['nodes']
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V50')

rows51 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 51]
assert len(rows51) == len(changed) and {r[5] for r in rows51} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V50; indici pe 32 de biți numai unde sunt necesari.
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


# Ce era închis rămâne închis, iar piesele noi sunt închise. Excepție fac fețele tăiate acum și marginile de tablă mutate între noduri.
# Garniturile 123 și 129 pierd prin turtire câteva sute de triunghiuri fără arie; golurile lor sunt sub 0,1 mm.
CUT = {123, 129, 76, 77, 78, 79, 105, 112, 300, 308, 656, 657, 789, 790, 875, 881, 887, 893, 1114, 1200, 1201, 1202, 1203}
opened = {}
for i in sorted(changed-CUT):
    n = sum(odd(new, p) for p in new.parts(i))
    m = 0 if i in NEW or i in (556, 654) else sum(odd(old, p) for p in old.parts(i))
    if n > 9 and not m:
        opened[i] = n
assert not opened, opened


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




# 3. Stânga și dreapta sunt oglindite.
def apart(l, r, skip=0):
    a, b = (np.vstack([new.data_of(p)[0] for p in new.parts(i)[skip:]]) for i in (l, r))
    b = b*[1, 1, -1]
    return max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max())


for l, r in ((1416, 1415), (1418, 1417), (1420, 1419), (1429, 1428), (1432, 1431)):
    assert apart(l, r) < .1, (l, r, apart(l, r))
for l, r in ((77, 76), (79, 78), (112, 105), (308, 300), (1201, 1200), (1203, 1202), (881, 875), (893, 887), (117, 110), (129, 123), (489, 487)):
    (a, b), (c, d) = box(l), box(r)
    u, w = points(old, l), points(old, r)*[1, 1, -1]
    was = max(np.abs(u.min(0)-w.min(0)).max(), np.abs(u.max(0)-w.max(0)).max(), .1)
    assert max(np.abs(a-[c[0], c[1], -d[2]]).max(), np.abs(b-[d[0], d[1], -c[2]]).max()) < was+.3, (l, r, was)
print('OK • materiale, suprafețe închise și 16 perechi stânga–dreapta')

# 4. Legăturile și distanțele cerute în V48–V50 rămân valabile pentru piesele schimbate, plus cele ale pieselor noi.
TOUCH, CLEAR = [], []
for v in ('v48', 'v49', 'v50'):
    source = ast.parse((BASE.parent.parent/v/'check.py').read_text(encoding='utf8'))
    for n in ast.walk(source):
        name = getattr(getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None), 'id', '')
        if name in ('TOUCH', 'CLEAR') and isinstance(n.value, ast.List):
            (TOUCH if name == 'TOUCH' else CLEAR).extend(t for t in ast.literal_eval(n.value) if all(isinstance(q, int) for q in t[:2]) and set(t[:2]) & changed)
# pompa în spumă, furtunurile și cablajul la fiecare element, tijele la broaște, capacele la ce acoperă
TOUCH += [(1413, 1414), (1413, 1424), (1413, 1426), (1424, 1425), *((1424, i) for i in (1415, 1416, 1417, 1418, 1421, 1423)), *((1426, i) for i in (1415, 1416, 1421)),
          (1416, 1201), (1415, 1200), (1418, 1203), (1417, 1202), (1420, 1203), (1419, 1202), (1416, 254), (1415, 248), (1418, 266), (1417, 261), (1421, 324), (1422, 324),
          (1428, 105), (1429, 112), (1431, 1114), (1432, 1114), (1434, 95), (654, 653), (487, 481), (489, 481), (881, 254), (875, 248), (893, 265), (887, 260)]
CLEAR += [(1424, 988, 2), (1426, 988, 2), (1426, 922, 2), (654, 656, .5), (1414, 131, .3)]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in TOUCH if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Punctele 29–32 și 37 din docs/GRESELI.md.
a, b = box(654)
c, d = np.minimum(box(653)[0], box(655)[0]), np.maximum(box(653)[1], box(655)[1])
assert (a > c).all() and (b < d).all(), ('elementul filtrului iese din carcasă', a, b, c, d)
import panouri
for k in (panouri.FRONT, panouri.REAR):
    e, t, n = panouri.axes(k)
    for i, side in zip(k['panel'], (1, -1)):
        v = points(new, i)
        near = cKDTree(np.c_[(v[:, :2]-e)@t, (v[:, :2]-e)@n]).query([(panouri.UP, 4), (panouri.UP, 40), (panouri.DOWN, 4), (panouri.DOWN, 30)])[0]
        v = points(old, i)
        was = cKDTree(np.c_[(v[:, :2]-e)@t, (v[:, :2]-e)@n]).query([(panouri.UP, 4), (panouri.DOWN, 4)])[0]
        assert near.max() < 3 < 8 < was.max(), ('panoul nu ajunge la ornament', i, near, was)
for i in (487, 489):
    v = points(new, i)
    assert not ((v[:, 1] > 500) & (v[:, 0] < -400)).any() and v[:, 0].max() > 170, ('șurubul plutește', i)
for door, low, high in ((1201, -857, 246), (1200, -857, 246), (1203, 177, 1176), (1202, 177, 1176)):
    a, b = box(door)
    assert a[0] > low and b[0] < high, ('în nodul ușii a rămas tablă străină', door, a, b)
for wing, s in ((79, 1), (78, -1)):
    v = points(new, wing)
    for y in range(560, 920, 40):
        m = (np.abs(v[:, 1]-y) < 25) & (v[:, 0] < v[np.abs(v[:, 1]-y) < 25][:, 0].min()+60)
        assert np.ptp(v[m, 2]) > 25, ('marginea întoarsă a aripii lipsește', wing, y)
v = points(new, 556, 82)
wide = [np.ptp(v[np.abs(v[:, 1]-y) < 12][:, 2]) for y in (530, 755)]
assert wide[1] > 1100 > 650 > wide[0], ('ornamentul 556 are partea lată jos', wide)
print('OK • reperele punctelor reparate')
