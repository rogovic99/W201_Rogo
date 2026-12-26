"""Control după redeschiderea scenei V57: număr de fețe, materiale și contacte.

blender -b src/v57/generated/W201_V57.blend --disable-autoexec --python-exit-code 1 -P src/v57/check_blender.py

Piesele schimbate pot atinge numai piesele pe care le atingeau și în V56 și cele din NEW, unde fiecare contact are un motiv.
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from base import Atlas, BASE

out = here/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V57.csv').open(encoding='utf-8-sig') as file:
    rows = {int(r[0]): r for r in list(csv.reader(file, delimiter=';'))[1:]}
names = {}                                                 # numele nodurilor, din toate versiunile reconstruite
for package in sorted(here.parent.glob('v*/generated/piese.npz'), key=lambda q: int(q.parts[-3][1:])):
    with np.load(package) as z:
        names.update({int(k.split('_')[0]): str(z[k]) for k in z.files if k.endswith('_name')})
objects = {o.name: o for o in scene.objects if o.type == 'MESH' and not o.name.startswith('Studio')}


def find(i):
    if names[i] in objects:
        return objects[names[i]]
    return next(o for n, o in objects.items() if len(n) > 40 and names[i].startswith(n))


ids = sorted(int(k.split('_')[0]) for k in data.files if k.endswith('_name'))
nodes = {i: find(i) for i in names if i in rows}
assert len({o.name for o in nodes.values()}) == len(nodes)
for i in ids:
    o = nodes[i]
    assert len(o.data.polygons) == int(rows[i][11]), (i, len(o.data.polygons), rows[i][11])
    assert all(o.data.materials) and o.data.has_custom_normals, i
print('OK •', len(ids), 'obiecte cu fețele din inventar')


def scene_triangles(o):
    v = np.empty(len(o.data.vertices)*3, 'f4')
    o.data.vertices.foreach_get('co', v)
    m = np.array(o.matrix_world)
    v = v.reshape(-1, 3)@m[:3, :3].T+m[:3, 3]
    f = np.empty(len(o.data.loops), 'i4')
    o.data.loops.foreach_get('vertex_index', f)
    return (np.c_[v[:, 0], v[:, 2], -v[:, 1]]*1000)[f.reshape(-1, 3)]


atlas = Atlas(BASE/'W201_V56.html')
after = {i: scene_triangles(o) for i, o in nodes.items()}
before = {i: np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)]) for i in rows}
same = [i for i in rows if i not in nodes]                 # fără nume în piese.npz: check.py arată că sunt identice cu V56
assert not set(same) & set(ids)
after.update({i: before[i] for i in same})
print('OK •', len(after), 'noduri comparate, dintre care', len(same), 'luate din atlas')


def contacts(tris):
    boxes = {i: (t.min((0, 1)), t.max((0, 1))) for i, t in tris.items()}
    trees = {}

    def tree(i):
        if i not in trees:
            trees[i] = BVHTree.FromPolygons(tris[i].reshape(-1, 3).tolist(), np.arange(len(tris[i])*3).reshape(-1, 3).tolist(), epsilon=0.)
        return trees[i]
    found = {}
    for i in (k for k in ids if k in tris):
        for j in tris:
            if j == i or (j in ids and j < i) or (boxes[i][0] > boxes[j][1]).any() or (boxes[j][0] > boxes[i][1]).any():
                continue
            hits = tree(i).overlap(tree(j))
            if hits:
                q = tris[i][[a for a, _ in hits]].reshape(-1, 3)
                found[i, j] = len(hits), q.min(0).round().tolist(), q.max(0).round().tolist()
    return found


# Contacte noi, cu motivul lor. Restul perechilor trebuie să existe și în V56.
SEAT = 'piesa stă strânsă pe cealaltă sau cu șuruburile trecute prin ea'
FIT = 'piesa intră în locașul ei'
WELD = 'tablele sunt sudate una de alta'
SOFT = 'spuma, mocheta sau garnitura este apăsată cu câțiva milimetri'
GUIDE = 'cablul, firul sau tubul trece prin ghidajul ori prin gaura lui'
KEPT = 'contactul exista și în V56, dar tabla era trecută la panoul spate'
NEW = {
    (25, 26): SEAT, (25, 1191): SEAT, (131, 772): SOFT, (131, 1424): SOFT, (131, 1426): SOFT, (134, 304): SOFT, (134, 312): SOFT, (134, 887): SOFT, (134, 893): SOFT,
    (134, 420): 'centura trece prin spătar', (134, 421): 'centura trece prin spătar', (134, 1426): SOFT, (134, 1466): SOFT,
    (665, 1464): GUIDE, (666, 1191): GUIDE, (958, 1464): SEAT, (960, 1103): WELD, (961, 1103): WELD, (1191, 1481): SOFT, (1472, 463): SOFT,
    (322, 324): FIT, (324, 1223): KEPT, (324, 1456): KEPT, (324, 1457): KEPT,
    (12, 1185): FIT, (1185, 79): FIT, (1186, 79): FIT, (1188, 79): SEAT, (78, 1423): FIT,
}
old = {frozenset(p) for p in contacts(before)}
bad = {p: h for p, h in contacts(after).items() if frozenset(p) not in old and frozenset(p) not in {frozenset(q) for q in NEW}}
assert not bad, '\n'.join(f'{i} {rows[i][2][:40]} – {j} {rows[j][2][:40]}: {h}' for (i, j), h in bad.items())
print('OK •', len(NEW), 'contacte noi cu motiv')
print('OK •', len(ids), 'piese schimbate ating numai piesele de care se prind')
