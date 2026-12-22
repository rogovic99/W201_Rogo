"""Controale pe atlasul V39 reconstruit: integritate, piese păstrate, conturul flanșelor, al bordurii și al chederelor."""
import csv

import numpy as np


import rebuild  # pune căile versiunilor anterioare
import openings


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V39.html'), Atlas(BASE/'W201_V38.html')
with (OUT/'Geometrie_V39.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V38.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V39'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V38')

rows39 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 39]
assert len(rows39) == len(changed) and {r[5] for r in rows39} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 19 and new.g['materials'] == old.g['materials']
# Stânga și dreapta sunt oglindite.
for i, j in openings.MIRROR.items():
    for m in {p['material'] for p in new.parts(i)}:
        p, q = points(new, i, m), points(new, j, m)*[1, 1, -1]
        assert np.allclose([p.min(0), p.max(0)], [q.min(0), q.max(0)], atol=.6), (i, j, m)


def turning(path, span=14):
    """Cea mai mare schimbare de direcție pe aproximativ 56 mm, în grade."""
    t = path-np.roll(path, span, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.degrees(np.arccos(np.clip((t*np.roll(t, -span, 0)).sum(1), -1, 1)))


# Contururile nu au trepte: pe montantul A direcția se schimbă lent, iar colțurile sunt singurele coturi.
front, rear = openings.closed(openings.FRONT), openings.closed(openings.REAR)
seals = {117: openings.on_frame(openings.closed(openings.DOOR_FRONT)), 129: openings.closed(openings.DOOR_REAR)}
for path in (front, seals[117]):
    zone = (path[:, 0] > -740) & (path[:, 0] < 60) & (path[:, 1] > 850)
    assert turning(path)[zone].max() < 16, turning(path)[zone].max()
zone = (rear[:, 0] > 380) & (rear[:, 0] < 1120) & (rear[:, 1] > 1000)
assert turning(rear)[zone].max() < 16
# Fiecare piesă urmează conturul ei pe toată lungimea, la distanța dată de secțiune.
for i, path, reach in ((311, front, 21), (312, rear, 21), (117, seals[117], 12), (129, seals[129], 12)):
    v = points(new, i, 69 if i > 300 else 14)
    e = np.array([np.linalg.norm(path-q, axis=1).min() for q in v])
    assert e.max() < reach, (i, e.max())
    gap = np.array([np.linalg.norm(v-q, axis=1).min() for q in path[::8]])
    assert gap.max() < 32, (i, gap.max())
    # Închis: fiecare muchie aparține la exact două fețe.
    for p in new.parts(i):
        if p['material'] not in (14, 69):
            continue
        v, _, f, *_ = new.data_of(p)
        _, k = np.unique(v.round(3), axis=0, return_inverse=True)
        k = k.ravel()[f]
        edge = np.sort(np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]]), axis=1)
        assert set(np.unique(edge, axis=0, return_counts=True)[1]) == {2}, i
# Clemele chederelor sunt cele din V38.
for i in (110, 117, 123, 129):
    assert np.array_equal(points(new, i, 4), points(old, i, 4)), i
# Privit din lateral, chederul ușii stă în interiorul bordurii. La montantul B se sprijină pe fața montantului.
for body, door in ((front, seals[117]), (rear, seals[129])):
    away = door[:, 0] < 90 if body is front else door[:, 0] > 330
    for q in door[away][::10]:
        a, b = body[:, :2]-q[:2], np.roll(body, -1, 0)[:, :2]-q[:2]
        angle = np.arctan2(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0], (a*b).sum(1)).sum()
        assert abs(abs(angle)-2*np.pi) < .01, q
# Ornamentul B ajunge la căptușeală; căptușeala nu mai trece dincolo de flanșă.
assert points(new, 861)[:, 1].max() > 1310
lining = points(new, 938)
for path in (front, rear):
    _, d, w = openings.frames(path)
    for q in lining[(np.abs(lining[:, 2]) > 400) & (lining[:, 1] > 1200)]:
        q = q*[1, 1, np.sign(q[2])]
        k = np.linalg.norm(path-q, axis=1).argmin()
        if np.linalg.norm(path[k]-q) < 60 and (q-path[k])@d[k] > -20:
            assert (q-path[k])@w[k] < 3, q
print('OK • flanșe fără trepte, borduri și chedere închise, ornamente și căptușeală sub bordură')
