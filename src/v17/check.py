"""Verificări pe fișierul HTML exportat, inclusiv contactul cu panoul."""
import csv
import numpy as np
from atlas import Atlas, BASE, OUT
from geometry import surface

old = Atlas(BASE/'W201_V16.html')
new = Atlas(OUT/'W201_V17.html')
assert old.g['nodes'] == new.g['nodes'][:1407]
assert new.g['scenes'][0]['nodes'] == old.g['scenes'][0]['nodes']+[1407,1408]
changed = set(range(137,145)) | {1407,1408,76,77,146,147,150,152,153,633,649,1098}
assert new.buf[:len(old.buf)] == old.buf
assert len(new.data['registry']) == 184
assert 'EXTERIOR V17' in new.post and 'W201 Atlas V17' in new.pre
with (BASE/'Geometrie_V16.csv').open(encoding='utf-8-sig') as file:
    old_rows = list(csv.reader(file, delimiter=';'))[1:]
SEAM = .6935-.001
with (OUT/'Geometrie_V17.csv').open(encoding='utf-8-sig') as file:
    header, *rows = csv.reader(file, delimiter=';')
assert len(rows) == len(set(r[0] for r in rows)) == 1252
assert sum(int(r[11]) for r in rows) == sum(r['faces'] for r in new.data['registry']) == 2549442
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

# Ornamentul de sub faruri, ID 147: fâșie închisă, simetrică, fără intersecții cu vecinii.
def triangles_of(atlas, part):
    v, f = atlas.mesh(part)
    return v[f]


def triangles(atlas, i):
    return np.vstack([atlas.mesh(p)[0][atlas.mesh(p)[1]] for p in atlas.parts(i)]).astype(float)


def crossings(segments, t):
    """Numărul de segmente care traversează triunghiurile t."""
    a, e1, e2 = t[:,0], t[:,1]-t[:,0], t[:,2]-t[:,0]
    lo, hi = t.min(1), t.max(1)
    count = 0
    for s0, s1 in segments:
        m = (np.minimum(s0,s1) <= hi).all(1) & (np.maximum(s0,s1) >= lo).all(1)
        if not m.any():
            continue
        d = s1-s0
        p = np.cross(d, e2[m])
        det = (e1[m]*p).sum(1)
        ok = abs(det) > 1e-15
        det = np.where(ok, det, 1)
        r = s0-a[m]
        u = (r*p).sum(1)/det
        q = np.cross(r, e1[m])
        v = (d*q).sum(1)/det
        w = (e2[m]*q).sum(1)/det
        # Traversare propriu-zisă: contactul în vârfuri sau pe muchii comune (sudura) nu contează.
        count += (ok & (u > 1e-7) & (v > 1e-7) & (u+v < 1-1e-7) & (w > 1e-4) & (w < 1-1e-4)).any()
    return count


(trim,) = new.parts(147)
assert trim['material'] == 15 == new.parts(77)[0]['material']
v, f = new.mesh(trim)
n = new.read(trim['attributes']['NORMAL'])
assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n,axis=1), 1) and f.max() < len(v)
a, b, c = v[f].astype(float).transpose(1,0,2)
assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min() > 1e-14
row = next(r for r in rows if r[0]=='147')
assert int(row[11]) == len(f) and row[-1] == 'V17' and row[4] == '88/030:29'
assert np.allclose(np.ptp(v,axis=0)[[0,2,1]]*1000, list(map(float,row[8:11])), atol=.0051)
assert new.data['geo9']['Bară față'][2][4] == 17
for side in (1,-1):
    half = v[v[:,2]*side > 0]
    # De la grila 709 (Z 353 mm) până la rostul de la capătul farului (Z 693,5 mm, joc 1,5 mm).
    assert .355 < abs(half[:,2]).min() < .362 and np.isclose(abs(half[:,2]).max(), .6925, atol=3e-5)
    # Muchia de jos este dreaptă sub far: aceeași înălțime pe toată porțiunea |Z| < 620 mm.
    # Nivelul muchiei de jos (peretele ascuns din spate coboară mai jos, spre bară).
    base = half[half[:,1] > .5445][:,1].min()
    assert half[:,1].min() > .5395
    front = half[abs(half[:,2]) < .62]
    assert .544 <= base < .549 and half[:,1].max() <= .5715
    low = front[(front[:,1] > base-1e-6) & (front[:,1] < base+.00005)]
    assert np.ptp(low[:,1]) < 1e-6, np.ptp(low[:,1])
    # Sub far rămâne sub dispersor (564 mm), sub aripă urcă până sub marginea ei (566–572 mm).
    assert half[abs(half[:,2]) < .69][:,1].max() <= .5636
