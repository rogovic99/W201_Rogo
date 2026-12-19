"""Actualizează scena Blender V23 cu piesele V24 și adaugă scenele de control 107–113.

blender -b src/v23/generated/W201_V23.blend --disable-autoexec --python-exit-code 1 -P src/v24/studio.py [-- --fara-randari]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V23.blend'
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
    view.cycles.samples, view.cycles.use_denoising = 12, True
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


mounted = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(('Bord (planșă de bord) · 0','Bloc instrumente','Volan ·','Carcasă coloană','Consolă centrală · 00','Consolă centrală · 01','Consolă centrală · 03','Consolă centrală · 04','Consolă centrală · 1','Radio · 01','Comenzi încălzire','Radio · 00','Schimbător viteze · 02','Schimbător viteze · 03'))]
mounted = [o for o in mounted if not o.name.startswith(('Consolă centrală · 10','Bord (planșă de bord) · 09'))]

all_parts = mounted
render('107   Bord W201',(-.65,0,.77),(3,0,.45),1.62,'Bord.png',826)
render('108   Vedere din dreapta',(-.56,0,.757),(2.65,1.78,1.32),1.66,'Pasager.png',980)
mounted = [o for o in all_parts if o.name.startswith(('Consolă centrală · 01','Consolă centrală · 14','Consolă centrală · 17','Radio · 01','Schimbător viteze · 03','Consolă centrală · 03','Consolă centrală · 04'))]
render('109   Schimbător',(-.429,0,.59),(.95,.83,3),.40,'Schimbator.png',1470)
mounted = [o for o in mounted if not o.name.startswith('Schimbător')]
render('110   Placă',(-.414,0,.56),(.001,0,3),.325,'Placa.png',1460)
mounted = [o for o in all_parts if not o.name.startswith(('Volan','Schimbător'))]
render('111   Lunetă',(-.63,-.04,.84),(3,.22,.52),.55,'Luneta.png',980)
mounted = all_parts+[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Scaun față','Frână de mână (manetă și cabluri) · 0','Mochetă și izolație podea','Tunel transmisie','Cotieră față'))]
render('112   Interior',(-.4,0,.74),(1.85,1.7,2.1),2.10,'Interior.png',1100)
mounted = [o for o in all_parts if not o.name.startswith(('Volan','Schimbător'))]
render('113   Profil planșă',(-.651,0,.808),(3,0,.12),1.585,'Profil.png',690)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V24.blend'),compress=True)
