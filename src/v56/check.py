"""Controale pe atlasul V56 reconstruit: integritate, piese păstrate, forme și racorduri."""
import ast
import csv
import json
import subprocess

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import rebuild  # pune căile versiunilor anterioare
import noduri
from noduri import ID
from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V56.html'), Atlas(BASE/'W201_V55.html')
with (OUT/'Geometrie_V56.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f, delimiter=';')
with (BASE/'Geometrie_V55.csv').open(encoding='utf-8-sig', newline='') as f:
    before = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
rows = {int(r[0]): r for r in rows}
changed = {i for g in rebuild.GROUPS for i in g[1]}
NEW = set(noduri.NEW)
assert len(rows) == 1328 and set(rows) == set(before) | NEW and not NEW & set(before) and NEW <= changed
assert {i for i, r in rows.items() if r[-1] == 'V56'} == changed


def points(atlas, i, material=None):
    return np.vstack([(lambda d: d[0][np.unique(d[2])])(atlas.data_of(p)) for p in atlas.parts(i)
                      if material is None or p['material'] == material])


def tris(atlas, i, material=None):
    if isinstance(i, tuple):                               # (nod, prima bucată): numai piesele adăugate acum
        return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i[0])[i[1]:]])
    return np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)
                           if material is None or p['material'] == material])


def same(i):
    """Nodul are aceleași date ca în V55."""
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
for i, title, group, label, pos, name, sub, key in noduri.names():
    assert new.g['nodes'][i]['name'] == name and rows[i][1:5] == [group, title, label, ', '.join(pos)], i
assert len(new.g['nodes']) == len(old.g['nodes'])+len(NEW)+sum(len(a[4]) > 1 for a in noduri.ASSEMBLIES) and new.g['nodes'][:len(old.g['nodes'])] == old.g['nodes']
print('OK •', len(rows), 'poziții •', total, 'triunghiuri •', len(rows)-len(changed), 'noduri identice cu V55')

rows56 = [row for group in new.data['geo9'].values() for row in group if row and len(row) > 5 and row[4] == 56]
assert len(rows56) == len(changed) and {r[5] for r in rows56} == {g[0] for g in rebuild.GROUPS}


# 2. Materialele rămân cele din V55; indici pe 32 de biți numai unde sunt necesari.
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
CUT = set()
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


for l, r in ((299, 307), (1407, 1408), (1024, 1036)):        # diferențele moștenite nu cresc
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
LINKS = [('pompa', 793), ('pinion_pompa', 'pompa'), ('lant_pompa', 'pinion_pompa'), ('lant_pompa', 1296), ('lant_pompa', 'patina_pompa'), ('intinzator', 1300), ('intinzator', 797), ('sina_bloc', 793), ('sina_chiulasa', 797), ('variator', 1297),
         ('senzor', 794), ('garnitura_baie', 793), ('garnitura_baie', 794), ('lateral_baie', 794), ('traverse', 1024), ('console', 1024), ('clapete_cric', 1407), ('clapete_cric', 1408), ('capac_fata', 515), ('inele_dop', 518),
         ('teanc_axial', 529), ('lagar_spate', 538), ('distantiere', 519)]
TOUCH += [tuple(ID.get(q, q) for q in t) for t in LINKS]+[(653, 654), (653, 655), (655, 656), (653, 657), (1299, 1296), (1299, 1297), (1299, 1298), (530, 538), (531, 538), (532, 538), (539, 533)]
CLEAR += [(1299, 1300, .2), (654, 656, .5), (654, 657, .5)]
gaps = {t[:2]: gap(*t[:2]) for t in TOUCH+CLEAR}
wrong = [('nu se ating', p, gaps[p]) for p in TOUCH if gaps[p] >= 2.6]+[('se ating', (i, j), low, gaps[i, j]) for i, j, low in CLEAR if gaps[i, j] < low]
assert not wrong, wrong
print('OK •', len(TOUCH), 'legături și', len(CLEAR), 'distanțe')

# 5. Lanțul: 126 de zale egale, fără frângeri, iar pagina web îl mișcă pe același traseu.
import distributie as d
import desen
q = d.links(d.PATH, d.LINKS)
step = np.linalg.norm(q-np.roll(q, 1, 0), axis=1)
bend = np.diff(np.unwrap(np.arctan2(*(np.roll(q, -1, 0)-q).T[::-1])))
assert d.LINKS == 126 and abs(step-9.525).max() < .06 and np.degrees(abs(bend)).max() < 20, (step.min(), step.max(), np.degrees(abs(bend)).max())
root = BASE.parents[2]
import ungere
js = "import('./tools/web/ui/motor.js').then(m => console.log(JSON.stringify([m.TIMING, m.OILING].map(c => Array.from({length: c.links}, (_, u) => c.point(u))))))"
web = json.loads(subprocess.run(['node', '-e', js], cwd=root, capture_output=True, text=True, check=True).stdout)
for page, path, count in ((web[0], q, 126), (web[1], d.links(ungere.PATH, ungere.LINKS), 52)):
    assert len(page) == len(path) == count and np.abs(np.array(page)[:, ::-1]-path).max() < .05, ('lanțul din pagină nu urmează geometria', count)
