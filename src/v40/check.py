"""Controale pe atlasul V40 reconstruit: integritate, piese păstrate, polița, scrumiera și capacul de sub bord."""
import csv

import numpy as np


import rebuild  # pune căile versiunilor anterioare
import cabin
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V40.html'), Atlas(BASE/'W201_V39.html')
with (OUT/'Geometrie_V40.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V39.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V40'} == changed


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
            # Indicii au aceleași valori; numai lățimea lor scade de la 32 la 16 biți.
            assert np.array_equal(new.read(p['indices']), old.read(q['indices'])), i
            for a, b in [(p['attributes'][k], q['attributes'][k]) for k in p['attributes']]:
                x, y = new.read(a), old.read(b)
                assert x.dtype == y.dtype and np.array_equal(x, y), i
            count += new.g['accessors'][p['indices']]['count']//3
    assert count == int(rows[i][11]), i
    total += count
for i in changed:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V39')

rows40 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 40]
assert len(rows40) == len(changed) and {r[5] for r in rows40} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 8 and new.g['materials'] == old.g['materials']
# Indicii pe 32 de biți rămân numai unde sunt necesari.
for i, node in enumerate(new.g['nodes']):
    for p in new.parts(i) if 'mesh' in node else ():
        wide = new.g['accessors'][p['indices']]['componentType'] == 5125
        assert wide == (new.g['accessors'][p['attributes']['POSITION']]['count'] >= 65536), i
# Bordura din față are aceeași formă ca în V39, dar textura nu mai este tăiată la marginea intervalului.
for i in (303, 311):
    assert np.array_equal(np.sort(tris(new, i), axis=None), np.sort(tris(old, i), axis=None)), i
    assert min(new.data_of(p)[4][:, 0].min() for p in new.parts(i) if p['material'] == 69) > .05, i
# Suprafețe închise: fiecare muchie are două fețe.
for i in (210, 485, 963, 964, 965, 981):
    for p in new.parts(i):
        v, _, f, *_ = new.data_of(p)
        _, k = np.unique(v.round(3), axis=0, return_inverse=True)
        k = k.ravel()[f]
        edge = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
        count = np.unique(np.sort(edge, axis=1), axis=0, return_counts=True)[1]
        assert (count % 2 == 0).mean() > .999, (i, p['material'], (count % 2).sum())
# Simetrie stânga/dreapta pentru poliță, ramă, trusă, difuzoare și scrumieră.
for i in (963, 964, 965, 981, 485):
    v = points(new, i)
    assert abs(v[:, 2].min()+v[:, 2].max()) < .5, i
# Câmpul poliței rămâne la 946 mm; în față e ruloul, iar în spate marginea ajunge sub garnitura lunetei fără să o depășească.
v, seal = points(new, 963, 69), tris(new, 742)
felt = tris(new, 963, 69)
for x in (1345, 1380, 1420):
    for z in (-480, -230, 5, 230, 480):
        assert abs(ray_depth(felt, 1, x, z, 1)-946) < .3, (x, z)
assert 952 < v[v[:, 0] < 1300][:, 1].max() < 957
def section(t, z):
    d, out = t[:, :, 2]-z, []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        m = d[:, i]*d[:, j] < 0
        k = (d[m, i]/(d[m, i]-d[m, j]))[:, None]
        out.append(t[m, i]*(1-k)+t[m, j]*k)
    return np.vstack(out)


for z in range(0, 560, 40):
    a, b = section(felt, z+.7), section(seal, z+.7)
    b = b[b[:, 0] > 1450]
    k, low = a[a[:, 0].argmax()], b[b[:, 1].argmin()]
    assert -14 < k[0]-low[0] < 6 and 0 < low[1]-a[:, 1].max() < 9, (z, k, low)
# Grilele acoperă decupajele, iar difuzoarele rămân deasupra rezervorului.
for x, z in cabin.SPEAKERS:
    g = points(new, 981, 35)
    g = g[g[:, 2]*np.sign(z) > 0]
    assert g[:, 0].min() < x-62 < x+62 < g[:, 0].max() and np.abs(g[:, 2]).min() < abs(z)-62 < abs(z)+62 < np.abs(g[:, 2]).max()
tank = points(new, 988)
assert points(new, 981)[:, 1].min() > tank[(tank[:, 0] > 1430) & (tank[:, 0] < 1570) & (np.abs(tank[:, 2]) > 340)][:, 1].max()
# Scrumiera începe la capătul consolei și stă pe toată lățimea ei. Capacul de sub bord rămâne sub planșă, pe partea șoferului.
ash, console, cover = points(new, 485), points(new, 481), points(new, 210)
assert 0 < ash[:, 0].min()-console[:, 0].max() < 6 and 76 < ash[:, 2].max() < 84
assert cover[:, 1].max() < 641 and cover[:, 2].min() > 150 and cover[:, 2].max() < 705
print('OK • poliță sub garnitura lunetei, grile peste decupaje, scrumieră la capătul consolei, capac sub planșă')
