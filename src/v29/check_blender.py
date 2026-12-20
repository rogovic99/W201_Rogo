"""Control după redeschiderea scenei V29: număr de fețe, materiale și identificatori.

blender -b src/v29/generated/W201_V29.blend --disable-autoexec --python-exit-code 1 -P src/v29/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V29.csv').open(encoding='utf-8-sig') as file:
    rows = {int(r[0]): r for r in list(csv.reader(file, delimiter=';'))[1:]}
objects = {o.name: o for o in scene.objects if o.type == 'MESH' and not o.name.startswith('Studio')}


def find(i):
    name = str(data[f'{i}_name'])
    if name in objects:
        return objects[name]
    return next(o for n, o in objects.items() if len(n) > 40 and name.startswith(n))


ids = sorted(int(k.split('_')[0]) for k in data.files if k.endswith('_name'))
target = {i: find(i) for i in ids}
assert len({o.name for o in target.values()}) == len(ids)
for i, o in target.items():
    assert len(o.data.polygons) == int(rows[i][11]), (i, len(o.data.polygons), rows[i][11])
    assert all(o.data.materials) and o.data.has_custom_normals, i
print('OK •', len(ids), 'obiecte cu fețele din inventar')


def tree(obj):
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in obj.data.polygons])


def part(i):
    if rows[i][2] in objects:
        return objects[rows[i][2]]
    prefix = rows[i][2]+' · '+format(i-min(k for k in rows if rows[k][2]==rows[i][2]),'02')
    return next(o for n,o in objects.items() if n.startswith(prefix))


def hit(i,j):
    return tree(part(i)).overlap(tree(part(j)))
tyres = [tree(o) for name,o in objects.items() if name.startswith('Anvelopă spate')]
assert len(tyres)==2
for i in ids:
    shape = tree(target[i])
    assert not any(shape.overlap(other) for other in tyres),i
    for j in (410,418,420,421,772,773,963,1103,1112,1113,740,742,988,989,1108,863,868,56,62,1105,1107):
        assert not shape.overlap(tree(part(j))), (i,j)

for i,j in [(131,132),(131,133),(131,134),(132,133),(132,1104),(134,135)]:
    assert hit(i,j),(i,j)
for i in (131,134):
    obj = target[i]
    pts = np.array([v.co[:] for v in obj.data.vertices])
    polys = np.array([p.vertices[:] for p in obj.data.polygons])
    idx = np.unique(pts,axis=0,return_inverse=True)[1].ravel()[polys]
    bvh = tree(obj)
    for a,b in bvh.overlap(bvh):
        if a<b:
            assert set(idx[a]) & set(idx[b]), (i,a,b)
print('OK • prinderi, separări și tapițerie fără autointersecții')
