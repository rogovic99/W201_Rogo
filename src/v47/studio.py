"""Actualizează scena Blender V46 cu piesele V47 și adaugă scenele de control 332–347.

blender -b src/v46/generated/W201_V46.blend --disable-autoexec --python-exit-code 1 -P src/v47/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V46.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V47.csv').open(encoding='utf-8-sig') as file:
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


# Direcțiile urmează fotografiile pieselor demontate din docs/V47.md; coordonatele sunt cele din atlas, în milimetri.
def shot(name, ids, center, offset, width, filename, height=1100):
    global mounted
    mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in ids]
    place = lambda p, k=1.: (p[0]*k, -p[2]*k, p[1]*k)
    v = np.array(offset, float)
    render(name, place(center, .001), place(v/np.linalg.norm(v)*2.2), width/1000, filename, height)


ids_set = set(ids)
HEAD = tuple(range(635, 646))
shot('332   Farul stâng, din față', HEAD, (-1985, 654, 517), (-1, .05, -.1), 430, 'Far.png', 900)
shot('333   Farul stâng, din spate', HEAD, (-1900, 654, 517), (1, .12, -.05), 430, 'Far_spate.png', 900)
shot('334   Farul stâng, de sus', (*HEAD, 649), (-1940, 654, 517), (.35, 1, .3), 480, 'Far_sus.png', 1000)
shot('335   Reflectoarele și becurile', (638, 639, 640, 641, 642), (-1960, 654, 517), (-1, .15, .35), 400, 'Reflectoare.png', 1000)
shot('336   Semnalizatorul din față, din exterior', (646, 647, 648), (-1935, 650, 735), (-.75, .1, .8), 300, 'Semnalizator.png', 1000)
shot('337   Semnalizatorul din față, din spate', (646, 647, 648), (-1935, 650, 735), (.6, .15, -.9), 300, 'Semnalizator_spate.png', 1000)
FRONT = (76, 77, 348, 1101, 147, 709, 710, 711, 712, 713, 714, 715, *range(619, 634), *range(635, 650))
shot('338   Masca, farurile și semnalizatoarele', FRONT, (-2000, 690, 0), (-1, .12, 0), 1720, 'Fata.png', 700)
shot('339   Masca, din trei sferturi', FRONT, (-2020, 690, 180), (-1, .25, .7), 1150, 'Masca.png', 900)
shot('340   Farul la locul lui, din compartiment', (*HEAD, 646, 647, 648, 649, 427, 426, 656, 1171, 709, 710), (-1930, 620, 520), (1, .35, -.1), 620, 'Far_montat.png', 1000)
STOP = tuple(range(1091, 1097))
shot('341   Stopul stâng, din spatele mașinii', STOP, (2110, 684, 500), (1, .1, .25), 470, 'Stop.png', 750)
shot('342   Suportul becurilor', STOP, (2090, 684, 500), (-1, .12, -.1), 470, 'Stop_suport.png', 750)
shot('343   Cupele stopului, fără dispersor', STOP[1:], (2110, 684, 500), (1, .15, -.1), 470, 'Stop_cupe.png', 750)
shot('344   Fișa și cablajul stopului', (*STOP, 275, 277, 1109, 79), (2070, 670, 520), (-1, .1, -.35), 520, 'Stop_fisa.png', 900)
shot('345   Lampa de număr', (744,), (2136, 768, 200), (.4, 1, .55), 125, 'Lampa_numar.png', 900)
shot('346   Lampa de număr, montată', (744, 745, 874, 103), (2150, 750, 150), (.75, -.9, 0), 480, 'Lampa_numar_montata.png', 900)
shot('347   Claxonul', (426,), (-2038, 450, 385), (1, .3, .2), 190, 'Claxon.png', 1000)
shot('348   Spatele, cu capota și stopurile', (324, 322, 874, 78, 79, 556, 744, 745, 1109, 1223, *range(1084, 1090), *range(1091, 1097), 550, 551, 552, 553), (2100, 760, 0), (1, .25, 0), 1720, 'Spate.png', 700)
shot('349   Tubul de admisie, lângă far', (*HEAD, 646, 647, 648, 649, 709, 710, 1171, 1101, 427, 384, 400, 651, 653, 654, 655, 656, 658, 971, 975, 1192, 1193, 1194, 1195, 77, 64), (-1800, 660, 380), (-.55, 1, .35), 900, 'Admisie.png', 1000)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V47.blend'),compress=True)
