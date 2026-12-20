"""Control după redeschiderea scenei V28: număr de fețe, materiale și identificatori.

blender -b src/v28/generated/W201_V28.blend --disable-autoexec --python-exit-code 1 -P src/v28/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V28.csv').open(encoding='utf-8-sig') as file:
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
    prefix = rows[i][2]+' · '+format(i-min(k for k in rows if rows[k][2]==rows[i][2]),'02')
    return next(o for n,o in objects.items() if n.startswith(prefix))


def hit(i,j):
    return tree(part(i)).overlap(tree(part(j)))

for k in (0,12):
    for i,j in [(1017,1019),(1024,1026),(1019,1020),(1020,1021),(1019,1023),(1022,1023),(1024,1025),
                (1019,1026),(1026,1027)]:
        assert hit(i+k,j+k), (i+k,j+k)
    for i,j in [(1019,1021),(1020,1023),(1021,1026),(1025,1026),(1017,1027)]:
        assert not hit(i+k,j+k), (i+k,j+k)
print('OK • prinderi și separări pe ambele scaune')

for i in (503,504,505,1031):
    assert hit(502,i), i
for i in (1019,481):
    assert not hit(502,i), i
print('OK • cotieră pe ax, placă și spătar')
