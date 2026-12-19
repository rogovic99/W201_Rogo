"""Controale pe atlasul V22 reconstruit: integritate, piese păstrate, scaune și simetrie."""
import csv

import numpy as np

import rebuild

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V22.html'), Atlas(BASE/'W201_V21.html')
with (OUT/'Geometrie_V22.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V21.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V22'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V21')


from solid import ray_depth
from manifold3d import Manifold, Mesh

for i in changed:
    triangles = tris(new, i)
    v, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    solid = Manifold(Mesh(v.astype('f4'), indices.reshape(-1, 3).astype('uint32')))
    assert solid.volume() > 0 and solid.genus() == 0 and solid.num_tri() == len(triangles), i
    assert np.isfinite(new.data_of(new.parts(i)[0])[4]).all()
for i in (1017, 1019, 1022):
    right = tris(new, i).copy()
    right[:,:,2] += 750
    assert np.allclose(right, tris(new, i+12), atol=.0001)

for base, side in ((1017,-1),(1029,1)):
    cushion, back, panel = (tris(new,base+k) for k in (0,2,3))
    for x in (-320,-150,0,85):
        for y in (345,365,385,400):
            inside = ray_depth(cushion,2,x,y,-side)
            carpet = ray_depth(tris(new,771),2,x,y,side)
            assert side*(inside-carpet)>10
    for y in (450,530,620,740,880,985):
        for z in (175,375,575):
            contact = ray_depth(back,0,y,side*z,1)
            assert ray_depth(panel,0,y,side*z,-1)<contact<ray_depth(panel,0,y,side*z,1)
    for z in (290,375,460):
        assert ray_depth(cushion,1,-95,side*z,1)+4 < ray_depth(cushion,1,-95,side*(z+18),1)
print('OK • volume închise, simetrie, canale, panouri și degajare față de mochetă')