assert np.allclose(np.sort(v[v[:,2]>0],axis=0), np.sort(v[v[:,2]<0]*[1,1,-1],axis=0), atol=1e-6)
# Volume închise: fiecare muchie aparține la două fețe, orientate spre exterior.
corners = np.unique(v.round(7), axis=0, return_inverse=True)[1].ravel()[f]
edges = np.sort(np.vstack([corners[:,[j,(j+1)%3]] for j in range(3)]), axis=1)
assert set(np.unique(edges, axis=0, return_counts=True)[1]) == {2}
for side in (1,-1):
    mask = (v[f][:,:,2] * side > 0).all(1)
    t = v[f][mask].astype(float)
    centre = t.reshape(-1,3).mean(0)
    vol = np.einsum('ij,ij->i', t[:,0]-centre, np.cross(t[:,1]-centre, t[:,2]-centre)).sum()/6
    assert vol > 1.5e-6, vol
# Golul vechi: sub far rămâne doar rostul spre bară, de cel mult 3,5 mm.
def height(t, z):
    """Cel mai înalt punct al secțiunii verticale Z = z."""
    d = t[:,:,2]-z
    best = -1
    for a, b in ((0,1),(1,2),(2,0)):
        cut = d[:,a]*d[:,b] < 0
        y = t[cut,a,1]+(t[cut,b,1]-t[cut,a,1])*d[cut,a]/(d[cut,a]-d[cut,b])
        best = max(best, y.max(initial=-1))
    return best


bar = triangles(new,150)
for z in (.40,.50,.60):
    for side in (1,-1):
        top = height(bar, side*z)
        assert 0 < base-top < .0065, (z, top)
mesh = triangles(new,147)
lo, hi = mesh.reshape(-1,3).min(0)-.01, mesh.reshape(-1,3).max(0)+.01
own = np.vstack([mesh[:,[0,1]],mesh[:,[1,2]],mesh[:,[2,0]]])
near = 0
for i, node in enumerate(new.g['nodes']):
    if 'mesh' not in node or i == 147:
        continue
    t = triangles(new,i)
    t = t[((t.min(1) <= hi) & (t.max(1) >= lo)).all(1)]
    if len(t):
        near += 1
        other = np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
        assert crossings(own,t) == crossings(other,mesh) == 0, node['name']
assert near >= 25
# Aripile 76/77: geometria V16 rămâne neschimbată, iar prelungirea de sub semnalizare continuă
# aceeași primitivă vopsită, sudată pe vârfurile pielii exterioare de pe marginea V16.
for i, side in ((76,-1),(77,1)):
    assert all(a == b for a, b in zip(old.parts(i)[1:], new.parts(i)[1:]))
    (v0, f0), (v1, f1) = old.mesh(old.parts(i)[0]), new.mesh(new.parts(i)[0])
    assert np.array_equal(v1[:len(v0)], v0) and np.array_equal(f1[:len(f0)], f0)
    assert 'COLOR_0' in new.parts(i)[0]['attributes']
    lip = v1[len(v0):]
    added = f1[len(f0):]
    shared = np.intersect1d(added.ravel(), f0.ravel())
    assert len(shared) >= 10 and (added >= len(v0)).any()
    strip = new.mesh(new.parts(147)[0])[0]
    strip = strip[strip[:,2]*side > 0]
    # Rostul de 2 mm de la capătul farului: buza începe după fâșie, fără vârfuri mai apropiate de 1,2 mm.
    gap = np.linalg.norm(lip[:,None,:].astype(float)-strip[None,:,:], axis=2).min()
    row = next(r for r in rows if r[0]==str(i))
    assert len(f1)-len(f0) == int(row[11])-int(next(r for r in old_rows if r[0]==str(i))[11])
    assert (lip[:,2]*side).min() > (strip[:,2]*side).max() and gap > .0012, gap
    # Marginea de jos dreaptă, la același nivel cu fâșia; spre roată se termină în buza pasajului.
    assert np.isclose(lip[:,1].min(), base, atol=1e-6) and lip[:,0].max() < -1.76
    row = next(r for r in rows if r[0]==str(i))
    assert int(row[11]) == sum(len(new.mesh(p)[1]) for p in new.parts(i)) and row[-1] == 'V17'
    t = v1[f1[len(f0):]].astype(float)
    lo, hi = t.reshape(-1,3).min(0)-.01, t.reshape(-1,3).max(0)+.01
    own = np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    for j, node in enumerate(new.g['nodes']):
        if 'mesh' not in node:
            continue
        other = [v1[f1[:len(f0)]]]+[new.mesh(p)[0][new.mesh(p)[1]] for p in new.parts(j)[1 if j == i else 0:]] if j == i else [triangles(new,j)]
        for o in other:
            o = o.astype(float)[((o.min(1) <= hi) & (o.max(1) >= lo)).all(1)]
            if len(o):
                edges = np.vstack([o[:,[0,1]],o[:,[1,2]],o[:,[2,0]]])
                assert crossings(own,o) == crossings(edges,t) == 0, (i, node['name'])

