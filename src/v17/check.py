"""Verificări pe fișierul HTML exportat, inclusiv contactul cu panoul."""
import csv
import numpy as np
from atlas import Atlas, BASE, OUT
from geometry import surface

old = Atlas(BASE/'W201_V16.html')
new = Atlas(OUT/'W201_V17.html')
assert old.g['nodes'] == new.g['nodes'][:1407]
assert new.g['scenes'][0]['nodes'] == old.g['scenes'][0]['nodes']+[1407,1408]
changed = set(range(137,145)) | {1407,1408,150,152,153}
assert new.buf[:len(old.buf)] == old.buf
assert len(new.data['registry']) == 184
assert 'EXTERIOR V17' in new.post and 'W201 Atlas V17' in new.pre
with (OUT/'Geometrie_V17.csv').open(encoding='utf-8-sig') as file:
    header, *rows = csv.reader(file, delimiter=';')
assert len(rows) == len(set(r[0] for r in rows)) == 1252
assert sum(int(r[11]) for r in rows) == sum(r['faces'] for r in new.data['registry']) == 2542504
assert {int(r[0]) for r in rows if r[-1]=='V17'} == changed
for i, node in enumerate(new.g['nodes']):
    if 'mesh' in node and i not in changed:
        assert old.parts(i) == new.parts(i)
for row in rows[:10]:
    i = int(row[0])
    side = -1 if i%2 else 1
    parts = new.parts(i)

    panel, indices = new.mesh(parts[0])
    triangles = panel[indices]*[1000,1000,side*1000]
    if i in (139,140):
        # Capătul rotunjit rămâne aproape de bordura 1110, inclusiv în colț.
        x,h,z = (panel*[1000,1000,side*1000]).T
        lip = (x>1450)&(x<1550)&(h>520)
        assert lip.any() and z[lip].max() < 837
        assert x[lip].min() < 1490 and h[lip].max()>548
    if i >= 1407:
        assert len(parts) == 1 and not row[4]
        assert panel[:,1].max() < .234 and np.ptp(panel[:,0]) > 1.62
    elif i in (137,138):
        assert np.isclose(panel[:,1].min(), .228)
    else:
        assert panel[:,1].min() > .234
        if i in (141,142):
            assert panel[:,0].max() < .215 and np.ptp(panel[:,0]) < 1.08
    points = []
    count = 0
    xmin, xmax = triangles[:,:,0].min(axis=1), triangles[:,:,0].max(axis=1)
    for p in parts:
        v, f = new.mesh(p)
        points.append(v)
        count += len(f)
        n = new.read(p['attributes']['NORMAL'])
        assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n,axis=1), 1)
        assert f.max() < len(v) and np.min(side*v[:,2]) > .65
        a, b, c = v[f].astype(float).transpose(1,0,2)
        cross = np.cross(b-a,c-a)
        assert np.linalg.norm(cross, axis=1).min() > 1e-14
        assert (cross*a).sum() > 0
        edges = np.vstack([f[:,[j,(j+1)%3]] for j in range(3)])
        assert np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1].tolist() == [2]*len(edges[::2])
        if side > 0:
            other = new.mesh(next(q for q in new.parts(i-1) if q['material']==p['material']))[0]
            assert np.allclose(v,other*[1,1,-1],atol=.0002)
        if p['material']==22:
            continue
        rings = (v*[1000,1000,side*1000]).reshape(-1,10,3)
        for ring in rings:
            for x,y,z in ring[[0,-1]]:
                depth = z-surface(triangles[(xmin <= x) & (xmax >= x)],x,y)
                assert abs(depth-(-.65 if p['material']==178 else 2.6)) < .01
    assert count == int(row[11])
    assert np.allclose(np.ptp(np.vstack(points),axis=0)[[0,2,1]]*1000,
                       list(map(float,row[8:11])), atol=.0051)
    assert new.data['geo9'][new.g['nodes'][i]['name']][0][4] == 17
def section(i, height):
    v, f = new.mesh(new.parts(i)[0])
    t = v[f].astype(float)*1000
    a = t.reshape(-1,3)
    b = np.roll(t, -1, axis=1).reshape(-1,3)
    cut = (a[:,1] < height) & (b[:,1] >= height)
    a, b = a[cut], b[cut]
    x = a[:,0]+(height-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1])
    return x.min(), x.max()


for shift in (0,1):
    for height in np.arange(245.5, 526, 2):
        front = section(141+shift, height)
        rear = section(143+shift, height)
        gaps = [front[0]-section(137+shift,height)[1], rear[0]-front[1]]
        if height > 312:
            gaps.append(section(139+shift,height)[0]-rear[1])
        assert all(2 < gap < 6 for gap in gaps), (height,gaps)
# Materiale și geometrie după reîncărcarea atlasului.
assert [p['material'] for p in new.parts(152)] == [22]
for i in [150,152,153]:
    before = np.vstack([old.mesh(p)[0] for p in old.parts(i)])
    after = np.vstack([new.mesh(p)[0] for p in new.parts(i)])
    row = next(r for r in rows if int(r[0])==i)
    assert int(row[11]) == sum(len(new.mesh(p)[1]) for p in new.parts(i))
    assert np.allclose(np.ptp(after,axis=0)[[0,2,1]]*1000,list(map(float,row[8:11])),atol=.0051)
    if i == 153:
        assert np.isclose(after[:,0].max(),before[:,0].max())
        assert np.allclose(np.ptp(after,axis=0)*1000,[324.84,238.43,1518.37],atol=.01)
    else:
        assert np.array_equal(before.min(0), after.min(0))
        assert np.array_equal(before.max(0), after.max(0))
    assert new.data['geo9'][row[2]][5 if i==150 else i-152][4]==17

def area(atlas, part):
    v, f = atlas.mesh(part)
    assert np.isfinite(v).all() and f.max()<len(v)
    a,b,c = v[f].astype(float).transpose(1,0,2)
    sizes = np.linalg.norm(np.cross(b-a,c-a),axis=1)
    assert sizes.min()>1e-14
    return sizes.sum()/2


for i, lower in [(150,.396),(153,.388)]:
    assert [p['material'] for p in new.parts(i)] == [22,185,178,185]
    paint, black = new.parts(i)[:2]
    for part in new.parts(i):
        assert area(new,part)>0
        assert np.isfinite(new.read(part['attributes']['NORMAL'])).all()
    if i == 150:
        assert np.isclose(area(old,old.parts(i)[0]),area(new,paint)+area(new,black),rtol=1e-6)
    x,y,z = new.mesh(black)[0].T
    assert np.allclose([y.min(),y.max()],[lower,.530])
    for side in (-1,1):
        mask = z*side > .65
        if i==150:
            assert np.max(x[mask]-.35*(y[mask]-.39)) <= -1.80599
        else:
            assert np.min(x[mask]-.35*(y[mask]-.533)) >= 1.98799

# Verificarea rostului oblic pe ambele părți în secțiuni orizontale.
for i, side in [(139,-1),(140,1)]:
    for height in range(302,529,2):
        v,f = new.mesh(new.parts(153)[0])
        t = v[f].astype(float)*1000
        a = t.reshape(-1,3)
        b = np.roll(t,-1,axis=1).reshape(-1,3)
        mask = (a[:,1]<height)&(b[:,1]>=height)&(a[:,2]*side>650)
        a,b = a[mask],b[mask]
        x = a[:,0]+(height-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1])
        gap = x.min()-section(i,height)[1]
        assert 3<gap<8, (i,height,gap)
print('V17 OK • 8 bandouri, 2 praguri și ambele bare • 1252 poziții • 2542504 triunghiuri')
