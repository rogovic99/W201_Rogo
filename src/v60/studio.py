"""Actualizează scena Blender V59 cu piesele V60 și adaugă scenele de control 506–522.

blender -b src/v59/generated/W201_V59.blend --disable-autoexec --python-exit-code 1 -P src/v60/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V59.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V60.csv').open(encoding='utf-8-sig') as file:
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
    assert i >= 1501, name                                      # pozițiile adăugate în V60
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    home = object_for(147, str(data['147_name']))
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
    order = sorted(k for k in rows if rows[k][2] == row).index(i)      # ID-urile unui ansamblu nu sunt mereu consecutive
    found = [o for o in scene.objects if o.type == 'MESH' and (o.name == row or o.name.startswith(f'{row} · {order:02} '))]
    assert len(found) == 1, (i, row, [o.name for o in found])
    return found[0]


# Direcțiile urmează fotografiile din docs/V60.md; coordonatele sunt cele din atlas, în milimetri.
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
FUEL = (1501, 1502, 1503, 1504, 1505, 468, 670)
shot('506   Termostatul de motorină', (1501, 1502, 1503), (-.5, .45, .8), 'Termostat.png', 1100)
shot('507   Termostatul, dinspre racorduri', (1501, 1502), (.2, 1, .35), 'Termostat_sus.png', 1000)
shot('508   Circuitul de motorină, pe bloc', (*FUEL, 793, 797, 800, 1328), (-.45, .25, .9), 'Termostat_montat.png', 1000, FUEL)
shot('509   Schimbătorul de căldură', (1505, 670, 797, 819), (.35, .5, .9), 'Schimbator.png', 1000, (1505,))
shot('510   Garniturile capotei', (1507, 1508, 1509, 65, 64, 70, 69, 1101, 621, 637), (-.6, .9, .35), 'Capota_garnituri.png', 1000, (1507, 1508))
shot('511   Garnitura de deasupra farului', (1507,), (-.6, 1, .2), 'Garnitura_far.png', 700)
shot('512   Panourile de sub faruri', (147, 1511), (.75, .3, .6), 'Panou_far.png', 700)
shot('513   Garnitura dintre pasaj și far', (1512, 64, 637, 427), (-.6, .4, -.8), 'Garnitura_pasaj.png', 1100, (1512,))
shot('514   Foliile din ușile din stânga', (1514, 1516, 1201, 1203), (.05, .05, -1), 'Folii_usi.png', 700, (1514, 1516))
shot('515   Plăcile amortizoare', (1518, 1200, 1202), (0, 0, 1), 'Amortizoare.png', 600, (1518,))
shot('516   Burduful ușii din față', (1520, 757, 112), (.5, .3, 1), 'Burduf_fata.png', 1200, (1520,))
shot('517   Burduful ușii din spate', (1521, 769, 308), (.4, .3, 1), 'Burduf_spate.png', 1200, (1521,))
shot('518   Cablul lunetei', (1523, 1524, 740, 1108), (-.6, .15, -1), 'Cablu_luneta.png', 1300, (1523,))
TRIM = (1526, 1527, 1528, 1529, 1530)
shot('519   Ornamentul de sub parbriz', (*TRIM, 342, 834, 912), (-.8, .9, .3), 'Ornament_parbriz.png', 700, (1526, 1527))
shot('520   Capacele șinelor de centură', (1532, 407, 415, 771), (.5, .8, .6), 'Capace_sina.png', 900, (1532, 407))
shot('521   Cheia', (1534,), (.2, .25, 1), 'Cheie.png', 800)
shot('522   Cutiile de rezervă', (1535, 1536), (.8, .6, .35), 'Cutii_rezerva.png', 900)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V60.blend'),compress=True)