# Garnitura bară–aripă 146: cauciuc, sub marginea de jos, retrasă din fața aripii, fără intersecții.
(seal,) = new.parts(146)
assert seal['material'] == 14
v, f = new.mesh(seal)
assert v[:,1].max() < base and len(f) == int(next(r for r in rows if r[0]=='146')[11])
t = v[f].astype(float)
lo, hi = t.reshape(-1,3).min(0)-.01, t.reshape(-1,3).max(0)+.01
own = np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
for j, node in enumerate(new.g['nodes']):
    if 'mesh' in node and j != 146:
        o = triangles(new,j)
        o = o[((o.min(1) <= hi) & (o.max(1) >= lo)).all(1)]
        if len(o):
            edges = np.vstack([o[:,[0,1]],o[:,[1,2]],o[:,[2,0]]])
            assert crossings(own,o) == crossings(edges,t) == 0, ('146', node['name'])

# Garniturile inferioare ale farurilor 633/649: tăiate la rost, cu capac, restul ca în V16.
for i in (633, 649):
    v, f = new.mesh(new.parts(i)[0])
    v0, f0 = old.mesh(old.parts(i)[0])
    assert abs(v[:,2]).max() <= SEAM+1e-6 and abs(v0[:,2]).max() > .71
    a, b, c = v[f].astype(float).transpose(1,0,2)
    assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min() > 1e-14
    corners = np.unique(v.round(7), axis=0, return_inverse=True)[1].ravel()[f]
    edges = np.sort(np.vstack([corners[:,[j,(j+1)%3]] for j in range(3)]), axis=1)
    counts = np.unique(edges, axis=0, return_counts=True)[1]
    assert (counts <= 2).all()

# Nodul 1098: lipsește doar cutia de colț din fața roților, restul triunghiurilor sunt cele din V16.
assert [p['material'] for p in new.parts(1098)] == [135,15]
for before, after in zip(old.parts(1098)[1:], new.parts(1098)):
    a, b = triangles_of(old, before), triangles_of(new, after)
    c = a.mean(1)
    corner = (c[:,0] < -1.757) & (c[:,1] > .536) & (abs(c[:,2]) > .68)
    assert np.array_equal(np.sort(a[~corner].reshape(len(b),-1),axis=0), np.sort(b.reshape(len(b),-1),axis=0))
row = next(r for r in rows if r[0]=='1098')
assert int(row[11]) == 82 == sum(len(new.mesh(p)[1]) for p in new.parts(1098)) and row[-1] == 'V17'
assert new.data['geo9']['Structură față'][0][4] == 17
print('V17 OK • 8 bandouri, 2 praguri, ambele bare, ornamentul sub faruri, aripile prelungite, garniturile farurilor și bară–aripă, colțul 1098 •', near,
      'vecini fără intersecții • 1252 poziții • 2549442 triunghiuri')
