"""Actualizează scena Blender V45 cu piesele V46 și adaugă scenele de control 284–326.

blender -b src/v45/generated/W201_V45.blend --disable-autoexec --python-exit-code 1 -P src/v46/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V45.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V46.csv').open(encoding='utf-8-sig') as file:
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


# Direcțiile urmează fotografiile pieselor demontate din docs/V46.md; coordonatele sunt cele din atlas, în milimetri.
def shot(name, ids, center, offset, width, filename, height=1100):
    global mounted
    mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in ids]
    place = lambda p, k=1.: (p[0]*k, -p[2]*k, p[1]*k)
    v = np.array(offset, float)
    render(name, place(center, .001), place(v/np.linalg.norm(v)*2.2), width/1000, filename, height)


ids_set = set(ids)
SHELL, FAR = (117, 700, 701), (113, 114, 115, 116)
shot('284   Macaraua ușii din față', (753, 754, 755, 756, 757), (-260, 610, 780), (-.15, .1, -1), 1000, 'Macara_fata.png')
shot('285   Macaraua ușii din față, spre geam', (753, 754, 755, 756, 757), (-260, 610, 780), (.2, .1, 1), 1000, 'Macara_fata_geam.png')
shot('286   Macaraua ușii din spate', (765, 766, 767, 768, 769), (590, 610, 780), (.2, .1, -1), 900, 'Macara_spate.png')
shot('287   Ușa din față fără panou', (1201, *SHELL, *FAR, 254, 255, 256, 257, 753, 754, 755, 756, 757), (-330, 640, 780), (-.25, .2, -1), 1250, 'Usa_fata.png', 1000)
shot('288   Ușa din spate fără panou', (1203, 129, 125, 126, 127, 128, 265, 266, 267, 765, 766, 767, 768, 769), (690, 640, 780), (.25, .2, -1), 1150, 'Usa_spate.png', 1000)
shot('289   Balamalele ușii din față', (113, 114), (-875, 566, 804), (-.6, .3, -.8), 640, 'Balamale_fata.png')
shot('290   Balamalele ușii din spate', (125, 126), (215, 600, 804), (-.3, .3, -1), 640, 'Balamale_spate.png')
shot('291   Opritorul ușii', (115, 116), (-800, 574, 803), (-.3, .5, -1), 230, 'Opritor.png', 900)
shot('292   Broasca din față', (254, 255), (145, 680, 800), (.8, .25, .7), 190, 'Broasca_fata.png')
shot('293   Broasca din față, spre ușă', (254, 256, 257), (130, 700, 800), (-.8, .25, .6), 230, 'Broasca_parghii.png')
shot('294   Broasca din spate', (265, 266, 267), (1060, 740, 800), (.9, -.2, -.5), 260, 'Broasca_spate.png')
shot('295   Ochiul de închidere', (258, 310, 308, 311), (172, 675, 758), (-1, .22, .3), 150, 'Ochi.png', 1100)
shot('296   Montantul B cu ochiul și balamalele', (258, 310, 308, 311, 312, 307, 125, 127), (190, 620, 780), (.2, .15, 1), 560, 'Montant_B.png', 1300)
shot('306   Montantul B văzut dinspre ușa din față', (258, 310, 308, 311, 312, 125, 126, 127, 128, 403, 404, 861, 862), (190, 570, 780), (-.75, .12, 1), 620, 'Montant_B_fata.png', 1200)
shot('307   Montantul B văzut dinspre ușa din spate', (308, 310, 311, 312, 125, 127, 129, 861, 862), (230, 570, 780), (.8, .15, 1), 620, 'Montant_B_spate.png', 1200)
shot('308   Ochiul din spate, pe montantul C', (268, 310, 307, 312), (1066, 722, 755), (-1, .45, .35), 260, 'Ochi_spate.png', 1100)
shot('297   Balamaua capotei', (87, 88, 89), (-1100, 845, 645), (-.3, .25, -1), 330, 'Balama_capota.png', 900)
shot('298   Încuietoarea capotei', (94,), (-1995, 785, 0), (.7, .6, .7), 200, 'Incuietoare_capota.png')
shot('299   Încuietoarea capotei pe traversă', (94, 974, 1101, 1170, 1173), (-1995, 780, 0), (.8, .5, .8), 300, 'Incuietoare_capota_montaj.png')
shot('300   Balamaua portbagajului', (97, 98, 99), (1640, 880, 500), (-.3, .3, 1), 620, 'Balama_portbagaj.png', 900)
shot('301   Arcul portbagajului', (97, 98), (1460, 900, 450), (1, .5, .3), 330, 'Arc_portbagaj.png', 900)
shot('302   Încuietoarea portbagajului', (1223,), (2125, 818, 0), (1, .1, .15), 130, 'Incuietoare_portbagaj.png', 900)
shot('303   Încuietoarea portbagajului, montată', (1223, 1224, 556), (2100, 800, 0), (-.8, .5, .6), 280, 'Incuietoare_portbagaj_montaj.png', 900)
shot('304   Capacul portbagajului, văzut de jos', (324, 874, 99, 102, 323), (1850, 900, 0), (.18, -1, 0), 1420, 'Capac_portbagaj.png', 900)
shot('305   Capacul portbagajului cu balamalele', (324, 97, 98, 99, 100, 101, 102, 103, 323), (1780, 900, 0), (-.55, -.6, .6), 1500, 'Capac_balamale.png', 1000)
GEAR, LINKS = tuple(range(385, 394)), (170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 1405, 1406)
COLUMN = (394, 429, 430, 431, 432, 433, 434, 435, 436)
shot('309   Caseta de direcție', GEAR, (-1270, 400, 330), (-.45, .35, -1), 420, 'Caseta.png')
shot('310   Caseta de direcție, spre lonjeron', GEAR, (-1270, 400, 330), (.2, .2, 1), 420, 'Caseta_spate.png')
shot('311   Direcția și traversa, văzute de jos', (1164, 1165, 794, 613, *GEAR, *LINKS), (-1420, 250, 0), (.35, -1, .15), 1150, 'Directie_jos.png', 1000)
shot('312   Levierele și barele de direcție', (1164, 1165, *GEAR, *LINKS), (-1330, 290, 0), (-.9, .55, .35), 1250, 'Directie.png', 900)
shot('313   Coloana de direcție', (*COLUMN, 1217, 1218, 1219), (-790, 670, 360), (-.25, .35, 1), 1000, 'Coloana.png', 900)
shot('314   Tubul gofrat, manșonul și cuplajul elastic', (394, 431, 432, 433, 434, 435, 436, 385), (-1050, 560, 360), (-.1, .25, 1), 520, 'Coloana_jos.png', 900)
shot('315   Contactul cu blocarea volanului', (1217, 1218, 1219), (-690, 727, 270), (.45, .35, .8), 230, 'Contact.png', 1000)
shot('316   Volanul și bordul', (203, 210, 209, 185, 359, 360, *range(1209, 1220)), (-600, 760, 330), (1, .25, -.25), 760, 'Volan_bord.png')
shot('317   Carcasa coloanei', (359, 360, 1215), (-540, 790, 370), (.35, .3, 1), 320, 'Carcasa_coloanei.png', 1000)
shot('318   Coloana prin peretele despărțitor', (925, 1078, 475, 524, *COLUMN, *GEAR), (-1090, 560, 340), (-.7, .4, -.6), 720, 'Perete.png')
DASH = (203, 204, 205, 211, 493, *range(185, 202), 206, 207, 209, 498, *range(1149, 1152))
CONSOLE = (*range(480, 486), 492, 494, 495, 496, 497, 979, 1043, 1044, *range(438, 447), 499, 978, 660, 661, 662)
shot('319   Planșa de bord', DASH, (-660, 830, 0), (1, .25, -.25), 1600, 'Bord.png')
shot('320   Planșa de bord, din spate', (*DASH, 1154, 448, 449, 451, 452, 980, 1176), (-760, 820, 0), (-1, .35, .3), 1700, 'Bord_spate.png')
shot('321   Blocul de ceasuri', (*range(185, 202), 203, 498), (-630, 890, 344), (1, .2, 0), 560, 'Ceasuri.png')
shot('322   Torpedoul', (203, *range(1149, 1163), 211), (-620, 790, -350), (1, .2, -.35), 700, 'Torpedou.png')
shot('323   Rama comenzilor cu scrumiera', CONSOLE, (-540, 640, 0), (1, .5, -.35), 620, 'Consola_rama.png')
shot('324   Consola tunelului', CONSOLE, (-300, 540, 0), (.6, .8, .7), 1100, 'Consola.png')
shot('325   Frâna de mână', (660, 661, 662, 663, 664, 481, 482), (-20, 530, 40), (.3, .5, 1), 460, 'Frana_mana.png')
shot('326   Bordul și consola la locul lor', (*DASH, *CONSOLE, 359, 360, *range(1209, 1217), 1217, 1218, 1219), (-560, 740, 0), (1, .55, -.7), 1700, 'Bord_consola.png')
WALL = (925, 926, 927, 928, 956, 957, 960, 961, 1191)
FOOT = (*WALL, 771, 773, 774, 776, 778, 780, 486, 488, 453, 454, 490, *range(916, 924))
shot('327   Peretele despărțitor, dinspre motor', (*WALL, 929, 930, 931, 968, 524, 475, 1046, 1050, 1078, 1079, 1081, 1198, 1221), (-1040, 480, 0), (-.8, .4, .35), 1700, 'Perete_motor.png')
shot('328   Podeaua picioarelor șoferului', FOOT, (-960, 380, 400), (1, .55, .1), 900, 'Picioare_sofer.png')
shot('329   Podeaua picioarelor pasagerului', FOOT, (-960, 380, -400), (1, .55, -.1), 900, 'Picioare_pasager.png')
shot('330   Pedalierul', (*range(916, 924), 524), (-990, 520, 380), (.8, .25, .6), 620, 'Pedalier.png')
shot('331   Unitatea ABS în suportul ei', (1198,), (-1040, 690, 650), (-.75, .6, .35), 330, 'Unitate_ABS.png')
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V46.blend'),compress=True)
