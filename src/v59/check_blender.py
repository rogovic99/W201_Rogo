"""Control după redeschiderea scenei V59: număr de fețe, materiale și contacte.

blender -b src/v59/generated/W201_V59.blend --disable-autoexec --python-exit-code 1 -P src/v59/check_blender.py

Piesele schimbate pot atinge numai piesele pe care le atingeau și în V58 și cele din NEW, unde fiecare contact are un motiv.
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from base import Atlas, BASE

out = here/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V59.csv').open(encoding='utf-8-sig') as file:
    rows = {int(r[0]): r for r in list(csv.reader(file, delimiter=';'))[1:]}
names = {}                                                 # numele nodurilor, din toate versiunile reconstruite
for package in sorted(here.parent.glob('v*/generated/piese.npz'), key=lambda q: int(q.parts[-3][1:])):
    with np.load(package) as z:
        names.update({int(k.split('_')[0]): str(z[k]) for k in z.files if k.endswith('_name')})
objects = {o.name: o for o in scene.objects if o.type == 'MESH' and not o.name.startswith('Studio')}


def find(i):
    if names[i] in objects:
        return objects[names[i]]
    return next(o for n, o in objects.items() if len(n) > 40 and names[i].startswith(n))


ids = sorted(int(k.split('_')[0]) for k in data.files if k.endswith('_name'))
nodes = {i: find(i) for i in names if i in rows}
assert len({o.name for o in nodes.values()}) == len(nodes)
for i in ids:
    o = nodes[i]
    assert len(o.data.polygons) == int(rows[i][11]), (i, len(o.data.polygons), rows[i][11])
    assert all(o.data.materials) and o.data.has_custom_normals, i
from scoase import IDS as GONE
assert not [n for n in bpy.data.objects.keys() for i in GONE if n.startswith(names[i][:40])], 'piesă scoasă, rămasă în scenă'
print('OK •', len(ids), 'obiecte cu fețele din inventar')


def scene_triangles(o):
    v = np.empty(len(o.data.vertices)*3, 'f4')
    o.data.vertices.foreach_get('co', v)
    m = np.array(o.matrix_world)
    v = v.reshape(-1, 3)@m[:3, :3].T+m[:3, 3]
    f = np.empty(len(o.data.loops), 'i4')
    o.data.loops.foreach_get('vertex_index', f)
    return (np.c_[v[:, 0], v[:, 2], -v[:, 1]]*1000)[f.reshape(-1, 3)]


atlas = Atlas(BASE/'W201_V58.html')
after = {i: scene_triangles(o) for i, o in nodes.items()}
before = {i: np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)]) for i in rows}
same = [i for i in rows if i not in nodes]                 # fără nume în piese.npz: check.py arată că sunt identice cu V58
assert not set(same) & set(ids)
after.update({i: before[i] for i in same})
print('OK •', len(after), 'noduri comparate, dintre care', len(same), 'luate din atlas')


def contacts(tris):
    boxes = {i: (t.min((0, 1)), t.max((0, 1))) for i, t in tris.items()}
    trees = {}

    def tree(i):
        if i not in trees:
            trees[i] = BVHTree.FromPolygons(tris[i].reshape(-1, 3).tolist(), np.arange(len(tris[i])*3).reshape(-1, 3).tolist(), epsilon=0.)
        return trees[i]
    found = {}
    for i in (k for k in ids if k in tris):
        for j in tris:
            if j == i or (j in ids and j < i) or (boxes[i][0] > boxes[j][1]).any() or (boxes[j][0] > boxes[i][1]).any():
                continue
            hits = tree(i).overlap(tree(j))
            if hits:
                q = tris[i][[a for a, _ in hits]].reshape(-1, 3)
                found[i, j] = len(hits), q.min(0).round().tolist(), q.max(0).round().tolist()
    return found


# Contacte noi, cu motivul lor. Restul perechilor trebuie să existe și în V58.
STUD = 'prezonul piuliței trece prin tablă'
CLAMP = 'piulița-clemă și șurubul prind marginea pragului'
PLATE = 'placa din capătul lonjeronului este sudată de rama farului'
COLUMN = 'suportul 20 și tijele 26 stau pe flanșa și pe urechile mantalei, sub aceleași piulițe'
NEW = {(801, 809): 'brațul întinzător stă pe scaunul de pe capac', (559, 70): STUD, (564, 65): STUD, (559, 1099): CLAMP, (564, 1099): CLAMP, (68, 1171): PLATE, (73, 1171): PLATE, (429, 1181): COLUMN, (430, 1181): COLUMN,
       (1117, 1116): 'scutul stă între braț și tampon', (1197, 64): 'papucul stă pe tablă',
       (658, 820): 'urechile stau sub puntea galeriei, iar șuruburile intră în ea',
       (512, 513): 'clema ține triunghiul', (324, 513): 'distanțierele clemei stau pe tabla capacului', (507, 508): 'arcul strânge tubul cricului'}
# Janta are din V59 diametrul real, deci atinge piesele de care se prinde.
for rim, tyre, hub, valve, weight in ((720, 13, 681, 722, 723), (725, 14, 693, 727, 728), (730, 15, 217, 732, 733), (735, 16, 233, 737, 738)):
    NEW |= {(rim, tyre): 'talonul stă pe scaunul jantei', (weight, tyre): 'clema greutății stă între buză și talon', (rim, hub): 'janta stă pe umărul butucului',
            (rim, valve): 'supapa trece prin peretele canalului'}
NEW |= {(1014, 1013): 'flancul stă pe buza jantei', (1014, 1015): 'șurubul apasă pe disc'}
old = {frozenset(p) for p in contacts(before)}
bad = {p: h for p, h in contacts(after).items() if frozenset(p) not in old and frozenset(p) not in {frozenset(q) for q in NEW}}
assert not bad, '\n'.join(f'{i} {rows[i][2][:40]} – {j} {rows[j][2][:40]}: {h}' for (i, j), h in bad.items())
print('OK •', len(NEW), 'contacte noi cu motiv')
print('OK •', len(ids), 'piese schimbate ating numai piesele de care se prind')
