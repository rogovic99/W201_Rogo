"""Controale pe atlasul V46 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V46.html'), Atlas(BASE/'W201_V45.html')
with (OUT/'Geometrie_V46.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V45.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1256 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V46'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V45')

rows46 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 46]
assert len(rows46) == len(changed) and {r[5] for r in rows46} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele: cinci noi, la sfârșitul listei; indici pe 32 de biți numai unde sunt necesari.
import materials
old_count = len(old.g['materials'])
assert new.g['materials'][:old_count] == old.g['materials'] and len(new.g['materials']) == old_count+5 and materials.BLUE_ROLL == old_count
for i, node in enumerate(new.g['nodes']):
    for p in new.parts(i) if 'mesh' in node else ():
        wide = new.g['accessors'][p['indices']]['componentType'] == 5125
        assert wide == (new.g['accessors'][p['attributes']['POSITION']]['count'] >= 65536), i


def odd(atlas, p):
    """Muchii cu număr impar de fețe; zero la o suprafață închisă."""
    v, _, f, *_ = atlas.data_of(p)
    pairs = cKDTree(v).query_pairs(.012, output_type='ndarray')          # după rotirea motorului, vârfurile comune diferă la a patra zecimală
    k = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(v), len(v))), directed=False)[1][f]
    k = k[(k != np.roll(k, 1, 1)).all(1)]
    edge = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
    return (np.unique(np.sort(edge, axis=1), axis=0, return_counts=True)[1] % 2).sum()


# Nodurile care păstrează geometrie veche, mutată sau decupată; celelalte sunt solide închise.
import trim
CARDS = {i for l in (*trim.FRONT, *trim.REAR) for i in (l, trim.RIGHT[l])}
CARVED = {974, 1101, 1170, 1173, 556, 555, 68, 73, 349, 351, 352, 354, 355, 357, 65, 70, 930, 956, 960, 961, 968, 1081}
MOVED = {308, 300, 129, 123, 403, 411, 404, 412, 988, 512, 513, 117, 110, 312, 304, 275, 1010, 307, 299, 311, 303, 861, 866,
         400, 468, 469, 470, 475, 524, 794, 1230, 1221, *range(1209, 1212), *range(1213, 1217),
         80, 187, 188, 189, 191, 192, 210, 449, 452, 499, 771, 773, 978, 1189, 1191}
SHEETS = {1200, 1201, 1202, 1203}
for i in sorted(changed-CARDS-CARVED-MOVED-SHEETS-{324}):
    assert sum(odd(new, p) for p in new.parts(i)) == 0, i
for i in SHEETS | {324}:
    assert odd(new, new.parts(i)[-1]) == 0, ('tabla interioară', i)


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def index(name):
    return next(k for k, m in enumerate(new.g['materials']) if m['name'] == name)


def near(i, target, limit, what):
    d = np.linalg.norm(points(new, i)-np.asarray(target, float), axis=1).min()
    assert d < limit, (what, i, d)


# 3. Stânga și dreapta sunt oglindite, cu excepția pieselor vechi asimetrice.
PAIRS = [*zip(range(753, 758), range(747, 752)), *zip(range(765, 770), range(759, 764)), *zip(range(113, 117), range(106, 110)), *zip(range(125, 129), range(119, 123)),
         *zip(range(254, 259), range(248, 253)), *zip(range(265, 269), range(260, 264)), (310, 302), (87, 90), (88, 91), (89, 92), (97, 100), (98, 101), (99, 102), *zip(range(174, 178), range(178, 182))]
for l, r in PAIRS:
    a, b = points(new, l), points(new, r)*[1, 1, -1]
    assert len(a) == len(b) and cKDTree(a).query(b)[0].max() < .01, (l, r)
    assert a[:, 2].min() > 0, l
for i in (94, 1223, 1224):                                                # cele de pe mijloc rămân pe mijloc
    a, b = box(i)
    assert abs(a[2]+b[2]) < 45, i

def gap(i, j, step=3, reach=25):
    """Distanța minimă dintre două piese, cu fețele eșantionate la `step` mm în zona comună; peste `reach` întoarce `reach`."""
    a, b = tris(new, i), tris(new, j)
    lo, hi = (np.maximum(a.min((0, 1)), b.min((0, 1)))-reach, np.minimum(a.max((0, 1)), b.max((0, 1)))+reach)
    clouds = []
    for t in (a, b):
        t = t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)]
        if not len(t):
            return reach
        edge = np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1)
        count, out = np.maximum(np.ceil(edge/step), 1).astype(int), []
        for n in np.unique(count):
            u, v = np.meshgrid(np.arange(n+1), np.arange(n+1), indexing='ij')
            m = u+v <= n
            q = np.einsum('wj,tjk->twk', np.c_[u[m], v[m], n-u[m]-v[m]]/n, t[count == n]).reshape(-1, 3)
            out.append(q[((q >= lo) & (q <= hi)).all(1)])
        clouds.append(np.vstack(out))
    if not all(map(len, clouds)):
        return reach
    return min(reach, cKDTree(clouds[0]).query(clouds[1], distance_upper_bound=reach)[0].min())




# 4. Broasca prinde ochiul: gheara stă în fereastra lui, iar corpul nu îl atinge în rest.
import hardware
import post
for front, lock, eye in ((True, 254, 258), (False, 265, 268)):
    t = tris(new, lock, hardware.STEEL)                   # gheara, eșantionată și pe fețe
    a, b = (q.ravel()/16 for q in np.meshgrid(range(17), range(17)))
    k = a+b <= 1
    steel = np.einsum('wj,tjk->twk', np.c_[a[k], b[k], 1-a[k]-b[k]], t).reshape(-1, 3)
    at, turn = hardware.PLACES[front]                      # din mașină în axele ochiului
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    v = steel-at
    v = np.c_[v[:, 0]*c+v[:, 1]*s, -v[:, 0]*s+v[:, 1]*c, v[:, 2]]-hardware.SEAT_EYE
    u = np.c_[v[:, 2], v[:, 1], -v[:, 0]]
    inside = u[(abs(u[:, 0]-2.5) < 7.4) & (abs(u[:, 1]) < 5.4)]
    assert len(inside), ('gheara în ochi', lock)
    assert inside[:, 2].min() > 13.6 and inside[:, 2].max() < 27, ('fereastra ochiului', lock, inside[:, 2].min(), inside[:, 2].max())
# 5. Balamalele: aceeași axă sus și jos pe fiecare ușă, la 2 mm; prinse de stâlp și de ușă.
for front, h, pillar, door in ((True, 113, 112, 1201), (False, 125, 308, 1203)):
    (y1, z1, x1), (y0, z0, x0) = hardware.HINGES[front]
    assert y1-y0 > 200, 'distanța dintre balamale'
    assert gap(h, pillar) < 3 and gap(h, door) < 6, ('balamaua prinsă', h)
# 6. Macaraua: patinele la șină, pinionul în sector, motorul pe carcasă; nimic din ea nu atinge geamul coborât din poziția desenată.
assert gap(753, 754) < 3 and gap(753, 756) < 1 and gap(765, 766) < 2 and gap(765, 768) < 6
short = []
for i, j, least in ((753, 881, .3), (755, 881, .3), (756, 881, 5), (765, 893, .9), (768, 893, 2), (769, 893, 1), (766, 893, 1), (753, 256, 2), (753, 257, 2), (765, 267, 1), (254, 881, 1), (265, 893, 1), (254, 311, 3),
                    (881, 308, 1), (881, 311, .3), (893, 312, .3), (893, 308, .3), (88, 93, 1), (88, 203, 1), (94, 95, .5), (98, 963, .4), (98, 981, 2), (100, 988, 3), (97, 963, 2), (103, 744, 1), (324, 512, .5), (324, 513, .2), (324, 556, .2), (99, 556, 1), (1223, 556, .5), (1223, 275, 3), (1224, 275, .5),
                    (125, 1201, 0), (258, 1203, 3), (113, 77, .5), (115, 1201, 0), (117, 113, 3), (117, 114, 3), (129, 125, .5), (129, 126, 1), (129, 127, .5), (129, 312, 0), (403, 308, .2), (404, 308, .5), (258, 1201, .5), (254, 308, 1), (255, 308, 1)):
    d = gap(i, j)
    if d < least:
        short.append((i, j, round(float(d), 2)))
assert not short, ('distanțe', short)
# 7. Proporții citite din fotografii și din planșe.
a, b = box(98, material=5) if any(p['material'] == 5 for p in new.parts(98)) else box(98)
assert (b-a)[2] > 2.2*(b-a)[1], 'arcul portbagajului stă transversal'
a, b = box(97)
assert 2.2 < (b[0]-a[0])/(b[1]-a[1]) < 2.7, ('lungimea față de înălțimea brațului portbagajului (2,5 în 42840)', b-a)
a, b = box(88)
assert 5 < (b[0]-a[0])/(b[1]-a[1]) < 9, 'balamaua capotei închisă este plată'
# 8. Cheia portbagajului: cilindrul este pe axul butucului din nodul 874, lucrat în V44.
hub = points(new, 874, 177)
hub = hub[(abs(hub[:, 2]) < 13)]
v = points(new, 1223)
v = v[v[:, 0] > 2165]
assert abs((v[:, 1].min()+v[:, 1].max())/2-(hub[:, 1].min()+hub[:, 1].max())/2) < 2.5, 'axul cheii'
# 9. Panourile: marginea de sus nu se mută, partea de jos coboară vertical spre habitaclu, fără să treacă de cotieră.
for i in trim.FRONT+trim.REAR:
    for j, s in ((i, 1), (trim.RIGHT[i], -1)):
        u, v = box(j), tuple(q for q in (lambda w: (w.min(0), w.max(0)))(points(old, j)))
        assert np.allclose(u[0][:2], v[0][:2], atol=.02) and np.allclose(u[1][:2], v[1][:2], atol=.02), ('conturul panoului', j)
        inner_new, inner_old = (u[0][2], v[0][2]) if s > 0 else (-u[1][2], -v[1][2])
        assert -.02 <= inner_old-inner_new <= 38.1, ('mutarea panoului', j, inner_old-inner_new)
# 10. Direcția: axele se întâlnesc, levierele rămân paralele la bracare, iar piesele care se mișcă nu ating vecinii.
import column
import steering
assert np.linalg.norm(column.point(805)*[1, 1, 0]-steering.END*[1, 1, 0]) < .5, 'coloana ajunge la casetă'
assert np.degrees(np.arccos(-column.D@steering.A)) < 5, 'unghiul cuplajului elastic'
axis = steering.at(*steering.HUB, steering.PLANE+28)
assert np.allclose(np.linalg.norm(np.cross(steering.DRAG-axis, steering.S)), 190, atol=.5), 'brațul levierului'
mid = box(170)
assert abs(mid[0][2]+mid[1][2]) < 1 and abs(mid[1][2]-steering.DRAG[2]) < 30, 'bara centrală între leviere'
assert steering.DRAG[0] < axis[0]-150, 'levierele merg spre fața mașinii'
rim = points(new, 1209)
rim = rim[np.linalg.norm(np.cross(rim-column.SEAT, column.D), axis=1) > 165]
assert np.linalg.norm((rim.min(0)+rim.max(0))/2-[-394, 852, 343]) < 6, 'centrul volanului față de desenul de fabrică'
for i, j, least in ((170, 1164, 25), (170, 794, 8), (182, 794, 8), (182, 613, 8), (174, 68, 5), (178, 73, 5), (172, 1230, 5), (1405, 1230, 3), (385, 1078, 5), (387, 1078, 5), (385, 615, 3), (385, 468, 1), (385, 470, 1), (385, 475, 2),
                    (434, 925, 5), (434, 524, 2), (429, 203, 0), (1164, 794, 1), (1217, 1176, 3), (1209, 359, 1), (1209, 360, 1), (397, 398, 2)):
    d = gap(i, j)
    if d < least:
        short.append((i, j, round(float(d), 2)))
assert not short, ('distanțe la direcție', short)
# Bracare: ±33° la levier. Axul e înclinat, deci bara centrală și urcă; se mută paralel cu ea însăși.
rod = points(new, 170)
near_rod = tris(new, 794)
near_rod = near_rod[((near_rod.max(1) >= [-1420, 180, -420]) & (near_rod.min(1) <= [-1220, 300, 420])).all(1)]
u, v = (g.ravel() for g in np.meshgrid(np.arange(21), np.arange(21)))
w = np.c_[u, v, 20-u-v][u+v <= 20]/20
floor = np.einsum('wj,tjk->wtk', w, near_rod).reshape(-1, 3)
floor = cKDTree(floor[np.unique((floor/2).round().astype(int), axis=0, return_index=True)[1]])
long = np.array([steering.DRAG*[1, 1, 0]+[11*np.cos(q), 11*np.sin(q), z] for z in range(-300, 301, 3) for q in np.arange(0, 2*np.pi, .3)])
arm, k = steering.DRAG-axis, steering.S
for turn in np.radians((-33, -16, 16, 33)):
    turned = arm*np.cos(turn)+np.cross(k, arm)*np.sin(turn)+k*(k@arm)*(1-np.cos(turn))
    d = floor.query(np.vstack([rod, long])+(turned-arm), distance_upper_bound=60, workers=-1)[0].min()
    assert d > 3, ('bara centrală și baia de ulei, la bracare', round(np.degrees(turn)), round(float(d), 1))
# 11. Bordul și consola: nu ating ușile, garniturile, volanul, scaunele, cutia de viteze și nici frâna de mână cotiera.
for i, j, least in ((203, 1149, 1), (203, 1200, 8), (203, 1201, 8), (203, 110, 8), (203, 117, 8), (203, 360, 10), (203, 359, .1), (928, 517, 4), (1191, 517, 5), (1191, 527, 2), (502, 661, 5), (1209, 185, 20), (1209, 203, 20),
                    (878, 203, 20), (884, 203, 20), (1154, 1176, 10), (495, 978, 10), (495, 481, 1), (661, 481, 20), (1044, 495, 20), (1029, 481, 10), (1038, 481, 8), (1020, 481, 8), (980, 449, 3), (980, 452, 5), (912, 203, 10), (203, 789, 10)):
    d = gap(i, j)
    if d < least:
        short.append((i, j, round(float(d), 2)))
assert not short, ('distanțe la bord și consolă', short)
a, b = box(203)
assert 1360 < b[2]-a[2] < 1450 and abs(a[2]+b[2]) < 1, ('lățimea bordului', a, b)
a, b = box(185)
assert abs(b[2]-a[2]-374) < 3 and abs((a[2]+b[2])/2-column.SEAT[2]) < 1, ('blocul de ceasuri pe axa volanului', a, b)
a, b = box(495)
c, d = box(978)
assert b[1] < c[1] and abs(a[2]+b[2]) < 1, 'scrumiera stă sub radio'
# 12. Peretele despărțitor, picioarele și pedalele.
for i, j, least in ((920, 917, 4), (917, 922, 20), (920, 923, 10), (917, 774, 20), (920, 774, 20), (922, 774, 3), (490, 926, 3), (453, 1191, 1), (454, 1191, 1), (453, 517, 10), (454, 527, 4), (927, 1230, 8), (926, 434, 10), (1046, 1230, 10),
                    (1198, 1078, 20), (1198, 65, 5), (475, 926, 2), (1118, 1230, 1)):
    d = gap(i, j)
    if d < least:
        short.append((i, j, round(float(d), 2)))
assert not short, ('distanțe la perete și pedale', short)
a, b = box(925)
assert abs(a[2]+b[2]) < 2, 'panoul despărțitor pe toată lățimea'
pads = [box(i)[0][1] for i in (917, 920)]
assert abs(pads[0]-pads[1]) < 25, ('frâna și ambreiajul la aceeași înălțime', pads)
a, b = box(1198)
assert a[2] > 540 and b[0] < -970, 'unitatea ABS pe perete, în spatele turnului din stânga'
print('OK • oglindire, broaște în ochi, balamale prinse, distanțe, proporții, panouri, direcție, bord, consolă, perete și pedale')
