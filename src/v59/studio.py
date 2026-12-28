"""Actualizează scena Blender V58 cu piesele V59 și adaugă scenele de control 454–505.

blender -b src/v58/generated/W201_V58.blend --disable-autoexec --python-exit-code 1 -P src/v59/studio.py [-- --fara-randari]
"""
import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V58.blend'
data = np.load(out/'piese.npz')
ids = sorted({int(k.split('_')[0]) for k in data.files if k.endswith('_name')})
scene = bpy.data.scenes[0]
with (out/'Geometrie_V59.csv').open(encoding='utf-8-sig') as file:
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
    assert False, name                                          # V59 nu adaugă poziții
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

# Piesele scoase ies din toate scenele fișierului.
sys.path.insert(0, str(out.parent))
from base import Atlas, BASE
from scoase import IDS as GONE
v58 = Atlas(BASE/'W201_V58.html')
for i in GONE:
    bpy.data.objects.remove(object_for(i, v58.g['nodes'][i]['name']), do_unlink=True)
del v58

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


# Direcțiile urmează fotografiile din docs/V59.md; coordonatele sunt cele din atlas, în milimetri.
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
LINER, WHEELHOUSE = (563, 564), (563, 564, 64, 65, 66, 67, 68, 42, 43, 44, 77)
shot('454   Căptușeala din stânga, dinspre tablă', LINER, (0, .7, -.7), 'Carenaj_tabla.png', 1000)
shot('455   Căptușeala din stânga, dinspre roată', LINER, (-.6, -.35, .5), 'Carenaj_roata.png', 1200)
shot('456   Pasajul roții din stânga', WHEELHOUSE, (-.15, -.25, 1), 'Pasaj_stanga.png', 1000, (563,))
shot('457   Căptușeala din dreapta', (558, 559), (-.6, -.35, -.5), 'Carenaj_dreapta.png', 1200)
shot('458   Suportul arcului', (67,), (0, .75, -.7), 'Suport_arc.png', 1200)
shot('459   Suportul arcului montat', (67, 68, 42, 43, 1474), (.3, .35, .8), 'Suport_arc_montat.png', 1200, (67,))
UNDER = (1191, 20, 21, 22, 23, 24, 25, 26, 27, 1146, 1147, 1142, 1141, 1236, 663, 664, 667)
FRONT = (1120, 1122, 1123, 1124, 1125, 1173, 426, 427, 68, 73, 971, 973, 974, 1170, 1171, 1101)
shot('460   Tunelul, cu ce stă pe el', (1191, 771, 773, 1464, 486, 488, 660, 1041, 1042, 1043), (-.7, .6, .5), 'Tunel.png', 1000)
shot('461   Cardanul și toba centrală, de dedesubt', UNDER, (-.4, -.8, .4), 'Cardan_toba.png', 900)
shot('462   Armătura barei din față, dinspre motor', (1120, 1122, 1123, 1124, 1125, 149, 150), (1, .35, .1), 'Bara_fata.png', 800)
shot('463   Claxoanele pe montant', FRONT, (-.8, .35, -.45), 'Claxoane.png', 1100, (426, 1173))
shot('464   Clemele radiatorului', (971, 973, 974, 1170, 1101, 94), (-.35, 1, 0), 'Radiator_cleme.png', 800, (971,))
shot('465   Partea din față, fără bară', FRONT, (-.8, .35, .45), 'Fata_structura.png', 1000, (1120, 1170))
HOLD = (1176, 1181, 1182, 429, 430, 431, 433)
shot('466   Traversa bordului', (1176, 1177, 1178, 1179, 1180), (1, .35, .1), 'Traversa_bord.png', 700)
shot('467   Prinderea coloanei pe traversă', HOLD, (.6, .6, .5), 'Coloana_prindere.png', 1200, (1181,))
shot('468   Suportul coloanei, dinspre volan', (1181,), (.75, -.35, .1), 'Suport_coloana.png', 1300)
shot('469   Prinderea coloanei, din stânga', HOLD, (-.35, .3, .9), 'Coloana_stanga.png', 1200, (1181,))
shot('470   Traversa cu vecinii ei', (*HOLD, 1177, 1178, 1179, 1180, 270, 363, 449, 450, 451), (.8, .5, .1), 'Traversa_vecini.png', 800, (1176,))
LINING = (550, 551)
shot('471   Căptușeala din stânga a portbagajului', LINING, (.15, .5, -1), 'Portbagaj_capitonaj.png', 1200)
shot('472   Buzunarul lateral, de sus', LINING, (.1, 2, -1), 'Portbagaj_buzunar.png', 1200)
shot('473   Portbagajul, fără capac', (549, 550, 551, 552, 553, 555, 556, 97, 100, 98, 101, 1093), (.75, 1, 0), 'Portbagaj.png', 1000, (549, 550, 552))
shot('474   Colțul din stânga spate', (549, 550, 551, 555, 97, 98, 1093, 1114, 275), (-.12, .8, -1), 'Portbagaj_colt.png', 1200, (550,))
shot('475   Lampa în capacul portbagajului', (324, 99, 554, 279, 1223), (-.55, -.8, .1), 'Lampa_capac.png', 1000, (554, 99))
shot('476   Lampa portbagajului, din spate', (554, 279), (1, .1, -.4), 'Lampa_spate.png', 1000, (554,))
FLOOR = (1114, 507, 508, 509, 510, 511)
shot('477   Podeaua portbagajului, fără roată', (*FLOOR, 550, 551, 552, 553), (.55, 1, 0), 'Podea_portbagaj.png', 1000, (507, 550, 552))
shot('478   Podeaua, cu roata de rezervă', (*FLOOR, 1013, 1014, 1015, 550, 551, 552, 553), (.55, 1, 0), 'Podea_roata.png', 1000, (507, 550, 552))
shot('479   Platforma din stânga', (1114, 507, 508, 550, 551), (.1, .9, -.6), 'Podea_platforma.png', 1100, (550, 551))
shot('480   Cricul', (507, 508), (.3, 1, -.3), 'Cric.png', 1000)
shot('481   Triunghiul pe capacul portbagajului', (324, 512, 513, 554, 99, 103, 1421, 1422), (.15, -1, 0), 'Triunghi_capac.png', 1000)
shot('482   Clema triunghiului', (513, 512), (.35, -1, -.2), 'Triunghi_clema.png', 1000, (513,))
MOUNT = (1116, 1117)
shot('483   Suporții motorului și scutul termic', MOUNT, (-.25, .35, -1), 'Suport_motor.png', 1000)
shot('484   Suporții motorului, de dedesubt', MOUNT, (-.4, -.9, -.4), 'Suport_motor_jos.png', 1000)
shot('485   Suportul din stânga, pe bloc', (*MOUNT, 793, 794, 1271, 613, 1164), (.4, .3, .8), 'Suport_motor_bloc.png', 1000, MOUNT)
shot('486   Suportul din dreapta, pe bloc', (*MOUNT, 793, 794, 1271, 1164, 290), (-.3, .3, -.9), 'Suport_motor_dreapta.png', 1000, MOUNT)
shot('487   Masa unității ABS', (1197, 1192, 64, 65), (-.3, .8, -.8), 'Masa_ABS.png', 1000, (1197,))
AIR = (658, 820, 653, 655)
shot('488   Suporții filtrului de aer', (658,), (.3, .35, -1), 'Suport_filtru.png', 1000)
shot('489   Suporții sub galeria de admisie', AIR, (-.2, -.55, -1), 'Suport_filtru_montat.png', 1000, (658,))
shot('490   Pasajul din stânga, partea din față', (64, 65), (-.2, .5, -1), 'Pasaj_fata.png', 1000, (64,))
STEER = (170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 385, 386, 1405, 1406)
shot('491   Levierele și barele direcției, de dedesubt', STEER, (-.12, -1, 0), 'Directie_jos.png', 700)
shot('492   Direcția cu puntea față, de dedesubt', (*STEER, 1164, 1165, 1166, 153, 155, 156, 793, 794, 515, 613), (-.2, -1, 0), 'Directie_punte.png', 500, STEER)
shot('493   Baia de ulei și bara centrală', (794, 1271, 1448, 1449, 170, 171), (-.25, -.35, 1), 'Baie_bara.png', 800, (794,))
BELT = (808, 809, 1343, 1344, 801)
shot('494   Cureaua și întinzătorul, din față', BELT, (-1, .02, 0), 'Curea_fata.png', 1000)
shot('495   Întinzătorul, din față', (809, 1343, 1344), (-1, 0, 0), 'Intinzator_fata.png', 1200)
shot('496   Întinzătorul, dintr-o parte', (809, 1343, 1344), (-.7, .35, .7), 'Intinzator.png', 1200)
shot('497   Brațul și rola, din spate', (809,), (.8, .3, -.5), 'Intinzator_spate.png', 1200)
shot('498   Axul cu came și supapele', (1272, 1298, *range(1276, 1296)), (-.45, .3, 1), 'Came.png', 900)
shot('499   Cilindrul 1, din față', (1272, 1276, 1277, 1278, 1279, 1298), (-1, .1, .35), 'Came_fata.png', 1100, (1272, 1276, 1278))
shot('500   Spatele capacului de roată', (330, 331, 332), (.12, .1, -1), 'Capac_spate.png', 1000)
shot('501   Spatele capacului, de aproape', (330, 331, 332), (.5, .75, -.9), 'Capac_cleme.png', 1000)
shot('502   Capacul pe jantă, din față', (330, 331, 332, 725, 727, 14), (-.25, .2, 1), 'Capac_fata.png', 1000)
shot('503   Janta, din față', (725,), (-.12, .22, 1), 'Janta_fata.png', 1000)
shot('504   Janta, din spate', (725,), (.1, .22, -1), 'Janta_spate.png', 1000)
shot('505   Janta, din profil', (725,), (.12, 1, .12), 'Janta_profil.png', 1000)
if not only:                                    # o randare parțială nu rescrie scena
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V59.blend'),compress=True)
