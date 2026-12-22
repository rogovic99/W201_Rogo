"""Controale pe atlasul V36 reconstruit: integritate, piese păstrate, forma plafonului și distanțele."""
import csv

import numpy as np


import rebuild
import roof
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V36.html'), Atlas(BASE/'W201_V35.html')
with (OUT/'Geometrie_V36.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V35.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V36'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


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
            a, b, d = v[f].transpose(1,0,2)
            assert np.all(np.linalg.norm(np.cross(b-a,d-a),axis=1)>0), i
            assert len(f) and f.min() >= 0 and f.max() < len(v) and np.isfinite(v).all() and np.isfinite(n).all(), i
            assert np.allclose(np.linalg.norm(n, axis=1), 1, atol=.02), i
            a = new.g['accessors'][p['attributes']['POSITION']]
            assert np.allclose(a['min'], v.min(0)/1000, atol=1e-6) and np.allclose(a['max'], v.max(0)/1000, atol=1e-6), i
            count += len(f)
        assert np.allclose(np.ptp(points(new, i), axis=0)[[0, 2, 1]], [float(x) for x in rows[i][8:11]], atol=.02), i
    else:
        assert node == old.g['nodes'][i], i
        assert len(new.parts(i)) == len(old.parts(i)), i
        for p, q in zip(new.parts(i), old.parts(i)):
            assert p['material'] == q['material'] and p['attributes'].keys() == q['attributes'].keys(), i
            for a, b in [(p['indices'], q['indices'])]+[(p['attributes'][k], q['attributes'][k]) for k in p['attributes']]:
                x, y = new.read(a), old.read(b)
                assert x.dtype == y.dtype and np.array_equal(x, y), i
            count += new.g['accessors'][p['indices']]['count']//3
    assert count == int(rows[i][11]), i
    total += count
for i in changed:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V35')

rows36 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 36]
assert len(rows36) == len(changed) and {r[5] for r in rows36} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 15
size = lambda i, m=None: np.ptp(points(new, i, m), axis=0)
low = lambda i, x, z, m=None: ray_depth(tris(new, i, m), 1, x+.13, z+.17, -1)
liner = roof.Liner(tris(old, 938).astype(float))

# Traversa acoperă toată lățimea și ține căptușeala, care începe de la marginea ei din spate.
a, b = points(new, 903), points(new, 938)
assert 1035 < np.ptp(a[:, 2]) < 1050 and abs(a[:, 0].min()+289.5) < .1 and a[:, 1].min() > 1255
assert 0 < a[:, 0].max()-b[:, 0].min() < 6
# Fața parasolarului iese puțin din traversă, iar locașul are fund deasupra lui.
for side, pad in ((1, 899), (-1, 901)):
    for x in (-230, -190, -150):
        for z in (150, 250, 350, 440):
            face, floor = low(pad, x, side*z), low(903, x, side*z)
            assert 14 < floor-face < 40, (x, z, floor, face)
    assert 3 < low(903, -190, side*60)-low(pad, -190, side*250) < 25
    assert 360 < size(pad)[2] < 390 and 120 < size(pad)[0] < 135
    # Capătul dinspre centru este oblic: muchia de lângă parbriz este mai lungă.
    p = points(new, pad, 43)*[1, 1, side]
    front, back = p[p[:, 0] < -240], p[p[:, 0] > -145]
    assert back[:, 2].min()-front[:, 2].min() > 35
for i, j in ((899, 901), (900, 902)):
    p, q = points(new, i), points(new, j)*[1, 1, -1]
    assert np.allclose([p.min(0), p.max(0)], [q.min(0), q.max(0)], atol=.02)
# Plafoniera are raportul 170 × 85 și stă în traversă. Dispersorul are piramide, nu o față plană.
f = size(906, 30)
assert abs(f[2]-170) < 1 and 80 < f[0] < 88
assert low(903, -110, 95)-1 > low(906, -110, 40) and np.isnan(low(903, -122, 40))
assert sum(len(new.data_of(p)[2]) for p in new.parts(906) if p['material'] == 83) > 5000
r = size(907, 83)
assert abs(r[2]-138) < .5 and 40 < r[0] < 43 and np.isnan(low(938, 940, 20))
assert low(907, 940, 20) < float(liner(940, 20))
# Oglinda: raport de aproximativ 4 la 1, geamul în ramă, piciorul în spatele carcasei.
m = points(new, 905)
glass = points(new, 905, 131)
assert 215 < size(905)[2] < 240 and 205 < np.ptp(glass[:, 2]) < 225
assert m[:, 0].min() < glass[:, 0].min()-15 and 1170 < m[:, 1].min() < 1200, (m.min(0), glass.min(0))
# Mânerele: trei bucăți, două în spate și unul la pasager; barele lasă loc pentru degete.
bars = points(new, 909, 130)
for x, side, length, hook in roof.HANDLES:
    near = bars[(np.abs(bars[:, 0]-x) < length/2+5) & (bars[:, 2]*side > 0)]
    assert abs(np.ptp(near[:, 0])-(length-8)) < 3, (x, np.ptp(near[:, 0]))
    z = side*511
    gap = float(liner(x, z))-near[np.abs(near[:, 0]-x) < 12][:, 1].min()
    assert 28 < gap < 48, gap
assert not ((bars[:, 0] < 200) & (bars[:, 2] > 0)).any(), 'șoferul nu are mâner'
# Benzile cusute ies sub căptușeală la fiecare arc și se opresc înaintea mânerelor.
bows = points(old, 939)
for x in roof.SEAMS:
    assert np.abs(bows[:, 0]-x).min() < 13, x
    for z in (-420, -150, 100, 420):
        assert 1 < float(liner(x, z))-low(938, x, z) < 2.6, (x, z, float(liner(x, z))-low(938, x, z))
    assert abs(float(liner(x, 485))-low(938, x, 485)) < 1
# Talpa oglinzii iese puțin din traversă.
foot = points(new, 905)
foot = foot[(foot[:, 0] > -262) & (np.abs(foot[:, 2]) > 22) & (foot[:, 1] > 1275)]
assert 3 < low(903, -230, 0)-foot[:, 1].min() < 22, low(903, -230, 0)-foot[:, 1].min()
# Tonul căptușelii și toate celelalte materiale.
for k, (p, q) in enumerate(zip(new.g['materials'], old.g['materials'])):
    if k == roof.CLOTH:
        assert np.allclose(p['pbrMetallicRoughness']['baseColorFactor'][:3], roof.CLOTH_COLOR)
        assert {**p, 'pbrMetallicRoughness': 0} == {**q, 'pbrMetallicRoughness': 0}
    else:
        assert p == q, k
print('OK • traversă, parasolare, plafoniere, oglindă și mânere: proporții, poziții și simetrie')
