"""Actualizează scena Blender V29 cu piesele V30 și adaugă scenele de control 155–162.

blender -b src/v29/generated/W201_V29.blend --disable-autoexec --python-exit-code 1 -P src/v30/studio.py [-- --fara-randari]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V29.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]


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
        mesh.materials.append(old.get(m) or bpy.data.materials[m])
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


def render(name, target, offset, width, filename, height=1000):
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
    view.camera = cam
    for obj in mounted:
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
    if '--fara-randari' not in sys.argv:
        view.render.filepath = str(out/filename)
        bpy.ops.render.render(scene=view.name, write_still=True)
    view.render.filepath = '//'+filename


def select(*ids):
    return [object_for(i,str(data[f'{i}_name'])) for i in ids]

mounted = select(*ids)+[o for o in scene.objects if o.type=='MESH' and o.name.startswith('Banchetă spate')]
render('155   Centuri montate',(.92,0,.79),(-3,1.12,1.5),1.69,'Montaj.png',1170)
render('156   Centură centrală',(.89,0,.632),(-1.35,-.65,2.4),.501,'Centru.png',1040)
render('157   Limbă laterală',(1.11,-.53,.975),(-3,1.24,1.65),.221,'Limba.png',1280)
mounted = select(420)
render('158   Închizătoare dublă',(.945,-.12,.608),(-1.6,-1.34,2.25),.172,'Inchizatoare.png',1350)
mounted = select(421)
render('159   Centură abdominală',(.872,.069,.615),(-1.83,-1.2,2.18),.368,'Abdominala.png',1220)
mounted = select(408,409,410)
render('160   Rulou și ghidaj',(1.29,-.55,1.063),(-1.1,-3,1.16),.377,'Rulou.png',1220)
mounted = select(*ids)
render('161   Centuri spate',(1.14,0,.849),(-3,-.56,.84),1.49,'Centuri.png',920)
mounted = [o for o in bpy.data.scenes['155   Centuri montate'].objects if o.type=='MESH']
mounted += [o for o in scene.objects if o.type=='MESH' and o.name.startswith(
    ('Poliță spate','Ornamente interioare stâlpi A, B, C · 03','Ornamente interioare stâlpi A, B, C · 08'))]
render('162   Locuri spate',(.95,0,.808),(-2.7,-1.7,1.55),1.87,'Locuri.png',1190)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V30.blend'),compress=True)
