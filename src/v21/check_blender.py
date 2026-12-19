"""Control după redeschiderea scenei V21: număr de fețe, materiale și identificatori.

blender -b src/v21/generated/W201_V21.blend --disable-autoexec --python-exit-code 1 -P src/v21/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V21.csv').open(encoding='utf-8-sig') as file:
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


# Ștergătorul și duzele nu ating geamul, capota, izolația sau bordul. Contactele dintre piesele lui sunt articulații.
fixed = {o: tree(*geometry(o)) for o in [target[i] for i in (1226, 1227, 1228, 834)]}
static = [single('Parbriz · 00'), single('Izolație capotă'), single('Capotă'), single('Bord (planșă de bord) · 00')]
for obj, shape in fixed.items():
    for other in static:
        assert not shape.overlap(tree(*geometry(other))), (obj.name, other.name)
assert not tree(*geometry(target[831])).overlap(tree(*geometry(static[3])))

# Spațiile eliberate: bancheta față de suspensie și anvelope, masca față de motor.
tyres = [o for name, o in objects.items() if name.startswith('Anvelopă spate')]
assert len(tyres) == 2
for i in (131, 132, 134, 410, 418, 772, 773, 1112):
    shape = tree(*geometry(target[i]))
    assert not any(shape.overlap(tree(*geometry(o))) for o in tyres), i
engine = [o for name, o in objects.items() if name.startswith('Motor OM602')]
assert len(engine) > 100
for i in (149, 150):
    shape = tree(*geometry(target[i]))
    assert not any(shape.overlap(tree(*geometry(o))) for o in engine), i
print('OK • ștergător, pasaje spate și mască,', len(engine), 'piese de motor')

# Aceeași rotație ca în atlas, în axele Blender (x, -z, y). Duzele urcă odată cu capota.
moving = [o for name, o in objects.items() if name.startswith(('Capotă', 'Izolație capotă', 'Grilă radiator'))]+[target[1011]]
assert len(moving) == 11, len(moving)
pivot = np.array([-.937, 0, .910])
for obj in moving:
    v, f = geometry(obj)
    for angle in np.linspace(0, 1.13, 131):
        c, s = np.cos(angle), np.sin(angle)
        current = tree((v-pivot) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + pivot, f)
        for other, shape in fixed.items():
            assert not current.overlap(shape), (obj.name, other.name, angle)
assert len([s for s in bpy.data.scenes if s.name[:2] in {str(k) for k in range(85, 93)}]) == 8
print('OK • 131 poziții ale capotei, 11 piese mobile, fără contact cu ștergătorul')
