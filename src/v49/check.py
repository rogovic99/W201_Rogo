"""Controale pe atlasul V49 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from scoase import IDS as GONE
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V49.html'), Atlas(BASE/'W201_V48.html')
with (OUT/'Geometrie_V49.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V48.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1255 and set(rows) == set(before)-set(GONE)
assert {i for i, r in rows.items() if r[-1] == 'V49'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V48; numai numărul plasei scade după piesa scoasă."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    return a == b


# Piesele scoase lipsesc din scenă, din listă și din fișe; restul își păstrează locul și numele.
assert {i for i, n in enumerate(new.g['nodes']) if 'mesh' in n} == set(rows)
kids = {n['name']: n['children'] for n in new.g['nodes'] if 'children' in n}
assert not set(GONE) & {c for k in kids.values() for c in k}
for part in new.data['registry']:
    cards = new.data['geo9'][part['name']]
    ids = kids.get(part['name'])
    if ids and len(ids) == len(part['subs']):
        assert [s['name'] for s in part['subs']] == [rows[i][3] for i in ids] and len(cards) == len(ids), part['name']
        for i, card in zip(ids, cards):
            assert not card or len(card) < 4 or not card[3] or card[3] == rows[i][5], i
assert len(kids['Motor OM602.911']) == 147 == len(next(p for p in new.data['registry'] if p['name'] == 'Motor OM602.911')['subs'])
print('OK • scoase din model:', *GONE)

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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V48')

rows49 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 49]
assert len(rows49) == len(changed) and {r[5] for r in rows49} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V48; indici pe 32 de biți numai unde sunt necesari.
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


# Ce era închis rămâne închis. Excepție fac fețele tăiate acum: decupajul panourilor de ușă, gaura din căptușeli, marginile de lângă
# lonjeroane și ce intră în recipientul filtrului 651. La deformarea fețelor vechi pot dispărea câteva triunghiuri mai înguste de 0,1 mm.
CUT = {651, 486, 488, 875, 881, 887, 893, 1046, 926}
opened = {}
for i in sorted(changed-CUT):
    n, m = (sum(odd(a, p) for p in a.parts(i)) for a in (new, old))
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
PAIRS = {140: 139, 144: 143, 307: 299, 312: 304, 254: 248, 265: 260, 117: 110, 129: 123}
for l, r in PAIRS.items():
    (a, b), (c, d) = box(l), box(r)
    was = max(np.abs(points(old, l).min(0)-points(old, r).min(0)*[1, 1, 0]-points(old, r).max(0)*[0, 0, -1]).max(), .1)
    assert max(np.abs(a-[c[0], c[1], -d[2]]).max(), np.abs(b-[d[0], d[1], -c[2]]).max()) < was+.2, (l, r, was)
for l, r in ((254, 248), (265, 260), (117, 110)):
    a, b = points(new, l), points(new, r)*[1, 1, -1]
    assert len(a) == len(b) and max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max()) < .01, (l, r)
print('OK • materiale, suprafețe închise și', len(PAIRS), 'perechi stânga–dreapta')

# 4. Legăturile și distanțele cerute în V48 rămân valabile pentru tot ce s-a mutat, plus cele ale reparațiilor.
source = ast.parse((BASE.parent/'check.py').read_text(encoding='utf8'))
LISTS = {n.targets[0].id: ast.literal_eval(n.value) for n in source.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in ('TOUCH', 'CLEAR')}
TOUCH = [p for p in LISTS['TOUCH'] if set(p) & changed]
TOUCH += [(385, 168), (168, 68), (1164, 73), (173, 73), (172, 173), (170, 171), (170, 182), (182, 183), (180, 178), (176, 174), (393, 398), (392, 397), (394, 436), (435, 925), (156, 68), (383, 1354), (383, 395), (384, 400), (1072, 568), (1072, 1073), (1072, 1075), (1074, 1075),
          (1074, 1113), (1196, 1198), (1196, 542), (289, 797), (1135, 820), (1136, 1135), (299, 263), (307, 268), (254, 881), (265, 893), (486, 771), (488, 771)]
# Conducta de frână 475 trece pe sub capătul lonjeronului, la 3,5 mm, ca în fotografia 04_2.
CLEAR = [t for t in LISTS['CLEAR'] if set(t[:2]) & changed and t[:2] != (475, 957)]
CLEAR += [(475, 957, 3), (385, 613, 3), (385, 794, 3), (172, 1230, 3), (1116, 613, 9), (651, 968, 1), (651, 384, 3), (1328, 1135, 1), (1328, 1136, 1), (155, 1164, 3), (170, 1164, 3), (153, 1114, 2), (153, 1141, 2), (210, 434, 3), (210, 922, 2), (210, 917, 3), (210, 925, 3),
          (486, 407, .3), (488, 415, .3), (1075, 27, 10), (1075, 292, 3)]
wrong = [('nu se ating', i, j, gap(i, j)) for i, j in TOUCH if gap(i, j) >= 2.6]+[('se ating', i, j, low, gap(i, j)) for i, j, low in CLEAR if gap(i, j) < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Reperele punctelor din docs/GRESELI.md.
for i, s in ((68, 1), (73, -1)):
    a, b = points(new, i)*[1, 1, s], points(old, i)*[1, 1, s]
    near = lambda v: v[(v[:, 0] > -1420) & (v[:, 0] < -1250)]
    assert near(b)[:, 2].min()-near(a)[:, 2].min() > 60 and near(a)[:, 1].min()-near(b)[:, 1].min() > 30, i       # mai spre interior și mai sus
for i in range(386, 392):
    assert np.allclose(points(new, i).max(0)-points(old, i).max(0), [0, 0, -70], atol=.6), ('caseta de direcție', i)
length = np.ptp(points(old, 170)[:, 2])-np.ptp(points(new, 170)[:, 2])
assert abs(length-140) < 2, ('bara centrală', length)
s = points(new, 1072)
assert s[:, 2].min() < -110 and s[:, 2].mean() < -60 and 1060 < s[:, 0].mean() < 1110, 'senzorul din spate stă pe dreapta nasului'
can = [p for p in new.parts(651) for v in [new.data_of(p)[0]] if abs(np.ptp(v[:, 0])-86) < 1]
assert can, 'filtrul are 86 mm peste inelul fălțuit'
for i, s in ((453, 1), (454, -1)):
    v = points(new, i)
    f = v[(np.abs(v[:, 0]+430) < 45) & (np.abs(np.abs(v[:, 2])-460) < 60)]
    assert abs(np.ptp(f[:, 1])-20) < 2, ('înălțimea canalului', i, np.ptp(f[:, 1]))
for i in (486, 488):
    assert abs(points(new, i)[:, 0].max()-points(old, i)[:, 0].max()-95) < 1.5, i
a, b = (points(q, 153) for q in (new, old))
low = lambda v: v[(np.abs(v[:, 2]) < 300) & (np.abs(v[:, 1]-300) < 6)][:, 0].max()
assert 30 < low(b)-low(a) < 40 and np.abs(b.max(0)-a.max(0)).max() < .1, ('fusta din spate', low(b)-low(a))
assert points(new, 210)[:, 0].min() < points(old, 210)[:, 0].min()-50, 'capacul de sub bord'
print('OK • reperele punctelor reparate')