print('OK • lanțuri de 126 și 52 de zale, aceleași în pagină')

# 6. Punctele reparate din docs/GRESELI.md.
a, b = box(654)
c, e = np.minimum(box(653)[0], box(655)[0]), np.maximum(box(653)[1], box(655)[1])
assert (a > c).all() and (b < e).all(), ('elementul filtrului iese din carcasă', a, b, c, e)
size = np.sort(b-a)
assert np.abs(size-[50, 170, 379]).max() < 3, ('elementul filtrului nu are mărimea reală', size)
from raza import Rays
for atlas, sticks in ((old, True), (new, False)):            # marginea lonjeronului rămâne sub tabla montantului C
    skin = Rays(atlas, [790, 791], 2)
    for i in (307, 299):
        v = points(atlas, i)
        v = v[(v[:, 0] > 850) & (v[:, 0] < 1110) & (v[:, 1] > 1000) & (np.abs(v[:, 2]) > 560)]
        s = np.sign(v[0, 2])
        out = [abs(p[2])-max(z) for p in v if (z := [abs(q) for q in skin.all(*p[:2]) if q*s > 500])]
        out = max(o for o in out if o < 6)
        assert (out > .5) == sticks, ('montantul C', i, out)
# Îmbinarea băii este la 62 mm sub axul cotit; fața blocului ajunge la ea, iar baia coboară de acolo.
seam = d.CRANK_[1]-62
a, b = box(ID['garnitura_baie'])
assert abs((a[1]+b[1])/2-seam) < 1.5 or a[1] < seam < b[1], (a, b, seam)
# Cutia: roțile stau pe cei doi arbori, la 62 mm; sincronul treptei a cincea este pe arborele intermediar.
import cutie
for i, c in ((530, cutie.S), (531, cutie.S), (532, cutie.S), (533, cutie.S), (534, cutie.S), (537, cutie.C), (538, cutie.C)):
    a, b = box(i)
    assert np.abs((a+b)[1:]/2-c[1:]).max() < 1, ('roata nu stă pe arborele ei', i, (a+b)/2, c)
print('OK • reperele punctelor reparate')
# Mecanismul motor se învârte un ciclu fără să atingă piesele noi din carter. Bielele se mișcă după manetoane, ca în tools/web/ui/motor.js.
from carter import engine
def cloud(i, step=2.5):
    t = engine(tris(new, i).reshape(-1, 3)).reshape(-1, 3, 3)
    n, out = np.clip(np.ceil(np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1)/step), 1, 60).astype(int), []
    for k in np.unique(n):
        u, v = np.meshgrid(np.arange(k+1), np.arange(k+1), indexing='ij')
        m = u+v <= k
        out.append(np.einsum('wj,tjk->twk', np.c_[u[m], v[m], k-u[m]-v[m]]/k, t[n == k]).reshape(-1, 3))
    out = np.vstack(out)
    return out[np.unique(out.round().astype(int)@[1, 1 << 20, 1 << 40], return_index=True)[1]]


def slider(k, q):
    p = (q-(1, 2, 4, 5, 3).index(k+1)*np.radians(144)) % (4*np.pi)
    return np.array([384+42*np.cos(p), 42*np.sin(p)]), np.arcsin(-42*np.sin(p)/149)


def turned_by(q, t, c, to):
    y, z = q[:, 1]-c[0], q[:, 2]-c[1]
    return np.c_[q[:, 0], to[0]+y*np.cos(t)-z*np.sin(t), to[1]+y*np.sin(t)+z*np.cos(t)]


still = cKDTree(np.vstack([cloud(q) for q in (ID['duze'], ID['pompa'], ID['suport_sorb'], ID['senzor'], ID['garnitura_baie'], 794)]))
label = lambda i: new.g['nodes'][i]['name'].split(' · ')[-1][3:]
rods = {i: (int(label(i)[-1])-1, cloud(i)) for i in range(1238, 1272) if label(i)[:-2].strip() in ('Bielă', 'Capac bielă', 'ielă', 'apac bielă')}
pistons = {i: (int(label(i)[-1])-1, cloud(i)) for i in range(1238, 1272) if label(i)[:-2].strip() in ('Piston', 'iston')}
assert len(rods) == 10 and len(pistons) == 5, rods.keys()
crank, near, rest = cloud(1238), 30., np.radians(17)
for g in range(0, 360, 10):
    q = [turned_by(crank, np.radians(g), (384, 0), (384, 0))]
    for k, c in rods.values():
        (a, s), (b, t) = slider(k, rest), slider(k, rest+np.radians(g))
        q.append(turned_by(c, t-s, a, b))
    for k, c in pistons.values():
        (a, s), (b, t) = slider(k, rest), slider(k, rest+np.radians(g))
        q.append(c+[0, b[0]+149*np.cos(t)-a[0]-149*np.cos(s), 0])
    near = min(near, still.query(np.vstack(q), distance_upper_bound=near+.01, workers=-1)[0].min())
assert near > 1, ('mecanismul motor atinge o piesă din carter', near)
print(f'OK • arborele, bielele și pistoanele trec la {near:.1f} mm de piesele din carter')
