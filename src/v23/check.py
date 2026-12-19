"""Controale pe atlasul V23 reconstruit: integritate, piese păstrate, bord, volan și consolă."""
import csv

import numpy as np

import rebuild

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V23.html'), Atlas(BASE/'W201_V22.html')
with (OUT/'Geometrie_V23.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V22.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V23'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V22')


from solid import ray_depth
from wheel import local

# Toate fețele revizuite sunt finite. Textura de furnir trebuie să rămână unică.
assert len(new.g['materials']) == len(old.g['materials'])+1
assert new.g['materials'][:-1] == old.g['materials']
assert [i for i in rows for p in new.parts(i) if p['material']==221] == [481]
for i in changed:
    for p in new.parts(i):
        v,n,f,c,t = new.data_of(p)
        for array in (c,t):
            assert array is None or np.isfinite(array).all()
        a,b,d = v[f].transpose(1,0,2)
        assert np.all(np.linalg.norm(np.cross(b-a,d-a),axis=1)>1e-9), i
for side in (-1,1):
    for x in (-945,-905,-875):
        for z in (688,695,704,714,719):
            assert ray_depth(tris(new,203),1,x,side*z,1)>838
plate = tris(new,481,221)
for x,z in [(-404,0),(-486,39),(-486,-40),(-345,-76)]+[(x,z) for x in (-437,-389) for z in (-80,80)]:
    assert np.isnan(ray_depth(plate,1,x,z,1)), (x,z)
for x,z in [(-505,0),(-328,0),(-412,80),(-412,-80)]:
    assert abs(ray_depth(plate,1,x,z,1)-562)<.01
assert points(new,441)[:,1].min()>points(new,439)[:,1].max()
assert points(new,483)[:,0].max()<plate[:,:,0].min()
assert points(new,484)[:,0].min()>plate[:,:,0].max()
assert points(new,494)[:,2].min()>0 and points(new,979)[:,2].max()<0
hazard = points(new,494)
assert hazard[:,1].max()<570 and hazard[:,1].min()<562
assert abs(hazard[:,0].mean()+486)<5 and 26<=hazard[:,2].min()+.01
assert not any(p['material']==38 for p in new.parts(493))
assert any(abs(z)<7 and 795<y<820 and x>-626 for x,y,z in points(new,493))
rim = local(points(new,1209,168))
radius = np.linalg.norm(rim[:,1:],axis=1)
assert 205<radius.max()<207 and np.allclose((rim[:,2].max()+rim[:,2].min())/2,0,atol=.2)
assert np.allclose(points(new,1214),points(old,1214))
print('OK • furnir doar pe 481, opt decupaje, tăvi, poziția comenzilor și raza volanului')
