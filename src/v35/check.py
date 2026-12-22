"""Controale pe atlasul V35 reconstruit: integritate, piese păstrate, forma panourilor și distanțele."""
import csv

import numpy as np


import rebuild
import doors
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V35.html'), Atlas(BASE/'W201_V34.html')
with (OUT/'Geometrie_V35.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V34.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V35'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V34')

rows35 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 35]
assert len(rows35) == len(changed) and {r[5] for r in rows35} == {g[0] for g in rebuild.GROUPS}

assert len(changed) == 20
# 2. Forma panourilor, măsurată cu raze din habitaclu pe geometria exportată.
DOORS = {True: (881, 875, [117, 254, 256, 257, 753, 755, 756, 757, 1201]), False: (893, 887, [129, 265, 266, 267, 765, 766, 767, 768, 769, 1203])}
for front, (left, right, hidden) in DOORS.items():
    s = 0 if front else doors.REAR
    ids = range(left, left+5)
    every = np.concatenate([tris(new, i) for i in ids])
    card, rest = tris(new, left), tris(new, left+1)
    seen = lambda x, y, t=every: ray_depth(t, 2, x+.13, y+.17, -1)
    # Cotiera iese cu 50–70 mm peste stofă, iar fața ei coboară spre exterior.
    cloth = tris(new, left, 220)
    x0 = -150 if front else 720
    fabric = seen(-560+s, 700, cloth)
    assert 50 < fabric-seen(x0, 600) < 70, (fabric, seen(x0, 600))
    assert seen(x0, 600)+4 < seen(x0, 530)
    # Piesa tăiată la conturul cotierei se închide la loc: nu rămâne gol în cusătură.
    for x in np.linspace(-420 if front else 570, 60 if front else 850, 60):
        for y in np.arange(440 if front else 470, 668, 4.):
            if doors.inside(doors.Card(front).outline, np.array([x]), np.array([y]))[0] > 6:
                assert np.isfinite(seen(x, y)), (front, x, y)
    # Rama mânerului are aceeași poziție relativă pe ambele uși. Clapeta stă în locaș, nu peste el.
    plate = points(new, left+(3 if front else 2), 30)
    assert abs((plate[:, 0].min()+plate[:, 0].max())/2-(-514+s)) < 4 and 154 < np.ptp(plate[:, 0]) < 168
    lever = tris(new, left+(3 if front else 2), 32)
    assert seen(-550+s, 774) == seen(-550+s, 774, lever)
    black = tris(new, left+(3 if front else 2), 30)
    assert seen(-560+s, 800, black)-seen(-500+s, 800, black) > 12
    # Mânerul lasă loc pentru degete în spatele barei.
    x, y = -442+s, 700
    assert seen(x, y, card)-ray_depth(rest, 2, x, y, 1) > 35, (seen(x, y, card), ray_depth(rest, 2, x, y, 1))
    # Mecanismele rămân în spatele feței vizibile.
    for i in hidden:
        t = tris(new, i)
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        for x in np.arange(max(lo[0], card[:, :, 0].min()+8), min(hi[0], card[:, :, 0].max()-8), 23.):
            for y in np.arange(max(lo[1], 316), min(hi[1], 850), 23.):
                a, b = seen(x, y), ray_depth(t, 2, x, y, -1)
                assert not (np.isfinite(a) and np.isfinite(b)) or b > a, (i, x, y, a, b)
    # Tivul are fire separate, iar stofa folosește aceeași scară ca scaunele: 1240 mm pe textură.
    assert sum(len(new.data_of(p)[2]) for p in new.parts(left) if p['material'] == 193) > 4000
    v, n, f, c, uv = next(new.data_of(p) for p in new.parts(left) if p['material'] == 220)
    k = np.argmax(v[:, 0]), np.argmin(v[:, 0])
    assert abs((uv[k[0], 0]-uv[k[1], 0])*1240-(v[k[0], 0]-v[k[1], 0])) < .1 and uv.min() >= 0 and uv.max() <= 1
    # Dreapta este oglinda stângii.
    for i, j in zip(ids, range(right, right+5)):
        a, b = points(new, i), points(new, j)*[1, 1, -1]
        assert np.allclose([a.min(0), a.max(0)], [b.min(0), b.max(0)], atol=.02), (i, j)
        assert rows[i][11] == rows[j][11]
# Buzunarul este gol și deschis sus.
pocket = tris(new, 883)
assert np.isnan(ray_depth(pocket, 1, -600.3, 772, 1)) or ray_depth(pocket, 1, -600.3, 764, 1) < 330, 'buzunar plin'
assert ray_depth(pocket, 2, -600.3, 400.2, 1)-ray_depth(pocket, 2, -600.3, 400.2, -1) < 8
assert points(new, 883)[:, 1].max() > 545 > 480 > ray_depth(pocket, 1, -600.3, 751, 1)
# Comutatorul electric spate este vertical, pe stofă.
s = points(new, 897)
assert np.ptp(s[:, 1]) > 1.6*np.ptp(s[:, 0]) and abs(s[:, 0].mean()-428) < 3
print('OK • cotiere, buzunare, rame, mânere și comutatoare; mecanismele rămân în spatele panourilor; simetrie')
