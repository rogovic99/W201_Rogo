"""Controale pe atlasul V19 reconstruit: integritate, piese păstrate, poziții, simetrie și jocuri."""
import csv

import numpy as np


import rebuild
from base import Atlas, BASE, OUT
from solid import ray_depth

new, old = Atlas(OUT/'W201_V19.html'), Atlas(BASE/'W201_V18.html')
with (OUT/'Geometrie_V19.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V18.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V19'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V18')

# Aripa izolată trebuie să oprească toate razele, chiar fără far sau bară.
right, left = tris(new, 76, 15), tris(new, 77, 15)
for y in range(550, 562):
    for z in range(696, 771, 2):
        x = ray_depth(right, 0, y, -z, -1)
        assert x < -1900 and abs(x-ray_depth(left, 0, y, z, -1)) < .1, (x, y, z)
assert np.isnan(ray_depth(tris(old, 76, 15), 0, 558, -720, -1))

hood = tris(new, 348, 15)
hood = hood[(hood[:, :, 0].min(1) < -1980) & (abs(hood[:, :, 2]).min(1) < 250)]
for k in (1, 2):
    v = new.data_of(new.parts(1101)[k])[0]
    assert np.allclose(v-old.data_of(old.parts(1101)[k])[0], [10, -22, 0], atol=.001)
    assert all(ray_depth(hood, 1, x, z, 1)-y > 20 for x, y, z in v)

for i, side in [(852, -1), (856, 1)]:
    glass, shell = points(new, i+1), points(new, i)
    assert (glass*side)[:, 2].min() > 790
    assert (glass.min(0) > shell.min(0)).all() and (glass.max(0) < shell.max(0)).all()
assert np.ptp(points(new, 852)[:, 1]) > np.ptp(points(new, 856)[:, 1])
assert np.ptp(points(new, 852)[:, 2]) < np.ptp(points(new, 856)[:, 2])
assert abs(points(new, 740)[:, 2]).max() < 630
for side in [-1, 1]:
    panel = tris(new, 741, 15)
    heights = np.arange(932, 990, .5)
    hits = np.isfinite([ray_depth(panel, 2, 1300, y, side) for y in heights])
    assert np.count_nonzero(hits[1:] & ~hits[:-1]) == 5  # panou și patru fante
for i in [152, 153]:
    assert np.max(abs(np.ptp(points(new, i), axis=0)-np.ptp(points(old, i), axis=0))) < 3
print('OK • 456 raze sub semnalizare, prinderi sub capotă, oglinzi, fante și gabaritele barei')
