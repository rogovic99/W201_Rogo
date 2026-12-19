"""Control după redeschiderea scenei V19: număr de fețe, materiale și identificatori.

blender -b src/v19/generated/W201_V19.blend --disable-autoexec --python-exit-code 1 -P src/v19/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V19.csv').open(encoding='utf-8-sig') as file:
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


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])


def part(name):
    return next(o for s, o in objects.items() if s.startswith(name))


for i, side in [(852, 'dreapta'), (856, 'stânga')]:
    shell, glass = tree(target[i]), tree(target[i+1])
    base = tree(part('Oglindă '+side+' · 02'))
    assert shell.overlap(base) and shell.overlap(glass) and not glass.overlap(base)
# Ambele ornamente sunt în același obiect. Testăm toți vecinii, inclusiv
# structura fixă, aripile și garniturile, apoi separăm materialele.
vent = target[741]
panel = tree(vent)
for obj in objects.values():
    if obj != vent:
        assert not panel.overlap(tree(obj)), obj.name
verts = [v.co for v in vent.data.vertices]
paint, backing = [BVHTree.FromPolygons(verts, [p.vertices[:] for p in vent.data.polygons if p.material_index == k])
                  for k in (0, 1)]
assert not paint.overlap(backing), len(paint.overlap(backing))
print('OK • ornament 741 fără intersecții cu', len(objects)-1, 'vecini sau între materiale')
assert not tree(target[152]).overlap(tree(target[153]))
assert not tree(target[153]).overlap(tree(part('Tobă finală · 00')))
assert len([s for s in bpy.data.scenes if s.name[:2] in {str(k) for k in range(75, 81)}]) == 6
print('OK • montaj oglinzi, ornament față de geamuri și uși, bară față de tobă, șase scene')
