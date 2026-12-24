"""Controale pe atlasul V45 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V45.html'), Atlas(BASE/'W201_V44.html')
with (OUT/'Geometrie_V45.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V44.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
FRESH = {1411, 1412}                                                     # pompa și rezervorul hidraulicii ASD
assert len(rows) == 1256 and set(rows)-set(before) == FRESH and set(before) <= set(rows)
assert {i for i, r in rows.items() if r[-1] == 'V45'} == changed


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
for i in changed-FRESH:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V44')

rows45 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 45]
assert len(rows45) == len(changed) and {r[5] for r in rows45} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele noi și indici pe 32 de biți numai unde sunt necesari.
fresh = new.g['materials'][len(old.g['materials']):]
assert new.g['materials'][:len(old.g['materials'])] == old.g['materials'] and [m['name'] for m in fresh] == ['Plastic albăstrui transparent (capac siguranțe)', 'Etichetă galbenă', 'Plastic vas expansiune îmbătrânit', 'Plastic spălător îngălbenit', 'Etichetă verde ulei hidraulic', 'Plastic turcoaz jojă',
    'Tablă de aluminiu oxidată', 'Aluminiu turnat îmbătrânit', 'Oțel zincat mat', 'Plastic translucid îmbrunit', 'Vopsea 355 prăfuită', 'Vopsea neagră mată', 'Conductă de frână acoperită', 'Izolație roșie ștearsă', 'Izolație bej', 'Țeavă neagră cu urme de rugină', 'Vopsea 355 murdară', 'Plastic albastru închis', 'Aluminiu strunjit mat', 'Fontă ruginită închisă', 'Vopsea albastru închis']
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


# Nodurile care păstrează geometrie veche sau doar mută vârfuri nu intră aici; piesele noi sunt închise.
STRUTS = {34, 36, 37, 38, 44, 46, 47, 48, *range(1387, 1390), *range(1396, 1399), *range(1055, 1061), *range(1065, 1072)}
DUSTY = next(k for k, m in enumerate(new.g['materials']) if m['name'] == 'Vopsea 355 prăfuită')
KEPT = {797, 155, 0, 2, 793, 1340, 1342, 1347, 1355, 809, 810, 813, 68, 95, 971, 972, 1170, 64, 69, 72, 73, 925, 926, 927, 928, 929, 931, 1098, 1101, 1167, 1171, 1, 5, 400, 802, 1353, 284, 669, 930, 287, 825, 814, 1356, 797, 806, 817, 1310, 1316, 1322, 1328, 818, 1138, 801, 816, 968, 1082, 286, 986, 1343, 1344, 1348, 1009, 1010, 657, 800, 820, 821, 651, 975, 164, 165, 166, 427, 798, 473, 475, 985, 288, 1196, 932, 933, 653, 654, 655, 658, 65, 70} | STRUTS
LAMPS = {621, 627, 629, 637, 643, 645}                                   # farurile păstrează geometria veche; numai adaosul este nou
for i in LAMPS:
    assert new.parts(i)[:-1] and len(new.parts(i)) == len(old.parts(i))+1 and (i == 637 or odd(new, new.parts(i)[-1]) == 0), i      # la 637 nervurile sunt tăiate pe planul dinspre radiator
for i in sorted(changed-KEPT-LAMPS):
    left = sum(odd(new, p) for p in new.parts(i))                          # la piesele numai mutate rămân muchiile deschise din V44
    was = sum(odd(old, p) for p in old.parts(i)) if left and i < len(old.g['nodes']) else 0
    assert left <= was, (i, left, was)


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def index(name):
    return next(k for k, m in enumerate(new.g['materials']) if m['name'] == name)


def near(i, target, limit, what):
    d = np.linalg.norm(points(new, i)-np.asarray(target, float), axis=1).min()
    assert d < limit, (what, i, d)


# 3. Conductele și cablurile ajung la piesele lor.
import airbox, brakes, electrics, engine, hydraulics
for q, i in ((brakes.PORTS[0], 472), (brakes.PORTS[1], 472), *((hydraulics.PORT[k], i) for k, i in (('tur 1', 472), ('tur 2', 472), ('roată stânga', 473), ('roată dreapta', 473), ('punte spate', 475)))):
    near(i, q, 8, 'racord')
    near(1192 if q[0] < -1600 else 1080, q, 12, 'port')
near(1196, np.array([-1787, 580, 558])+hydraulics.SHIFT, 9, 'cablajul în capacul ABS')
near(1196, (-1196, 765, 570), 9, 'cablajul la cutia de siguranțe')
near(985, electrics.spot(-50, 688, -8), 9, 'cablajul bujiilor la releu')
near(288, electrics.spot(-50, 688, 4), 9, 'ramificația la releu')
near(288, (-1196, 742, 570), 9, 'ramificația la cutia de siguranțe, spre aripă')
for q in (electrics.spot(-45, 700, -25), electrics.spot(45, 700, -25)):
    near(984, q, 9, 'colțurile capacului releului, triangulate')
near(288, (-1050, 793.5, 474), 8, 'ramificația la cutia de siguranțe')


def joined(i, low, high, step=12):
    """Traseul nu are goluri: secțiuni la fiecare pas pe X."""
    v = np.vstack([t.reshape(-1, 9) for t in [tris(new, i)]]).reshape(-1, 3, 3)
    v = v[(v.max(1) >= low).all(1) & (v.min(1) <= high).all(1)]
    a, b = v[:, :, 0].min(1), v[:, :, 0].max(1)
    for x in np.arange(low[0], high[0], step):
        assert ((a <= x) & (b >= x)).any(), (i, x)


joined(473, (-1684, 500, 400), (-1310, 720, 500))
joined(475, (-1820, 220, 320), (-1050, 720, 480))
joined(985, (-1650, 540, 100), (-1526, 625, 575), 6)
joined(1196, (-1700, 680, 440), (-1212, 800, 660), 6)

# 4. Proporțiile citite din fotografii.
a, b = np.minimum(box(1192, material=index('Aluminiu turnat îmbătrânit'))[0], box(1193)[0]), np.maximum(box(1192)[1], box(1193)[1])
assert 1.05 < (b[2]-a[2])/(b[1]-a[1]) < 1.3, 'lungimea față de înălțimea unității ABS (1,17 în 33273)'
a, b = box(544)                                                          # fără urechi
assert 1.9 < (b[0]-a[0])/(b[2]-a[2]) < 2.3, 'lungimea față de lățimea cutiei de siguranțe'
assert box(542)[0][2] > 440 and box(1192)[1][2] < box(1193)[1][2]+4      # blocul spre motor, capacul spre aripă
a, b = box(1078)
v = points(new, 1078)
v = v[abs(v[:, 0]+1140) < 4]                                                # marginea sertizată dă axa
assert np.allclose((v.min(0)+v.max(0))[1:]/2, [brakes.Y, brakes.Z], atol=2), 'axa servofrânei'
piulita, rezervor = box(50), box(1081, material=index('Plastic translucid îmbrunit'))
assert 15 < rezervor[0][0]-(piulita[0][0]+piulita[1][0])/2 < 95, 'rezervorul începe puțin în spatele axului amortizorului, ca în fotografii'
front = [box(i, material=96)[0][0] for i in (653, 655)]
assert np.allclose(front, [-1718, -1685.5], atol=2) and 400 < np.ptp([c[0] for c in box(653, material=96)]) < 420                    # lungimea triangulată

# 5. Mijlocul chederului rămâne cel vechi; corecțiile după mașina proprietarului.
for m in (210, 185):
    f = lambda t: t[(t[:, :, 2] < 380).all(1) & (t[:, :, 2] > (-200 if m == 210 else -350)).all(1)].reshape(-1, 9)
    x, y = f(tris(new, 933, m)), f(tris(old, 933, m))
    assert len(x) == len(y) and np.array_equal(x[np.lexsort(x.T)], y[np.lexsort(y.T)]), m
v = points(new, 163)[:, [0, 2]]
w = np.linalg.eigvalsh(np.cov(v.T))
assert w[1] > 1.7*w[0], 'bateria stă transversal, rotită ca în fotografie'
GRIME = next(k for k, m in enumerate(new.g['materials']) if m['name'] == 'Vopsea 355 murdară')
wall = points(new, 932, GRIME)
wall = wall[wall[:, 2] < 0]
from towers import CX, CZ, TOP_R
w = wall[(wall[:, 1] > 700) & (wall[:, 1] < 745)]                          # peretele ocolește turnul prin față și prin spate
assert np.hypot(w[:, 0]-CX, -w[:, 2]-CZ).min() > TOP_R-1, 'peretele taie turnul'
t = tris(new, 655, 96)                                                    # capacul filtrului nu are fante: fiecare verticală întâlnește o față de sus
inside = airbox.plan(-10)
for x in np.arange(-1670, -1320, 35):
    for z in np.arange(292, 445, 4):
        if (inside ^ type(inside).square((.2, .2)).translate((x, z))).area() < .03:
            continue                                                     # în afara conturului sau în colțul tăiat
        p, q, r = t[:, 0][:, [0, 2]], t[:, 1][:, [0, 2]], t[:, 2][:, [0, 2]]
        side = [(b[:, 0]-a[:, 0])*(z+.013-a[:, 1])-(b[:, 1]-a[:, 1])*(x+.017-a[:, 0]) for a, b in ((p, q), (q, r), (r, p))]
        hit = (np.min(side, axis=0) >= 0) | (np.max(side, axis=0) <= 0)
        assert hit.any() and t[hit][:, :, 1].max() > 755, ('fantă în capacul filtrului', x, z)
a, b = box(656)
assert b[0]-a[0] > 180 and b[1]-a[1] > 160, 'tub de admisie lung'
near(164, points(new, 163, 25)[points(new, 163, 25)[:, 2] > -500].mean(0), 30, 'borna plus')
near(165, points(new, 163, 25)[points(new, 163, 25)[:, 2] < -580].mean(0), 30, 'borna minus')
joined(933, (-1456, 780, -650), (-1115, 880, -240))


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


for i, j, least in ((983, 473, 2), (472, 653, 2), (473, 653, 1.5), (475, 653, 1), (472, 656, 1), (475, 656, 1), (472, 66, 1.5), (475, 66, 1.5), (475, 1060, 1), (472, 475, .3), (1061, 473, 1), (1061, 66, .3), (985, 472, 1), (985, 475, 1), (984, 1196, 3), (1196, 288, .3), (1196, 427, 1.5), (1196, 66, 1), (1196, 93, 1.5), (288, 93, 0.5), (427, 984, 3), (985, 1195, 3), (985, 473, 2), (653, 1081, 3), (653, 1080, 3), (655, 1081, 3), (655, 1082, 1.5), (1081, 1082, 2), (1078, 932, 3), (1078, 545, 1.5), (1078, 542, 3), (1080, 473, 3), (1082, 1134, 5), (656, 824, 5), (656, 637, 3), (656, 1193, 3), (656, 473, 3), (163, 932, 3), (163, 284, 1), (932, 669, 3), (933, 669, 3), (933, 284, 1), (799, 798, 0),
                   (820, 657, 3), (820, 817, 3), (820, 1310, 3), (820, 1316, .2), (820, 1322, 2), (820, 1328, 2.5), (820, 1137, 0), (820, 1138, 0), (820, 800, 1.2), (820, 655, 0),
                   (821, 669, 1.5), (821, 798, 1), (821, 284, 1), (975, 1082, 2), (975, 968, 1), (975, 651, 5), (975, 972, 1), (975, 808, 3), (975, 1354, 3), (651, 820, 2), (651, 817, 1), (651, 1082, 0),
                   (1204, 1006, 0), (1204, 70, 1), (1204, 473, 0), (1206, 1006, 1), (1207, 0, 3), (1207, 1, 3), (1207, 1006, 2), (1006, 69, 0), (1006, 70, 3), (1006, 621, 3),
                   (1008, 621, 1), (1008, 627, 1), (1009, 70, 3), (1205, 933, 5),
                   (1411, 972, 2), (1411, 806, 3), (1411, 808, 2), (1411, 1343, 2), (1411, 804, 2), (1412, 1207, 2), (1412, 0, 3), (1412, 1, 3), (1412, 621, 2), (1412, 1171, 2), (1412, 972, 2), (1412, 808, 2),
                   (967, 808, 1), (967, 1354, 1), (967, 972, 2), (967, 1344, 0), (1082, 1344, 1), (1082, 1207, 2), (1082, 798, 1), (1082, 801, .5), (1207, 718, 2), (1207, 1411, 0),
                   (798, 1299, .3), (798, 1298, 0), (798, 817, 2), (798, 651, 0), (803, 651, 1), (803, 384, 3), (986, 798, 0),
                   (817, 798, 2), (1310, 817, 0), (1316, 1310, 0), (1316, 817, 1), (1322, 1138, .5), (1328, 819, .5), (1328, 1136, 0), (1322, 1136, 1), (1322, 1135, 1), (817, 800, 0), (1310, 800, 0), (1316, 800, .1),
                   (816, 817, 1), (816, 1310, 1), (816, 1316, 1), (816, 1322, 1), (816, 1328, 1), (816, 1136, 1), (818, 800, 0), (818, 657, 1), (818, 651, 2), (806, 972, 3), (972, 1411, 2), (972, 808, 3), (972, 975, 1), (823, 1411, 0), (823, 284, 1), (823, 976, 2), (823, 0, 2), (823, 1412, 2), (1411, 1207, 0), (1411, 1204, 0.5), (1411, 669, 1), (1411, 1412, 0),
                   (1134, 655, 5), (1134, 718, 5), (1136, 718, 5), (797, 718, 5), (1134, 287, 1), (1134, 288, 1), (1134, 1082, 1), (1134, 933, 1), (1137, 820, 0),
                   (384, 651, 1), (384, 653, 1), (384, 1354, 0), (384, 808, 0), (384, 975, 1), (384, 1082, 1), (824, 820, 1), (824, 985, .5), (824, 968, 1), (824, 818, 1), (824, 1322, 1), (284, 820, 1), (284, 932, .5), (284, 933, .5), (284, 1136, 1), (800, 1138, 1), (800, 817, 0), (657, 820, 1),
                   (821, 932, 1), (821, 930, 3), (1, 0, .5), (1, 976, 3), (1, 1412, 2), (0, 669, 5), (0, 821, 2), (0, 976, 1), (0, 1207, 1), (827, 976, 1), (827, 669, 3), (669, 823, 3), (669, 1412, 3), (669, 1411, 1), (669, 976, 1), (1116, 1230, 2), (1116, 794, 1), (1116, 290, 2), (1116, 685, 3), (1116, 42, 5), (1117, 1116, 0), (802, 804, 1), (802, 823, 3), (802, 1411, 2),
                   (1354, 384, 0), (1354, 801, 2), (395, 814, 3), (395, 400, 1.5), (395, 653, 5), (400, 653, 1), (400, 1192, 2), (400, 814, 3), (930, 373, 3), (930, 798, 5), (930, 797, 3), (930, 284, 1), (930, 288, 1), (930, 670, 2), (669, 366, 1), (669, 284, 3), (669, 798, 5)):
    d = gap(i, j)
    assert d >= least, ('distanță', i, j, round(d, 1))
# 6. Turnurile: axul din fotografie, simetria și marginea de lângă aripă.
from towers import CX, CZ, LEDGE, TOP_R, X1, hug, rail
for nut, wing, s in ((40, 76, -1), (50, 77, 1)):
    a, b = box(nut, material=183)
    c = (a+b)/2
    assert np.hypot(c[0]-CX, c[2]-s*CZ) < 1, 'piulița pe axul turnului'
    v = points(new, wing)
    edge = abs(v[abs(v[:, 0]-CX) < 40][:, 2]).min()
    assert abs(abs(c[2])/edge-.745) < .02, ('distanța dintre piulițe față de marginile aripilor (0,745 în vederea 76)', abs(c[2])/edge)
for l, r in ((64, 69), (65, 70), (66, 71), (49, 39)):
    (a, b), (c, d) = box(l), box(r)
    assert np.allclose(a[:2], c[:2], atol=.01) and np.allclose(b[:2], d[:2], atol=.01) and np.allclose([a[2], b[2]], [-d[2], -c[2]], atol=.01), (l, r)
for i in (64, 65, 69, 70):
    v = points(new, i, DUSTY)
    top = v[(abs(v[:, 2]) > 689.5) & (v[:, 1] > 740)]
    assert (top[:, 1] < rail(top[:, 0])+2).all(), (i, 'marginea de sus')
for i in (65, 70):                                                       # în spatele turnului panoul este cel vechi
    f = lambda t: t[(t[:, :, 0] > X1+.01).all(1)].reshape(-1, 9)
    x, y = {tuple(q) for q in f(tris(new, i)).round(2)}, {tuple(q) for q in f(tris(old, i)).round(2)}
    lost = [q for q in y-x if not (i == 70 and min(q[::3]) > -1262 and max(q[2::3]) < -580)]      # în dreapta, adâncitura bateriei
    assert not lost, (i, len(lost))
for i, s in ((34, -1), (44, 1)):                                         # fuzeta nu se mută
    f = lambda t: t[t[:, 1] < 430]
    assert np.allclose(np.sort(f(points(new, i)), axis=0), np.sort(f(points(old, i)), axis=0), atol=.01), i
v = points(new, 473, index('Conductă de frână acoperită'))
v = v[(v[:, 1] > 690) & (abs(v[:, 0]-CX) < 70) & (abs(v[:, 2]) < 480)]       # partea dinspre motor a pasajului
assert np.hypot(v[:, 0]-CX, abs(v[:, 2])-CZ).min() > TOP_R+1, 'conducta trece pe lângă turn'
joined(473, (-1600, 690, 430), (-1330, 710, 480))
joined(473, (-1500, 690, -480), (-1330, 710, -430))
fuzeta, varf = points(new, 1387), points(new, 40)
assert varf[:, 0].mean() > fuzeta[fuzeta[:, 1] < 460][:, 0].mean()+20, 'axul pivotului se înclină spre spate'
# 7. Galeria: flanșele vechi, tuburi separate, capete în manșoane; supapa EGR și capul filtrului.
import front
import intake
AGED, DULL = (next(k for k, m in enumerate(new.g['materials']) if m['name'] == s) for s in ('Aluminiu turnat îmbătrânit', 'Oțel zincat mat'))
for i, fresh_ in ((820, (DULL, 14)), (821, (182, 14)), (651, (AGED, DULL, 155)), (975, (14,))):   # corpurile noi sunt închise
    for p in new.parts(i):
        assert p['material'] not in fresh_ or p in old.parts(i) or odd(new, p) == 0, (i, p['material'])
v = tris(new, 820, AGED).reshape(-1, 3)
x = np.sort(v[(v[:, 1] > 742) & (abs(v[:, 2]-190) < 6)][:, 0])             # tuburi separate: patru goluri, deasupra punților
assert (np.diff(x) > 20).sum() == 4, np.diff(x)[np.diff(x) > 8]
for x in intake.BOOT:
    near(820, (x, 703, 264), 24, 'tubul în manșon')
near(821, (-1586, 662, -168), 24, 'burduful EGR pe galerie')
assert box(821)[1][1] < box(798)[1][1]+25, 'supapa EGR nu depășește mult capacul'
assert all(p['material'] != 190 for p in new.parts(820)), 'interior vechi rămas în galerie'
# 8. Vasele: proporțiile din 42986 și 53873, conducta de frână continuă prin spatele vasului.
a, b = box(1204)
assert 1.4 < (b[2]-a[2])/(b[1]-a[1]) < 1.62, (b-a)                          # triangulat din cele două fotografii
a, b = box(1006)
assert 2.2 < (b[1]-a[1])/(b[2]-a[2]) < 2.45 and 1.05 < (b[1]-a[1])/(b[0]-a[0]) < 1.25, (b-a)      # partea de sus lungă, ca în fotografii
v = points(new, 473, index('Conductă de frână acoperită'))
for y in range(465, 695, 6):
    assert (np.hypot(v[:, 0]+1583, v[:, 2]+452) < 70)[abs(v[:, 1]-y) < 45].any(), y
# 9. Fața motorului: brațul în L acoperă lanțul, pompa ASD stă pe axa arborelui cu came, pompa de vacuum pe pinionul pompei de injecție.
E = lambda i, m=None: engine.engine(points(new, i, m))                       # punctele piesei în reperul motorului
mid = lambda v: (v.min(0)+v.max(0))/2
lid_ = E(798, AGED)
assert abs(lid_[:, 1].min()-engine.TOP) < 1.5 and lid_[:, 0].min() > -1812 and E(1299)[:, 1].max() < lid_[:, 1].max(), 'capacul stă pe planul chiulasei, peste lanț'
assert np.allclose(mid(E(1298))[1:], engine.CAM, atol=.5) and np.allclose(mid(E(1297))[1:], engine.PUMP, atol=.5), 'pinioanele pe axele lor'
assert np.hypot(*(mid(E(1411, index('Aluminiu strunjit mat')))-mid(E(1298)))[1:]) < 6, 'pompa ASD pe axa arborelui cu came'
c = mid(E(1297))
near(967, engine.body((-1812, c[1], c[2])), 45, 'pompa de vacuum pe pinion')
near(1082, (-1821, 663, 132), 9, 'furtunul servofrânei la ramificația pompei de vacuum')
near(1207, engine.body(front.NOZZLE), 9, 'furtunul de aerisire la termostat')
near(975, engine.body(front.ELBOW), 25, 'furtunul radiatorului la termostat')
near(1412, engine.body(front.SUCTION), 9, 'aspirația la pompa ASD')
for x in np.arange(-1890, -1712, 6):
    assert (abs(points(new, 1207)[:, 0]-x) < 8).any(), x
# 10. Conductele: continue de la injector la pompă, la aceeași distanță de coliere; furtunurile textile închid arcul; cablul ajunge la pârghie.
import injection
for k, i in enumerate(injection.LINES):
    v = E(i)
    nozzle = E(815 if k == 0 else (1305, 1311, 1317, 1323)[k-1])
    assert np.linalg.norm(mid(nozzle)[[0]]-engine.BORES[k]) < 1 and v[:, 1].max() < 780, 'injectorul pe axa cilindrului'
    assert cKDTree(nozzle).query(v)[0].min() < 8, 'conducta la injector'
    assert cKDTree(points(new, 1329+0)).n and v[:, 1].min() < 615 and abs(v[v[:, 1] < 625][:, 2].mean()-155) < 25, 'conducta la pompă'
    for y in range(615, int(v[:, 1].max())-5, 5):
        assert (abs(v[:, 1]-y) < 12).any(), ('conductă întreruptă', i, y)
v = points(new, 816, 155)
for a, b in zip(injection.HEAD[:-1], injection.HEAD[1:]):
    for x in np.arange(a+18, b-16, 6):
        assert (abs(v[:, 0]-x) < 5).any(), ('retur', x)
assert gap(1136, 1134) < 2, 'cablul în pârghie'
near(1134, (-994, 727, 304), 6, 'cablul la pedală')
near(923, (-994, 727, 304), 9, 'cablul la pedală')
for x in np.arange(-1330, -1000, 6):
    assert (abs(points(new, 1134)[:, 0]-x) < 6).any(), x
# Racordurile galeriei nu se mută odată cu filtrul.
for m in (14, 17, 182):
    a, b = points(new, 653, m), points(old, 653, m)
    k = abs(b[:, :1]-airbox.OLD).argmin(1)
    assert len(a) == len(b) and np.allclose(a-b, np.c_[(airbox.BOOT-airbox.OLD)[k], 0*k, 0*k], atol=.01), ('manșoanele se mută rigid', m)
# Capacul este îngust: spre injectoare rămâne chiulasa la vedere; bușonul stă îngropat, iar cotul de aerisire este lângă el.
import rocker
lid = E(798, AGED)
strip = lid[lid[:, 0] > -1700]
assert strip[:, 2].max() < 56 and strip[:, 2].min() > -110 and len(lid) > 2000
deck = lid[(abs(lid[:, 0]-rocker.OIL[0]) < 60) & (abs(lid[:, 2]-rocker.OIL[2]) < 60)][:, 1].max()
cap_ = E(799)
assert deck-20 < cap_[:, 1].max() < deck-5 and np.hypot(*(mid(cap_)-rocker.OIL)[[0, 2]]) < 1, 'bușonul în locaș'
near(800, engine.body(rocker.VENT), 22, 'cotul în capac')
# Galeria: mijlocul tuburilor 1–3 urcă peste capacul filtrului, ca în fotografii.
q = points(new, 820, AGED)
for x in (-1656, -1560, -1470, -1380):
    top = q[(abs(q[:, 0]-x) < 30) & (q[:, 2] > 60)][:, 1].max()
    assert 785 < top < 830, (x, top)
near(975, (-1820, 742.7, 112), 9, 'cotul de sus al furtunului de radiator')
# 11. Aerisirea leagă capacul de caseta rotundă și de filtru; cablajul trece pe perete; rezervorul servodirecției stă lângă filtrul de motorină.
import looms
for x in np.arange(-1645, -1290, 10):
    assert (abs(points(new, 800)[:, 0]-x) < 12).any(), ('conducta de aerisire', x)
near(800, looms.CASE+[0, 738, 30], 40, 'caseta de aerisire')
near(657, (-1318, 738, 314), 12, 'furtunul casetei la filtru')
for q in looms.TRUNK:
    near(284, q, 24, 'trunchiul cablajului')
a, b = box(384)
assert (a+b)[2]/2-239 > 75 and np.ptp(points(new, 1356), axis=0).max() < 80, 'rezervorul lângă filtru'
a, b = box(1356)
c, d = box(384)
assert (a > c-.1).all() and (b < d+.1).all(), 'filtrul în rezervor'
a, b = box(825)
c, d = box(824)
assert (a > c).all() and (b < d).all(), 'cartușul în carcasă'
# 12. Peretele negru acoperă ventilatorul, iar conducta de încălzire trece prin manșon și ajunge la furtunul vechi din față.
a, b = box(930, material=96)
c = points(new, 366)
c = c[c[:, 0] < b[0]-4]
assert c[:, 0].min() > a[0]+2 and c[:, 2].min() > a[2]+2 and c[:, 2].max() < b[2]-2, 'peretele acoperă ventilatorul'
assert 540 < b[2]-a[2] < 580, 'garnitura panoului are 550 mm în EPC'
near(669, (-1123, 700, -131), 15, 'conducta la supapă')
import heating
near(669, (heating.FRONT, *heating.SEAT), 16, 'conducta în manșon')
near(669, heating.HOSE[-1], 18, 'furtunul la pompa de apă')
for x in range(-1700, -1200, 10):
    assert (abs(points(new, 669)[:, 0]-x) < 12).any(), ('conducta de încălzire', x)
# 13. Alternatorul, pompa de servodirecție și racordul pompei de apă.
import units
z, y, _ = engine.PULLEY['alternator']
for a, b in units.EYES:                                                  # șuruburile trec prin alternator și prin suport, în axele motorului
    for i in (0, 827):
        c = E(i)
        c = c[np.hypot(c[:, 1]-a-y+500, c[:, 2]-b-z-225) < 9]
        assert len(c) and c[:, 0].min() < -1750 and c[:, 0].max() > -1755, ('șurubul alternatorului', i)
assert gap(0, 827) < 3 and gap(827, 793) < 6, 'suportul alternatorului'
near(5, engine.body(np.array([-1637, *units.PLUG_AT])+units.ALTERNATOR), 7, 'cablul la priză')
near(5, engine.body(np.array([-1647, *units.STUD])+units.ALTERNATOR), 10, 'cablul la borna B+')
near(400, (-1735, 429, 341.5), 11, 'returul servodirecției la conductă')
near(395, (-1741, 449, 308), 10, 'presiunea la conductă')
assert gap(669, 802) < 1, 'returul încălzirii pe pompa de apă'
for s in (-1, 1):
    near(1116, (-1476, 350, s*117), 60, 'brațul la bloc')
    c = points(new, 1116)
    c = c[c[:, 2]*s > 0]
    assert abs(c[:, 1].min()-234) < .5 and abs(c[:, 2]*s).min() < 119, 'suportul stă pe punte și pe bloc'
c = points(new, 1354)
r = np.hypot(c[:, 1]-units.PUMP[0], c[:, 2]-units.PUMP[1])
assert abs(r.max()-71) < .3 and not ((r > 36) & (r < 58) & (c[:, 0] > -1836)).any(), 'fulia este un disc închis'
# 14. Radiatorul se vede între traversă și carcasă, chederul e neîntrerupt, iar unitatea ABS stă la locul din fotografii.
top = points(new, 971, next(k for k, m in enumerate(new.g['materials']) if m['name'] == 'Tablă de aluminiu oxidată'))
panel = points(new, 1170)
assert panel[(abs(panel[:, 2]) < 280) & (abs(panel[:, 2]) > 40)][:, 0].max() < top[:, 0].min()-5, 'traversa acoperă radiatorul'
assert points(new, 974)[:, 0].min() > -1988 and top[:, 1].max() < 760
seal_ = points(new, 933, 14)
for z in np.arange(-560, 541, 10):
    assert (abs(seal_[:, 2]-z) < 9).any(), ('cheder întrerupt', z)
for z, q in ((-200, 0), (0, 0), (300, 0)):
    w = seal_[abs(seal_[:, 2]-z) < 9]
    assert w[:, 0].max() < -1125 and 875 < w[:, 1].max() < 884, z
dome = points(new, 1192, AGED)
dome = dome[dome[:, 1] > dome[:, 1].max()-1].mean(0)
assert abs(dome[1]-732) < 12 and abs(dome[2]-514) < 45 and abs(dome[0]+1718) < 45, ('domul ABS față de triangulație', dome)
for i, j in ((69, 64),):                                                  # pasajele rămân simetrice
    a, b = points(new, i), points(new, j)
    assert np.allclose(np.sort(a[:, 0]), np.sort(b[:, 0]), atol=.2) and abs(a[:, 2].max()+b[:, 2].min()) < .5
only = __import__('finish').ONLY
for i in only:
    assert np.array_equal(np.sort(points(new, i), 0), np.sort(points(old, i), 0)), ('formă schimbată', i)
# 15. Motorul înclinat cu 15° (18.10-005/2) și cotele din manual; lonjeroanele; traseele nu mai trec prin piesele rigide.
import fit, rails
for i in (793, 1261, 1264):                                               # piese numai rotite: aceeași formă, unghiul din manual
    a, b = points(old, i), points(new, i)
    if len(a) == len(b) and i != 793:
        m = np.linalg.svd((a-a.mean(0)).T@(b-b.mean(0)))
        turn = (m[0]@m[2]).T
        assert abs(np.degrees(np.arctan2(turn[1, 2], turn[1, 1]))-15) < .1, i
assert abs(np.degrees(np.arctan2(engine.S15, engine.C15))-15) < 1e-6
belt = E(808)
assert abs(engine.PULLEY['crank'][1]-384) < .1 and np.ptp(belt[:, 0]) < 30
for i, s in ((68, 1), (73, -1)):                                          # podeaua închide golul dintre lonjeron și pasaj
    v = points(new, i)
    deck = v[(v[:, 0] > -1690) & (v[:, 0] < -1500) & (v[:, 1] > 468)]
    assert abs((deck[:, 2]*s).min()-388) < 6, 'muchia interioară măsurată din fotografie'
    near(i, (-1650, 469, s*560), 32, 'podeaua ajunge la pasajul roții')
for i in (68, 73):
    fresh_ = [p for p in new.parts(i) if len(new.data_of(p)[2]) > 800]
    assert fresh_ and all(odd(new, p) == 0 for p in fresh_), i
SOLID = [(816, 798), (816, 797), (800, 820), (800, 797), (817, 800), (1310, 817), (1316, 1310), (1328, 1136), (820, 1137), (820, 1138), (820, 655), (1204, 1006), (1204, 473), (384, 1354),
         (823, 1411), (1196, 66), (288, 66), (985, 653), (985, 655), (968, 651), (427, 932), (1010, 1006), (395, 400), (1207, 1411), (1069, 1411), (473, 71), (475, 66), (656, 1192), (286, 823), (73, 1204), (808, 798)]
for i, j in SOLID:                                                        # atingere, nu pătrundere
    a, b = points(new, i), points(new, j)
    area_ = np.maximum(a.min(0), b.min(0))-6, np.minimum(a.max(0), b.max(0))+6
    p, _ = fit.cloud(new, i, 3, area_)
    q, n = fit.cloud(new, j, 2, area_)
    if len(p) and len(q):
        deep = -fit.signed(p, cKDTree(q), q, n, 14.)[0].min()
        assert deep < 2.6, ('piese care se întrepătrund', i, j, round(deep, 1))
print('OK • racorduri, trasee continue, proporții și vecini păstrați')
