"""Controale pe atlasul V28 reconstruit: integritate, piese păstrate, scaune."""
import csv

import numpy as np

from manifold3d import Manifold, Mesh
import rebuild
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V28.html'), Atlas(BASE/'W201_V27.html')
with (OUT/'Geometrie_V28.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V27.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V28'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V27')

for i in rebuild.seats.DETAILS:
    for p,q in zip(new.parts(i),new.parts(i+12),strict=True):
        assert p['material']==q['material']
        v,n,f,*_ = new.data_of(p)
        w,m,g,*_ = new.data_of(q)
        assert np.allclose(v*[1,1,-1],w) and np.allclose(n*[1,1,-1],m)
        assert np.array_equal(f[:,::-1],g)
        a,b,c = v[f].transpose(1,0,2)
        assert np.einsum('ij,ij->',a,np.cross(b-a,c-a))>0

for k,center in [(0,-375),(12,375)]:
    back,panel = tris(new,1019+k),tris(new,1020+k)
    for y in (475,545,675,810,932,965):
        y = rebuild.upholstery.height(y)
        for z in (-175,0,175):
            gap = ray_depth(panel,0,y,center+z,1)-ray_depth(back,0,y,center+z,1)
            assert 5 < gap < 14, (y,z,gap)
    # Firele textile rămân în fața panoului. Numai cadrul îl poate atinge.
    net = points(new,1021+k,149)
    assert np.min(net[:,0]-rebuild.seats.rear(420+(net[:,1]-420)/rebuild.upholstery.RATIO))>10
    assert 338 < np.ptp(points(new,1021+k)[:,2]) < 346
    rods = points(new,1023+k,32)
    assert np.allclose(np.abs(rods[:,2]-center).min(),67,atol=.1)
    assert np.allclose(np.abs(rods[:,2]-center).max(),79,atol=.1)
    knob = points(new,1027+k,35)
    assert np.allclose((knob.min(0)+knob.max(0))[:2]/2,[130,420],atol=.1)
print('OK • simetrie, orientare, profil panou, plasă, tije și axe rozete')


for i in rebuild.upholstery.IDS:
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
    for x in (-295,-150,0,85):
        for y in (345,365,385,400):
            inside = ray_depth(cushion,2,x,y,-side)
            carpet = ray_depth(tris(new,771),2,x,y,side)
            assert side*(inside-carpet)>10
    for y in (450,530,620,740,880,985):
        y = rebuild.upholstery.height(y)
        for z in (205,375,545):
            contact = ray_depth(back,0,y,side*z,1)
            assert ray_depth(panel,0,y,side*z,-1)<contact<ray_depth(panel,0,y,side*z,1)
    for z in (298,375,452):
        assert ray_depth(cushion,1,-95,side*z,1)+4 < ray_depth(cushion,1,-95,side*(z+18),1)
print('OK • volume închise, simetrie, canale, panouri și degajare față de mochetă')

for base,side in ((1017,-1),(1029,1)):
    cushion,back = tris(new,base),tris(new,base+2)
    head = points(new,base+5)
    assert 180 < np.ptp(head[:,1]) < 182
    assert head[head[:,1]>1150,0].mean() < head[head[:,1]<1020,0].mean()-30
    assert 580 < np.ptp(points(new,base+2)[:,1]) < 595
    assert ray_depth(back,0,550,side*375,-1)-ray_depth(back,0,550,side*584,-1)>50
    assert ray_depth(cushion,1,-275,side*580,1)-ray_depth(cushion,1,-275,side*375,1)>24
print('OK • proporții din profil și sprijin lateral')
