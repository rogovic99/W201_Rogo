"""Control după redeschiderea scenei V30: număr de fețe, materiale și identificatori.

blender -b src/v30/generated/W201_V30.blend --disable-autoexec --python-exit-code 1 -P src/v30/check_blender.py
"""
import csv
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V30.csv').open(encoding='utf-8-sig') as file:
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

# Contactele sunt limitate la ghidaje, tamburi, ornamente și fixările modelate.
contacts = [(408,410),(416,418),(409,410),(417,418),(408,963),(416,963),
            (409,863),(417,868),(410,1113),(418,1113),(420,1113),(421,1113)]
for i,j in contacts:
    assert hit(i,j),(i,j)
neighbors = (131,132,134,772,773,963,964,1103,1104,1112,1113,740,742,988,989,1108,863,868,56,62,1105,1107,790,741)
tyres = [tree(o) for name,o in objects.items() if name.startswith('Anvelopă spate')]
assert len(tyres)==2
for i in ids:
    shape = tree(target[i])
    assert not any(shape.overlap(other) for other in tyres)
    for j in (*ids,*neighbors):
        if i!=j and (i,j) not in contacts and (j,i) not in contacts:
            assert not shape.overlap(tree(part(j))), (i,j)
print('OK • prinderi, separări de banchetă, geamuri, caroserie și roți')

# Verificăm separat porțiunile de chingă. Pliurile cusute ating intenționat banda.
for i,expected in [(410,3),(418,3),(420,1),(421,2)]:
    obj = target[i]
    pts = np.array([v.co[:] for v in obj.data.vertices])
    faces = np.array([p.vertices[:] for p in obj.data.polygons
                      if obj.data.materials[p.material_index].name=='Chingă centură'])
    vertices,idx = np.unique(pts[faces].reshape(-1,3),axis=0,return_inverse=True)
    faces = idx.reshape(-1,3)
    near = [[] for _ in vertices]
    for k,face in enumerate(faces):
        for v in face:
            near[v].append(k)
    unused = set(range(len(faces)))
    count = 0
    while unused:
        group = [unused.pop()]
        for k in group:
            for v in faces[k]:
                for j in near[v]:
                    if j in unused:
                        unused.remove(j)
                        group.append(j)
        tris = faces[group]
        bvh = BVHTree.FromPolygons(vertices.tolist(),tris.tolist(),all_triangles=True)
        for a,b in bvh.overlap(bvh):
            if a<b:
                assert set(tris[a]) & set(tris[b]),(i,a,b)
        count += 1
    assert count==expected,(i,count)
print('OK • fără autointersecții în fiecare porțiune de chingă')
