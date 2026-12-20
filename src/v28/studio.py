"""Actualizează scena Blender V27 cu piesele V28 și adaugă scenele de control 136–146.

blender -b src/v27/generated/W201_V27.blend --disable-autoexec --python-exit-code 1 -P src/v28/studio.py [-- --fara-randari]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V27.blend'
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
    if filename == 'Frontal.png':
        cam.data.type = 'PERSP'
        cam.data.lens = 53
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

mounted = [o for o in scene.objects if o.type=='MESH' and o.name.startswith('Scaun față ')]
render('136   Scaune față',(.07,0,.75),(3,1.35,.96),1.69,'Scaune.png',1240)
mounted = select(1032,1033)
render('137   Panou și plasă',(.293,-.375,.68),(3,0,-.87),.82,'Panou.png',1310)
mounted = select(1021)
render('138   Buzunar',(.275,.375,.574),(3,1.14,.42),.43,'Plasa.png',990)
mounted = [o for o in scene.objects if o.type=='MESH' and o.name.startswith('Scaun față stânga')]
render('139   Rozetă',(.13,-.65,.42),(1,-3,1.1),.293,'Rozeta.png',1120)
render('140   Ghidaje',(.33,-.375,.991),(2,-1,.32),.326,'Ghidaje.png',880)
render('141   Manetă',(-.218,-.64,.302),(-1,-3,-.56),.351,'Maneta.png',980)
render('142   Profil exterior',(.012,-.375,.69),(0,-3,.12),1.25,'Profil.png',1520)
mounted = [o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Scaun față','Cotieră față'))]
render('143   Scaune montate',(.015,0,.675),(-3,-1.45,1.56),1.83,'Fata.png',1350)
mounted = [o for o in mounted if not o.name.startswith('Scaun față dreapta')]
render('144   Frontal',(.01,-.31,.656),(-1.73,0,.92),1.29,'Frontal.png',1580)
mounted = select(1029,1031,1034)
render('145   Tapițerie',(.01,-.375,.725),(-2.2,1.86,1.25),1.16,'Tapiterie.png',1450)
mounted = [o for o in bpy.data.scenes['96   Habitaclu'].objects if o.type=='MESH']
render('146   Habitaclu',(.0,0,.68),(-2.1,1.65,2.8),2.33,'Habitaclu.png',1300)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V28.blend'),compress=True)
