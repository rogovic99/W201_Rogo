"""Verificări pe fișierul HTML exportat, inclusiv contactul cu panoul."""
import csv
import numpy as np
from atlas import Atlas, BASE, OUT
from geometry import surface

old = Atlas(BASE/'W201_V16.html')
new = Atlas(OUT/'W201_V17.html')
assert old.g['nodes'] == new.g['nodes']
assert new.buf[:len(old.buf)] == old.buf
assert len(new.data['registry']) == 182
assert 'BANDOURI V17' in new.post and 'W201 Atlas V17' in new.pre
with (OUT/'Geometrie_V17.csv').open(encoding='utf-8-sig') as file:
    header, *rows = csv.reader(file, delimiter=';')
assert len(rows) == len(set(r[0] for r in rows)) == 1250
assert sum(int(r[11]) for r in rows) == sum(r['faces'] for r in new.data['registry']) == 2502202
assert {int(r[0]) for r in rows if r[-1]=='V17'} == set(range(137,145))
for i, node in enumerate(new.g['nodes']):
    if 'mesh' in node and i not in range(137,145):
        assert old.parts(i) == new.parts(i)
for row in rows[:8]:
    i = int(row[0])
    side = -1 if i%2 else 1
    parts = new.parts(i)
    assert parts[0] == old.parts(i)[0]
    panel, indices = new.mesh(parts[0])
    triangles = panel[indices]*[1000,1000,side*1000]
    points = [panel]
    count = len(indices)
    for p in parts[1:]:
        v, f = new.mesh(p)
        points.append(v)
        count += len(f)
        n = new.read(p['attributes']['NORMAL'])
        assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n,axis=1), 1)
        assert f.max() < len(v) and np.min(side*v[:,2]) > .7
        a, b, c = v[f].astype(float).transpose(1,0,2)
        cross = np.cross(b-a,c-a)
        assert np.linalg.norm(cross, axis=1).min() > 1e-14
        assert (cross*a).sum() > 0
        edges = np.vstack([f[:,[j,(j+1)%3]] for j in range(3)])
        assert np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1].tolist() == [2]*len(edges[::2])
        rings = (v*[1000,1000,side*1000]).reshape(-1,10,3)
        for ring in rings:
            for x,y,z in ring[[0,-1]]:
                depth = z-surface(triangles,x,y)
                assert abs(depth-(-.65 if p['material']==178 else 2.6)) < .01
        if side > 0:
            other = new.mesh(next(q for q in new.parts(i-1) if q['material']==p['material']))[0]
            assert np.allclose(v,other*[1,1,-1],atol=.0002)
    assert count == int(row[11])
    assert np.allclose(np.ptp(np.vstack(points),axis=0)[[0,2,1]]*1000,
                       list(map(float,row[8:11])), atol=.0051)
    assert new.data['geo9'][new.g['nodes'][i]['name']][0][4] == 17
print('V17 OK • 8 bandouri • 1250 poziții • 2502202 triunghiuri')
