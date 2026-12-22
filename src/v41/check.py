"""Controale pe atlasul V41 reconstruit: integritate, piese păstrate, torpedoul, cotiera, covorașele și pedalele."""
import csv

import numpy as np

import rebuild  # pune căile versiunilor anterioare
import floor
from solid import ray_depth
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V41.html'), Atlas(BASE/'W201_V40.html')
with (OUT/'Geometrie_V41.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V40.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V41'} == changed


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
            a, b, d = v[f].transpose(1, 0, 2)
            assert np.all(np.linalg.norm(np.cross(b-a, d-a), axis=1) > 0), i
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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V40')

rows41 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 41]
assert len(rows41) == len(changed) and {r[5] for r in rows41} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 30 and new.g['materials'] == old.g['materials']
for i, node in enumerate(new.g['nodes']):                # indici pe 32 de biți numai unde sunt necesari
    for p in new.parts(i) if 'mesh' in node else ():
        wide = new.g['accessors'][p['indices']]['componentType'] == 5125
        assert wide == (new.g['accessors'][p['attributes']['POSITION']]['count'] >= 65536), i
# Suprafețe închise: fiecare muchie are două fețe. Planșa 203 are deschideri tăiate în coajă.
for i in sorted(changed-{203}):
    for p in new.parts(i):
        v, _, f, *_ = new.data_of(p)
        _, k = np.unique(v.round(3), axis=0, return_inverse=True)
        k = k.ravel()[f]
        edge = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
        count = np.unique(np.sort(edge, axis=1), axis=0, return_counts=True)[1]
        assert (count % 2 == 0).mean() > .998, (i, p['material'], (count % 2).sum(), len(count))


def box(i, material=None):
    v = points(new, i, material)
    return v.min(0), v.max(0)


def gap(value, low, high, what):
    assert low < value < high, (what, value)


# Torpedoul: capacul umple deschiderea planșei, iar planșa nu mai are o a doua față în spatele lui.
lid, band = box(1149), box(1151, 185)
for a, b in ((lid[0][2], -589), (lid[1][2], -169), (band[0][2], -589), (band[1][2], -169)):
    assert abs(a-b) < 1, (a, b)
gap(band[0][1]-lid[1][1], .5, 5, 'rost bandă și capac')
shell = tris(new, 203)
for y in (670, 700, 735, 760):
    for z in (-560, -470, -380, -290, -200):
        front = ray_depth(tris(new, 1149), 0, y, z, 1)
        assert -705 < front < -615, (y, z, front)
        dash = ray_depth(shell, 0, y, z, 1)                 # prima suprafață din planșă rămâne în urma cutiei
        assert not np.isfinite(dash) or dash < front-20, (y, z, front, dash)
well, key = box(1151, 21), box(1154)
assert -285 < (well[0][2]+well[1][2])/2 < -255 and key[0][0] < -850 and key[1][0] > -662
lens = box(1161, 83)
assert lens[0][2] > key[0][2] and lens[1][2] < key[1][2] and lens[1][1] < key[1][1]+3

# Articulația: axul trece coaxial prin capac, cotieră și prindere.
for i, m in ((503, 35), (505, 21)):
    a, b = box(i, m)
    if i == 503:
        assert np.allclose((a+b)[:2]/2, (175, 620), atol=.6), (a, b)
shaft = box(504, 21)
assert shaft[0][2] < 45 and shaft[1][2] > 184 and box(505)[1][2] < shaft[1][2]

# Covorașele: 5 mm deasupra mochetei calculate, niciun punct sub ea; perechea din spate este simetrică.
for i in (774, 775, 776, 777):
    v = points(new, i, 105)
    h = v[:, 1]-floor.ground(v[:, 0], np.abs(v[:, 2]))
    assert h.min() > -.05 and h.max() < 5.05, (i, h.min(), h.max())
left, right = tris(new, 775), tris(new, 777)
assert len(left) == len(right) and np.allclose(np.sort(left[:, :, 2].ravel()), np.sort(-right[:, :, 2].ravel()), atol=.02)
assert np.allclose(box(775)[0][:2], box(777)[0][:2], atol=.01)

# Pedalele: ordinea ambreiaj, frână, accelerație de la stânga la dreapta, tampoane la aceeași înălțime.
pads = []
for i in (920, 917, 922):
    v = points(new, i, 47)
    pads.append(v[v[:, 1] < 430])
c, b, a = [(v.min(0)+v.max(0))/2 for v in pads]
gap(c[2]-b[2], 110, 135, 'ambreiaj și frână')
gap(b[2]-a[2], 70, 115, 'frână și accelerație')
assert abs(c[1]-b[1]) < 6 and np.ptp(pads[1][:, 2]) > 60 and pads[2][:, 1].max() > 405
gap(pads[1][:, 2].min()-pads[2][:, 2].max(), 8, 60, 'loc liber lângă accelerație')
# Pedalele trec prin decupajul capacului 210.
cover = points(new, 210)
for i in (917, 920):
    v = points(new, i, 20)
    v = v[(v[:, 1] > cover[:, 1].min()) & (v[:, 1] < cover[:, 1].max())]
    assert -924 < v[:, 0].min() and v[:, 0].max() < -846 and 334 < v[:, 2].min() and v[:, 2].max() < 528, i
print('OK • torpedoul închide deschiderea, articulația este coaxială, covorașele stau pe mochetă, pedalele trec prin capacul de sub bord')
