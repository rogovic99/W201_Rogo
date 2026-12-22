"""Controale pe atlasul V34 reconstruit: integritate, piese păstrate, ornamente și ghidaje."""
import csv

import numpy as np


import rebuild
import grain
import structure
import trims
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V34.html'), Atlas(BASE/'W201_V33.html')
with (OUT/'Geometrie_V34.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V33.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V34'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V33')

rows34 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 34]
assert len(rows34) == len(changed) and {r[5] for r in rows34} == {g[0] for g in rebuild.GROUPS}

# 2. Formele: evazarea montantului, capacul la nivel, praguri și ornamente de prag.
structure.widen()
for solid in (trims.upper(), structure.lower()[43][0], structure.sill(), *[structure.rail(*r)[107][0] for r in structure.RAILS.values()]):
    assert len(solid.decompose()) == 1 and solid.volume() > 0


def width(t, y):
    """Întinderea pe X a secțiunii orizontale la înălțimea y."""
    x = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        p, q = t[:, a], t[:, b]
        d = (p[:, 1]-y)*(q[:, 1]-y) < 0
        k = (y-p[d, 1])/(q[d, 1]-p[d, 1])
        x.append(p[d, 0]+k*(q[d, 0]-p[d, 0]))
    x = np.concatenate(x)
    return x.min(), x.max()


SIDES = [(1, dict(pillar=308, front=311, rear=312, sill=309, strap=404, anchor=406, trim=861, cover=862, slider=864, guide=405, rails=(782, 783))),
         (-1, dict(pillar=300, front=303, rear=304, sill=301, strap=412, anchor=414, trim=866, cover=867, slider=869, guide=413, rails=(784, 785)))]
for sign, ids in SIDES:
    flip = [1, 1, sign]
    at = lambda i, x, y, side=-1, m=None: ray_depth(tris(new, i, m)*flip, 2, x, y, side)
    trim, cover, slider, strap, guide = [ids[k] for k in ('trim', 'cover', 'slider', 'strap', 'guide')]
    # Proporțiile urmărite din fotografii: circa 106 la mijloc, 180 la rost, 300 la aripi.
    w = [np.ptp(width(tris(new, trim), y)) for y in (406, 700)]+[np.ptp(width(tris(new, cover, 43), 310))]
    assert 176 < w[0] < 182 and 105 < w[1] < 114 and 298 < w[2] < 302, w
    # Tabla rămâne sub ornamente, iar garniturile urmează tabla pe toată înălțimea evazată.
    for y in (305, 330, 360, 420, 500, 600, 700):
        a, b = width(tris(new, ids['pillar']), y), width(tris(new, cover, 43) if y < 403 else tris(new, trim), y)
        assert b[0]+3 < a[0] and a[1] < b[1]-3, (y, a, b)
        # secțiunea locală a garniturilor, lângă montant
        for i, edge in ((ids['front'], a[0]), (ids['rear'], a[1])):
            t = tris(new, i)
            near = width(t[np.abs(t[:, :, 0].mean(1)-219) < 130], y)
            assert min(abs(near[0]-edge), abs(near[1]-edge)) < 9, (i, y, near, edge)
    # Montantul refăcut este închis la cusătura de la Y 760: nicio margine liberă nouă.
    def borders(atlas, i):
        t = np.vstack([atlas.data_of(p)[0][atlas.data_of(p)[2]] for p in atlas.parts(i)[:1]])
        key, idx = np.unique(t.reshape(-1, 3).round(2), axis=0, return_inverse=True)
        idx = idx.reshape(-1, 3)
        e = np.sort(np.vstack([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1)
        u, n = np.unique(e, axis=0, return_counts=True)
        return key[u[n == 1]].mean(1)
    for i in (ids['pillar'], ids['front'], ids['rear']):
        fresh = borders(new, i)
        assert not len(fresh) or (np.abs(fresh[:, 1]-760) > 5).all() and not ((fresh[:, 1] < 755) & (np.abs(fresh[:, 0]-219) < 180)).any(), (i, fresh)
    for x in (140, 170, 219, 268, 300):
        assert abs(at(trim, x, 406)-at(cover, x, 402.5)) < .4, x
        assert np.isfinite(at(cover, x, 404.3)), 'buza nu închide rostul'
    # Chinga rămâne în fața ornamentelor, cu cel puțin 4 mm.
    for x, y in [(125, 325), (145, 325), (160, 340), (145, 360), (160, 380), (160, 430), (160, 520), (168, 600)]:
        behind = at(cover if y < 403 else trim, x, y)
        assert behind-ray_depth(tris(new, strap, 63)*flip, 2, x, y, 1) > 4, (x, y)
    # Glisorul și ghidajul V33 sunt neatinse. Golul de sub cupolă rămâne liber.
    for x, y in [(200, 1015), (218, 1000), (236, 1015)]:
        assert np.isnan(at(slider, x, y)) and np.isnan(at(trim, x, y)), (x, y)
    # Treapta ornamentului de prag stă mai jos decât canalul, iar ornamentul trece peste garnitură.
    for i, x in zip(ids['rails'], (-300, 600)):
        depth = np.ptp(points(new, i, 107)[:, 2])
        assert 80 < depth < 90, depth
        t = tris(new, i, 107)*flip
        level = lambda z: ray_depth(t, 1, x+.37, z, 1)          # raza coboară pe Y, la (X, Z)
        assert level(704.3) > level(722)+8 and level(762) > level(722)+3, (level(704), level(722), level(762))
    # Perete interior de prag, cu șurubul ancorei prins în el.
    wall = points(new, ids['sill'])*flip
    assert abs(wall[:, 2].min()-726) < .1 and (points(new, ids['anchor'])*flip)[:, 2].max() > 730
for a, b in zip(SIDES[0][1].values(), SIDES[1][1].values()):
    for i, j in zip(np.atleast_1d(a), np.atleast_1d(b)):
        if i in changed and i != 312:
            p, q = points(new, int(i)), points(new, int(j))*[1, 1, -1]
            assert np.allclose([p.min(0), p.max(0)], [q.min(0), q.max(0)], atol=.1), (i, j)

# 3. Relieful: fiecare regulă apare o singură dată și materialele vizate există.
for text in (grain.LEATHER, grain.WEB):
    assert new.post.count(text.replace('\n', '')) == 1
names = {m['name'] for m in new.g['materials']}
assert {'Plastic interior albastru', 'Plastic interior albastru mat', 'Chingă centură'} <= names
print('OK • montanți evazați, garnituri racordate, capac la nivel, chingă liberă, praguri și ornamente în trepte')
