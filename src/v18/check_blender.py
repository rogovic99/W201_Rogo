"""Control după redeschiderea scenei V18: număr de fețe, materiale și intersecții între piesele noi și vecini.

blender -b src/v18/generated/W201_V18.blend --disable-autoexec --python-exit-code 1 -P src/v18/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V18.csv').open(encoding='utf-8-sig') as file:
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

box, tree = {}, {}
for o in objects.values():
    v = np.empty(len(o.data.vertices)*3)
    o.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)@np.array(o.matrix_world)[:3, :3].T+np.array(o.matrix_world)[:3, 3]
    box[o] = v.min(0), v.max(0), v


def bvh(o):
    if o not in tree:
        tree[o] = BVHTree.FromPolygons(box[o][2].tolist(), [p.vertices[:] for p in o.data.polygons])
    return tree[o]


# Contacte de montaj permise: piese îmbinate sau sprijinite.
allowed = {1141: {1142}, 1142: {1141, 1236}, 1143: set(), 1144: set(), 1049: {1050}, 1114: {1112, 1113}, 1013: {1014},
           1014: {1013, 1015}, 1015: {1014}, 12: {79}, 13: set(), 14: set()}
names = {o: i for i, o in target.items()}
problems = []
for i, friends in allowed.items():
    o = target[i]
    for q in objects.values():
        if q is not o and (box[o][0] <= box[q][1]).all() and (box[q][0] <= box[o][1]).all():
            if names.get(q) in friends:
                continue
            pairs = bvh(o).overlap(bvh(q))
            if pairs:
                problems.append((i, q.name[:60], len(pairs)))
assert not problems, problems
print('OK •', len(allowed), 'piese fără intersecții cu vecinii, în afara îmbinărilor')
scenes = [s.name for s in bpy.data.scenes if s.name[:2] in {str(k) for k in range(67, 75)}]
assert len(scenes) == 8, scenes
