"""Control după redeschiderea scenei V23: număr de fețe, materiale și identificatori.

blender -b src/v23/generated/W201_V23.blend --disable-autoexec --python-exit-code 1 -P src/v23/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V23.csv').open(encoding='utf-8-sig') as file:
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


for i,j in [(1209,1213),(1209,1210),(1209,1211),(1213,1214),
            (481,497),(481,494),(481,1043),(481,1044),(1043,1044),
            (1043,1041),(481,480),(441,480),(481,484),(481,483),(481,979),(480,492),(494,500)]:
    assert hit(i,j), (i,j)
for i,j in [(1209,1215),(1209,203),(1209,1044),(1044,661),
            (481,1029),(481,1017),(481,661),(203,914),(203,1226),
            (494,497),(494,979),(497,979),(1044,439),(1044,440)]:
    assert not hit(i,j), (i,j)
assert [i for i,o in target.items() if any(m.name.startswith('Furnir') for m in o.data.materials)] == [481]
assert any(im.packed_file for im in bpy.data.images if im.name.startswith('Furnir'))
print('OK • prinderi, separarea comenzilor, scaune, frâna de mână și materialul plăcii')
for o in [objects['Tunel transmisie'],part(771),part(773)]:
    print('Trecere pârghie prin',o.name,len(tree(o).overlap(tree(part(1043)))))
