"""Controale pe atlasul V43 reconstruit: integritate, piese păstrate, încălzirea, ventilatorul, conductele, comenzile și căptușelile consolei."""
import csv

import numpy as np

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V43.html'), Atlas(BASE/'W201_V42.html')
with (OUT/'Geometrie_V43.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V42.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V43'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V42')

rows43 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 43]
assert len(rows43) == len(changed) and {r[5] for r in rows43} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 55 and new.g['materials'] == old.g['materials']
for i, node in enumerate(new.g['nodes']):                # indici pe 32 de biți numai unde sunt necesari
    for p in new.parts(i) if 'mesh' in node else ():
        wide = new.g['accessors'][p['indices']]['componentType'] == 5125
        assert wide == (new.g['accessors'][p['attributes']['POSITION']]['count'] >= 65536), i


def odd(atlas, p):
    """Muchii cu număr impar de fețe; zero la o suprafață închisă."""
    v, _, f, *_ = atlas.data_of(p)
    _, k = np.unique(v.round(3), axis=0, return_inverse=True)
    k = k.ravel()[f]
    edge = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
    count = np.unique(np.sort(edge, axis=1), axis=0, return_counts=True)[1]
    return (count % 2).sum(), len(count)


# Piesele refăcute sunt închise; vecinii păstrează cel mult muchiile deschise pe care le aveau.
AROUND = set(rebuild.GROUPS[-1][1])
for i in sorted(changed-AROUND-{493}):
    for p in new.parts(i):
        a, b = odd(new, p)
        # 669 păstrează racordurile din V42, cu aceleași muchii deschise.
        assert a == 0 or i == 669 and (a, b) in [odd(old, q) for q in old.parts(i)], (i, p['material'], a, b)


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def gap(value, low, high, what):
    assert low < value < high, (what, value)


# Stânga și dreapta: același gabarit în oglindă (coloana conductelor diferă sub covor, numai spre scaun).
for right, left in ((375, 374), (454, 453)):
    a, b = box(right), box(left)
    assert np.allclose(a[0][:2], b[0][:2], atol=3) and np.allclose(a[1][:2], b[1][:2], atol=3), (right, left, a, b)
    assert np.allclose((a[0][2], a[1][2]), (-b[1][2], -b[0][2]), atol=12), (right, left, a, b)
for i in (362, 365, 372, 443, 448, 455):
    a, b = box(i)
    assert abs(a[2]+b[2]) < 14, (i, a[2], b[2])

# Rotorul: Ø150 mm din catalog, în interiorul carcasei, pe axa ei.
a, b = box(368)
rotor = max((points(new, i, p['material']) for i in (366, 367, 368) for p in new.parts(i)), key=lambda v: np.ptp(v[:, 2]) if 145 < np.ptp(v[:, 1]) < 155 else 0)
gap(np.ptp(rotor[:, 1]), 148, 152, 'diametrul rotorului')
gap(np.ptp(rotor[:, 0]), 148, 152, 'diametrul rotorului')

# Conductele pornesc din ieșirile carcasei și ajung la duze.
gap(box(449)[0][2], 185, 205, 'gura conductei stângi')
gap(-box(450)[1][2], 185, 205, 'gura conductei drepte')
gap(box(449)[1][0], -690, -665, 'conducta stângă la duză')
gap(box(452)[1][0], -690, -665, 'racordul drept la duză')
assert box(450)[0][2] < box(451)[1][2] and box(451)[0][2] < box(452)[1][2]                  # cot, furtun, racord, cap la cap
for i in (453, 454):
    assert box(i)[1][1] > box(374)[0][1] and box(i)[1][0] > -60, i                            # de la clapetă până sub scaun
    v = points(new, i)
    gap(v[(v[:, 0] > -450)][:, 1].min(), 196, 206, 'conducta stă pe podea')

# Mocheta trece peste conductele podelei și nu urcă peste șinele scaunelor.
for i in (453, 454):
    v = points(new, i)
    v = v[(v[:, 0] > -480) & (v[:, 0] < -200)]
    assert v[:, 1].max() < 212.5, (i, v[:, 1].max())
for i in (486, 488):
    a, b = box(i)
    gap(b[0]-a[0], 650, 760, 'lungimea căptușelii')
    gap(a[1], 215, 240, 'marginea de jos a căptușelii')

# Geometria veche a vecinilor rămâne: gabaritele planșei, consolei și covorașelor nu se schimbă.
for i in (203, 480, 771, 773):
    for x, y in zip(box(i), (lambda v: (v.min(0), v.max(0)))(points(old, i))):
        assert np.allclose(x, y, atol=1.), (i, x, y)
print('OK • suprafețe închise, rotorul Ø150, conductele legate la carcasă și la duze, căptușelile și vecinii la gabarit')
