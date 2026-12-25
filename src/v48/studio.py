"""Actualizează scena Blender V47 cu piesele V48 și adaugă scenele de control 350–373.

blender -b src/v47/generated/W201_V47.blend --disable-autoexec --python-exit-code 1 -P src/v48/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V47.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V48.csv').open(encoding='utf-8-sig') as file:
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


# Direcțiile urmează fotografiile pieselor demontate din docs/V48.md; coordonatele sunt cele din atlas, în milimetri.
def shot(name, ids, center, offset, width, filename, height=1100):
    global mounted
    mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in ids]
    place = lambda p, k=1.: (p[0]*k, -p[2]*k, p[1]*k)
    v = np.array(offset, float)
    render(name, place(center, .001), place(v/np.linalg.norm(v)*2.2), width/1000, filename, height)


ids_set = set(ids)
FLOOR = (956, 957, 958, 959, 960, 961, 1191, 1103, 1105, 1107, 1111, 1112, 1113, 1114, 1013, 1014, 1015)
ARMS = tuple(i for i in ids if 216 <= i <= 246 or i in range(52, 63) or i in range(1390, 1405))
AXLE = (*ARMS, 292, 293, 294, 295, 296, *range(568, 576), 579, 942, 943, 945, 949, 950, 952, 159, 160, 161, *range(601, 606), *range(607, 612))
PIPE = (1230, 1232, 1146, 1147, 1236, 1141, 1142, 1143, 1144)
SHIELD = (1047, 1048, 1049, 1050)
LINES = (*range(457, 466), 475, 476, 477, 478)
BRAKE = (663, 665, 666, 667)
TANK = (988, 991, 992, 995, 996, 997, 999, 1000, 1001, 1002)
FRONT_AXLE = tuple(i for i in (*range(32, 51), *range(583, 600), *range(673, 696), 155, 156, 157, *range(170, 184), 474, *range(1052, 1057), *range(1062, 1067), 1164, 1165, 1166, 1167, 720, 725, 1230) if i in rows)
shot('350   Mașina văzută de dedesubt', ids, (450, 250, 0), (-.02, -1, 0), 3700, 'Dedesubt.png', 900)
shot('351   Puntea spate, de dedesubt', (*AXLE, *PIPE, *LINES, *BRAKE, *FLOOR), (1290, 250, 0), (-.25, -1, 0), 1750, 'Punte.png', 1000)
shot('352   Puntea spate, demontată', AXLE, (1250, 300, 0), (.7, .35, .8), 1750, 'Punte_izolata.png', 900)
shot('353   Brațele din stânga', tuple(i for i in ARMS if i >= 58 and i not in range(216, 231)), (1200, 260, 520), (.6, .35, 1), 800, 'Brate.png', 1000)
shot('354   Bara stabilizatoare din spate', (159, 160, 161), (1330, 380, 0), (.8, .5, .45), 1300, 'Stabilizator.png', 700)
shot('355   Evacuarea și scuturile termice', (*PIPE, *SHIELD), (620, 220, 0), (-.2, -1, .45), 3300, 'Evacuare.png', 600)
shot('356   Toba din mijloc', (1146, 1230, 1232, 1236), (560, 220, -30), (-.35, -1, .4), 1150, 'Toba.png', 800)
shot('357   Podeaua, de dedesubt', FLOOR, (450, 250, 0), (-.02, -1, 0), 3400, 'Podea.png', 900)
shot('358   Locașul roții de rezervă', (1111, 1112, 1113, 1114, 1013, 1014, 1015, 507, 508, 509), (1800, 420, 0), (.55, 1, .2), 1500, 'Locas.png', 1000)
shot('359   Conductele de sub podea', LINES, (250, 300, 200), (-.1, -1, .3), 2900, 'Conducte.png', 600)
shot('360   Cablurile frânei de mână', BRAKE, (700, 260, 0), (-.3, -1, .3), 1500, 'Frana_mana.png', 900)
shot('361   Rezervorul', TANK, (1420, 760, 0), (-.7, .4, .5), 1250, 'Rezervor.png', 1000)
shot('362   Ambreiajul și volanta', (8, 9, 10), (-1180, 397, 0), (1, .15, .55), 400, 'Ambreiaj.png', 1000)
shot('363   Electromotorul', (613, 614, 615, 616, 617), (-1300, 430, 180), (.2, .25, 1), 330, 'Electromotor.png', 900)
shot('364   Electromotorul în clopot', (613, 614, 615, 616, 617, 287, 515, 516, 8, 793, 794), (-1220, 400, 60), (-.45, .3, 1), 700, 'Electromotor_montat.png', 1000)
shot('365   Butucul, frâna și fuzeta din spate stânga', (*range(607, 612), *range(1378, 1387), *range(232, 246), 952, 953, 954, 735, 736), (1209, 305, 640), (.75, .35, -1), 760, 'Butuc.png', 1000)
shot('366   Clopotul, văzut dinspre motor', (515, 523, 525, 526, 517), (-1100, 390, 0), (-1, .12, .25), 460, 'Clopot.png', 1100)
shot('367   Spatele motorului, fără cutie', (793, 794, 828, 1238, 613, 615), (-1200, 400, 0), (1, .15, .3), 520, 'Spate_motor.png', 1100)
shot('368   Diferențialul', (*range(568, 576), 579, 581, 293, 294), (1150, 310, 0), (-.6, .35, .85), 480, 'Diferential.png', 1000)
shot('369   Suportul roții și cablul frânei de mână', (232, 666), (1190, 310, 640), (-.55, .1, -1), 420, 'Suport_roata.png', 1100)
shot('370   Puntea față, de dedesubt', FRONT_AXLE, (-1420, 250, 0), (.05, -1, 0), 1800, 'Punte_fata.png', 1000)
shot('371   Fuzeta din față stânga', (*range(688, 693), 599, 595, 44, 45, 1403), (-1440, 330, 660), (-.6, .15, -1), 520, 'Fuzeta.png', 1100)
shot('372   Cutia de viteze și schimbătorul', (*range(515, 523), 527, 1041, 1042, 1043, 1118), (-720, 420, 0), (-.25, .25, 1), 1000, 'Cutie.png', 900)
shot('373   Saboții frânei de mână', (608, 611, 666, *range(1381, 1385)), (1209, 305, 720), (0, .05, 1), 330, 'Saboti.png', 1100)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V48.blend'),compress=True)
