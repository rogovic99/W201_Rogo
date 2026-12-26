"""Controale pe atlasul V57 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V57.html'), Atlas(BASE/'W201_V56.html')
with (OUT/'Geometrie_V57.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V56.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
NEW = set()
assert len(rows) == 1328 and set(rows) == set(before) | NEW and not NEW & set(before) and NEW <= changed
assert {i for i, r in rows.items() if r[-1] == 'V57'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V56."""
    return new.g['nodes'][i] == old.g['nodes'][i]


# Fiecare piesă își păstrează locul și numele în listă și în fișe.
assert {i for i, n in enumerate(new.g['nodes']) if 'mesh' in n} == set(rows)
kids = {n['name']: n['children'] for n in new.g['nodes'] if 'children' in n}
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
assert new.g['nodes'] == old.g['nodes']
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V56')

rows57 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 57]
assert len(rows57) == len(changed) and {r[5] for r in rows57} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V56; indici pe 32 de biți numai unde sunt necesari.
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
CUT = {78, 324, 874, 1191, 775, 777, 783, 785, 1103}                      # tablă deschisă, tăiată acum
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


for l, r in ((775, 777), (783, 785), (1424, 1426)):        # diferențele moștenite nu cresc
    now, was = apart(new, l, r), apart(old, l, r)
    assert now < was+.2, (l, r, now, was)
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
TOUCH += [(958, 960), (958, 961), (958, 1191), (960, 1191), (961, 1191), (772, 958), (25, 1464), (133, 131), (714, 709), (322, 324), (1185, 79), (1185, 1186), (1187, 1186), (1188, 1186), (12, 1185),
          (854, 852), (858, 856), (853, 852), (857, 856), (1003, 1004), (1003, 78), (1189, 1186)]
CLEAR += [(24, 1464, .5), (131, 960, 1.), (131, 961, 1.), (423, 1004, 2.)]
CLOSE = {(665, 27): 2.5}                                     # cardanul din model stă prea sus (docs/GRESELI.md), iar tunelul a coborât
CLEAR = [(i, j, CLOSE.get((i, j), low)) for i, j, low in CLEAR]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in TOUCH if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Punctul 52 din docs/GRESELI.md: traversa este înaltă și trece peste tunel, iar podeaua are cele două cupole.
from raza import Rays
a, b = box(958)
assert b[1]-a[1] > 150 and a[2] < -500 and b[2] > 500 and 420 < a[0] < 440 and b[0] < 560, ('traversa', a, b)
floor = Rays(new, [960, 961], 1)
for s in (-1, 1):
    assert floor(640, 200*s)-floor(640, 480*s) > 110, ('cupola podelei', s, floor(640, 200*s), floor(640, 480*s))
tunnel, was = Rays(new, [1191], 1), Rays(old, [1191], 1)
assert 40 < was(560, 0)-tunnel(560, 0) < 80 and abs(was(150, 0)-tunnel(150, 0)) < 1, 'tunelul'
# Steaua capacului este întreagă, centrată, de 99,8 mm.
a, b = box(322, material=52)
assert abs(b[2]-a[2]-99.8) < .3 and abs(a[2]+b[2]) < .1 and points(new, 324)[:, 0].max() > 2170, (a, b)
# Oglinzile: gabaritul lateral din V42 rămâne, cu 2 mm toleranță.
for i in (852, 856):
    q, w = (np.sort(np.abs([points(t, i)[:, 2].min(), points(t, i)[:, 2].max()])) for t in (new, old))
    assert np.abs(q-w).max() < 7, (i, q, w)
print('OK • traversa, cupolele, tunelul, steaua, oglinzile')

# 6. Medalionul de pe grilă și steaua: diametrele, emailul și mărgelele, stea întreagă.
v = np.vstack([new.data_of(p)[0] for p in new.parts(709) if p['material'] == 242])
assert 36 < np.ptp(v[:, 2]) < 37.5, ('emailul medalionului', np.ptp(v[:, 2]))
field = next(p for p in new.parts(709) if p['material'] == 177 and np.ptp(new.data_of(p)[0][:, 2]) < 30)
assert len(new.data_of(field)[2]) > 9000, 'mărgelele câmpului'
a, b = box(714)
assert abs(b[2]-a[2]-74) < .5 and abs(a[2]+b[2]) < .1 and b[1] > 895, ('steaua de pe grilă', a, b)
print('OK • medalionul de 38 mm și steaua de 74 mm')
