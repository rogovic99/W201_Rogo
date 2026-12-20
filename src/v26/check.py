"""Controale pe atlasul V26 reconstruit: integritate, piese păstrate, bord, volan și consolă."""
import csv

import numpy as np

import rebuild
from solid import ray_depth
from wheel import local

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V26.html'), Atlas(BASE/'W201_V25.html')
with (OUT/'Geometrie_V26.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V25.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V26'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V25')

# Distanțele dintre cele trei rame și acoperirea carcasei sub cozoroc.
dash,case=tris(new,203),tris(new,185)
for z in [160,180,210,280,370,480,550,580]:
    for x in [-669,-662,-650]:
        assert ray_depth(dash,1,x,z,1)>ray_depth(case,1,x,z,1)
for i,z,n in [(187,484,3),(188,370,1),(189,256,3)]:
    assert abs(np.mean([points(new,i)[:,2].min(),points(new,i)[:,2].max()])-z)<.1
    assert sum(p['material']==39 for p in new.parts(i))>=n
    assert ray_depth(tris(new,i),0,862,z,1)>-657.5
assert np.ptp(points(new,190)[:,2])<80
for i,z in [(211,646),(493,80)]:
    t=tris(new,i)
    for sign in (-1,1):
        for y in range(788,829,8):
            assert ray_depth(t,0,y,sign*(z+16),1)>-632
        assert ray_depth(t,0,792,sign*(z+16),1)<-640
for z in [-75,75]:
    assert ray_depth(tris(new,439),0,703,z,1)>-594
    assert ray_depth(tris(new,438,201),0,703,z+25,1)>-611
    assert ray_depth(tris(new,438,38),0,703,z-25,1)>-611
assert np.isclose(np.ptp(points(new,978)[:,2]),180)
assert not {140,141}.intersection(p['material'] for p in new.parts(978))
for j in range(6):
    assert ray_depth(tris(new,978),0,622,30-17.5*j,1)>-605.5
r=np.linalg.norm(local(points(new,1209))[:,1:],axis=1)
assert 204<max(r)<206
print('OK • profil, cadrane, grile, arce termice, memorii și coroană')
