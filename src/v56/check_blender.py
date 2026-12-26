"""Control după redeschiderea scenei V56: număr de fețe, materiale și contacte.

blender -b src/v56/generated/W201_V56.blend --disable-autoexec --python-exit-code 1 -P src/v56/check_blender.py

Piesele schimbate pot atinge numai piesele pe care le atingeau și în V55 și cele din NEW, unde fiecare contact are un motiv.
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
with (out/'Geometrie_V56.csv').open(encoding='utf-8-sig') as file:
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


atlas = Atlas(BASE/'W201_V55.html')
after = {i: scene_triangles(o) for i, o in nodes.items()}
before = {i: np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)]) for i in nodes if i < 1435}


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


# Contacte noi, cu motivul lor. Restul perechilor trebuie să existe și în V55.
SEAT = 'piesa stă strânsă pe cealaltă, cu garnitura sau cu șuruburile trecute prin ea'
MESH = 'dinții sau rolele angrenează'
FIT = 'piesa intră în locașul ei'
PLUG = 'dopul prinde marginea găurii din tablă'
WELD = 'tabla este sudată sau prinsă cu șurub pe podea ori pe tunel'
SOFT = 'mocheta, izolația sau spuma este apăsată cu câțiva milimetri'
GUIDE = 'cablul sau piesa trece prin ghidajul ei'
NEW = {
    (515, 528): FIT, (515, 538): FIT, (515, 1493): SEAT, (518, 1494): SEAT, (517, 1494): SEAT, (519, 529): FIT, (519, 1497): SEAT, (521, 529): MESH, (528, 8): FIT, (528, 9): FIT,
    (655, 656): FIT, (771, 1026): SOFT, (771, 1038): SOFT, (771, 782): SOFT, (771, 784): SOFT, (771, 774): SOFT, (771, 776): SOFT, (771, 1461): SOFT, (771, 1462): SOFT, (771, 1464): GUIDE, (771, 1485): SEAT,
    (773, 1461): SOFT, (773, 1462): SOFT, (773, 1464): GUIDE, (773, 1485): SEAT,
    (793, 1300): FIT, (793, 827): SEAT, (793, 1116): SEAT, (793, 1435): SEAT, (793, 1440): FIT, (793, 1442): SEAT, (793, 1446): FIT, (793, 1448): SEAT, (793, 1452): FIT,
    (794, 828): SEAT, (794, 1441): SEAT, (794, 1448): SEAT, (794, 1449): SEAT, (801, 827): SEAT, (801, 1271): SEAT, (801, 1343): SEAT, (801, 1448): SEAT,
    (1024, 1462): SEAT, (1036, 1462): SEAT, (1240, 1437): SEAT, (1240, 1452): FIT, (1296, 1439): MESH, (1296, 1453): FIT, (1297, 1454): SEAT, (1300, 1444): SEAT, (1330, 1454): FIT,
    (1407, 301): FIT, (1408, 309): FIT, (1435, 1436): FIT, (1435, 1437): SEAT, (1435, 1438): FIT, (1438, 1439): MESH, (1444, 797): FIT, (1445, 797): FIT, (1448, 828): SEAT,
    (1451, 1241): FIT, (1451, 1247): FIT, (1451, 1253): FIT, (1451, 1259): FIT, (1451, 1265): FIT, (1453, 807): FIT, (1453, 1238): FIT,
    (1456, 874): SEAT, (1457, 874): SEAT, (1459, 960): SEAT, (1459, 961): SEAT,
    (1461, 960): WELD, (1461, 961): WELD, (1461, 1191): WELD, (1462, 1191): WELD, (1463, 960): WELD, (1463, 961): WELD, (1464, 481): GUIDE, (1464, 1191): WELD, (1464, 663): GUIDE, (1464, 666): GUIDE, (1464, 667): GUIDE, (1466, 1113): WELD,
    (1465, 1118): SEAT, (1465, 956): WELD, (1465, 1047): SEAT,
    (1468, 342): FIT, (1468, 65): FIT, (1468, 70): FIT, (1468, 1469): FIT, (1470, 925): SEAT,
    **{(i, j): PLUG for i, js in ((1472, (1113, 958, 960, 961, 1191)), (1473, (1114, 1112, 874)), (1474, (957, 68, 73)), (1475, (925,))) for j in js},
    (1472, 1480): SOFT, (1475, 780): SOFT, (1475, 781): SOFT, (1473, 1013): 'anvelopa de rezervă apasă buza de cauciuc a manșonului de scurgere',
    (1477, 364): SOFT, (1477, 781): SOFT, (1480, 1112): SEAT, (1480, 134): SOFT, (1481, 131): SOFT, (1481, 134): SOFT, (1483, 788): SOFT, (1485, 1191): SEAT, (1487, 1112): WELD,
}
old = {frozenset(p) for p in contacts(before)}
bad = {p: h for p, h in contacts(after).items() if frozenset(p) not in old and frozenset(p) not in {frozenset(q) for q in NEW}}
assert not bad, '\n'.join(f'{i} {rows[i][2][:40]} – {j} {rows[j][2][:40]}: {h}' for (i, j), h in bad.items())
print('OK •', len(NEW), 'contacte noi cu motiv')
print('OK •', len(ids), 'piese schimbate ating numai piesele de care se prind')
