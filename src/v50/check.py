"""Controale pe atlasul V50 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.signal import savgol_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
import usi
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V50.html'), Atlas(BASE/'W201_V49.html')
with (OUT/'Geometrie_V50.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V49.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1255 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V50'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V49."""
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
for i in changed:
    assert same(i) and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V49')

rows50 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 50]
assert len(rows50) == len(changed) and {r[5] for r in rows50} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V49; indici pe 32 de biți numai unde sunt necesari.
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


# Ce era închis rămâne închis. Excepție fac fețele tăiate acum: tabla ușilor și panourile lor.
CUT = {1200, 1201, 1202, 1203, 875, 881, 887, 893}
opened = {}
for i in sorted(changed-CUT):
    n, m = (sum(odd(a, p) for p in a.parts(i)) for a in (new, old))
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
PAIRS = {77: 76, 700: 697, 701: 698, 706: 703, 707: 704, 753: 747, 766: 760, 1201: 1200, 1203: 1202, 881: 875, 893: 887, 885: 879, 896: 890, 256: 250, 266: 261}
for l, r in PAIRS.items():
    (a, b), (c, d) = box(l), box(r)
    u, w = points(old, l), points(old, r)*[1, 1, -1]
    was = max(np.abs(u.min(0)-w.min(0)).max(), np.abs(u.max(0)-w.max(0)).max(), .1)
    assert max(np.abs(a-[c[0], c[1], -d[2]]).max(), np.abs(b-[d[0], d[1], -c[2]]).max()) < was+.2, (l, r, was)
for l, r in ((700, 697), (701, 698), (706, 703), (707, 704), (753, 747), (766, 760)):
    k = 0 if l in (753, 766) else len(old.parts(l))                       # numai bucățile adăugate acum
    a, b = (np.vstack([new.data_of(p)[0] for p in new.parts(i)[k:]]) for i in (l, r))
    assert max(cKDTree(a).query(b*[1, 1, -1])[0].max(), cKDTree(b*[1, 1, -1]).query(a)[0].max()) < .1, (l, r)
a = points(new, 134)
b = a*[1, 1, -1]
assert cKDTree(a[a[:, 2] > 610]).query(b[b[:, 2] > 610])[0].max() < .1, 'lateralele banchetei'
print('OK • materiale, suprafețe închise și', len(PAIRS), 'perechi stânga–dreapta')

# 4. Legăturile și distanțele cerute în V48 și V49 rămân valabile pentru piesele schimbate, plus cele ale reparațiilor.
TOUCH, CLEAR = [], []
for v in ('v48', 'v49'):
    source = ast.parse((BASE.parent.parent/v/'check.py').read_text(encoding='utf8'))
    for n in ast.walk(source):
        name = getattr(getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None), 'id', '')
        if name in ('TOUCH', 'CLEAR') and isinstance(n.value, ast.List):
            (TOUCH if name == 'TOUCH' else CLEAR).extend(t for t in ast.literal_eval(n.value) if set(t[:2]) & changed)
TOUCH += [(753, 700), (766, 706), (701, 700), (707, 706), (1201, 881), (1203, 893), (885, 256), (896, 266), (885, 881), (896, 893)]
CLEAR += [(881, 700, 1), (893, 706, 1), ((1201, -1), (700, 1), .7), ((1203, -1), (706, 1), .8), (256, 700, .5), (266, 706, .5), (881, 753, 2), (893, 766, 2), (134, 1112, 1), (275, 134, 1)]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in TOUCH if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Punctele 33–36 din docs/GRESELI.md.
from aripi import PAINT, Panel, named

panel = Panel(old)


def rough(atlas, i, s):
    """Abaterea feței aripii de la curba lină locală (fereastră de 110 mm), pe rânduri paralele cu muchia, în mm.

    Sub muchie se măsoară numai în spatele roții: deasupra ei tabla se răsfrânge cu adevărat spre arc, iar lângă far se întoarce spre colț."""
    k, = named(atlas, i, PAINT)
    v, _, f, *_ = atlas.data_of(atlas.parts(i)[k])
    t = (v*[1, 1, s])[f]
    t = t[(t[:, :, 2].min(1) > 740) & (np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2]*s > 0)]
    a, e, g = t[:, 0], t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
    d = e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0]
    out = []
    for low in range(-60, 40, 12):
        x = np.arange(-1660 if low >= 0 else -1060, -860, 10.)
        y, z = panel.crease(x)+low, np.full(len(x), np.nan)
        for j, (p, q) in enumerate(zip(x, y)):
            r = np.array([p, q])-a[:, :2]
            u, w = (r[:, 0]*g[:, 1]-r[:, 1]*g[:, 0])/d, (e[:, 0]*r[:, 1]-e[:, 1]*r[:, 0])/d
            ok = np.minimum(np.minimum(u, w), 1-u-w) > -1e-6
            if ok.any():
                z[j] = (a[:, 2]+u*e[:, 2]+w*g[:, 2])[ok].max()
        z = z[np.isfinite(z)]
        out.append(np.abs(z-savgol_filter(z, 11, 3))[3:-3])
    return np.percentile(np.concatenate(out), 95)


for i, s in ((77, 1), (76, -1)):
    a, b = rough(new, i, s), rough(old, i, s)
    print('aripa', i, '• ondulații față de curba lină', round(b, 2), '→', round(a, 2), 'mm')
    assert a < .1 and a < b/3, 'aripa este ondulată'

for front, lift, card, glass in ((True, (753, 747), (881, 875), (700, 697)), (False, (766, 760), (893, 887), (706, 703))):
    for i in lift:
        v = points(new, i)
        assert (usi.belt(v[:, 0], front)-v[:, 1]).min() > 5, ('macaraua trece peste linia ușii', i)
    for i in card:
        t = np.vstack([v[f] for v, _, f, *_ in map(new.data_of, new.parts(i))])
        a, b = t[:, [0, 1, 2]].reshape(-1, 3), t[:, [1, 2, 0]].reshape(-1, 3)
        x = np.arange(*((-600, 100) if front else (400, 850)), 25.)
        top = []
        for q in x:                                        # cel mai înalt punct al laturilor care trec prin x = q
            k = (a[:, 0]-q)*(b[:, 0]-q) < 0
            top.append((a[k, 1]+(b[k, 1]-a[k, 1])*(q-a[k, 0])/(b[k, 0]-a[k, 0])).max())
        top = np.array(top)
        assert np.abs(top-usi.belt(x, front)).max() < 6, ('panoul nu ajunge la geam', i, top-usi.belt(x, front))
    for i in glass:
        assert points(new, i)[:, 1].min() < points(old, i)[:, 1].min()-40, ('geamul nu coboară în ușă', i)
flank = points(new, 134)
flank = flank[flank[:, 2] > 610]
seal = points(new, 312)
for y in range(520, 930, 30):
    near = cKDTree(flank).query(seal[(np.abs(seal[:, 1]-y) < 6) & (seal[:, 0] > 840)])[0].min()
    assert near < 14, ('gol între banchetă și ușă', y, near)
print('OK • reperele punctelor reparate')
