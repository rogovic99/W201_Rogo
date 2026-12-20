"""Controale pe atlasul V25 reconstruit: integritate, piese păstrate, bord, volan și consolă."""
import csv

import numpy as np

import rebuild
from solid import ray_depth
from wheel import local

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V25.html'), Atlas(BASE/'W201_V24.html')
with (OUT/'Geometrie_V25.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V24.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V25'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V24')

# Cuva emblemei, arcul inferior și cele patru reazeme.
pad = local(tris(new,1213))
star = local(tris(new,1214))
assert ray_depth(pad,0,-4,0,1)<ray_depth(star,0,-4,0,1)<ray_depth(pad,0,-4,40,1)
assert ray_depth(pad,1,13,0,-1)>ray_depth(pad,1,13,58,-1)+12
for y in (-35,35):
    for z in (-35,35):
        assert ray_depth(pad,0,y,z+5,-1)<-37
lock = tris(new,1218)
assert ray_depth(lock,0,745,250,1)+2<ray_depth(lock,0,745,255,1)
ink = points(new,1215,216)
assert ink[:,2].min()>520 and ink[:,2].max()>577
assert np.ptp(points(new,1044,216),axis=0)[2]>21
assert ray_depth(tris(new,1044),1,-384,0,1)>752
print('OK • emblemă, arc, patru prinderi, fantă, manetă și grilă')
