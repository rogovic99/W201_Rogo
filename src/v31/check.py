"""Controale pe atlasul V31 reconstruit: integritate, piese păstrate, centuri."""
import csv

import numpy as np


import rebuild
from manifold3d import Manifold, OpType
import belts


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V31.html'), Atlas(BASE/'W201_V30.html')
with (OUT/'Geometrie_V31.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V30.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V31'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V30')

for make in (belts.retractor,belts.guide,belts.anchor,belts.shoulder,belts.latch,lambda: belts.latch(False)):
    solids = [s for group in make().values() for s in group]
    assert all(s.status().name=='NoError' and s.volume()>0 for s in solids)
    union = Manifold.batch_boolean(solids,OpType.Add)
    assert union.status().name=='NoError'
    assert len([s for s in union.decompose() if s.volume()>.01])==1, make

for i in range(403,407):
    for p,q in zip(new.parts(i),new.parts(i+8),strict=True):
        assert p['material']==q['material']
        v,n,f,*_ = new.data_of(p)
        w,m,g,*_ = new.data_of(q)
        assert np.allclose(v*[1,1,-1],w) and np.allclose(n*[1,1,-1],m)
        assert np.array_equal(f[:,::-1],g)
for i in (404,412):
    strap = points(new,i,63)
    assert 279<strap[:,1].min()<280 and 1040<strap[:,1].max()<1042
    assert 534<abs(strap[:,2]).min()<535 and 763<abs(strap[:,2]).max()<765
    assert len(new.parts(i))==4
for i in (407,415):
    red = points(new,i,38)
    assert 541<red[:,1].max()<543
    assert bool((red[:,1]<320).any()) == (i==407)
# Pinii mufei sunt singurele adaosuri metalice pe stânga.
left,right = points(new,407,32),points(new,415,32)
assert np.allclose(left[:len(right)]*[1,1,-1],right)
assert len(left)>len(right) and np.all(left[len(right):,1]<315)
print('OK • ansambluri conectate, simetrie laterală, trasee, butoane și mufă șofer')
