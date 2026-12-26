"""Controale pe atlasul V55 reconstruit: integritate, piese păstrate, forme și racorduri."""
import csv

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
import geam
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V55.html'), Atlas(BASE/'W201_V54.html')
with (OUT/'Geometrie_V55.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V54.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1273 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V55'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V54."""
    a, b = ({k: v for k, v in x.g['nodes'][i].items() if k != 'mesh'} for x in (new, old))
    return a == b


assert {i for i, n in enumerate(new.g['nodes']) if 'mesh' in n} == set(rows)
for part in new.data['registry']:
    assert part['name'] in new.data['geo9'] and len(new.data['geo9'][part['name']]) == len(old.data['geo9'][part['name']]), part['name']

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
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V54')

rows55 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 55]
assert len(rows55) == len(changed) and {r[5] for r in rows55} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V54; indici pe 32 de biți numai unde sunt necesari.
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


# 3. Geamul este un singur corp închis: cele trei materiale ale lui se leagă fără margini libere.
def welded(atlas, i):
    v, f, k = [], [], 0
    for p in atlas.parts(i):
        a, _, b, *_ = atlas.data_of(p)
        v.append(a); f.append(b+k); k += len(a)
    v, f = np.vstack(v), np.vstack(f)
    pairs = cKDTree(v).query_pairs(.002, output_type='ndarray')
    return v, f, connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(v), len(v))), directed=False)[1][f]


for i in changed:
    v, f, k = welded(new, i)
    k = k[(k != np.roll(k, 1, 1)).all(1)]
    edge = np.sort(np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]]), axis=1)
    assert (np.unique(edge, axis=0, return_counts=True)[1] % 2).sum() == 0, ('geam deschis', i)
    q = v[f]
    volume = np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum()/6
    assert 2.5e5 < volume < 3.5e5, ('fețe întoarse sau grosime greșită', i, volume)
    assert {p['material'] for p in new.parts(i)} == {geam.GLASS, geam.FLUTE, geam.GROOVE}
assert geam.solid().decompose().__len__() == 1
print('OK • sticla dintr-o bucată, închisă, pe ambele părți')

# 4. Conturul din V54 rămâne, deci garnitura și vecinii nu se mută; stânga și dreapta sunt oglindite.
for i in changed:
    a, b = points(new, i), points(old, i)
    assert np.allclose(a.min(0), b.min(0), atol=.05) and np.allclose(a.max(0), b.max(0), atol=.05), i
a, b = points(new, 635), points(new, 619)*[1, 1, -1]
assert np.allclose(a.min(0), b.min(0), atol=.01) and np.allclose(a.max(0), b.max(0), atol=.01)
a, b = points(new, 635, geam.GROOVE), points(new, 619, geam.GROOVE)*[1, 1, -1]
assert max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max()) < .01, 'striațiile nu sunt oglindite'

# 5. Striațiile: adâncimea și panta din docs/V55.md, scobituri concave, toate în grosimea sticlei.
G = geam.G
for field in geam.FIELDS:
    pitch, at = field[4], field[8]
    h = geam.profile(np.linspace(0, .5, 400), *field[5:8])*pitch
    assert .2 < h[-1] < .6 and (np.diff(h) > -1e-9).all(), field
    assert at-h[-1] > geam.FLOOR+.05, ('scobitura trece sub fundul neted', field)
for i in changed:
    v = points(new, i, geam.FLUTE)*[1, 1, 1 if i == 635 else -1]
    d = v[:, 0]-G.lens(v[:, 2], v[:, 1])
    assert -.4 < d.min() and d.max() < 4.7, (i, d.min(), d.max())
    # striația nu atinge reflectoarele din spatele ei
    for j in (638, 639) if i == 635 else (622, 623):
        w = points(new, j)*[1, 1, 1 if i == 635 else -1]
        assert (w[:, 0]-G.lens(w[:, 2], w[:, 1])).min() > 10, (i, j)

# 6. Fotorealist: geamul este tratat ca volum, altfel lumina trece drept prin el.
assert new.post.count('let w201v=w201block();try{return n()}finally{w201v();') == 1 and new.post.count('function w201block(){') == 1
print('OK • contur neschimbat, striații oglindite, adâncimi și refracție')
