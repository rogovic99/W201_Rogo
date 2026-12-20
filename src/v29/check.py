"""Controale pe atlasul V29 reconstruit: integritate, piese păstrate, banchetă."""
import csv

import numpy as np

from manifold3d import Manifold, Mesh
import rebuild
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V29.html'), Atlas(BASE/'W201_V28.html')
with (OUT/'Geometrie_V29.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V28.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V29'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V28')
for i,x0 in ((131,880),(134,940)):
    tr = tris(new,i)
    v,indices = np.unique(tr.reshape(-1,3),axis=0,return_inverse=True)
    shape = Manifold(Mesh(v.astype('f4'),indices.reshape(-1,3).astype('u4')))
    assert shape.volume()>0 and shape.genus()==0 and shape.num_tri()==len(tr),i
    assert shape.status().name=='NoError'
    assert np.abs(v[(v[:,0]>x0)&(v[:,1]<640),2]).max()<594,i
    assert np.isclose(np.ptp(v[:,2]),1300 if i==131 else 1212,atol=.001)
    assert new.parts(i)[0]['material']==220
    uv = new.data_of(new.parts(i)[0])[4]
    assert np.all((uv>0)&(uv<1))
    # Fiecare dintre cele opt cusături trebuie să fie adâncită și simetrică.
    axis,station,width,sign = (1,680,650,1) if i==131 else (0,825,606,-1)
    for line in (.305,.455,.605,.755):
        for side in (-1,1):
            z = width*line*side
            low = sign*ray_depth(tr,axis,station,z,sign)
            opposite = sign*ray_depth(tr,axis,station,-z,sign)
            assert abs(low-opposite)<.1,(i,z)
            assert all(sign*ray_depth(tr,axis,station,z+d,sign)>low+5 for d in (-19,19)),(i,z)
print('OK • volume închise, canale bilaterale, UV și spațiu în pasajele roților')
