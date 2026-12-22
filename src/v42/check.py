"""Controale pe atlasul V42 reconstruit: integritate, piese păstrate, barele, pragurile, bandourile, grila, mânerele, oglinzile și carenajele."""
import csv

import numpy as np

import rebuild  # pune căile versiunilor anterioare
import details
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V42.html'), Atlas(BASE/'W201_V41.html')
with (OUT/'Geometrie_V42.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V41.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V42'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V41')

rows42 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 42]
assert len(rows42) == len(changed) and {r[5] for r in rows42} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 61 and new.g['materials'][:-2] == old.g['materials']
assert [m['name'] for m in new.g['materials'][-2:]] == ['Plastic grilă (gri)', 'Plastic catadioptru (roșu)']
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


# Capacele de roți își schimbă numai materialul.
COVERS = {326, 327, 330, 331, 334, 335, 338, 339}
for i in COVERS:
    for p, q in zip(new.parts(i), old.parts(i), strict=True):
        assert np.array_equal(new.data_of(p)[0], old.data_of(q)[0]) and np.array_equal(new.data_of(p)[2], old.data_of(q)[2]), i

# Suprafețele refăcute sunt închise. Aripile și ușile rămân panouri deschise, ca în V41; banda lor e verificată mai jos.
for i in sorted(changed-{76, 77, 78, 79, 1200, 1201, 1202, 1203}-COVERS):
    for p in new.parts(i):
        a, b = odd(new, p)
        # 148, 709, 874 și 957 păstrează câte o parte din V41, cu aceleași muchii deschise.
        assert a == 0 or i in (148, 709, 874, 957) and (a, b) in [odd(old, q) for q in old.parts(i)], (i, p['material'], a, b)


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def gap(value, low, high, what):
    assert low < value < high, (what, value)


# Stânga și dreapta: același gabarit în oglindă.
for right, left in ((76, 77), (1084, 1091), (137, 138), (139, 140), (141, 142), (143, 144), (1407, 1408), (836, 840), (837, 841), (844, 848), (845, 849), (852, 856), (853, 857)):
    a, b = box(right), box(left)
    if right in (852, 853):                               # oglinda din dreapta este mai scurtă, dar mai înaltă
        assert a[0][2]+b[1][2] > 25 and np.ptp([a[0][1], a[1][1]])-np.ptp([b[0][1], b[1][1]]) > 10, (right, a, b)
        continue
    assert np.allclose(a[0]*[1, 1, -1], [b[0][0], b[0][1], b[1][2]], atol=1.1), (right, left, a, b)
    assert np.allclose(a[1]*[1, 1, -1], [b[1][0], b[1][1], b[0][2]], atol=1.1), (right, left, a, b)
for i in (149, 150, 153, 1098, 1099, 1120, 1121):
    a, b = box(i)
    assert abs(a[2]+b[2]) < .6, (i, a[2], b[2])

# Conturul din desenul de fabrică.
front, back = box(150)[0][0], box(153)[1][0]
gap(back-front, 4415, 4450, 'lungimea peste bare')
gap(box(149)[0][1], 210, 228, 'marginea de jos a spoilerului')
gap(box(1099)[0][1], 150, 164, 'marginea de jos a pragului')
sill = points(new, 1099)
assert sill[:, 0].min() < -1090 and max(abs(sill[:, 2])) < 833
# Lonjeronul interior rămâne sub prag.
assert max(abs(points(new, 957)[:, 2])) < 806.5
# Traversa radiatorului rămâne în spatele spoilerului.
assert box(1172)[0][0] > box(149)[0][0]+20
# Carenajele pasajelor: stau între aripă și roată.
liner = points(new, 1098, 135)
gap(abs(liner[:, 2]).max(), 815, 830, 'marginea carenajului')
tyres = [i for i, n in enumerate(new.g['nodes']) if 'mesh' in n and 'Anvelop' in n['name'] and points(new, i)[:, 0].max() < -900]
assert tyres
for i in tyres:
    v = points(new, i)
    c = (v.min(0)+v.max(0))/2
    side = liner[np.sign(liner[:, 2]) == np.sign(c[2])]
    r, q = np.hypot(*(v-c)[:, :2].T).max(), np.hypot(*(side-c)[:, :2].T).min()
    gap(q-r, 8, 90, 'carenaj și anvelopă')
