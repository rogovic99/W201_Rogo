"""Controale pe atlasul V33 reconstruit: integritate, piese păstrate, ornamente și ghidaje."""
import csv

import numpy as np


import rebuild
import trims
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V33.html'), Atlas(BASE/'W201_V32.html')
with (OUT/'Geometrie_V33.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V32.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V33'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V32')

for solids in (trims.lower(), trims.slider(), {43: [trims.upper()]}):
    assert len(solids[43]) == 1 and len(solids[43][0].decompose()) == 1 and solids[43][0].volume() > 0
for k, sign in [(0, 1), (1, -1)]:
    trim, cover, slider, strap, guide = 861+5*k, 862+5*k, 864+5*k, 404+8*k, 405+8*k
    at = lambda i, x, y, side=-1, m=None: ray_depth(tris(new, i, m)*[1, 1, sign], 2, x, y, side)
    # Un singur ornament de la plafon la capacul de prag, cu rost de cel mult 2 mm și fețele la nivel.
    a, b = points(new, trim)*[1, 1, sign], points(new, cover, 43)*[1, 1, sign]
    assert np.allclose([a[:, 1].min(), a[:, 1].max()], [405, 1245], atol=2)
    assert 200 < np.ptp(b[:, 0]) < 235 and abs(b[:, 1].min()-297) < 1
    for x in (195, 219, 243, 270):
        assert abs(at(trim, x, 406)-at(cover, x, 402.5)) < .4, x
        assert np.isfinite(at(cover, x, 404.3)), 'buza nu închide rostul'
    # Chinga rămâne în fața ornamentului și a capacului, cu cel puțin 1 mm.
    for x, y in [(125, 325), (145, 325), (160, 340), (145, 360), (163, 380), (164, 430), (166, 520), (168, 600)]:
        behind = at(cover if y < 403 else trim, x, y)
        front = tris(new, strap, 63)*[1, 1, sign]
        assert np.isnan(behind) or behind-ray_depth(front, 2, x, y, 1) > 1, (x, y)
    # Cupola acoperă ghidajul, iar golul de sub ea rămâne liber.
    for x, y in [(218, 1074), (218, 1060), (198, 1046), (238, 1046)]:
        assert at(slider, x, y)+1.5 < at(guide, x, y), (x, y)
    for x, y in [(200, 1015), (218, 1000), (236, 1015)]:
        assert np.isnan(at(slider, x, y)) and np.isnan(at(trim, x, y)), (x, y)
    # Inelul de la polița spate este neschimbat.
    rear = lambda t: t[t[:, :, 0].mean(1) > 1000]
    assert np.array_equal(rear(tris(old, slider)), rear(tris(new, slider)))
for left, right in [(404, 412), (405, 413), (861, 866), (862, 867), (864, 869)]:
    a, b = points(new, left), points(new, right)
    a, b = a[a[:, 0] < 500], b[b[:, 0] < 500]*[1, 1, -1]
    assert np.allclose([a.min(0), a.max(0)], [b.min(0), b.max(0)], atol=.02), left
print('OK • ornament continuu, capac la nivel, chingă liberă, ghidaj acoperit, inele spate păstrate')
