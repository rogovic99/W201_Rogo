"""Actualizează obiectele existente din copia Blender V16 și adaugă scene de control."""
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
    elif name.startswith('Aripă față'):
        # Prelungirea aripii sub semnalizare se unește cu aripa, fără să se refacă restul obiectului.
        obj = bpy.data.objects[name]
        (v, f, n, rgba), = meshes
        lip = bpy.data.meshes.new(name+' • buză')
        lip.from_pydata([(x, -z, y) for x, y, z in v], [], f)
        lip.materials.append(obj.data.materials[0])
        assert obj.data.materials[0].name == 'Vopsea 355'
        lip.polygons.foreach_set('use_smooth', [True]*len(f))
        lip.normals_split_custom_set_from_vertices([Vector((x, -z, y)).normalized() for x, y, z in n])
        colors = lip.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
        colors.data.foreach_set('color', [k for loop in lip.loops for k in rgba[loop.vertex_index]])
        part = bpy.data.objects.new(lip.name, lip)
        for collection in obj.users_collection:
            collection.objects.link(part)
        count = len(obj.data.polygons)
        with bpy.context.temp_override(active_object=obj, object=obj, selected_editable_objects=[obj, part],
                                       selected_objects=[obj, part]):
            bpy.ops.object.join()
        assert len(obj.data.polygons) == count+len(f)
        continue
    elif name.startswith('Far '):
        # Garnitura inferioară a farului, tăiată la rost: aceleași materiale, normale și culori.
        obj = bpy.data.objects[name]
        (v, f, n, rgba), = meshes
        mesh = bpy.data.meshes.new(name)
        for material in obj.data.materials:
            mesh.materials.append(material)
        mesh.from_pydata([(x, -z, y) for x, y, z in v], [], f)
        mesh.polygons.foreach_set('use_smooth', [True]*len(f))
        mesh.normals_split_custom_set_from_vertices([Vector((x, -z, y)).normalized() for x, y, z in n])
        colors = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
        colors.data.foreach_set('color', [k for loop in mesh.loops for k in rgba[loop.vertex_index]])
        mesh.color_attributes.active_color = colors
        obj.data = mesh
        continue
    else:
        obj = bpy.data.objects[name]
    materials = list(obj.data.materials)
    if name.startswith('Bară față · 01'):
        # Garnitura bară–aripă este de cauciuc negru.
        materials = [bpy.data.materials['Cauciuc']]
    elif name.startswith('Bară față · 02'):
        # Ornamentul de sub faruri are vopseaua caroseriei, ca aripa.
        materials = [bpy.data.materials['Vopsea 355']]
    elif name.startswith('Structură față · 00'):
        # Sloturile V16 rămân în ordine. Primul, buza de colț, nu mai are fețe.
        assert [m.name for m in materials] == ['Bandouri și bare', 'Căptușeală aripă', 'Vopsea 355']
    elif name.startswith('Bară '):
        materials = [bpy.data.materials['Bandouri și bare']]
        if len(meshes) == 4:
            black = obj.data.materials[0]
            materials.extend([black, obj.data.materials[1], black])
    else:
        assert [m.name for m in obj.data.materials] == ['Bandouri și bare', 'Cauciuc profil', 'Crom satinat'][:len(meshes)]
    vertices, faces, slots = [], [], []
    normals = []
    for index, data in enumerate(meshes):
        v,f = data[:2]
        if len(data)==3:
            normals.extend(Vector((x,-z,y)).normalized() for x,y,z in data[2])
        offset = len(vertices)
        vertices.extend((x, -z, y) for x, y, z in v)
        faces.extend(tuple(k+offset for k in face) for face in f)
        slots.extend([index]*len(f))
    mesh = bpy.data.meshes.new(name)
    for material in materials:
        mesh.materials.append(material)
    mesh.from_pydata(vertices, [], faces)
    mesh.polygons.foreach_set('material_index', slots)
    mesh.update()
    mesh.set_sharp_from_angle(angle=.75)
    mesh.polygons.foreach_set('use_smooth', [True]*len(faces))
    if normals:
        mesh.normals_split_custom_set_from_vertices(normals)
    # Materialele moștenite multiplică nuanța cu atributul de culoare.
    colors = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
    colors.data.foreach_set('color', [1.0]*4*len(mesh.loops))
    mesh.color_attributes.active_color = colors
    obj.data = mesh
    if not name.startswith(('Bară ', 'Structură ')):
        objects.append(obj)


def render(name, selection, target, offset, width, filename):
    scene = bpy.data.scenes.new(name)
    scene.world = bpy.data.scenes['20   Cutie manuală'].world
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 700 if int(name[:2])>=58 or len(selection)==1 or name.startswith(('56','57')) else 500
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
        if offset[0] > 3:
            obj.location = Vector(target)+Vector((1.5, 0, dz))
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
render('56   Bară spate montată', mounted, (2.12,0,.56), (4,-1.35,.61), 2.12, 'Spate.png')
render('57   Bară spate izolată', [o for o in mounted if o.name.startswith('Bară spate ·')],
       (2.1,0,.41), (4,0,.62), 1.77, 'Bara.png')
render('58   Racord bară stânga', mounted, (1.89,-.75,.42), (.92,-3,-.25), 1.06, 'Racord.png')
render('59   Profil bară dreapta', mounted, (1.85,.75,.42), (0,3,0), 1.12, 'Profil.png')
render('60   Bandă față', mounted, (-1.92,-.80,.435), (-1.7,-3,.56), .90, 'Fata.png')
render('61   Profil față', mounted, (-1.99,.80,.412), (0,3,0), .91, 'FataDreapta.png')
render('64   Sub far stânga', mounted, (-1.94,-.72,.555), (-1.5,-1.6,.5), .62, 'SubFar.png')
render('65   Colț față jos', mounted, (-2.0,-.70,.56), (-1.6,-.25,-.12), .42, 'ColtFata.png')
render('66   Colț de dedesubt', mounted, (-1.93,-.72,.55), (-1.2,-.6,-.75), .5, 'ColtJos.png')
render('62   Pasaj spate dreapta', mounted, (1.55,.81,.457), (-3,1.3,1.13), .74, 'Pasaj.png')
render('63   Pasaj spate stânga', mounted, (1.54,-.81,.425), (-1.6,-2,.62), .84, 'PasajStanga.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'W201_V17.blend'), compress=True)
