"""Controale pe atlasul V60 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT
from noduri import ID, NEW as ADDED

new, old = Atlas(OUT/'W201_V60.html'), Atlas(BASE/'W201_V59.html')
with (OUT/'Geometrie_V60.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V59.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
NEW = set(ADDED)
REFS = {147, 773}                                            # repere EPC completate sau corectate
assert len(rows) == 1355 and set(rows) == set(before) | NEW and not NEW & set(before) and NEW <= changed
assert {i for i, r in rows.items() if r[-1] == 'V60'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V59; la REFS se adaugă numai repere."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    if i in REFS:
        assert a['extras']['epc_pos'] == {147: '88/015:86', 773: b['extras']['epc_pos']+',68/085:44,68/085:62'}[i], i
        a, b = ({**x, 'extras': {**x['extras'], 'epc_pos': ''}} for x in (a, b))
    return a == b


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
    assert same(i) and rows[i][:4] == before[i][:4] and (i in REFS or rows[i][4] == before[i][4]), i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V59')

rows60 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 60]
assert len(rows60) == len(changed) and {r[5] for r in rows60} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V59, plus trei noi; indici pe 32 de biți numai unde sunt necesari.
import materiale60
assert new.g['materials'][:283] == old.g['materials'] and new.g['materials'][283:] == materiale60.NEW, len(new.g['materials'])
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
CUT = {914, 763, 769}                                        # rampa scoasă de sub geam; capătul vechi al cablului, acoperit de tubul nou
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

# 3. Legăturile și distanțele cerute în versiunile trecute rămân valabile pentru piesele schimbate, plus cele ale pieselor noi.
TOUCH, CLEAR = [], []
for path in sorted(BASE.parent.parent.glob('v*/check.py')):
    if path.parent.name == 'v60':
        continue
    for n in ast.walk(ast.parse(path.read_text(encoding='utf8'))):
        target = getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None)
        if getattr(target, 'id', '') in ('TOUCH', 'CLEAR') and isinstance(n.value, ast.List):
            for e in n.value.elts:
                try:
                    t = ast.literal_eval(e)
                except ValueError:
                    continue
                if all(isinstance(q, int) for q in t[:2]) and set(t[:2]) & changed and set(t[:2]) <= set(rows):
                    (TOUCH if target.id == 'TOUCH' else CLEAR).append(t)
known = len(TOUCH)+len(CLEAR)
I = ID
TOUCH += [(I['corp'], I['capac']), (I['corp'], I['surub']), (I['surub'], 793), (I['furtunuri'], I['corp']), (I['furtunuri'], I['schimbator']), (468, I['corp']), (670, I['schimbator']), (I['schimbator'], 797),
          (I['garn_far'], 1101), (I['garn_aripi'], 65), (I['garn_aripi'], 70), (I['tampoane'], 65), (I['prinderi_panou'], 147), (I['garn_pasaj'], 64), (I['garn_pasaj'], 69),
          (I['cablu_luneta'], I['conector_luneta']), (I['cablu_luneta'], 740), (I['cablu_luneta'], 275), (I['conector_luneta'], 1108),
          (I['orn_st'], I['snur']), (I['orn_dr'], I['snur']), (I['snur'], 912), (I['opritoare'], 912), (I['opritoare'], 929), (I['cleme_orn'], 342),
          (I['capace_sina'], 407), (I['capace_sina'], 415), (I['supapa_rezerva'], 1014), (I['cheie'], 1218), (I['burduf_fata'], 112), (I['burduf_fata'], 105), (I['burduf_spate'], 308), (I['burduf_spate'], 1203)]
CLEAR += [(I['corp'], 794, 5.), (I['corp'], 613, 5.), (I['schimbator'], 800, .5), (I['schimbator'], 1328, .5), (I['schimbator'], 796, .5), (I['furtunuri'], 793, 1.), (670, 366, 1.),
          (I['orn_st'], 834, .5), (I['orn_dr'], 834, .5), (I['orn_st'], 348, .5), (I['orn_dr'], 348, .5), (I['cleme_orn'], 834, 1.), (I['garn_pasaj'], 427, 1.),
          (I['folie_fs'], 254, .5), (I['folie_ss'], 265, .5), (I['folie_ss'], 134, .5), (I['folie_ss'], 312, .5), (I['folie_fs'], 117, .5), (I['folie_fs'], 756, .3),
          (I['burduf_spate'], 125, .5), (I['burduf_spate'], 127, .3), (I['burduf_spate'], 128, .5), (I['burduf_fata'], 77, .1), (757, 1424, .3), (757, 1426, .3),
          (I['cutie_becuri'], 1154, .2), (I['cutie_sigurante'], 1154, .2), (I['cutie_becuri'], 1160, .5), (I['cutie_becuri'], I['cutie_sigurante'], 2.), (I['cablu_luneta'], 97, 5.), (I['cablu_luneta'], 1189, 5.)]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in (t[:2] for t in TOUCH) if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, '\n'.join(map(str, wrong))
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe, dintre care', known, 'din versiunile trecute')

# 4. Stânga și dreapta sunt oglindite, unde piesele sunt perechi.
side = {i: points(new, i) for i in changed}


def mirrored(a, b):
    b = b*[1, 1, -1]
    return max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max())


assert mirrored(side[I['folie_fs']], side[I['folie_fd']]) < .1 and mirrored(side[I['folie_ss']], side[I['folie_sd']]) < .1
for k in ('garn_far', 'tampoane', 'prinderi_panou', 'garn_pasaj', 'amortizoare', 'burduf_fata', 'burduf_spate', 'opritoare', 'capace_sina'):
    text = 4. if k == 'garn_far' else .2                       # inscripția garniturii se citește la fel pe ambele părți
    assert mirrored(side[I[k]], side[I[k]]) < text, (k, mirrored(side[I[k]], side[I[k]]))
q = side[I['garn_aripi']]                                    # catalogul dă 485 mm la stânga și 460 mm la dreapta
assert abs(np.ptp(q[q[:, 2] > 0][:, 0])-487) < 2 and abs(np.ptp(q[q[:, 2] < 0][:, 0])-462) < 2
a, b = side[I['orn_st']], side[I['orn_dr']]
b = b*[1, 1, -1]
assert abs(a[:, 2].min()-26) < .5 and abs(b[:, 2].min()-106) < .5
for p, q in ((a, b), (b, a)):                                # vârfurile sunt la circa 12 mm, altele pe fiecare parte
    assert cKDTree(p).query(q[q[:, 2] > 125])[0].max() < 7
print('OK • stânga și dreapta')

# 5. Cablurile trec prin burdufuri, supapa stă în canalul jantei, cheia pe axul butucului, rampa veche a dispărut.
import usi60
for i, s in ((757, 1), (751, -1)):
    q = side[i]*[1, 1, s]
    q = q[(q[:, 0] > usi60.P0[0]+4) & (q[:, 0] < usi60.P1[0]-6)]
    t = (q[:, 0]-usi60.P0[0])/(usi60.P1[0]-usi60.P0[0])
    c = usi60.P0+t[:, None]*(usi60.P1-usi60.P0)
    assert len(q) > 10 and abs(q[:, 1]-c[:, 1]).max() < 25 and abs(q[:, 2]-c[:, 2]).max() < 11, i
for i, s in ((769, 1), (763, -1)):
    q = side[i]*[1, 1, s]
    q = q[(q[:, 0] > usi60.R0[0]) & (q[:, 0] < 236)]
    assert len(q) > 10 and np.hypot(q[:, 1]-usi60.R0[1], q[:, 2]-usi60.R0[2]).max() < 9, i
q = side[I['supapa_rezerva']]
r = np.hypot(q[:, 0]-1770, q[:, 2]+125)
assert 150 < r.min() and r.max() < 185, (r.min(), r.max())
q = side[914]
assert not ((q[:, 1] < 940) & (abs(q[:, 2]) < 630) & (q[:, 0] < -880)).any() and len(old.parts(914)) >= len(new.parts(914))
lo, hi = box(I['cheie'])
assert abs((lo[2]+hi[2])/2-187) < .1 and abs((lo[1]+hi[1])/2-787) < .1 and -560 < hi[0] < -550
lo, hi = box(I['capac'], I['corp'])
assert 60 < np.ptp([lo, hi], axis=0).max() < 130, hi-lo
print('OK • burdufuri, supapă, cheie, ornament, termostat')
