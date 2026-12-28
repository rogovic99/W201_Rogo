"""Control după redeschiderea scenei V60: număr de fețe, materiale și contacte.

blender -b src/v60/generated/W201_V60.blend --disable-autoexec --python-exit-code 1 -P src/v60/check_blender.py

Piesele schimbate pot atinge numai piesele pe care le atingeau și în V59 și cele din NEW, unde fiecare contact are un motiv.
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
with (out/'Geometrie_V60.csv').open(encoding='utf-8-sig') as file:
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


atlas = Atlas(BASE/'W201_V59.html')
after = {i: scene_triangles(o) for i, o in nodes.items()}
before = {i: np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(p)) for p in atlas.parts(i)]) for i in rows if i < 1501}
same = [i for i in rows if i not in nodes]                 # fără nume în piese.npz: check.py arată că sunt identice cu V59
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


# Contacte noi, cu motivul lor. Restul perechilor trebuie să existe și în V59.
from noduri import ID as I
SEAL = 'cauciucul apasă pe piesele pe care le etanșează'
FIX = 'piesă prinsă aici'
HOSE = 'furtun pe racord'
WIRE = 'cablul trece prin tablă sau prin conector'
FOIL = 'tapițeria apasă folia; tapițeria și tabla ușii se suprapuneau deja cu 1-3 mm'
WINDOW = 'ornamentul prinde marginea grilei și stă lângă geam'
NEW = {(I['surub'], 793): FIX, (I['surub'], I['corp']): FIX, (468, I['corp']): HOSE, (I['furtunuri'], I['corp']): HOSE, (I['furtunuri'], I['capac']): HOSE, (I['furtunuri'], I['schimbator']): HOSE, (670, I['schimbator']): HOSE,
       (I['schimbator'], 797): 'ștuțul stă pe chiulasă',
       **{(I['garn_far'], k): SEAL for k in (348, 620, 636, 1101)}, **{(I['garn_aripi'], k): SEAL for k in (64, 65, 69, 70, 76, 77, 560, 565)}, (I['tampoane'], 65): FIX, (I['tampoane'], 70): FIX,
       (147, I['prinderi_panou']): FIX, (633, I['prinderi_panou']): SEAL, (649, I['prinderi_panou']): SEAL, (64, I['garn_pasaj']): FIX, (69, I['garn_pasaj']): FIX,
       **{(I[k], j): FOIL for k, js in (('folie_fs', (881, 882)), ('folie_fd', (875, 876)), ('folie_ss', (893, 894)), ('folie_sd', (887, 888))) for j in js},
       (I['burduf_fata'], 105): FIX, (I['burduf_fata'], 112): FIX, (I['burduf_spate'], 1202): FIX, (I['burduf_spate'], 1203): FIX,
       (757, 112): WIRE, (751, 105): WIRE, (757, 1201): WIRE, (751, 1200): WIRE, (769, 308): WIRE, (763, 300): WIRE,
       (275, I['cablu_luneta']): 'ramura iese din mănunchi', (740, I['cablu_luneta']): 'papucul stă pe geam', (742, I['cablu_luneta']): 'papucul stă sub ramă', (I['cablu_luneta'], I['conector_luneta']): WIRE, (1108, I['conector_luneta']): FIX,
       **{(I[k], 342): WINDOW for k in ('orn_st', 'orn_dr', 'cleme_orn')}, (912, I['snur']): SEAL, (914, I['snur']): SEAL, (I['orn_st'], I['snur']): SEAL, (I['orn_dr'], I['snur']): SEAL,
       (912, I['opritoare']): 'geamul stă pe tampon', (914, I['opritoare']): 'colțarul stă sub ornamentul de sus', (929, I['opritoare']): FIX, (I['snur'], I['opritoare']): SEAL,
       (407, I['capace_sina']): FIX, (415, I['capace_sina']): FIX, (1014, I['supapa_rezerva']): 'supapa trece prin peretele canalului', (1217, I['cheie']): FIX, (1218, I['cheie']): FIX}
old = {frozenset(p) for p in contacts(before)}
bad = {p: h for p, h in contacts(after).items() if frozenset(p) not in old and frozenset(p) not in {frozenset(q) for q in NEW}}
assert not bad, '\n'.join(f'{i} {rows[i][2][:40]} – {j} {rows[j][2][:40]}: {h}' for (i, j), h in bad.items())
print('OK •', len(NEW), 'contacte noi cu motiv')
print('OK •', len(ids), 'piese schimbate ating numai piesele de care se prind')
