"""Control după redeschiderea scenei V20: număr de fețe, materiale și identificatori.

blender -b src/v20/generated/W201_V20.blend --disable-autoexec --python-exit-code 1 -P src/v20/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V20.csv').open(encoding='utf-8-sig') as file:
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


def geometry(o):
    vertices = np.empty((len(o.data.vertices), 3), 'f4')
    o.data.vertices.foreach_get('co', vertices.ravel())
    matrix = np.array(o.matrix_world)
    return vertices @ matrix[:3, :3].T + matrix[:3, 3], [p.vertices[:] for p in o.data.polygons]


def tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f)


def single(prefix):
    matches = [o for name, o in objects.items() if name.startswith(prefix)]
    assert len(matches) == 1, prefix
    return matches[0]


lights = [o for name, o in objects.items() if name.startswith(('Far stânga ·', 'Far dreapta ·'))]
supports = [target[1101], single('Traversă radiator (față) · 00'), target[1171], target[1173]]
moving = [o for name, o in objects.items() if name.startswith(('Capotă', 'Izolație capotă', 'Grilă radiator'))]
assert len(lights) == 30 and len(moving) == 10, (len(lights), len(moving))
fixed = {o: tree(*geometry(o)) for o in lights + supports + [target[95]]}
for k, obj in enumerate(supports):
    for other in lights + supports[:k] + [target[95]]:
        assert not fixed[obj].overlap(fixed[other]), (obj.name, other.name)

# Aceeași rotație ca în atlas, în axele Blender (x, -z, y).
pivot = np.array([-.937, 0, .910])
angles = np.linspace(0, 1.13, 131)
for obj in moving:
    v, f = geometry(obj)
    for angle in angles:
        c, s = np.cos(angle), np.sin(angle)
        pos = (v-pivot) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + pivot
        current = tree(pos, f)
        for other in lights + supports:
            assert not current.overlap(fixed[other]), (obj.name, other.name, angle)
assert len([s for s in bpy.data.scenes if s.name[:2] in {'81', '82', '83', '84'}]) == 4
print('OK • 131 poziții, 10 piese mobile, ambele faruri și patru elemente de structură')
