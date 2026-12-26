"""Controale pe atlasul V54 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from manifold3d import CrossSection
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from banda import PLUG, V52 as comenzi, plug
from scoase import IDS as GONE
from console import FACE, tilted
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V54.html'), Atlas(BASE/'W201_V52.html')
with (OUT/'Geometrie_V54.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V52.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1273 and set(rows) == set(before)-set(GONE)
assert {i for i, r in rows.items() if r[-1] == 'V54'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V52; numai numărul plasei scade după piesa scoasă."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    return a == b


# Piesa scoasă lipsește din scenă, din listă și din fișe; restul își păstrează locul și numele.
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
for i in changed:
    assert same(i) and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V52')

rows54 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 54]
assert len(rows54) == len(changed) and {r[5] for r in rows54} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V52; indici pe 32 de biți numai unde sunt necesari.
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


# 3. Piesele refăcute sunt închise; ce era închis rămâne închis.
opened = {}
for i in sorted(changed):
    n, m = (sum(odd(a, p) for p in a.parts(i)) for a in (new, old))
    if n > 9 and (i == 441 or not m):
        opened[i] = n
assert not opened, opened
print('OK • suprafețe închise')

# 4. Panoul fără recirculare; controalele V52 pentru punctele 40–42 din docs/GRESELI.md rămân.
ms, mk = comenzi.strip_frame(), tilted(758)
local = lambda atlas, i, m, material=None: (points(atlas, i, material)-m[:, 3])@m[:, :3]
plate, ink = local(new, 441, ms, comenzi.MATT), local(new, 441, ms, comenzi.INK)
# Banda umple fereastra de la un capăt la altul, cu cel mult 1,5 mm sub fața ramei.
front = plate[plate[:, 2] > -3.3]
assert -1.5 < plate[:, 2].max() < 0 and np.allclose([front[:, 0].min(), front[:, 0].max()], [-comenzi.WIDE, comenzi.WIDE], atol=.02)
# Semnele sunt cele din V52, iar mufa comutatorului a plecat, fără să ia și alte mufe.
assert np.allclose(ink, local(old, 441, ms, comenzi.INK), atol=1e-3)
assert np.linalg.norm(points(new, 500)-plug(), axis=1).min() > PLUG and len(tris(new, 500)) < len(tris(old, 500))
# Rama nu mai are o a doua bandă: în fereastră nu rămâne nimic din ea.
q = local(new, 480, ms)
inside = (np.abs(q[:, 0]) < comenzi.WIDE-1) & (np.abs(q[:, 1]) < comenzi.HIGH-1) & (q[:, 2] > -10)
assert not inside.any(), 'rama are încă bandă proprie'
# Toate simbolurile sunt pe placă, deasupra ei și departe de margine.
flat = ink[ink[:, 2] < 0]
assert (np.abs(flat[:, 1]) < comenzi.HIGH-.5).all() and flat[:, 0].min() > comenzi.SWITCH[1]+.3 and flat[:, 0].max() < comenzi.WIDE-1
assert flat[:, 2].max() > plate[:, 2].max()+.03, 'simbolurile sunt acoperite'
# Inelele umplu golul ramei, deci suportul alb 438 nu se mai vede pe lângă ele.
ring, frame, white = local(new, 442, mk), local(new, 480, mk), local(new, 438, mk)
for k in (-1, 0, 1):
    far = lambda p: np.hypot(p[:, 0]-comenzi.PITCH*k, p[:, 1])
    edge = far(ring)
    edge = edge[edge < 34].max()
    wall = frame[(frame[:, 2] > -6) & (frame[:, 2] < 1)]
    hole = far(wall).min()
    assert hole-.01 < edge, ('gol între inel și ramă', k, edge, hole)
    assert far(white[white[:, 2] > -8]).min() > hole+.5, ('suportul alb se vede', k)
# Prin rosturile ferestrei se văd numai piesele negre, din față și oblic; altfel apare suportul alb.
shapes = np.concatenate([((v-ms[:, 3])@ms[:, :3])[f] for i in (441, 480) for v, n, f, *_ in map(new.data_of, new.parts(i))])
shapes = shapes[(np.abs(shapes[:, :, 0]).min(1) < 125) & (np.abs(shapes[:, :, 1]).min(1) < 14) & (shapes[:, :, 2].min(1) > -14)]
for tilt in ((0, 0), (.4, 0), (-.4, 0), (0, .5), (0, -.3)):
    flat = shapes[:, :, :2]-shapes[:, :, 2:]*tilt
    p, q = flat[:, 1]-flat[:, 0], flat[:, 2]-flat[:, 0]
    turn = p[:, 0]*q[:, 1]-p[:, 1]*q[:, 0]
    flat = np.where((turn < 0)[:, None, None], flat[:, ::-1], flat)[np.abs(turn) > 1e-6]
    gap = CrossSection.square([2*comenzi.WIDE, 2*comenzi.HIGH], True)-CrossSection(list(flat))
    assert gap.area() < .02, ('se vede prin panou', tilt, gap.area(), gap.bounds())
# Între pâlnii și locașul radioului rămâne fața ramei.
low = tilted(comenzi.RADIO)
recess = low[1, 3]+36*low[1, 1]
bowl = mk[1, 3]-comenzi.BOWL*mk[1, 1]
assert bowl-recess > 4, (bowl, recess)
print('OK • bandă unică, simboluri libere, inele fără gol,', round(bowl-recess, 1), 'mm între butoane și radio')
