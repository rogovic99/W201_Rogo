"""Control după redeschiderea scenei V22: număr de fețe, materiale și identificatori.

blender -b src/v22/generated/W201_V22.blend --disable-autoexec --python-exit-code 1 -P src/v22/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V22.csv').open(encoding='utf-8-sig') as file:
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


for base in (1017,1029):
    seat, back, head = [tree(target[base+k]) for k in (0,2,5)]
    rods = tree(part(base+6))
    for left,right in [(seat,tree(part(base+1))), (seat,back), (back,rods), (head,rods), (back,tree(part(base+3)))]:
        assert left.overlap(right), base
    for i in (771,481,1191,502):
        neighbor = tree(part(i) if i!=1191 else objects['Tunel transmisie'])
        assert not seat.overlap(neighbor) and not back.overlap(neighbor), (base,i)

assert tree(target[1031]).overlap(tree(part(505)))
print('OK • contacte cu șezutul, cadrul, panoul, tijele și placa cotierei. Tunel și consolă degajate.')
