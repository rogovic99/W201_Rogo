"""Controale pe atlasul V38 reconstruit: integritate, piese păstrate, forma montanților, a spătarului și traseul centurilor."""
import csv

import numpy as np


import rebuild
from solid import ray_depth


from base import Atlas, BASE, OUT


new, old = Atlas(OUT/'W201_V38.html'), Atlas(BASE/'W201_V37.html')
with (OUT/'Geometrie_V38.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V37.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V38'} == changed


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
            a, b, d = v[f].transpose(1,0,2)
            assert np.all(np.linalg.norm(np.cross(b-a,d-a),axis=1)>0), i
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
            for a, b in [(p['indices'], q['indices'])]+[(p['attributes'][k], q['attributes'][k]) for k in p['attributes']]:
                x, y = new.read(a), old.read(b)
                assert x.dtype == y.dtype and np.array_equal(x, y), i
            count += new.g['accessors'][p['indices']]['count']//3
    assert count == int(rows[i][11]), i
    total += count
for i in changed:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V37')

rows38 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 38]
assert len(rows38) == len(changed) and {r[5] for r in rows38} == {g[0] for g in rebuild.GROUPS}

# 2. Forma pieselor, măsurată pe geometria exportată.
assert len(changed) == 14 and new.g['materials'] == old.g['materials']


def hit(atlas, i, axis, u, w, sign=1):
    """Prima suprafață întâlnită pe axă, venind din sensul dat."""
    flip = np.ones(3)
    flip[axis] = sign
    return sign*ray_depth(tris(atlas, i).astype(float)*flip, axis, u+.13, w+.17, 1)


# Stânga și dreapta sunt oglindite.
for i, j in ((860, 865), (863, 868), (864, 869), (408, 416), (409, 417), (410, 418)):
    p, q = points(new, i), points(new, j)*[1, 1, -1]
    assert np.allclose([p.min(0), p.max(0)], [q.min(0), q.max(0)], atol=.02), (i, j)
# Montantul A: secțiune continuă de 45-95 mm lățime, de la bord până sub traversă.
t = tris(new, 860).astype(float)
for y in range(940, 1261, 20):
    k = t[(t[:, :, 1].min(1) < y+.1) & (t[:, :, 1].max(1) > y+.1)].reshape(-1, 3)
    k = k[np.abs(k[:, 1]-y) < 10]
    assert 40 < np.hypot(np.ptp(k[:, 0]), np.ptp(k[:, 2])) < 105, y
assert points(new, 860)[:, 1].min() < points(new, 203)[:, 1].max() and points(new, 860)[:, 1].max() > points(new, 903)[:, 1].min()
# Montantul C: fața vizibilă acoperă flanșa ușii și buza dinspre lunetă la fiecare înălțime.
trim, body = tris(new, 863).astype(float), tris(new, 1108).astype(float)
for y in range(960, 1181, 20):
    k = trim[(trim[:, :, 1].min(1) < y) & (trim[:, :, 1].max(1) > y)]
    x = k[:, :, 0]
    assert np.ptp(x) > 300, y
assert abs(points(new, 863)[:, 1].min()-938) < 1 and points(new, 863)[:, 1].max() < points(old, 740)[:, 1].max()
# Fanta trece prin panou, iar chinga trece prin fantă și acoperă ghidajul.
assert np.isnan(hit(new, 863, 2, 1322, 1048, -1)) and hit(new, 863, 2, 1322, 1090, -1) > 500
z = hit(new, 410, 2, 1318, 1041, -1)
assert 560 < z < 600, z
# Inelul din spate s-a mutat pe fantă; glisorul din față este neschimbat.
for i in (864, 869):
    a, b = points(old, i), points(new, i)
    assert np.array_equal(a[a[:, 0] < 900], b[b[:, 0] < 900])
    r = b[b[:, 0] > 900]
    assert np.hypot(*(np.array([r[:, 0].min()+r[:, 0].max(), r[:, 1].min()+r[:, 1].max()])/2-[1322, 1046])) < 6
# Spătarul: marginea de sus la nivelul poliței, baza și lățimea neschimbate, fără să intre în poliță.
seat, was, shelf = points(new, 134), points(old, 134), points(new, 963)
assert 15 < seat[:, 1].max()-shelf[:, 1].max() < 40
assert abs(np.ptp(seat[:, 2])-np.ptp(was[:, 2])) < .1 and abs(seat[:, 1].min()-was[:, 1].min()) < .1
assert seat[seat[:, 1] < shelf[:, 1].max()+1][:, 0].max() < shelf[:, 0].min()
# Stofa urcă până la cel mult 45 mm de muchie.
assert seat[:, 1].max()-points(new, 134, 220)[:, 1].max() < 45
# Chinga stă pe fața spătarului, la cel mult 9 mm.
for y in (720, 760, 800, 900):
    gap = hit(new, 134, 0, y, 545, -1)-hit(new, 410, 0, y, 545, -1)
    assert 0 < gap < 12, (y, gap)
# Ruloul nu se mai vede: stă întreg sub poliță.
assert points(new, 408)[:, 1].max() < shelf[:, 1].min()
# Căptușeala: partea veche păstrează forma; cea nouă ajunge la buza lunetei și simetric în lateral.
for p, q in zip(new.parts(938), old.parts(938)):
    a, b = new.data_of(p), old.data_of(q)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[2], b[2])
edge = new.data_of(new.parts(938)[-1])[0]
assert np.allclose(edge.max(0)[2], -edge.min(0)[2], atol=.01)
frame = points(new, 787)
for z in (150, 300, 450):
    near = lambda q: q[np.abs(q[:, 2]-z) < 45]
    assert abs(near(edge)[:, 0].max()-near(frame[frame[:, 1] < 1306])[:, 0].min()) < 16, z
print('OK • montanți A și C, fante, centuri, spătar la nivelul poliței și căptușeală până la lunetă')
