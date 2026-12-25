"""Controale pe atlasul V48 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V48.html'), Atlas(BASE/'W201_V47.html')
with (OUT/'Geometrie_V48.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V47.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1256 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V48'} == changed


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
            assert t is not None or 'baseColorTexture' not in new.g['materials'][p['material']]['pbrMetallicRoughness'], ('textură fără UV', i, p['material'])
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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V47')

rows48 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 48]
assert len(rows48) == len(changed) and {r[5] for r in rows48} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele: cele noi stau la sfârșitul listei; indici pe 32 de biți numai unde sunt necesari.
import materials48 as materials
old_count = len(old.g['materials'])
assert new.g['materials'][:old_count] == old.g['materials'] and len(new.g['materials']) == old_count+len(materials.NEW) and materials.PVC == old_count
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


# Tabla veche tăiată sau păstrată rămâne deschisă; tot ce este modelat acum este închis.
# La 1238 marginea tăiată a formei vechi stă ascunsă în flanșa nouă, care este închisă.
KEPT = {80, 524, 793, 1042, 1238, 956, 957, 1103, 1112, 1113, 1191, 771, 772, 773, 777, 988, 475, 663, 1230, 516, 515, 287, 507, 508, 509, 1013, 1014, 1015, 1395, 1404, 56, 62, 942, 943, 945, 949, 950, 952, 573, 603, 604, 605, 609, 610, 611}
KEPT |= set(__import__('mechanisms').INNER)
KEPT |= {349, 351, 354, 357, 589, 598, 720, 725, 774, 776, 1056, 1066, 1118}           # deschise din V8–V47 sau tăiate lângă piesele noi
KEPT |= {*range(1390, 1394), *range(1399, 1403)}
for i in sorted(changed):
    n = sum(odd(new, p) for p in new.parts(i))
    if i not in KEPT:
        assert n == 0, ('suprafață deschisă', i, n)


def box(*ids, material=None):
    v = np.vstack([points(new, i, material) for i in ids])
    return v.min(0), v.max(0)


def index(name):
    return next(k for k, m in enumerate(new.g['materials']) if m['name'] == name)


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
        out = np.vstack(out)
        clouds.append(out[np.unique((out*2).round().astype(np.int64)@[1, 1 << 20, 1 << 40], return_index=True)[1]] if len(out) else out)
    if not all(map(len, clouds)):
        return reach
    return min(reach, cKDTree(clouds[0]).query(clouds[1], distance_upper_bound=reach, workers=-1)[0].min())




# 3. Stânga și dreapta sunt oglindite.
from apply import MODULES
import importlib
PAIRS = {l: r for m in MODULES for l, r in getattr(importlib.import_module(m), 'RIGHT', {}).items() if l in changed}
assert len(PAIRS) == 70, PAIRS
TURNED = {l: PAIRS.pop(l) for l in (233, 592, 693, 725, 726)}          # găurile și știfturile sunt rotite diferit în V8–V16
OLD = {607: 601, 609: 603, 610: 604, 735: 730, 736: 731, 952: 945, 953: 946, 1378: 1364, 1385: 1371, 1386: 1372, }          # piese din V8–V16 mutate: găurile pot fi rotite, gabaritul nu
for l, r in PAIRS.items():
    a, b = points(new, l), points(new, r)*[1, 1, -1]
    assert len(a) == len(b) and max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max()) < .01, (l, r)
    assert a[:, 2].min() > 0, l
for l, r in {**OLD, **TURNED}.items():
    (a, b), (c, d) = box(l), box(r)
    assert np.abs(np.r_[a-[c[0], c[1], -d[2]], b-[d[0], d[1], -c[2]]]).max() < 12 and abs(a[2]+d[2]) < .5 and abs(b[2]+c[2]) < .5, (l, r)
print('OK • materiale, suprafețe închise și', len(PAIRS), 'perechi oglindite')

# 4. Piesele legate se ating; cele care trec una pe lângă alta au loc.
TOUCH = [(1103, 1104), (828, 793), (828, 1238), (515, 793), (515, 794), (516, 793), (516, 613), (515, 517), (523, 515), (524, 523), (525, 523), (526, 10), (8, 1238), (29, 573), (28, 573), (568, 292), (569, 568), (572, 568), (579, 568), (232, 235), (232, 242), (235, 58), (235, 61), (235, 161), (159, 160), (159, 161), (292, 295), (292, 296), (457, 459), (458, 460), (459, 988), (460, 988),
         (475, 476), (476, 477), (477, 478), (478, 609), (478, 603), (663, 665), (665, 666), (665, 667), (988, 990), (1230, 1232), (1146, 1232), (1146, 1236), (1236, 1142), (1141, 1142), (8, 9), (9, 10), (613, 793), (613, 614), (613, 615), (616, 287), (617, 287), (607, 735), (607, 233), (232, 1378), (609, 232), (666, 611), (667, 605), (666, 232), (667, 216),
         (515, 517), (517, 519), (519, 520), (520, 522), (522, 17), (17, 20), (527, 1042), (1042, 1041), (1041, 1043), (520, 1118), (519, 1233), (1233, 1234), (1234, 1230),
         (660, 663), (608, 1381), (608, 1382), (608, 1383), (608, 1384), (666, 1382),
         (689, 599), (689, 595), (689, 691), (689, 44), (689, 694), (689, 1403), (689, 1052), (1403, 688), (688, 685), (685, 686), (686, 687), (687, 1164), (687, 1166), (1164, 1165), (1164, 68), (1166, 68),
         (691, 177), (177, 175), (176, 385), (155, 157), (155, 156), (157, 685), (592, 725), (592, 693), (693, 1373), (595, 593), (593, 474), (44, 1396), (1055, 1052), (1055, 1056)]
CLEAR = [(1230, 1047, 3), (828, 613, 1.5), (1146, 961, 1.5), (1146, 1191, 4), (1146, 27, 15), (1141, 1114, 6), (1141, 568, 12), (1141, 945, 15), (1141, 292, 12), (1230, 961, 5), (1230, 1191, 10),
         (161, 232, 4), (161, 609, 8), (161, 611, 4), (161, 953, 4), (60, 1112, 6), (58, 292, 10), (159, 292, 10), (666, 952, 6), (666, 27, 15), (667, 1146, 15), (667, 1141, 12),
         (457, 957, 10), (458, 957, 8), (475, 957, 6), (457, 292, 10), (475, 292, 10), (457, 1113, 10), (475, 1113, 10), (475, 458, 2), (988, 1112, 2), (988, 1113, 8), (988, 134, 15),
         (8, 515, 2), (614, 8, 1.5), (8, 828, 2), (8, 793, 1.2), (8, 794, 1.2), (10, 515, 1.5), (515, 926, 5), (515, 670, 4), (515, 928, 5), (573, 292, 10), (27, 1191, 10), (246, 666, 1.5), (230, 667, 1.5), (10, 526, 1), (613, 828, 2), (613, 287, 1), (616, 617, 1), (16, 235, 10), (16, 242, 4), (16, 478, 10),
         (607, 244, 15), (607, 234, 15), (607, 232, 2), (609, 735, 1.5), (611, 244, 15), (666, 244, 3), (339, 736, 3), (615, 470, 3), (615, 169, 3), (613, 1116, .8), (8, 516, 2), (460, 296, 6), (477, 296, 6), (244, 960, 1),
         (517, 1191, 2), (519, 1191, 6), (527, 1191, 3), (1042, 1191, 3), (1042, 517, 1.5), (522, 1191, 10), (663, 20, 8), (665, 20, 8), (665, 27, 8),
         (725, 593, 1.5), (725, 595, 3), (725, 44, 4), (725, 689, 4), (725, 691, 4), (725, 177, 4), (725, 685, 4), (592, 599, 3), (592, 595, 1), (592, 689, 3), (599, 1373, 1), (155, 685, 2), (155, 68, 2), (155, 794, 1), (155, 351, 1), (155, 353, 1), (155, 42, 8),
         (44, 1055, 1), (44, 474, 5), (691, 474, 5), (177, 685, 3), (174, 685, 5), (174, 44, 5), (1230, 1166, 4), (1164, 793, 4), (1164, 794, 4), (185, 1164, 3), (331, 1375, 1)]
for i, j in TOUCH:
    d = gap(i, j)
    assert d < 2.6, ('nu se ating', i, j, d)
for i, j, low in CLEAR:
    d = gap(i, j)
    assert d >= low, ('se ating', i, j, d)
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# Janta de 6J×15 are ET 49, discul de 258 mm are 54 mm înălțime și stă lipit de ea.
rim_, disc_ = points(new, 735), points(new, 607)
middle = (rim_[:, 2].min()+rim_[:, 2].max())/2
face = rim_[np.hypot(rim_[:, 0]-1209, rim_[:, 1]-305) < 84][:, 2]
assert abs(face.min()-middle-49) < 1 and abs(disc_[:, 2].max()-face.min()) < 1 and abs(np.ptp(disc_[:, 2])-54) < .5, (face.min(), middle, disc_[:, 2].max())

# Față: aceeași jantă, discul de 262×11 mm are 44 mm înălțime; pivotul trece prin capătul amortizorului.
import fata
rim_, disc_ = points(new, 725), points(new, 592)
middle = (rim_[:, 2].min()+rim_[:, 2].max())/2
face = rim_[np.hypot(rim_[:, 0]+1456, rim_[:, 1]-305) < 84][:, 2]
assert abs(face.min()-middle-49) < 1 and abs(disc_[:, 2].max()-face.min()) < 1 and abs(np.ptp(disc_[:, 2])-44) < .6, (face.min(), middle, disc_[:, 2].max(), np.ptp(disc_[:, 2]))
scrub = fata.BALL+fata.KP*((10-fata.BALL[1])/fata.KP[1])
assert abs(middle-scrub[2]) < 25 and 0 < fata.HUB[0]-scrub[0]+0 < 60, ('axa de pivotare pe sol', scrub)

# Cutia: arborele primar pe axa motorului, 510 mm de la clopot la capătul arborelui.
import cutie, flansa
assert abs(points(new, 529)[:, 0].max()-(flansa.PLANE+cutie.TIP)) < 1.5, points(new, 529)[:, 0].max()
for i in (528, 529):
    v = points(new, i)
    assert np.abs((v.min(0)+v.max(0))[1:]/2-[flansa.AXIS, 0]).max() < .6, (i, (v.min(0)+v.max(0))/2)
lo, hi = box(527)
assert hi[2] > 95 and points(new, 527)[:, 2].mean() > 60 and points(new, 1042)[:, 2].min() > 0, 'pârghiile și tijele de schimbare stau pe stânga'

# 5. Reperele citite pe fotografiile făcute de dedesubt.
near = lambda v, target, tol, what: (_ for _ in ()).throw(AssertionError((what, v, target))) if abs(v-target) > tol else None
lo, hi = box(1146)
near(hi[2], -30, 80, 'toba din mijloc stă pe dreapta')
assert lo[0] > 130 and hi[0] < 1000, 'toba din mijloc este în fața punții'
lo, hi = box(1114)
well = points(new, 1114)
near(well[well[:, 1] < 300][:, 0].mean(), 1770, 40, 'locașul roții, X')
near(well[(well[:, 1] < 262)][:, 2].mean(), -125, 60, 'locașul roții, Z')
for i in (603, 609):
    assert points(new, i)[:, 0].mean() > 1209+60, 'etrierul stă în spatele punții'
a, b = points(new, 8), points(new, 614)
import ambreiaj
axis = lambda v: np.hypot(*((v-ambreiaj.MOUTH)@ambreiaj.TURN)[:, 1:].T)
tip = axis(a).max()
pin = ((b-ambreiaj.MOUTH)@ambreiaj.TURN+ambreiaj.MOUTH-ambreiaj.C)[:, 1:]
centre = np.hypot(*(ambreiaj.C-ambreiaj.SHAFT)[1:])
assert abs(tip-ambreiaj.TIP) < .3 and abs(centre-(ambreiaj.TEETH+10)*ambreiaj.MODULE/2) < 1.5, ('distanța de angrenare', tip, centre)
assert 0 < centre-tip-np.hypot(*pin.T).min() < 30 and centre-np.hypot(*pin.T).max() < tip, 'pinionul ajunge la dinții coroanei'
for i in (1013, 1014, 1015):
    assert np.allclose(points(new, i).mean(0)-points(old, i).mean(0), [-41, 0, -80], atol=.05), i
print('OK • repere din fotografii')
