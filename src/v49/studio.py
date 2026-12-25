"""Actualizează scena Blender V48 cu piesele V49 și adaugă scenele de control 374–385.

blender -b src/v48/generated/W201_V48.blend --disable-autoexec --python-exit-code 1 -P src/v49/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V48.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V49.csv').open(encoding='utf-8-sig') as file:
    rows = {int(r[0]): r for r in list(csv.reader(file, delimiter=';'))[1:]}


def material(name):
    """Materialul scenei sau, dacă lipsește, unul simplu cu culoarea din atlas."""
    if name not in bpy.data.materials:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = data['material_'+name].tolist()
        for slot, value in zip(('Metallic', 'Roughness'), data['finish_'+name].tolist()):
            m.node_tree.nodes['Principled BSDF'].inputs[slot].default_value = value
        if data['material_'+name][3] < 1:
            m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = float(data['material_'+name][3])
            m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .12
    return bpy.data.materials[name]


def swizzle(a):
    return np.c_[a[:, 0], -a[:, 2], a[:, 1]]


def object_for(i, name):
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    short = name.encode()[:63].decode(errors='ignore')          # Blender 4 trunchia numele la 63 de octeți
    found = [o for o in scene.objects if o.type == 'MESH' and (o.name == short or name.startswith(o.name) and len(o.name) > 40)]
    if found:
        assert len(found) == 1, (name, [o.name for o in found])
        return found[0]
    raise KeyError(name)


for i in ids:
    obj = object_for(i, str(data[f'{i}_name']))
    old = {m.name: m for m in obj.data.materials if m}
    v, n, f, slot, color, uv, names, base = [], [], [], [], [], [], [], 0
    k = 0
    while f'{i}_{k}_v' in data.files:
        p = lambda s: data[f'{i}_{k}_{s}'] if f'{i}_{k}_{s}' in data.files else None
        m = str(p('m'))
        if m not in names:
            names.append(m)
        v.append(swizzle(p('v'))/1000)
        n.append(swizzle(p('n')))
        f.append(p('f')+base)
        slot.append(np.full(len(p('f')), names.index(m)))
        color.append(p('c') if p('c') is not None else np.ones((len(p('v')), 4)))
        uv.append(p('t') if p('t') is not None else np.zeros((len(p('v')), 2)))
        base += len(p('v'))
        k += 1
    v, n, f, slot, color, uv = map(np.concatenate, (v, n, f, slot, color, uv))
    mesh = bpy.data.meshes.new(obj.name)
    for m in names:
        mesh.materials.append(old.get(m) or material(m))
    mesh.from_pydata(v.tolist(), [], f.tolist())
    assert len(mesh.polygons) == len(f)
    mesh.polygons.foreach_set('material_index', slot)
    mesh.polygons.foreach_set('use_smooth', [True]*len(f))
    if np.any(uv):
        layer = mesh.uv_layers.new(name=obj.data.uv_layers[0].name if obj.data.uv_layers else 'UVMap')
        flat = uv[f.ravel()]
        layer.data.foreach_set('uv', np.c_[flat[:, 0], 1-flat[:, 1]].ravel())
    layer = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
    layer.data.foreach_set('color', color[f.ravel()].ravel())
    mesh.color_attributes.active_color = layer
    mesh.update()
    mesh.normals_split_custom_set_from_vertices(n.tolist())
    obj.data = mesh
print('Piese actualizate:', len(ids))

# Piesele scoase ies din toate scenele fișierului.
sys.path.insert(0, str(out.parent))
from base import Atlas, BASE
from scoase import IDS as GONE
v48 = Atlas(BASE/'W201_V48.html')
for i in GONE:
    bpy.data.objects.remove(object_for(i, v48.g['nodes'][i]['name']), do_unlink=True)
del v48


only = [a for a in sys.argv if a.endswith('.png')]          # opțional, doar anumite randări


def render(name, target, offset, width, filename, height=1000, near=0):
    view = bpy.data.scenes.new(name)
    view.world = bpy.data.scenes['20   Cutie manuală'].world
    view.render.engine = 'CYCLES'
    view.cycles.samples, view.cycles.use_denoising = 16, True
    view.render.resolution_x, view.render.resolution_y = 1600, height
    view.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', width
    cam.location = Vector(target)+Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat('-Z', 'Y').to_euler()
    view.collection.objects.link(cam)
    if near:                                    # taie partea opusă a mașinii și pune lumină în habitaclu
        cam.data.clip_start = Vector(offset).length-near
        light = bpy.data.lights.new('Habitaclu', 'AREA')
        light.size, light.energy = .5, 9
        lamp = bpy.data.objects.new('Habitaclu', light)
        lamp.location = Vector(target)+Vector(offset).normalized()*near*.95
        lamp.rotation_euler = cam.rotation_euler
        view.collection.objects.link(lamp)
    view.camera = cam
    for obj in dict.fromkeys(mounted):
        view.collection.objects.link(obj)
    side = 1 if offset[1] > 0 else -1
    for location, size, power in (((target[0], 0, 4.2), (4.5, 1.2), 190), ((target[0]+1.5*np.sign(offset[0] or 1), 3.6*side, 1.9), (3, .8), 130),
                                  ((target[0], 2.2*side, -1.6), (3, 1), 45)):
        light = bpy.data.lights.new('Softbox', 'AREA')
        light.shape, (light.size, light.size_y), light.energy = 'RECTANGLE', size, power
        lamp = bpy.data.objects.new('Softbox', light)
        lamp.location = location
        lamp.rotation_euler = (Vector(target)-lamp.location).to_track_quat('-Z', 'Y').to_euler()
        view.collection.objects.link(lamp)
    if '--fara-randari' not in sys.argv and (not only or filename in only):
        view.render.filepath = str(out/filename)
        bpy.ops.render.render(scene=view.name, write_still=True)
    view.render.filepath = '//'+filename


def select(*ids):
    return [object_for(i,str(data[f'{i}_name'])) for i in ids]

def find(i):
    """Obiectul unui nod, după numele din inventar."""
    row = rows[i][2]
    first = min(k for k in rows if rows[k][2] == row)
    found = [o for o in scene.objects if o.type == 'MESH' and (o.name == row or o.name.startswith(f'{row} · {i-first:02} '))]
    assert len(found) == 1, (i, row, [o.name for o in found])
    return found[0]


# Direcțiile urmează fotografiile pieselor demontate din docs/V49.md; coordonatele sunt cele din atlas, în milimetri.
def shot(name, ids, center, offset, width, filename, height=1100):
    global mounted
    mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in ids]
    place = lambda p, k=1.: (p[0]*k, -p[2]*k, p[1]*k)
    v = np.array(offset, float)
    render(name, place(center, .001), place(v/np.linalg.norm(v)*2.2), width/1000, filename, height)


ids_set = set(ids)
STEER = (*range(385, 395), 168, 169, *range(170, 184), 1405, 1406, 433, 434, 435, 436)
RAILS = (68, 73, 957, 1100, 1164, 1165, 1166, 155, 156, 157, 685, 673)
shot('374   Lonjeroanele, direcția și traversa, de dedesubt', (*RAILS, *STEER, 793, 794, 613, 1230), (-1380, 250, 0), (.02, -1, 0), 1500, 'Lonjeroane.png', 1000)
shot('375   Caseta, pârghiile și barele', STEER, (-1250, 350, 0), (-.8, .5, .45), 1000, 'Directie.png', 900)
shot('376   Pompa de servodirecție, rezervorul și filtrul de motorină', (383, 384, 395, 400, 651, 1354, 1355, 1356, 968), (-1770, 660, 270), (-.75, .4, .6), 420, 'Pompa.png', 1100)
shot('377   Mecanismul accelerației și supapa EGR', (797, 820, 821, 1134, 1135, 1136, 1137, 1328), (-1350, 760, 0), (.1, .5, 1), 420, 'Acceleratie.png', 1000)
shot('378   Senzorul ABS din spate', (*range(568, 576), *range(1072, 1077), 1113, 292), (1130, 380, -60), (-.5, -.35, -1), 620, 'Senzor_spate.png', 1000)
shot('379   Unitatea ABS cu mufa ei', (1196, 1197, 1198, 542), (-1150, 760, 560), (.4, .5, -1), 520, 'Mufa_ABS.png', 1000)
shot('380   Montantul C și ochiul broaștei', (299, 304, 263, 302, 78), (1040, 700, -790), (-1, .55, -.55), 520, 'Montant.png', 1100)
shot('381   Ornamentul broaștei, ușa din față', (254, 881, 117, 1201, 882), (110, 680, 740), (.35, .25, -1), 330, 'Ornament_fata.png', 1000)
shot('382   Ornamentul broaștei, ușa din spate', (265, 893, 129, 1203), (1040, 720, 745), (.35, .25, -1), 420, 'Ornament_spate.png', 1000)
shot('383   Capacul de sub bord', (210, 916, 917, 920, 922, 434), (-830, 580, 380), (.55, -.6, .1), 720, 'Capac.png', 1000)
shot('384   Căptușelile consolei și canalele de aer', (453, 454, 486, 487, 488, 489, 481, 407, 415), (-480, 360, 60), (.3, .55, 1), 1200, 'Captuseli.png', 900)
shot('385   Bara din spate', (153, 1114, 1113, 1141), (2050, 390, 0), (.75, -.35, .8), 1500, 'Bara_spate.png', 800)
shot('386   Galeria de evacuare, fără scutul termic', (797, 798, 820, 821, 1230, 986, 284, 289), (-1500, 720, -60), (.25, .8, -1), 900, 'Galerie.png', 1000)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V49.blend'),compress=True)
