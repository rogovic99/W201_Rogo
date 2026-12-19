"""Control după redeschiderea scenei V17, cu triunghiuri în coordonate globale."""
import bpy
import csv
from pathlib import Path
from mathutils.bvhtree import BVHTree

scene = bpy.data.scenes[0]
out = Path(__file__).resolve().parent/'generated'
with (out/'Geometrie_V17.csv').open(encoding='utf-8-sig') as file:
    rows = list(csv.reader(file, delimiter=';'))[1:11]
targets = [scene.objects[row[2]] for row in rows]
assert len(targets) == 10
for obj, row in zip(targets, rows):
    assert len(obj.data.polygons) == int(row[11])
    assert not obj.data.validate()
for prefix, count in [('51 ',5), ('52 ',1), ('53 ',1), ('54 ',5), ('57 ',2)]:
    view = next(s for s in bpy.data.scenes if s.name.startswith(prefix))
    assert len([o for o in view.objects if o.type=='MESH']) == count
    if prefix in ('52 ', '53 '):
        obj = next(o for o in view.objects if o.type=='MESH')
        assert obj.name == ('Bandou ușă față stânga' if prefix=='52 ' else 'Înveliș prag stânga')

neighbors = ('Ușă ', 'Aripă ', 'Podea ', 'Cadru deschideri', 'Structură ', 'Macara geam',
             'Balamale', 'Panou ușă', 'Bară ', 'Traversă', 'Anvelopă')
trees = {o: BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                 [p.vertices[:] for p in o.data.polygons])
         for o in scene.objects if o.type=='MESH' and (o in targets or o.name.startswith(neighbors))}
collisions = []
for obj in targets:
    for other in trees:
        if other != obj:
            pairs = trees[obj].overlap(trees[other])
            if pairs:
                collisions.append((obj.name,other.name,len(pairs)))
assert not collisions, collisions
print('OK • 10 piese și', len(trees)-10, 'vecini • fără intersecții')

bumper = next(o for o in scene.objects if o.name.startswith('Bară spate · 01'))
assert len(bumper.data.polygons) == 13194
assert bumper.data.materials[0] == bpy.data.materials['Bandouri și bare']
assert bumper.data.materials[1] == bumper.data.materials[3]
assert not bumper.data.validate()
assert bumper.data.materials[0] == scene.objects["Bandou aripă spate stânga"].data.materials[0]
print('OK • bară spate • nuanță Sacco și bandă neagră')
front = next(o for o in scene.objects if o.name.startswith('Bară față · 05'))
assert len(front.data.polygons) == 15384
for obj in (front,bumper):
    assert obj.data.materials[0] == scene.objects['Bandou aripă spate stânga'].data.materials[0]
    assert obj.data.color_attributes.active_color.data[0].color[0] > .99
    assert not obj.data.validate()
    for neighbor in trees:
        if neighbor.name.startswith('Anvelopă'):
            assert not trees[obj].overlap(trees[neighbor])
print('OK • bandă față și margini Sacco')
trim = scene.objects['Bară față · 02 Ornamente superioare sub faruri']
corner = scene.objects['Structură față · 00 Carcase roți față (aripi interioare)']
assert len(trim.data.polygons) == 4516 and len(corner.data.polygons) == 82
seal = scene.objects['Bară față · 01 Garnituri bară – aripă']
assert seal.data.materials[0] == bpy.data.materials['Cauciuc'] and len(seal.data.polygons) == 1296
for name, count in (('Aripă față stânga', 9563), ('Aripă față dreapta', 9673)):
    wing = scene.objects[name]
    assert len(wing.data.polygons) == count and not wing.data.validate()
    assert [m.name for m in wing.data.materials][0] == 'Vopsea 355' and wing.data.has_custom_normals
assert trim.data.materials[0] == scene.objects['Aripă față stânga'].data.materials[0] == bpy.data.materials['Vopsea 355']
assert not trim.data.validate() and not corner.data.validate()
tree = BVHTree.FromPolygons([trim.matrix_world@v.co for v in trim.data.vertices], [p.vertices[:] for p in trim.data.polygons])
hits = [o.name for o in trees if o != trim and tree.overlap(trees[o])]
assert not hits, hits
print('OK • ornament sub faruri și aripile prelungite în vopseaua 355, colțul 1098 eliminat, fără intersecții')
