"""Controale pe atlasul V18 reconstruit: integritate, piese păstrate, poziții, simetrie și jocuri."""
import csv

import numpy as np
from manifold3d import Manifold, Mesh

import rebuild
from atlas import Atlas, BASE, OUT
from solid import cylinder, ray_depth

new, old = Atlas(OUT/'W201_V18.html'), Atlas(BASE/'W201_V17.html')
with (OUT/'Geometrie_V18.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V17.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
assert len(rows) == 1254 and set(rows)-set(before) == {1409, 1410}
assert {i for i, r in rows.items() if r[-1] == 'V18'} == changed


def points(atlas, i):
    return np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])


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
            assert len(f) and f.min() >= 0 and f.max() < len(v) and np.isfinite(v).all() and np.isfinite(n).all(), i
            assert np.allclose(np.linalg.norm(n, axis=1), 1, atol=.02), i
            a = new.g['accessors'][p['attributes']['POSITION']]
            assert np.allclose(a['min'], v.min(0)/1000, atol=1e-6) and np.allclose(a['max'], v.max(0)/1000, atol=1e-6), i
            count += len(f)
        v = np.vstack([(lambda d: d[0][np.unique(d[2])])(new.data_of(p)) for p in new.parts(i)])
        assert np.allclose(np.ptp(v, axis=0)[[0, 2, 1]], [float(x) for x in rows[i][8:11]], atol=.02), i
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
for i in changed-{1409, 1410}:
    assert new.g['nodes'][i] == old.g['nodes'][i] and rows[i][:5] == before[i][:5], i
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V17')

# 2. Toba: pe lung, la stânga, sub bară, aproape de cotele din desen.
body = points(new, 1141)
body = body[(body[:, 0] > 1655) & (body[:, 0] < 1965) & (body[:, 2] < 445) & (body[:, 1] > 230)]
size = np.ptp(body, axis=0)
assert size[0] > 1.7*size[2] and abs((body[:, 2].min()+body[:, 2].max())/2-345) < 15
assert 225 < body[:, 1].min() < 245, body[:, 1].min()
tail = points(new, 1141)
tail = tail[tail[:, 0] > 1990]
assert 215 < tail[:, 1].min() < 250 and tail[:, 0].max() < points(new, 153)[:, 0].max()-100
assert points(new, 1141)[:, 1].min() > 145, 'evacuarea e prea jos'
print(f'OK • toba: {size[0]:.0f} × {size[2]:.0f} × {size[1]:.0f} mm, jos la {body[:, 1].min():.0f} mm, capăt la {tail[:, 1].min():.0f} mm')


# 3. Corpurile noi sunt închise și nu se intersectează între ele.
def solid(i, only=None):
    t = tris(new, i) if only is None else only
    v, f = np.unique(t.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    m = Mesh(v.astype('f4'), f.reshape(-1, 3).astype('u4'))
    m.merge()
    s = Manifold(m)
    assert s.status().name == 'NoError' and s.volume() > 0, (i, s.status())
    return s


floor, muffler, shield = solid(1114), solid(1141), solid(1049)
# plasa V16 a roții de rezervă e deschisă: se folosește învelitoarea convexă, fără golul jantei
tyre = Manifold.hull_points(points(new, 1013).astype('f4'))-cylinder((1811, 0, -45), (1811, 600, -45), 200)
for name, a, b in (('toba–podea', muffler, floor), ('toba–scut', muffler, shield), ('toba–roata de rezervă', muffler, tyre),
                   ('scut–podea', shield, floor), ('inele–tobă', solid(1143), muffler), ('cârlige–inele', solid(1144), solid(1143))):
    assert (a ^ b).volume() < 1, (name, (a ^ b).volume())
    gap = a.min_gap(b, 60)
    assert gap > (3 if name.startswith('toba') else 0), (name, gap)
    print('OK • joc', name, round(gap, 1), 'mm')
assert tyre.min_gap(floor, 20) > .5

# 4. Roata de rezervă: orizontală, în locaș, fără bara 153 și traversa 1127.
v = points(new, 1013)
assert abs(np.ptp(v[:, 0])-np.ptp(v[:, 2])) < 8 and np.ptp(v[:, 1]) < 195
assert v[:, 0].max() < points(new, 1127)[:, 0].min()

# 5. Bara 153: fața vizibilă neschimbată, doar returul de jos e mai scurt.
a, b = points(new, 153), points(old, 153)
assert np.allclose([a.min(0), a.max(0)], [b.min(0), b.max(0)], atol=.01)
face = lambda q: np.unique(q[q[:, 1] > 345].round(1), axis=0)
assert np.array_equal(face(a), face(b))

# 6. Anvelopele: rotunde, același gabarit, talon închis sub umărul jantei.
for i in (13, 14, 15, 16):
    v, w = points(new, i), points(old, i)
    c = (w.min(0)+w.max(0))[:2]/2
    r = np.hypot(*(v[:, :2]-c).T)
    assert np.abs(np.ptp(v, axis=0)-np.ptp(w, axis=0)).max() < 1.5 and r.min() < 202.1
    ring = v[r > r.max()-.6]
    gap = np.diff(np.sort(np.unique(np.degrees(np.arctan2(*(ring[:, :2]-c).T[::-1])).round(2))))
    assert gap.max() < 2.4, (i, gap.max())

# 7. Ușile au primit toate fragmentele, la aceleași poziții; chederele sunt simetrice.
for door, seal in ((1200, 698), (1201, 701), (1202, 704), (1203, 707)):
    soup = lambda t: {tuple(sorted(map(tuple, q.round(2)))) for q in t}
    want = soup(np.concatenate([tris(old, door), tris(old, seal)]))
    assert len(want-soup(tris(new, door))) <= .002*len(want), door
for right, left in ((314, 316), (318, 320), (698, 701), (704, 707), (1409, 1410)):
    a, b = points(new, right)*[1, 1, -1], points(new, left)
    assert np.abs(a.min(0)-b.min(0)).max() < 2.5 and np.abs(a.max(0)-b.max(0)).max() < 2.5, (right, left)
bar = points(new, 1410)
assert abs((bar[:, 0].min()+bar[:, 0].max())/2-777) < 1 and np.ptp(bar[:, 1]) > 290

# 8. Piesele interioare mutate rămân sub tabla exterioară.
skin = np.concatenate([tris(new, i, 15) for i in (79, 77, 790, 1201, 788, 936)])
skin = skin[skin[:, :, 2].min(1) > 300]
for i in (408, 910, 203, 204, 306):
    v = np.vstack([(lambda d: d[0][np.unique(d[2])])(new.data_of(p)) for p in new.parts(i)])
    v = v[(v[:, 2] > 480) & (v[:, 1] > 840)]
    for q in v[::max(1, len(v)//250)]:
        z = ray_depth(skin, 2, q[0], q[1], 1)
        assert np.isnan(z) or q[2] < z+.3, (i, q.round(1), z)
print('OK • roată de rezervă, bară, anvelope, uși, chedere și piese interioare')
html = (OUT/'W201_V18.html').read_text(encoding='utf8')
assert '<title>W201 Atlas V18 ' in html and f'EXTERIOR V18 · {len(changed)} COMPONENTE' in html
