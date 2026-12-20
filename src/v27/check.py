"""Controale pe atlasul V27 reconstruit: integritate, piese păstrate, bord, volan și consolă."""
import csv

import numpy as np

import rebuild
from solid import ray_depth
from wheel import local

from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V27.html'), Atlas(BASE/'W201_V26.html')
with (OUT/'Geometrie_V27.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V26.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V27'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V26')

# Distanțele dintre cele trei rame și acoperirea carcasei sub cozoroc.
dash,case=tris(new,203),tris(new,185)
for z in [160,180,210,280,370,480,550,580]:
    for x in [-669,-662,-650]:
        assert ray_depth(dash,1,x,z,1)>ray_depth(case,1,x,z,1)
# Cele trei cadrane, cele șapte ace și benzile de martori.
for i,z,n in [(187,486,3),(188,370,1),(189,254,3)]:
    v=points(new,i)
    assert abs((v[:,2].max()+v[:,2].min())/2-z)<.1
    assert sum(p['material']==214 for p in new.parts(i))==n
    assert ray_depth(tris(new,i),0,860,z,1)>-657.5
assert np.ptp(points(new,190)[:,2])>90
assert points(new,191)[:,2].min()>410 and points(new,192)[:,2].max()<330
assert points(new,192,216)[:,2].min()<178
assert np.ptp(points(new,1209)[:,2])<412
wheel=new.parts(1209)
for j in (2,3):
    left,right=[local(new.data_of(wheel[k])[0]) for k in (j,j+2)]
    # Comparația se face în planul volanului, inclusiv pe muchiile teșite.
    for sign,vertices in [(-1,left),(1,right)]:
        assert (sign*vertices[:,2]>0).all()
        assert 183<np.linalg.norm(vertices[:,1:],axis=1).max()<188
    assert np.allclose(left.min(0)[:2],right.min(0)[:2],atol=.01)
    assert np.allclose(left.max(0)[:2],right.max(0)[:2],atol=.01)
    assert abs(left[:,2].min()+right[:,2].max())<.01
# Verificarea deschiderilor și a punctelor de prindere pe ambele părți.
arms=local(tris(new,1209))
for sign in (-1,1):
    for y,z in [(38,150),(-111,103)]:
        assert np.isfinite(ray_depth(arms,0,y,sign*z,1))
    for y,z in [(-45,138),(-128,55),(99,80)]:
        assert np.isnan(ray_depth(arms,0,y,sign*z,1))
print('OK • profil, cadrane, ace, martori și simetria spițelor')
