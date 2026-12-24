"""Actualizează scena Blender V44 cu piesele V45 și adaugă scenele de control 252–283.

blender -b src/v44/generated/W201_V44.blend --disable-autoexec --python-exit-code 1 -P src/v45/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V44.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V45.csv').open(encoding='utf-8-sig') as file:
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
    assert i in (1411, 1412), name                              # pozițiile adăugate în V45
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    home = object_for(967, str(data['967_name']))
    obj.matrix_world = home.matrix_world
    for collection in home.users_collection:
        collection.objects.link(obj)
    return obj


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


# Direcțiile urmează fotografiile pieselor demontate și vederile montajului din docs/V45.md.
ABS = select(1192, 1193, 1194, 1195, 1197)
BRAKES = select(1078, 1079, 1080, 1081)
FUSES = select(542, 543, 544, 545, 546)
mounted = ABS
render('252   Unitatea ABS, față', (-1.757, -.54, .65), (-2, .1, .65), .3, 'ABS_fata.png', 1100)
render('253   Unitatea ABS, dinspre motor', (-1.757, -.54, .65), (0, 2, .6), .3, 'ABS_bloc.png', 1100)
mounted = BRAKES
render('254   Servofrâna și pompa', (-1.23, -.43, .67), (-1.4, -1.9, 1), .42, 'Servofrana.png', 1100)
mounted = select(1080)
render('255   Pompa centrală', (-1.29, -.43, .68), (.1, -2, .4), .22, 'Pompa_centrala.png', 1000)
mounted = FUSES
render('256   Cutia de siguranțe', (-1.105, -.526, .775), (-1.6, -1.5, .9), .36, 'Cutie_sigurante.png', 1000)
mounted = select(983, 984)
render('257   Releul de bujii', (-1.653, -.56, .66), (-.2, 2, .75), .17, 'Releu_bujii.png', 1000)
mounted = [o for o in scene.objects if o.type == 'MESH' and not o.name.startswith('Studio') and max((o.matrix_world @ Vector(c)).x for c in o.bound_box) < -.25
           and o not in {find(i) for i in (348, 718, 342, 343, 344, 345, 346, 95, 1011, 912, 913, 914, 1226, 1227, 1228, 715, 94)}]
render('258   Compartimentul motor', (-1.45, -.2, .6), (-1.3, -2.1, 2.4), 1.7, 'Compartiment.png', 1200)
render('259   Compartimentul motor, stânga sus', (-1.38, -.44, .6), (0, 0, 3), 1.15, 'Compartiment_sus.png', 1200)
mounted = select(64, 65, 66, 44, 47, 48, 49, 50, 983, 984)
render('260   Turnul amortizorului stânga', (-1.53, -.52, .64), (-2.3, -1.0, 1.5), .5, 'Turn_stanga.png', 1100)
mounted = select(69, 70, 71, 34, 37, 38, 39, 40)
render('261   Turnul amortizorului dreapta', (-1.5, .52, .64), (-2.3, 1.0, 1.5), .5, 'Turn_dreapta.png', 1100)
mounted = select(163, 164, 165, 166, 427, 932, 933, 69, 70, 71, 39, 40)
render('262   Bateria și peretele din dreapta', (-1.25, .36, .7), (-1.6, -.9, 2.1), .75, 'Baterie.png', 1100)
mounted = select(798, 799, 653, 655, 656, 1078, 1080, 1081, 1082)+[find(i) for i in (800, 801, 803, 820)]
render('263   Capacul motorului și filtrul de aer', (-1.5, -.2, .72), (-1.4, -1.2, 1.9), .8, 'Capac_motor.png', 1100)
mounted = select(820, 653, 655, 798)+[find(797)]
render('264   Galeria de admisie', (-1.5, -.2, .73), (-1.1, -.5, 1.7), .62, 'Galerie_admisie.png', 1100)
mounted = select(821, 798)+[find(i) for i in (797, 822)]
render('265   Supapa EGR', (-1.5, .16, .69), (-1.1, .9, 1.5), .5, 'Supapa_EGR.png', 1100)
mounted = select(651, 975, 820, 798)+[find(i) for i in (801, 824, 1082, 803)]
render('266   Filtrul de motorină', (-1.81, -.22, .72), (-1.3, -.5, 1.6), .42, 'Filtru_motorina.png', 1100)
mounted = select(1204, 1205, 1206, 1207)
render('267   Vasul de expansiune', (-1.68, .4, .69), (-1.7, 1.5, 1.2), .34, 'Vas_expansiune.png', 1100)
mounted = select(1006, 1007, 1008, 1009, 1010, 1412)
render('268   Rezervorul spălătorului și rezervorul ASD', (-1.82, .43, .6), (-2, -1.3, 1), .48, 'Rezervoare.png', 1100)
FRONT = [798, 799, 801, 803, 967, 968, 975, 1082, 1207, 1343, 1344, 1411, 651]
mounted = select(*FRONT)+[find(i) for i in (793, 797, 804, 808, 809, 384, 383)]
render('269   Fața motorului', (-1.8, -.06, .62), (-2.4, -.5, .7), .72, 'Fata_motorului.png', 1200)
mounted = select(1411, 798)
render('270   Pompa hidraulică ASD', (-1.83, 0, .75), (-2, -.4, 1.5), .3, 'Pompa_ASD.png', 1000)
mounted = select(817, 1310, 1316, 1322, 1328, 818, 816, 800, 798, 820, 651)+[find(i) for i in (797, 815)]
render('271   Conductele de injecție și suportul lor', (-1.59, -.14, .77), (-2.15, -.09, 1.78), .36, 'Conducte_injectie.png', 1200)
mounted = select(1134, 1135, 1136, 1137, 1138, 820, 798, 1322, 1328, 797)
render('272   Mecanismul accelerației', (-1.35, -.19, .8), (-2.15, -.09, 1.78), .24, 'Acceleratie.png', 1200)
mounted = select(806, 972, 823, 1207, 1411, 1412, 975, 801, 798)
render('273   Ventilatorul, carcasa și joja', (-1.86, 0, .62), (-2.9, -.45, 1.35), .72, 'Ventilator.png', 1200)
mounted = select(284, 287, 289, 657, 800, 824, 820, 798, 653, 655, 1134, 1135, 1136, 1137, 797)
render('274   Cablajele, aerisirea și filtrul de ulei', (-1.36, -.17, .78), (-1.5, -1.2, 1.7), .62, 'Cablaje_aerisire.png', 1200)
mounted = select(651, 384, 1356, 814, 975, 1082, 798, 820, 653, 655, 801, 803)+[find(i) for i in (383, 656)]
render('275   Filtrul de motorină și rezervorul servodirecției', (-1.79, -.27, .7), (-1.3, .3, 3.1), .42, 'Rezervor_servodirectie.png', 1100)
mounted = select(930, 669, 284, 289, 821, 798, 932, 933)+[find(i) for i in (797,)]
render('276   Peretele din fața ventilatorului și conducta de încălzire', (-1.33, .17, .76), (-2, .1, 2.2), .56, 'Incalzire.png', 1200)
ALTERNATOR = [0, 1, 2, 3, 4, 5, 827, 1350, 1351, 1353]
mounted = select(*(i for i in ALTERNATOR if i != 1351))
render('277   Alternatorul', (-1.75, .21, .5), (-2.6, 1.05, .78), .3, 'Alternator.png', 1100)
render('278   Alternatorul, din spate', (-1.72, .22, .5), (.8, .45, .2), .27, 'Alternator_spate.png', 1100)
mounted = select(383, 384, 395, 400, 1354, 1356)
render('279   Pompa de servodirecție', (-1.79, -.28, .59), (-2.3, -1.5, .85), .36, 'Pompa_servodirectie.png', 1100)
mounted = select(1116, 1117)+[find(i) for i in (793, 794, 1164)]
render('280   Suportul motorului, dreapta', (-1.476, .22, .31), (-1.95, 1.1, .7), .34, 'Suport_motor.png', 1100)
mounted = select(971, 972, 974, 975, 1170, 95)+select(1101, 1171)+[find(i) for i in (973,)]
render('281   Radiatorul și traversa din față', (-1.94, 0, .68), (-1.5, -.5, 1.9), .8, 'Radiator_traversa.png', 1200)
mounted = select(798, 799, 800)
render('282   Capacul motorului, singur', (-1.52, 0, .76), (-2.1, -1.3, 1.7), .72, 'Capac_singur.png', 1200)
render('283   Bușonul de ulei și cotul de aerisire', (-1.69, .04, .8), (-1.5, -.45, 1.6), .22, 'Buson.png', 1100)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V45.blend'),compress=True)
