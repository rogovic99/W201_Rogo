"""Actualizează obiectele existente din copia Blender V16 și adaugă două scene."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

out = Path(__file__).resolve().parent/'generated'
assert Path(bpy.data.filepath).name == 'W201_V16.blend'
objects = []
for name, meshes in json.loads((out/'panouri.json').read_text()).items():
    if name.startswith('Înveliș prag'):
        obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
        obj.data.materials.append(bpy.data.materials['Bandouri și bare'])
        obj['atlas_id'] = 1407 if name.endswith('dreapta') else 1408
        obj['grupa'] = 'Caroserie'
        for collection in bpy.data.objects['Bandou ușă față '+name.split()[-1]].users_collection:
            collection.objects.link(obj)
    else:
        obj = bpy.data.objects[name]
    assert [m.name for m in obj.data.materials] == ['Bandouri și bare', 'Cauciuc profil', 'Crom satinat'][:len(meshes)]
    vertices, faces, slots = [], [], []
    for index, (v, f) in enumerate(meshes):
        offset = len(vertices)
        vertices.extend((x, -z, y) for x, y, z in v)
        faces.extend(tuple(k+offset for k in face) for face in f)
        slots.extend([index]*len(f))
    mesh = bpy.data.meshes.new(name)
    for material in obj.data.materials:
        mesh.materials.append(material)
    mesh.from_pydata(vertices, [], faces)
    mesh.polygons.foreach_set('material_index', slots)
    mesh.update()
    mesh.set_sharp_from_angle(angle=.75)
    mesh.polygons.foreach_set('use_smooth', [True]*len(faces))
    obj.data = mesh
    objects.append(obj)


def render(name, selection, target, offset, width, filename):
    scene = bpy.data.scenes.new(name)
    scene.world = bpy.data.scenes['20   Cutie manuală'].world
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 500 if len(selection)>1 else 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(out/filename)
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = width
    cam.location = Vector(target)+Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    for obj in selection:
        scene.collection.objects.link(obj)
    for dz, power in [(1.2, 95), (-.7, 45)]:
        light = bpy.data.lights.new('Softbox', 'AREA')
        light.shape = 'RECTANGLE'
        light.size, light.size_y, light.energy = 3, .6, power
        obj = bpy.data.objects.new('Softbox', light)
        scene.collection.objects.link(obj)
        obj.location = Vector(target)+Vector((0, 1.5 if offset[1]>0 else -1.5, dz))
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.render.render(scene=scene.name, write_still=True)
    scene.render.filepath = '//'+filename


render('51   Bandouri stânga', [o for o in objects if o.name.endswith('stânga')],
       (.49,-.82,.35), (0,-3,.22), 3.55, 'Bandouri.png')
render('52   Bandou ușă față', [bpy.data.objects['Bandou ușă față stânga']],
       (-.32,-.82,.39), (-1.25,-2,.5), 1.18, 'Usa.png')
render('53   Înveliș prag', [bpy.data.objects['Înveliș prag stânga']],
       (.01,-.81,.20), (-1.8,-2,1.15), 1.55, 'Prag.png')
render('54   Rosturi dreapta', [o for o in objects if o.name.endswith('dreapta')],
       (.19,.82,.35), (0,3,-.25), 1.48, 'Rosturi.png')
mounted = [o for o in bpy.data.scenes[0].objects if o.type=='MESH' and not o.name.startswith('Studio')]
render('55   Panouri montate', mounted, (0,-.8,.66), (-.35,-4,.09), 4.9, 'Montaj.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V17.blend'), compress=True)
