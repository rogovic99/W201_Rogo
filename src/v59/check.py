"""Controale pe atlasul V59 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT
from scoase import IDS as GONE

new, old = Atlas(OUT/'W201_V59.html'), Atlas(BASE/'W201_V58.html')
with (OUT/'Geometrie_V59.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V58.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
NEW = set()
assert len(rows) == 1326 and set(rows) == set(before)-set(GONE) and not NEW & set(before) and NEW <= changed
assert {i for i, r in rows.items() if r[-1] == 'V59'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V58; numai numărul plasei scade după piesele scoase."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    return a == b


# Fiecare piesă își păstrează locul și numele în listă și în fișe.
assert {i for i, n in enumerate(new.g['nodes']) if 'mesh' in n} == set(rows)
kids = {n['name']: n['children'] for n in new.g['nodes'] if 'children' in n}
assert not set(GONE) & {c for k in kids.values() for c in k}
for part in new.data['registry']:
    cards = new.data['geo9'][part['name']]
    ids = kids.get(part['name'])
    if ids and len(ids) == len(part['subs']):
        assert [s['name'] for s in part['subs']] == [rows[i][3] for i in ids] and len(cards) == len(ids), part['name']
        for i, card in zip(ids, cards):
            assert not card or len(card) < 4 or not card[3] or card[3] == rows[i][5], i
assert len(kids['Motor OM602.911']) == 147 == len(next(p for p in new.data['registry'] if p['name'] == 'Motor OM602.911')['subs'])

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
        assert same(i), i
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
for i in changed-NEW:
    assert same(i) and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V58')

rows59 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 59]
assert len(rows59) == len(changed) and {r[5] for r in rows59} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V58; indici pe 32 de biți numai unde sunt necesari.
assert new.g['materials'] == old.g['materials']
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


# Ce era închis rămâne închis, iar piesele noi sunt închise. Excepție fac fețele tăiate acum și marginile de tablă mutate între noduri.
CUT = {68, 73}                                               # gaura prezonului de jos al barei, în fața lonjeronului
opened = {}
for i in sorted(changed-CUT):
    n = sum(odd(new, p) for p in new.parts(i))
    m = 0 if i in NEW else sum(odd(old, p) for p in old.parts(i))
    if n > 9 and not m:
        opened[i] = n
assert not opened, opened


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
def apart(atlas, l, r):
    a, b = (np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)]) for i in (l, r))
    b = b*[1, 1, -1]
    return max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max())


assert apart(new, 67, 72) < .2, apart(new, 67, 72)
# Căptușelile diferă lângă locașul bateriei (sub 45 mm); codul este altul pe fiecare parte.
a, b = (points(new, i) for i in (563, 558))
b = b*[1, 1, -1]
far = cKDTree(a).query(b)[0]
battery = (b[:, 0] > -1300) & (b[:, 0] < -1120)
print('căptușeli, abatere stânga–dreapta', far[~battery].max().round(2), far.max().round(2))
assert far[~battery].max() < 13 and far.max() < 45, (far[~battery].max(), far.max())
print('OK • materiale, suprafețe închise, stânga și dreapta')

# 4. Legăturile și distanțele cerute în V48–V51 rămân valabile pentru piesele schimbate, plus cele ale pieselor noi.
TOUCH, CLEAR = [], []
for v in ('v48', 'v49', 'v50', 'v51'):
    source = ast.parse((BASE.parent.parent/v/'check.py').read_text(encoding='utf8'))
    for n in ast.walk(source):
        target = getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None)
        if getattr(target, 'id', '') in ('TOUCH', 'CLEAR') and isinstance(n.value, ast.List):
            for e in n.value.elts:
                try:
                    t = ast.literal_eval(e)
                except ValueError:
                    continue
                if all(isinstance(q, int) for q in t[:2]) and set(t[:2]) & changed:
                    (TOUCH if target.id == 'TOUCH' else CLEAR).append(t)
TOUCH = [t for t in TOUCH if not set(t[:2]) & set(GONE)]
CLEAR = [t for t in CLEAR if not set(t[:2]) & set(GONE)]
TOUCH += [(1116, 793), (1116, 1117), (1197, 64), (1197, 1192), (563, 564), (558, 559), (564, 65), (559, 70), (564, 1099), (559, 1099), (67, 68), (72, 73), (67, 43), (72, 33)]
CLEAR += [(1117, 290, 3.), (1117, 1164, 5.), (1116, 794, 1.), (1116, 1271, 1.), (1116, 385, 5.), (65, 46, 3.), (65, 47, 3.), (70, 36, 3.), (70, 37, 3.), (563, 14, 12.), (558, 13, 12.), (563, 77, 1.), (558, 76, 1.), (564, 77, .3), (559, 76, .3), (563, 150, .5), (558, 150, .5), (563, 1197, .5), (563, 474, 2.),
          (558, 1204, 1.), (67, 1474, 2.), (72, 1474, 2.), (67, 44, 2.), (72, 34, 2.), (67, 1055, .5), (67, 473, 2.), (67, 42, .5), (72, 32, .5)]
# Tunelul, cardanul și toba; apoi bara, claxoanele și radiatorul.
TOUCH += [(1146, 1147), (1146, 1236), (1120, 1121), (1120, 1122), (1120, 1124), (1122, 68), (1124, 73), (1123, 68), (1125, 73), (426, 1173), (426, 427),
          (973, 971), (973, 974)]
CLEAR += [(26, 1191, 4.), (21, 1191, 3.), (27, 1191, 8.), (1146, 1191, 5.), (1146, 667, 2.), (1236, 667, 1.), (426, 710, 4.), (426, 1120, 1.5), (426, 971, 8.), (1120, 971, 20.),
          (1120, 149, 1.), (1120, 150, 1.), (973, 95, 1.), (427, 150, 3.)]
# Traversa bordului: ce se prinde și ce îi face loc.
TOUCH += [(1176, 1181), (1181, 429), (1181, 430), (429, 430), (1176, 1178), (1176, 1179), (1176, 1182)]
CLEAR += [(1176, 363, .8), (1176, 449, 2.), (1176, 451, .5), (1176, 270, 3.), (1181, 270, 1.5), (1181, 449, 2.), (1181, 433, 2.), (1181, 929, 4.), (1181, 80, 2.), (1176, 429, 5.),
          (1176, 1221, 5.), (449, 923, 1.), (449, 930, 2.), (270, 203, .5), (1181, 916, 5.)]
# Portbagajul: căptușeala, covorul și lampa din capac.
TOUCH += [(550, 551), (552, 553), (554, 324), (513, 324), (513, 512), (508, 507), (508, 1114), (554, 279), (279, 275)]
CLEAR += [(549, 550, 1.), (549, 552, 1.), (550, 275, 1.), (550, 281, 1.), (550, 1186, 1.), (550, 1432, .5), (552, 1431, .5), (550, 1114, 1.), (552, 1114, 1.), (551, 1093, 3.), (553, 1093, 0.),
          (550, 79, 3.), (552, 80, 3.), (550, 97, 2.), (549, 1013, 15.), (279, 97, .3), (279, 98, 2.), (279, 324, .3), (279, 99, .5), (279, 103, 2.), (554, 99, 5.),
          (549, 1114, .3), (549, 507, 5.), (549, 510, 5.), (549, 1013, 15.), (507, 1013, 3.), (507, 1114, .5), (509, 1114, .3), (509, 507, 2.), (510, 1013, .5), (510, 1114, .3), (511, 1013, 5.),
          (511, 1114, .1), (1114, 550, .5), (1114, 552, .5), (1114, 1130, .5), (1114, 1132, .5), (1114, 1109, .3), (512, 324, .3), (512, 1422, 20.), (512, 554, 15.), (512, 555, 20.)]
# Filtrul de aer pe galerie; foile din față ale pasajelor.
TOUCH += [(385, 171), (385, 176), (170, 171), (170, 182), (182, 183), (183, 1166)]
CLEAR += [(170, 794, 20.), (170, 613, 3.), (170, 1164, 3.), (170, 515, 3.), (182, 794, 3.), (182, 613, 3.), (182, 515, 3.), (385, 613, .5), (385, 794, 3.), (174, 68, .5), (178, 73, .5)]
TOUCH += [(658, 820), (658, 653), (64, 65), (69, 70), (64, 68), (69, 73), (69, 1006)]
CLEAR += [(658, 1138, 1.), (658, 1139, 1.), (658, 284, .5), (658, 968, 20.), (658, 810, 20.), (658, 824, 20.), (64, 1192, 5.), (64, 563, .5), (69, 558, .5)]
# Cureaua și întinzătorul.
TOUCH += [(808, 809), (809, 801), (809, 1343), (809, 1344), (1343, 801)]
CLEAR += [(808, 801, 2.), (808, 967, 1.5), (808, 1343, 2.), (808, 1344, 1.5), (809, 967, .2), (1344, 967, .2), (1343, 1344, .3), (801, 1207, .3)]
# Capacele de roată.
TOUCH += [(327, 328), (331, 332), (335, 336), (339, 340), (1014, 1015), (1014, 1013)]
TOUCH += [(r, i) for r, t, k, b, v, w, d, h in ((720, 13, 327, 721, 722, 723, 583, 0), (725, 14, 331, 726, 727, 728, 592, 693), (730, 15, 335, 731, 732, 733, 0, 0), (735, 16, 339, 736, 737, 738, 0, 233)) for i in (t, k, b, v, w, d, h) if i]
CLEAR += [(a, b, .3) for a, b in ((328, 720), (332, 725), (336, 730), (340, 735), (328, 722), (332, 727), (336, 732), (340, 737))]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in TOUCH if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Căptușeala este o singură bucată continuă, de la limba din față la coada de la prag; suportul are cupa pe axa arcului.
for i, side in ((563, 1), (558, -1)):
    p, = new.parts(i)
    v, _, f, *_ = new.data_of(p)
    u, w = np.unique(v.round(3), axis=0, return_inverse=True)
    g = w.ravel()[f]
    label = connected_components(coo_matrix((np.ones(2*len(g)), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (len(u),)*2), directed=False)[1]
    main = np.bincount(label[g[:, 0]]).argmax()
    q = u[label == main]
    assert np.ptp(q[:, 0]) > 690 and np.ptp(q[:, 1]) > 540 and np.ptp(q[:, 2]*side) > 200, (i, q.min(0), q.max(0))
for i, side in ((67, 1), (72, -1)):
    q = points(new, i)
    r = np.hypot(q[:, 0]+1505, q[:, 2]*side-440)
    assert abs((q[:, 2]*side).max()-513) < 1 and ((r > 71) & (r < 73.2)).sum() > 200, (i, (q[:, 2]*side).max())
print('OK • căptușeli continue, cupe pe axa arcului')

# Suporții motorului: talpa cu patru șuruburi pe bloc, tampoanele neschimbate, scutul sub braț. Urechea a treia are perete în spate.
from raza import Rays
l, r_ = (Rays(new, (i,), 2) for i in (65, 70))                # zona coborâtă, cu raze pe z; restul tablei diferă la locașul bateriei
for x in range(-1490, -1295, 15):
    for y in range(690, 780, 12):
        p, q = l.all(x+.13, y+.17), -r_.all(x+.13, y+.17)[::-1]
        assert len(p) == len(q) and np.allclose(p, q, atol=.05), (x, y, p, q)
for i in (65, 70):
    assert np.allclose(box(i)[0], np.r_[points(old, i).min(0)], atol=.01) and np.allclose(box(i)[1], points(old, i).max(0), atol=.01), i
a, b = (np.vstack([q.data_of(p)[0] for p in q.parts(1116) if p['material'] == 14]) for q in (new, old))
assert np.allclose(a.min(0), b.min(0), atol=.05) and np.allclose(a.max(0), b.max(0), atol=.05)
q, c = points(new, 1117), points(new, 1116)
assert q[:, 1].max() < 308 and q[:, 1].min() < 275 and np.ptp(q[:, 0]) > 105, (q.min(0), q.max(0))
assert (c[:, 2] > 0).any() and c[:, 0].min() > -1566 and c[:, 0].max() < -1434, (c.min(0), c.max(0))
print('OK • suporții motorului, scutul, raftul pasajului')
# Foaia din față a pasajului: aceeași secțiune ca tabla din spate la îmbinare, grosime păstrată, stânga ca dreapta.
assert apart(new, 64, 69) < .05
for front, back in ((64, 65), (69, 70)):
    a, b = (Rays(new, (i,), 1) for i in (front, back))
    c, d = (Rays(new, (i,), 2, 235) for i in (front, back))          # fără șuruburi
    s = 1 if front == 64 else -1
    for z in range(606, 648, 4):                             # raftul
        p, q = a.all(-1699.7, s*(z+.13)), b.all(-1699.2, s*(z+.13))
        assert len(p) == len(q) == 2 and np.abs(p-q).max() < 1.6, (front, z, p, q)
    for y in range(640, 750, 10):                            # peretele
        p, q = c.all(-1699.7, y+.17), d.all(-1699.2, y+.17)
        assert len(p) == len(q) == 2 and np.abs(p-q).max() < .5, (front, y, p, q)
    for x in range(-1840, -1700, 7):                         # nicio crăpătură: fiecare rază trece prin două fețe, la o grosime de tablă
        for y in [*range(320, 580, 20), *range(645, 730, 6)]:
            p = c.all(x+.11, y+.17)
            assert len(p) == 2 and 1.4 < p[1]-p[0] < 2.6, (front, x, y, p)
print('OK • pasajele din față, continue până la tabla din spate')

# 5b. Levierele direcției bat spre interior, ca în fotografie, iar amortizorul încape între ochii lui.
for i, half in ((170, 199.), (171, 238.)):                   # bara centrală se termină la 22 mm de ochi, articulația la 17
    z = points(new, i)[:, 2]
    assert abs(z.max()-half) < 1.5 and abs(z.min()+half) < 1.5, (i, z.min(), z.max())
z = points(new, 182)[:, 2]
assert abs(z.max()-177.5) < 1.5 and abs(z.min()+272.5) < 1.5, ('amortizorul de direcție', z.min(), z.max())
for a, b in ((174, 178), (175, 179), (176, 180), (177, 181)):
    p, q = points(new, a), points(new, b)*[1, 1, -1]
    assert np.abs(p.min(0)-q.min(0)).max() < .1 and np.abs(p.max(0)-q.max(0)).max() < .1, ('bieletele', a, b)
q, e = points(new, 794), points(old, 794)                    # baia: fundul din spate urcă, flanșa și cuva rămân
low = lambda p, x: p[(abs(p[:, 0]-x) < 12) & (p[:, 1] < 330), 1].min()
assert 13 < low(q, -1300)-low(e, -1300) < 18 and np.abs(q.min(0)-e.min(0)).max() < .1 and np.abs(q.max(0)-e.max(0)).max() < .1, 'baia'
print('OK • levierele, barele și amortizorul direcției')

# 6. Spinarea tunelului stă la înălțimea din fotografii, iar cardanul se termină unde se termina.
def ridge(x):
    q = points(new, 1191)
    q = q[(abs(q[:, 0]-x) < 30) & (abs(q[:, 2]) < 40)]
    return q[:, 1].max()


for x, y in ((-200, 412), (0, 402), (150, 397)):
    assert abs(ridge(x)-y) < 9, (x, ridge(x))
a, b = (np.vstack([points(q, i) for i in (20, 21, 22, 23, 24, 25, 27)]) for q in (new, old))
for f in (np.argmin, np.argmax):
    assert np.linalg.norm(a[f(a[:, 0])]-b[f(b[:, 0])]) < 1.5
# 7. Armătura barei: 114 mm înălțime, suporții în dreptul lonjeroanelor, stânga ca dreapta. Claxoanele stau numai în dreapta.
q = points(new, 1120)
assert 112 < np.ptp(q[abs(q[:, 0]-q[:, 0].min()) < 5][:, 1]) < 122 and apart(new, 1122, 1124) < .2 and apart(new, 1123, 1125) < .2
assert points(new, 426)[:, 2].max() < -40 and len(new.parts(426)) == 2
print('OK • tunel, cardan, armătură, claxoane')

# 8. Traversa: lăsătura de la coloană, în mijlocul a două urechi egale; suportul 20 este concentric cu mantaua.
import bord
y = lambda z: bord.on(z)[0][1]
assert 33 < y(470)-y(350) < 41, (y(470), y(350))
assert abs(np.mean([e[2] for e in bord.EARS])-bord.ZS) < .01 and abs(bord.EARS[0][2]-bord.EARS[1][2]-72) < .01
reach = np.linalg.norm(bord.APEX-np.mean(bord.EARS, axis=0))
assert 140 < reach < 185, reach
print('OK • traversa bordului, contrafișe')

# 9. Căptușeala portbagajului: cele două porțiuni se continuă fără treaptă; lampa stă în decupajul din stânga capacului.
import portbagaj
a, b = portbagaj.lining()
assert len(a.decompose()) == len(b.decompose()) == 1
for i, j in ((550, 552), (551, 553)):
    assert apart(new, i, j) < .5, (i, apart(new, i, j))
p, q = points(new, 550), points(new, 551)
d = cKDTree(p).query(q)[0]
assert (d < .5).sum() > 20, (d < .5).sum()
lo, hi = box(554)
assert lo[2] > 295 and hi[2] < 390 and lo[0] > 2080 and lo[1] > 820, (lo, hi)
assert points(new, 549)[:, 2].max() < 551
# Podeaua: platforma la nivelul capacului, cricul între ea și roată, triunghiul în stânga broaștei.
q = points(new, 1114)
q = q[(q[:, 0] > 1650) & (q[:, 0] < 2050) & (q[:, 2] > 400) & (q[:, 2] < 470)]
assert 496 < q[:, 1].max() < 506, q[:, 1].max()
lo, hi = box(507)
assert lo[2] > 20 and hi[2] < 330 and np.ptp([lo[0], hi[0]]) > 500, (lo, hi)
lo, hi = box(512)
assert abs((lo[2]+hi[2])/2-115) < 1 and 417 < hi[2]-lo[2] < 423 and lo[1] > 890, (lo, hi)
print('OK • căptușeala portbagajului, podeaua, sculele, lampa în capac')

# 10. Cureaua: fiecare fulie este atinsă cu o singură față, iar traseul nu se încrucișează.
import curea
sense = {}
for name, way in curea.drive.ROUTE:
    assert sense.setdefault(name, way) == way, name
assert [n for n, w in sense.items() if w < 0] == ['idler']
p = np.asarray(curea.drive.belt_path()[0], float)[:, :2]
a, b = p, np.roll(p, -1, axis=0)
turn = lambda o, q, r: (q[..., 0]-o[..., 0])*(r[..., 1]-o[..., 1])-(q[..., 1]-o[..., 1])*(r[..., 0]-o[..., 0])
A, B, C, D = a[:, None], b[:, None], a[None], b[None]
cross = (turn(A, B, C)*turn(A, B, D) < -1e-9) & (turn(C, D, A)*turn(C, D, B) < -1e-9)
assert not cross.any(), np.argwhere(cross)[:3]
assert abs(np.linalg.norm(curea.IDLER-curea.PIVOT)-49) < .5 and abs(np.linalg.norm(curea.FORK-curea.PIVOT)-61) < .01
print('OK • cureaua și întinzătorul')

# 11. Camele: fiecare vârf stă la unghiul din manual, iar tachetul atinge cama la cursa cerută. Admisia este în spate.
import came
shaft = came.engine.engine(points(new, 1272))
heads = []
for (k, kind), i in came.VALVES.items():
    x = came.BORES[k]+came.SIDE[kind]
    q = shaft[abs(shaft[:, 0]-x) < 9][:, 1:]-came.engine.CAM
    r = np.hypot(*q.T)
    tip = q[r > r.max()-.3].mean(0)
    off = (np.degrees(np.arctan2(tip[1], tip[0]))-came.angle(k, kind)+180) % 360-180
    e = came.engine.engine(points(new, i+1))
    top = e[np.hypot(e[:, 0]-x, e[:, 2]-came.engine.CAM[1]) > 16, 1].max()
    low = came.engine.CAM[0]+q[:, 0].min()
    assert abs(off) < 1.5 and -.02 < low-top < .15, (k+1, kind, off, low-top)
    v = came.engine.engine(points(new, i))
    assert abs(v[:, 0].mean()-x) < 4, (i, v[:, 0].mean())
    heads.append(621.8-v[:, 1].min())
assert sorted(np.round(heads, 1))[-3:] == [2.8, 5., 6.6] and sum(h > .3 for h in heads) == 3, heads
assert np.allclose([came.lift(0, k, c) for k, o in came.OPEN.items() for c in o], 2)
print('OK • camele, tacheții și supapele')

# 12. Jantele: 6J×15 H2 ET 49, cu 18 găuri; capacul lasă liberă buza.
import janta
for i, (c, side, lip, *_) in janta.WHEELS.items():
    p = points(new, i)
    r, w = np.hypot(p[:, 0]-c, p[:, 1]-305), lip-side*p[:, 2]
    seat = r[(w > 14) & (w < 24)].max()
    assert abs(r.max()-207.4) < .4 and abs(seat-190.1) < .6 and 170.5 < np.ptp(w) < 172, (i, r.max(), seat, np.ptp(w))
    hub = w[r < 73].max()
    assert abs((w.min()+w.max())/2-hub-49) < 1.5, (i, 'ET', hub)
    a = np.degrees(np.arctan2(p[:, 1]-305, p[:, 0]-c))[(abs(r-144) < .5) & (w > 5) & (w < 50)]
    a = np.sort(a % 360)
    assert (np.diff(np.r_[a, a[0]+360]) > 9).sum() == 18, (i, 'găuri')
    q = points(new, {720: 327, 725: 331, 730: 335, 735: 339}[i])
    assert 201 < np.hypot(q[:, 0]-c, q[:, 1]-305).max() < 203.5, i
print('OK • jantele și marginea capacelor')