# Banda decorativă: închisă, continuă peste rosturi și lipită sub muchie; mânerele negre, butucul metalic.
heights = {}
for i in (76, 77, 78, 79, 1200, 1201, 1202, 1203):
    p, = [p for p in new.parts(i) if p['material'] == 180]
    assert odd(new, p)[0] == 0, i
    for q, r in zip(new.parts(i), old.parts(i)):
        if i in (78, 79) and q['material'] != 180:
            assert np.array_equal(new.data_of(q)[0], old.data_of(r)[0]), i
        if i >= 1200 and q['material'] != 180:                # ușa se schimbă numai în jurul locașului
            a, b = ({tuple(x) for x in w.round(2)} for w in (new.data_of(q)[0], old.data_of(r)[0]))
            for x in a ^ b:
                assert details.CUPS[i][1]-150 < x[0] < details.CUPS[i][1]+100 and abs(x[1]-details.CUPS[i][2]) < 60, (i, x)
    heights[i] = points(new, i, 180)
for side in ((77, 1201), (1201, 1203), (1203, 79), (76, 1200), (1200, 1202), (1202, 78)):
    a, b = (heights[i] for i in side)
    a, b = a[a[:, 0] > a[:, 0].max()-20], b[b[:, 0] < b[:, 0].min()+20]
    gap(b[:, 0].min()-a[:, 0].max(), 5, 30, side)
    assert abs(a[:, 1].max()-b[:, 1].max()) < 3 and abs(np.median(a[:, 2])-np.median(b[:, 2])) < 6, side
for i in (836, 837, 838, 840, 841, 842, 844, 845, 846, 848, 849, 850):
    used = {p['material'] for p in new.parts(i)}
    assert 185 in used and (124 in used) == (i in (838, 842)), i
# Banda trece de pe aripi pe portbagaj la aceeași înălțime.
lid = points(new, 874, 180)
lid = lid[(lid[:, 1] > 750) & (abs(lid[:, 2]) > 560)]
for i, s in ((78, -1), (79, 1)):
    c = heights[i][(heights[i][:, 0] > 2090)]
    e = lid[lid[:, 2]*s > 0]
    gap(abs(c[:, 2]).min()-abs(e[:, 2]).max(), 2, 40, 'rostul portbagajului')
    assert abs(c[:, 1].max()-e[:, 1].max()) < 1 and abs(c[:, 1].min()-e[:, 1].min()) < 1, i
# Linia cromată înconjoară ambele bare și iese în fața benzii.
for i, s in ((150, -1), (153, 1)):
    c, b = points(new, i, 177), points(new, i, 178)
    assert np.ptp(c[:, 2]) > 1500 and abs(c[:, 2].max()+c[:, 2].min()) < .6, i
    gap(abs(c[:, 0]).max()-abs(b[:, 0]).max(), 1, 3, 'listelul barei')
# Stopurile: culorile de la număr spre aripă, treptele și capătul înclinat din decupajul aripii.
for i in (1084, 1091):
    near = lambda m: abs(points(new, i, m)[:, 2])
    glow = len(new.g['materials'])-1
    edges = near(207).min(), near(207).max(), near(glow).min(), near(glow).max(), near(208).min()
    assert np.allclose(edges, (375, 445, 445, 520, 592), atol=3.5), (i, edges)   # muchiile din spate se suprapun puțin
    v = points(new, i, glow)
    v = v[abs(abs(v[:, 2])-480) < 25]
    gap(v[(v[:, 1] > 671.2) & (v[:, 1] < 674)][:, 0].max()-v[(v[:, 1] > 668) & (v[:, 1] < 671)][:, 0].max(), 11, 16, 'treapta nervurilor')
    v = points(new, i, 208)
    gap(v[v[:, 1] > 725][:, 0].min()-v[v[:, 1] < 640][:, 0].min(), 25, 50, 'capătul înclinat')
print('OK • perechile stânga și dreapta, lungimea peste bare, pragurile, spoilerul și jocul carenajelor față de anvelope')
print('OK • banda decorativă este continuă peste rosturi, mânerele sunt negre')
