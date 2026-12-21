"""Actualizează scena Blender V36 cu piesele V37 și adaugă scenele de control 204–211.

blender -b src/v36/generated/W201_V36.blend --disable-autoexec --python-exit-code 1 -P src/v37/studio.py [-- --fara-randari]
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V36.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]


def material(name):
    """Materialul scenei sau, dacă lipsește, unul simplu cu culoarea din atlas."""
    if name not in bpy.data.materials:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = data['material_'+name].tolist()
        m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35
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
    if '--fara-randari' not in sys.argv:
        view.render.filepath = str(out/filename)
        bpy.ops.render.render(scene=view.name, write_still=True)
    view.render.filepath = '//'+filename


def select(*ids):
    return [object_for(i,str(data[f'{i}_name'])) for i in ids]

def named(*prefixes):
    return [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(prefixes)]


mounted = select(203, 206, 207)
render('204   Comutatorul de lumini', (-.636, -.645, .723), (1, -.1, .12), .16, 'Lumini.png', 1000)
mounted = select(203, 209, 1218)
render('205   Contactul', (-.638, -.25, .729), (1, .35, .25), .1, 'Contact.png', 1000)
mounted = select(359, 360)
render('206   Carcasa coloanei', (-.61, -.37, .79), (.8, -.9, .35), .2, 'Coloana.png', 1000)
mounted = select(438, 439, 440, 441, 442)+named('Consolă centrală', 'Radio')+select(209)
render('207   Comenzile de încălzire', (-.61, 0, .72), (1, 0, .22), .27, 'Incalzire.png', 800)
mounted = select(492, 495, 496)+named('Consolă centrală')
render('208   Scrumiera', (-.625, -.04, .6), (1, -.75, .45), .3, 'Scrumiera.png', 800)
mounted = select(495, 496)
render('209   Scrumiera și bricheta, din spate', (-.63, 0, .585), (-1, -.5, .4), .24, 'Bricheta.png', 700)
mounted = select(906)
render('210   Plafoniera cu martori', (-.122, 0, 1.31), (.45, 0, -1), .2, 'Martori.png', 800)
mounted = select(*ids)[:-1]+named('Bord', 'Bloc instrumente', 'Consolă centrală', 'Radio', 'Volan')
mounted = [o for o in mounted if o not in select(906)]
render('211   Bordul montat', (-.62, 0, .74), (1, 0, .35), 1.5, 'Bord.png', 800)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V37.blend'),compress=True)
