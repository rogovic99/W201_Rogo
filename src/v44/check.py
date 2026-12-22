"""Controale pe atlasul V44 reconstruit: integritate, piese păstrate și finisajul barelor."""
import csv

import numpy as np

import rebuild  # pune căile versiunilor anterioare
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V44.html'), Atlas(BASE/'W201_V43.html')
with (OUT/'Geometrie_V44.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V43.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows) == set(before)
assert {i for i, r in rows.items() if r[-1] == 'V44'} == changed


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
for i in changed:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V43')

rows44 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 44]
assert len(rows44) == len(changed) and {r[5] for r in rows44} == {g[0] for g in rebuild.GROUPS}


# 2. Forma barelor rămâne cea din V43, triunghi cu triunghi. Se schimbă doar materialul.
CLADDING, BLACK = 22, 185
assert changed == {149, 153} and new.g['materials'] == old.g['materials']


def shape(atlas, i):
    t = np.concatenate([atlas.read(p['attributes']['POSITION'])[atlas.read(p['indices']).reshape(-1, 3)].reshape(-1, 9) for p in atlas.parts(i)])
    return t[np.lexsort(t.T)]


for i in changed:
    assert np.array_equal(shape(new, i), shape(old, i)), i
    assert rows[i][8:12] == before[i][8:12], i


# 3. Pe fiecare bară este neagră numai banda (și, în față, inserția din spatele fantelor).
def height(i, material):
    y = points(new, i, material)[:, 1]
    return y.min(), y.max()


low, high = height(149, CLADDING)                        # spoilerul
assert 215 < low < 225 and 390 < high < 398, (low, high)
low, high = height(149, BLACK)                           # inserția fantelor
assert 290 < low and high < 345, (low, high)
low, high = height(153, CLADDING)                        # fusta și buza de sus
assert 248 < low < 256 and 530 < high < 537, (low, high)
low, high = height(153, BLACK)                           # banda spate
assert 355 < low and high < 530, (low, high)
low, high = height(150, BLACK)                           # banda față, neatinsă
assert 385 < low and high < 536, (low, high)
print('OK • sub benzi barele sunt în culoarea panourilor, iar forma este cea din V43')
