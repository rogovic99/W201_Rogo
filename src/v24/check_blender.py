"""Control după redeschiderea scenei V24: număr de fețe, materiale și identificatori.

blender -b src/v24/generated/W201_V24.blend --disable-autoexec --python-exit-code 1 -P src/v24/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V24.csv').open(encoding='utf-8-sig') as file:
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


contacts = [(498,203),(498,500),(499,500),(499,480),(494,500),(203,204),(203,205),
            (203,185),(203,211),(203,493),(481,494),(481,497),(481,979),(481,1044),
            (481,1043),(481,483),(481,484),(481,480),(480,492)]
separate = [(498,493),(498,185),(498,1209),(203,1209),(203,914),(203,1226),
            (481,661),(481,1029),(481,1017),(499,441),(498,499)]
for i,j in contacts:
    assert hit(i,j), (i,j)
for i,j in separate:
    assert not hit(i,j), (i,j)
print('OK •', len(contacts), 'contacte și', len(separate), 'perechi separate')
