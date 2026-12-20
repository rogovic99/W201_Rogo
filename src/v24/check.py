"""Controale pe atlasul V24 reconstruit: integritate, piese păstrate, bord, volan și consolă."""
import csv

import numpy as np

import rebuild
from solid import ray_depth
from tunnel import CUTS

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V24.html'), Atlas(BASE/'W201_V23.html')
with (OUT/'Geometrie_V24.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V23.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V24'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V23')

assert [i for i in rows for p in new.parts(i) if p['material']==221] == [481]
plate = tris(new,481,221)
assert len(CUTS) == 6
for x,z,l,w,r in CUTS:
    assert np.isnan(ray_depth(plate,1,x,z,1)), (x,z)
    for side in (-1,1):
        assert np.isfinite(ray_depth(plate,1,x,z+side*(w/2+1),1)), (x,z)
for i,z in [(494,39),(979,-39)]:
    v = points(new,i)
    assert np.allclose((v.max(0)+v.min(0))[[0,2]]/2, [-493,z], atol=2)
v = points(new,497)
for x in (-490,-440):
    for z in (-65,65):
        assert ray_depth(tris(new,497),1,x,z,1)>562
button = points(new,498)
assert button[:,1].min()>points(new,493)[:,1].max()
assert button[:,2].min()>0 and np.ptp(button[:,2])>np.ptp(button[:,1])
dash = tris(new,203)
a,b,c,d,e = [ray_depth(dash,1,-650,z,1) for z in (-200,0,100,370,650)]
assert a<b<c<d and d>e and 85<d-a<95
assert np.isfinite(ray_depth(dash,0,784,245,1))
print('OK • placă, patru taste, avarii, rolă, lunetă și profilul planșei')
