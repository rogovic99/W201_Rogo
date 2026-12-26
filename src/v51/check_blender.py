"""Control după redeschiderea scenei V51: număr de fețe, materiale și contacte.

blender -b src/v51/generated/W201_V51.blend --disable-autoexec --python-exit-code 1 -P src/v51/check_blender.py

Piesele schimbate pot atinge numai piesele pe care le atingeau și în V50 și cele din NEW, unde fiecare contact are un motiv.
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
with (out/'Geometrie_V51.csv').open(encoding='utf-8-sig') as file:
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
print('OK •', len(ids), 'obiecte cu fețele din inventar')


def scene_triangles(o):
    v = np.empty(len(o.data.vertices)*3, 'f4')
    o.data.vertices.foreach_get('co', v)
    m = np.array(o.matrix_world)
    v = v.reshape(-1, 3)@m[:3, :3].T+m[:3, 3]
    f = np.empty(len(o.data.loops), 'i4')
    o.data.loops.foreach_get('vertex_index', f)
    return (np.c_[v[:, 0], v[:, 2], -v[:, 1]]*1000)[f.reshape(-1, 3)]


atlas = Atlas(BASE/'W201_V50.html')
after = {i: scene_triangles(o) for i, o in nodes.items()}
before = {i: np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)]) for i in nodes if i < 1413}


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


# Contacte noi, cu motivul lor. Restul perechilor trebuie să existe și în V50.
MUTAT = 'marginea întoarsă atingea piesa și în V50, dar stătea în nodul ușii'
CLEMA = 'furtunul sau cablul stă pe piesă, în clemele lui'
TRECERE = 'inelul de cauciuc sau furtunul trece prin gaura decupată'
SURUB = 'elementul este strâns pe tablă, cu șuruburile trecute prin ea'
TIJA = 'tija elementului se prinde de broască sau de tija butonului'
NEW = {(76, 106): MUTAT, (76, 107): MUTAT, (76, 109): MUTAT, (76, 789): MUTAT, (77, 113): MUTAT, (77, 114): MUTAT, (77, 116): MUTAT, (77, 789): MUTAT,
       (78, 304): MUTAT, (78, 299): MUTAT, (78, 260): MUTAT, (79, 312): MUTAT, (79, 307): MUTAT, (79, 265): MUTAT, (789, 913): MUTAT, (790, 312): MUTAT, (790, 304): MUTAT, (1200, 1202): MUTAT,
       (105, 1424): TRECERE, (112, 1424): TRECERE, (300, 1424): TRECERE, (308, 1424): TRECERE, (301, 1424): TRECERE, (309, 1424): TRECERE,
       (1200, 1424): TRECERE, (1201, 1424): TRECERE, (1202, 1424): TRECERE, (1203, 1424): TRECERE, (1200, 1426): TRECERE, (1201, 1426): TRECERE,
       (123, 1424): 'inelul 108 stă sub buza garniturii', (129, 1424): 'inelul 108 stă sub buza garniturii', (134, 1424): 'furtunul apasă buretele spătarului pe 6 mm',
       (771, 1424): CLEMA, (772, 1424): CLEMA, (773, 1424): CLEMA, (275, 1424): CLEMA, (100, 1424): CLEMA, (771, 1426): CLEMA, (772, 1426): CLEMA, (773, 1426): CLEMA, (100, 1426): CLEMA,
       (1200, 1415): SURUB, (1201, 1416): SURUB, (1202, 1417): SURUB, (1203, 1418): SURUB, (1202, 1419): SURUB, (1203, 1420): SURUB, (324, 1421): SURUB, (324, 1422): SURUB, (481, 487): SURUB, (481, 489): SURUB,
       (875, 1415): 'marginea elementului atinge spatele panoului pe 5 mm', (881, 1416): 'marginea elementului atinge spatele panoului pe 5 mm',
       (248, 1415): TIJA, (250, 1415): TIJA, (254, 1416): TIJA, (256, 1416): TIJA, (261, 1417): TIJA, (266, 1418): TIJA,
       (1114, 1431): 'clema prinde marginea deschiderii', (1114, 1432): 'clema prinde marginea deschiderii',
       (95, 1434): 'capătul cablului intră în mâneca lui', (778, 1434): 'cablul trece prin izolație', (925, 1434): 'cablul trece prin perete, pe lângă mâneca lui'}
old = {frozenset(p) for p in contacts(before)}
bad = {p: h for p, h in contacts(after).items() if frozenset(p) not in old and frozenset(p) not in {frozenset(q) for q in NEW} and not set(p) <= set(range(1413, 1427))}    # sistemul 1413–1426 se leagă între el
assert not bad, '\n'.join(f'{i} {rows[i][2][:40]} – {j} {rows[j][2][:40]}: {h}' for (i, j), h in bad.items())
print('OK •', len(ids), 'piese schimbate ating numai piesele de care se prind')
