"""Control după redeschiderea scenei V27: număr de fețe, materiale și identificatori.

blender -b src/v27/generated/W201_V27.blend --disable-autoexec --python-exit-code 1 -P src/v27/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V27.csv').open(encoding='utf-8-sig') as file:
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


contacts = [(185,203),(185,187),(185,188),(185,189),(185,190),(185,191),(185,192),
            (1209,1213),(1213,1211),(1213,1214)]
separate = [(187,188),(188,189),(190,188),(1209,1214),(1209,1215),(1209,203),
            (1213,1215),(1213,203),(191,190),(192,190)]
for i,j in contacts:
    assert hit(i,j), (i,j)
for i,j in separate:
    assert not hit(i,j), (i,j)


def primitive(i,k):
    return BVHTree.FromPolygons(data[f'{i}_{k}_v'].tolist(),data[f'{i}_{k}_f'].tolist())


rim,pad=primitive(1209,1),primitive(1213,0)
for k in range(2,6):
    spoke=primitive(1209,k)
    assert spoke.overlap(rim) and spoke.overlap(pad), k
print('OK •',len(contacts),'contacte,',len(separate),'perechi separate și patru spițe racordate')
