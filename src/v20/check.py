"""Controale pe atlasul V20 reconstruit: integritate, piese păstrate, poziții, simetrie și jocuri."""
import csv

import numpy as np


import rebuild
from base import Atlas, BASE, OUT
from solid import ray_depth

new, old = Atlas(OUT/'W201_V20.html'), Atlas(BASE/'W201_V19.html')
with (OUT/'Geometrie_V20.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V19.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V20'} == changed


def points(atlas, i):
    return np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])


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
        v = np.vstack([(lambda d: d[0][np.unique(d[2])])(new.data_of(p)) for p in new.parts(i)])
        assert np.allclose(np.ptp(v, axis=0)[[0, 2, 1]], [float(x) for x in rows[i][8:11]], atol=.02), i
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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V19')


# Găurile și garniturile se verifică în poziție montată.
panel = tris(new, 1101, 15)
hood = tris(new, 348, 15)
for side, i in [(-1, 620), (1, 636)]:
    seal = tris(new, i, 14)
    for z, x in [(375, -2025), (412, -2019), (491, -2006), (578, -1989), (639, -1976)]:
        top = ray_depth(seal, 1, x, side*z, 1)
        assert 746 < top < 749, top
        assert ray_depth(hood, 1, x+12, side*z, 1) > top, z
    for z in [128, 226]:
        assert np.isnan(ray_depth(panel, 1, -2017, side*z, 1))
        assert abs(ray_depth(panel, 1, -2024, side*z, 1)-781) < .1
assert np.isnan(ray_depth(panel, 1, -2010, 0, 1))
assert new.parts(348)[0]['attributes']['TEXCOORD_1'] == old.parts(348)[0]['attributes']['TEXCOORD_1']
assert np.allclose(points(new, 348)[points(old, 348)[:, 1] > 920],
                   points(old, 348)[points(old, 348)[:, 1] > 920], atol=1e-3)
print('OK • garnituri, prinderi și locașul zăvorului')
