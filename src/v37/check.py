"""Controale pe atlasul V37 reconstruit: integritate, piese păstrate, forma comenzilor și distanțele."""
import csv

import numpy as np


import rebuild
import controls
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V37.html'), Atlas(BASE/'W201_V36.html')
with (OUT/'Geometrie_V37.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V36.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V37'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V36')

rows37 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 37]
assert len(rows37) == len(changed) and {r[5] for r in rows37} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 16
def size(i, m=None):
    return np.ptp(points(new, i, m), axis=0)


def front(i, y, z, m=None):
    """Prima suprafață dinspre scaune."""
    return ray_depth(tris(new, i, m).astype(float), 0, y+.13, z+.17, 1)


# Bordul: doar suprafața mare de vinil s-a schimbat, iar locașurile sunt goale.
assert len(new.parts(203)) == len(old.parts(203))
assert np.allclose([points(new, 203).min(0), points(new, 203).max(0)], [points(old, 203).min(0), points(old, 203).max(0)], atol=.01)
same = sum(len(a.data_of(p)[2]) == len(b.data_of(q)[2]) and np.array_equal(a.data_of(p)[0], b.data_of(q)[0])
           for a, b, p, q in ((new, old, p, q) for p, q in zip(new.parts(203), old.parts(203))))
assert same == len(new.parts(203))-1
for y, z in ((720, 665), (745, 610), (700, 610), (729, 250), (745, 250), (715, 262)):
    was = ray_depth(tris(old, 203).astype(float), 0, y+.13, z+.17, 1)
    now = front(203, y, z)
    assert np.isnan(now) or now < was-8, (y, z, was, now)
# Panoul de lumini: 104 × 62 mm, iese cel mult 3 mm din bord pe tot conturul, cu butonul pe partea ușii.
p = points(new, 206, 30)
assert abs(np.ptp(p[:, 2])-104) < .5 and 60 < np.ptp(p[:, 1]) < 65
for y in (697, 723, 748):
    for z in (597, 693):
        step = front(206, y, z, 30)-ray_depth(tris(old, 203).astype(float), 0, y+.13, z+.17, 1)
        assert 0 < step < 3, (y, z, step)
knob = points(new, 207, 30)
assert abs((knob[:, 2].min()+knob[:, 2].max())/2-665) < 3 and 8 < knob[:, 0].max()-p[:, 0].max() < 14
# Contactul: inelul stă pe pâlnie, iar butucul în spatele inelului.
assert abs(size(209, 219)[2]-47) < .3 and abs(size(209, 30)[2]-60) < .3
assert points(new, 1218, 219)[:, 0].max() < points(new, 209, 219)[:, 0].max()-1
# Carcasa coloanei: jumătățile se întâlnesc fără suprapunere, iar volanul și blocul au loc.
o, d = np.array([-694.85, 739.85, 370]), np.array([275.9, 183.3, 0])/np.hypot(275.9, 183.3)
up = np.array([-d[1], d[0], 0])
polar = lambda q: (lambda w: (w@d, np.hypot(w@up, w[:, 2]), np.degrees(np.arctan2(w@up, np.abs(w[:, 2])))))(q.astype(float)-o)
s, r, t = polar(points(new, 359))
S, R, T = polar(points(new, 360, 43))
assert t.min() > -4.7 and T.max() < -4.5 and t.min()-T.max() > .3
assert 39 < r.min() and max(r.max(), R.max()) < 57 and max(s.max(), S.max()) < 139 and S.min() < 23
wheel = min(polar(points(new, i))[0][polar(points(new, i))[1] < 70].min() for i in (1209, 1210))
assert wheel > max(s.max(), S.max())+2, wheel
# Încălzirea: inelele stau la nivelul consolei, butoanele în inele, segmentele doar pe stânga.
face = points(new, 438, 43)[:, 0].max()
assert abs(points(new, 442, 217)[:, 0].max()-face) < .1
for i, zs in ((439, (75, -75)), (440, (0,))):
    q = points(new, i, 30)
    for z in zs:
        k = q[np.abs(q[:, 2]-z) < 30]
        assert np.hypot(k[:, 1]-703, k[:, 2]-z).max() < 22 and 10 < k[:, 0].max()-face < 18
red = points(new, 442, 38)
for z in (75, -75):
    k = red[np.abs(red[:, 2]-z) < 31]
    assert k[:, 2].min() > z-2 and abs(np.hypot(k[:, 1]-703, k[:, 2]-z).max()-29.2) < .1
assert front(438, 700, 37) < ray_depth(tris(old, 480).astype(float), 0, 700.1, 125.1, 1)+1
# Scrumiera acoperă bricheta pe toată înălțimea ei.
assert size(495)[2] > 185 and points(new, 496)[:, 0].max() < points(new, 495, 217)[:, 0].max()-6
assert front(495, 580, -65) > points(new, 496)[:, 0].max()+5
# Grilele laterale: cinci lamele pe fiecare parte, simetrice.
q = points(new, 492)
assert np.allclose([q[q[:, 2] > 0].min(0), q[q[:, 2] > 0].max(0)], [(q*[1, 1, -1])[q[:, 2] < 0].min(0), (q*[1, 1, -1])[q[:, 2] < 0].max(0)], atol=.02)
# Plafoniera: corpul rămâne cel din V36, plus trei martori roșii în banda dinspre parbriz.
red = tris(new, 906, 38)
assert np.allclose([points(new, 906).min(0), points(new, 906).max(0)], [points(old, 906).min(0), points(old, 906).max(0)], atol=.02)
z = np.sort(np.unique(red[:, :, 2].round(1)))
assert (np.diff(z) > 2).sum() >= 2 and red[:, :, 0].max() < points(new, 906, 83)[:, 0].min()
assert new.g['materials'] == old.g['materials']
print('OK • bord, comutator de lumini, contact, coloană, încălzire, scrumieră, grile și martori')
