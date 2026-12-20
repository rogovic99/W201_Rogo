"""Actualizează scena Blender V30 cu piesele V31 și adaugă scenele de control 163–171.

blender -b src/v30/generated/W201_V30.blend --disable-autoexec --python-exit-code 1 -P src/v31/studio.py [-- --fara-randari]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V30.blend'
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

seats = [o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Scaun față','Cotieră față'))]
pillars = [o for o in scene.objects if o.type=='MESH' and o.name.startswith(
    tuple('Ornamente interioare stâlpi A, B, C · '+n for n in ('01','02','06','07')))]
assert len(seats)>=22 and len(pillars)==4
mounted = select(*ids)+seats+pillars
render('163   Centuri față montate',(.021,0,.68),(-3,-1.34,1.04),1.85,'Montaj.png',1220)
mounted = select(403,404,405,406,407)
render('164   Centură șofer',(.148,-.48,.678),(-1.9,1.22,.71),1.15,'Sofer.png',1520)
mounted = select(403)
render('165   Rulou față',(.218,-.735,.55),(-2.2,2,1.25),.276,'Rulou.png',1530)
mounted = select(404,405)
render('166   Ghidaj superior',(.213,-.572,1.053),(-1.6,2.4,.95),.219,'Ghidaj.png',1400)
render('167   Limbă față',(.15,-.654,.718),(-1.12,3,.42),.126,'Limba.png',1320)
mounted = select(404,406)
render('168   Ancoraj inferior',(.14,-.717,.323),(-1,3,1.5),.227,'Ancora.png',1470)
mounted = select(407)
render('169   Închizătoare șofer',(.008,-.121,.41),(1,-3,1.52),.317,'Inchizatoare.png',1450)
render('170   Buton închizătoare',(.005,-.107,.523),(-1.9,1.44,2.72),.089,'Buton.png',1290)
mounted = select(403,404,405,406,407)+[o for o in seats if o.name.startswith('Scaun față stânga')]
render('171   Scaun șofer',(.018,-.409,.69),(-1.7,-2.9,1.2),1.28,'Profil.png',1490)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V31.blend'),compress=True)
