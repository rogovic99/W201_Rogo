"""Controale pe atlasul V21 reconstruit: integritate, piese păstrate, ștergător, rosturi și simetrie."""
import csv

import numpy as np

import rebuild
import wiper
from base import Atlas, BASE, OUT
from solid import ray_depth

new, old = Atlas(OUT/'W201_V21.html'), Atlas(BASE/'W201_V20.html')
with (OUT/'Geometrie_V21.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V20.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V21'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V20')

# 2. Ștergătorul: cauciucul atinge geamul pe toată lungimea, restul stă în fața lui.
m = {x['name']: k for k, x in reversed(list(enumerate(new.g['materials'])))}
glass = tris(new, 912)


def above(p):
    """Distanța până la geam, perpendicular pe el. NaN în afara geamului."""
    return np.array([(q[1]-ray_depth(glass, 1, q[0], q[2], 1))*wiper.N[1] for q in p])


rubber = points(new, 1226, m['Cauciuc'])
for z in range(70, 640, 30):
    d = above(rubber[abs(rubber[:, 2]-z) < 4])
    assert -.15 < np.nanmin(d) < 1, (z, np.nanmin(d))
for i in (1226, 1227, 1228, 834):
    for k in range(len(new.parts(i))):
        v, _, f, _, _ = new.data_of(new.parts(i)[k])
        d = above(v[np.unique(f)][::3])
        d = d[(d > -8)]                               # axul coboară în fața marginii de jos a geamului
        d = d[np.isfinite(d)]
        assert not len(d) or d.min() > -.2, (i, k, d.min())
size = np.linalg.norm(np.diff(wiper.contact(glass, np.linspace(0, 1, 61)), axis=0), axis=1).sum()
assert 595 < size < 625, size
hood = tris(new, 348)
for side in (-1, 1):
    p = points(new, 1011)
    p = p[p[:, 2]*side > 0]
    assert abs(abs(p[:, 2]).mean()-169) < 8
    assert 4 < p[:, 1].max()-ray_depth(hood, 1, -1073, 169*side, 1) < 9
print('OK • lamelă', round(size), 'mm pe curbura geamului, capac și braț în fața parbrizului, duze pe capotă')

# 3. Rosturi: fanta de sub geamuri este acoperită, jgheabul are fund, clapeta urmează aripa.
for i, side, xs in ((1200, -1, range(-620, 190, 45)), (1201, 1, range(-620, 190, 45)),
                    (1202, -1, range(215, 1140, 45)), (1203, 1, range(215, 1140, 45))):
    for atlas, closed in ((old, False), (new, True)):
        tri, seen = tris(atlas, i, m['Vopsea 355']), []
        for x in xs:
            ys = 890.5+.0284*x+np.arange(-4, 9, .5)
            seen.append(sum(not (abs(ray_depth(tri, 2, x, y, side)) > 712) for y in ys))
        assert (max(seen) == 0) == closed, (i, closed, seen)
for side in (-1, 1):
    strip = points(new, 788, m['Plastic negru satinat'])
    assert len(strip[strip[:, 2]*side > 0]) > 300
wing = tris(old, 78, m['Vopsea 355'])
door = tris(new, 423, m['Vopsea 355'])
for x in range(1455, 1546, 15):
    for y in range(812, 888, 12):
        d = ray_depth(wing, 2, x, y, -1)-ray_depth(door, 2, x, y, -1)
        assert .2 < d < 3.2, (x, y, d)
print('OK • rame, jgheaburi și clapetă')

# 4. Montantul A: cele două laturi sunt oglindite. Pasajele spate rămân libere.
key = lambda p: np.unique(np.round(p*[1, 1, -1], 1), axis=0)
for a, b in ((298, 306), (303, 311), (110, 117)):
    p, q = key(points(new, a)), np.unique(np.round(points(new, b), 1), axis=0)
    assert p.shape == q.shape and np.allclose(p, q, atol=.11), (a, b)
for i, x0 in ((131, 880), (134, 940), (772, 880), (773, 880)):
    p = points(new, i)
    p = p[(p[:, 0] > x0) & (p[:, 1] < 640)]
    assert abs(p[:, 2]).max() < 594, (i, abs(p[:, 2]).max())
for i, x0 in ((149, -1834), (150, -1798)):
    t = tris(new, i, 22)
    assert not ((t[:, :, 0].min(1) > x0) & (abs(t[:, :, 2]).max(1) < 600) & (t[:, :, 1].max(1) > 228)).any(), i
print('OK • montanți A, pasaje spate și mască față')
