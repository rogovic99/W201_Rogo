"""Controale pe atlasul V47 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V47.html'), Atlas(BASE/'W201_V46.html')
with (OUT/'Geometrie_V47.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V46.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1256 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V47'} == changed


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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V46')

rows47 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 47]
assert len(rows47) == len(changed) and {r[5] for r in rows47} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele: cele noi stau la sfârșitul listei; indici pe 32 de biți numai unde sunt necesari.
import materials
old_count = len(old.g['materials'])
assert new.g['materials'][:old_count] == old.g['materials'] and len(new.g['materials']) == old_count+len(materials.NEW) and materials.GREY == old_count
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


# Suprafețe deschise prin natura lor (reflectoare, prisme) sau geometrie veche păstrată; restul sunt solide închise.
OPEN = {635, 638, 639, 646, 1091, 1094, 744}
OPEN |= {i-16 for i in (635, 638, 639, 646)} | {1084, 1087, 745}
KEPT = {76, 77, 78, 79, 324, 709, 275, 874, 427, 1171, 716}
for i in sorted(changed):
    n = sum(odd(new, p) for p in new.parts(i))
    if i not in OPEN | KEPT:
        assert n == 0, ('suprafață deschisă', i, n)
    elif i in KEPT-{709, 874}:
        assert n <= sum(odd(old, p) for p in old.parts(i)), ('tablă veche', i, n)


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
        clouds.append(np.vstack(out))
    if not all(map(len, clouds)):
        return reach
    return min(reach, cKDTree(clouds[0]).query(clouds[1], distance_upper_bound=reach)[0].min())


# 3. Stânga și dreapta sunt oglindite.
def side(atlas, i):
    a = points(atlas, i)
    return a, a[a[:, 2] > 0], a[a[:, 2] < 0]*[1, 1, -1]


WORDS = {635, 638, 637, 643, 644, 648, 1091, 1094}                      # au inscripții sau cifre, care rămân citibile pe ambele părți
for l, r in [*((i, i-16) for i in (*range(635, 647), 647, 648, 649)), *((i, i-7) for i in range(1091, 1097)), (744, 745), (711, 712)]:
    a, b = points(new, l), points(new, r)*[1, 1, -1]
    far = np.r_[cKDTree(a).query(b)[0], cKDTree(b).query(a)[0]]
    if l in WORDS:
        assert np.allclose(a.min(0), b.min(0), atol=.01) and np.allclose(a.max(0), b.max(0), atol=.01) and far.max() < 12, (l, r, far.max())
    else:
        assert len(a) == len(b) and far.max() < .01, (l, r)
    assert a[:, 2].min() > 0, l
for i in (426, 277):
    _, a, b = side(new, i)
    assert len(a) == len(b) and cKDTree(a).query(b)[0].max() < .01, i
for i, limit in ((709, .2), (710, .2), (713, .1)):
    a, b = box(i)
    assert abs(a[2]+b[2]) < limit, i


# 4. Farul și semnalizatorul: adâncimea, becul pe axa reflectorului, locașul din aripă.
import headlight
import mouth
a, b = box(635)
assert 335 < b[2]-a[2] < 348 and 170 < b[1]-a[1] < 178, ('fața farului', a, b)
z, y = headlight.H4
v = points(new, 640)
v = v[v[:, 0] < v[:, 0].min()+12]
assert np.linalg.norm((v.min(0)+v.max(0))[1:]/2-[y, z]) < 4, ('becul H4 pe axa reflectorului', v.min(0), v.max(0))
x = np.linspace(-1948, -1860, 12)
assert (np.diff(mouth.edge(x)) < 0).all() and 30 < mouth.edge(-1954)-mouth.edge(-1848) < 40, 'marginea locașului coboară'
rim = points(new, 77)
lens_ = points(new, 646)
for q in x:                                                               # dispersorul rămâne sub tabla aripii
    top = lens_[abs(lens_[:, 0]-q) < 5][:, 1].max()
    assert top < mouth.edge(q)+1.5, ('semnalizatorul în locaș', q, top, mouth.edge(q))

# 5. Masca: laturi care se apropie în jos, baghete la treimi, douăsprezece lamele.
import mask
v = points(new, 709)
wide = [v[abs(v[:, 1]-q) < 14][:, 2].max() for q in (570, 735)]
assert 12 < wide[1]-wide[0] < 22, ('înclinarea laturilor măștii', wide)
v = points(new, 711)
rows_ = [v[abs(v[:, 1]-q) < 4] for q in mask.STRIPS]
assert sum(map(len, rows_)) == len(v) and all(np.ptp(r[:, 1]) < 6 for r in rows_), 'baghetele înguste'
low, high = mask.STRIPS
assert abs((high-low)-(low-mask.BOTTOM)) < .01 and abs((high-low)-(mask.TOP-high)) < .01, 'câmpurile măștii sunt egale'

# 6. Spatele: cupele stau în spatele dispersorului, becul în gaura cupei, fișa în mufa ei.
import stoplight
assert len(stoplight.CENTRE) == 5
bulbs = tris(new, 1095, stoplight.BULB).mean(1)
for z, y in stoplight.CENTRE:
    assert (abs(bulbs[:, 2]-z) < 13).any(), ('becul din cupă', z)
a, b = box(744)
assert abs(b[2]-a[2]-100) < .2 and 20 < b[0]-a[0] < 23, ('lampa de număr de 100 x 21 mm', b-a)
import small
for s in (1, -1):                                                        # decupajul din panou lasă corpul lămpii liber
    v = np.concatenate([tris(new, 874, m).mean(1) for m in (11, 15)])*[1, 1, s]
    q = (v-small.SPOT)@small.M[:, :3]
    assert not ((abs(q[:, 0]) < 40) & (abs(q[:, 1]) < 6) & (q[:, 2] > -4) & (q[:, 2] < 6)).any(), ('decupajul lămpii de număr', s)
v = side(new, 426)[1]
assert abs(np.ptp(v[abs(v[:, 0]+2053) < 1.5][:, 1])-98) < 1, 'diametrul claxonului'

# Capota: rama interioară rămâne sub tabla exterioară, iar normalele se potrivesc pe cusătura cu panoul din spate.
import bootlid
frame = new.data_of(new.parts(324)[1])[0]
frame = np.unique(frame[frame[:, 0] > 2095].round(2), axis=0)
skin = np.vstack([t[(t[:, :, 0].max(1) > 2040) & (t[:, :, 1].min(1) > 780)] for t in (new.data_of(new.parts(324)[0]), *(new.data_of(p) for p in new.parts(874) if p['material'] == 15)) for t in [t[0][t[2]]]])
under = bootlid.depth(frame, skin)
assert np.nanmin(under) > bootlid.GAP-.15, ('rama iese prin tablă', np.nanmin(under))

# 7. Distanțe față de vecini.
short = []
for i, j, least in ((643, 656, 3), (656, 384, 3), (656, 400, 3), (427, 70, .5), (427, 1010, .3), (636, 646, .1), (636, 647, .1), (637, 975, .5), (643, 975, 1), (645, 1171, .5), (643, 427, .5), (648, 1171, 3), (648, 64, 2), (637, 1101, .1), (641, 656, 3), (427, 64, 1), (427, 1171, 2), (427, 656, 3), (656, 1192, 2), (656, 1193, 2),
                    (621, 1101, .1), (629, 1171, .5), (627, 427, .5), (632, 69, 2), (632, 1171, 3), (627, 1010, 1.5), (621, 1010, 2), (1094, 551, 5), (1087, 553, 5), (277, 551, 5), (277, 553, 5), (275, 1094, 1), (275, 1087, 1), (275, 1093, 1),
                    (275, 1086, 1), (275, 556, .5), (744, 103, .5), (745, 103, .5), (426, 1120, 3), (426, 150, 3), (710, 971, 10), (1093, 79, .2), (1086, 78, .2)):
    d = gap(i, j)
    if d < least:
        short.append((i, j, round(float(d), 2)))
assert not short, ('distanțe', short)
print('OK • oglindire, far, semnalizator, mască, stopuri, lămpi de număr, claxoane și distanțe față de vecini')
