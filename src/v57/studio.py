"""Actualizează scena Blender V56 cu piesele V57 și adaugă scenele de control 434–443.

blender -b src/v56/generated/W201_V56.blend --disable-autoexec --python-exit-code 1 -P src/v57/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V56.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V57.csv').open(encoding='utf-8-sig') as file:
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
    assert False, name                                          # V57 nu adaugă poziții
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    home = object_for(771, str(data['771_name']))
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


# Direcțiile urmează fotografiile din docs/V57.md; coordonatele sunt cele din atlas, în milimetri.
def shot(name, ids, offset, filename, height=1100, focus=None):
    """Cadrul se potrivește singur pe piesele din `focus` (implicit toate), privite din direcția `offset`."""
    global mounted
    mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in ids]
    d = np.array([offset[0], -offset[2], offset[1]], float)
    d /= np.linalg.norm(d)
    turn = np.array((-Vector(d)).to_track_quat('-Z', 'Y').to_matrix())
    v = np.vstack([np.array([o.matrix_world@q.co for q in o.data.vertices]) for i, o in zip(ids, mounted) if not focus or i in focus])@turn
    lo, hi = v.min(0), v.max(0)
    span = hi-lo
    render(name, turn@((lo+hi)/2), d*2.2, 1.08*max(span[0], span[1]*1600/height)*max(1, height/1600), filename, height)


ids_set = set(ids)
GRILLE = (709, 710, 711, 712, 714)
shot('434   Medalionul și steaua de pe grilă', GRILLE, (-1, .35, -.6), 'Medalion.png', 1300, (714,))
mounted = [find(i) if i not in ids_set else object_for(i, str(data[f'{i}_name'])) for i in GRILLE]
render('435   Medalionul de pe ramă', (-2.086, 0, .784), (-1, .55, .3), .062, 'Medalion_aproape.png', 1500)
shot('436   Traversa din fața banchetei', (958, 960, 961, 1191, 1103), (-.7, .8, .5), 'Traversa.png', 1000)
shot('437   Mocheta peste traversă și tunel', (771, 772, 773, 131), (-.8, .8, .5), 'Mocheta_traversa.png', 1000)
shot('438   Bancheta la locul ei', (131, 132, 133, 134, 420, 421), (-1, .5, .6), 'Bancheta.png', 1200)
shot('439   Frâna de mână sub tunel', (663, 665, 666, 667, 1191, 1464), (-.5, -1, .4), 'Frana_mana.png', 1000, (663, 665, 666, 667))
shot('440   Steaua de pe capac', (322, 324, 1456, 1457), (1, .3, .2), 'Stea_capac.png', 1000, (322,))
shot('441   Antena și soclul ei', (12, 1185, 1186, 1187, 1188), (.6, .2, 1), 'Antena.png', 1600, (1185, 1186, 1187, 1188))
shot('442   Oglinzile', (852, 853, 854, 856, 857, 858), (1, .2, 0), 'Oglinzi.png', 700, (852, 853, 854))
shot('443   Gura de alimentare', (78, 424, 1003, 1004), (.15, .15, -1), 'Alimentare.png', 1300, (1003,))
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V57.blend'),compress=True)
