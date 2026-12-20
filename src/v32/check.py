"""Controale pe atlasul V32 reconstruit: integritate, piese păstrate, centuri."""
import csv

import numpy as np


import rebuild
import pillars
from solid import ray_depth
from manifold3d import Manifold, OpType


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V32.html'), Atlas(BASE/'W201_V31.html')
with (OUT/'Geometrie_V32.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V31.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V32'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V31')

slider = Manifold.batch_boolean(sum(pillars.slider().values(), []), OpType.Add)
assert len(slider.decompose())==1 and slider.volume()>0
for pillar,trim,ring,sign in [(308,861,864,1),(300,866,869,-1)]:
    # La fiecare deschidere rămâne numai peretele exterior original.
    sheet = tris(new,pillar)*[1,1,sign]
    source = tris(old,pillar)*[1,1,sign]
    cover = tris(new,trim)*[1,1,sign]
    frame = tris(new,ring)*[1,1,sign]
    for x,y in [(216,1074), (212,1074), (220,1074), (196,1031), (218,1031), (240,1031)]:
        outer = ray_depth(source,2,x,y,1)
        assert np.isclose(ray_depth(sheet,2,x,y,-1),outer,atol=.02),(pillar,x,y)
        for surface in (cover,frame):
            assert np.isnan(ray_depth(surface,2,x,y,-1)), (trim,x,y)
    assert ray_depth(sheet,2,216,1064,-1)<580
    assert np.isfinite(ray_depth(frame,2,218,1111,-1))
    # Cele două inele de la polița spate rămân pe nodurile comune cu ramele.
    rear = tris(old,ring)
    assert np.array_equal(rear[rear[:,:,0].mean(1)>1000],tris(new,ring)[:200])
for left,right in [(861,866),(864,869)]:
    a,b = points(new,left),points(new,right)
    a,b = a[a[:,0]<500],b[b[:,0]<500]*[1,1,-1]
    assert np.allclose([a.min(0),a.max(0)],[b.min(0),b.max(0)],atol=.02)
print('OK • ferestre libere, exterior și inele spate păstrate, rame conectate')
