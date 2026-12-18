import os,bpy,json,gzip
from mathutils import Vector,Matrix
sc=bpy.data.scenes[0]
seen=set()
for key,vals in json.load(gzip.open('model.gz','rt')).items():
 o=next(o for o in sc.objects if o.name==key or (len(o.name.encode())>=60 and key.startswith(o.name)))
 vv=[];ff=[];ids=[];me=bpy.data.meshes.new(key)
 for j,(m,v,f) in enumerate(vals):
  mat=bpy.data.materials.get(m)
  if not mat:mat=bpy.data.materials.new(m);mat.diffuse_color=(.2,.22,.23,1)
  me.materials.append(mat);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.polygons.foreach_set('use_smooth',[True]*len(ff));me.update()
 assert o.name not in seen,o.name;seen.add(o.name);o.data=me
def scene(name,fn,at,target,lens,objects,z):
 ss=bpy.data.scenes.new(name);ss.world=sc.world;ss.render.engine='CYCLES';ss.cycles.samples=44;ss.cycles.use_denoising=False;ss.cycles.max_bounces=4;ss.cycles.adaptive_threshold=.014
 ss.view_settings.view_transform='AgX';ss.view_settings.look='AgX - Medium High Contrast';ss.view_settings.exposure=1.75
 ss.render.resolution_x=1100;ss.render.resolution_y=660;ss.render.resolution_percentage=100
 ss.render.filepath='//'+fn+'_V11.jpg';ss.render.image_settings.file_format='JPEG';ss.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;ss.collection.objects.link(cam);ss.camera=cam
 for o in sc.objects:
  if o.name.startswith('Studio • pardoseală'):
   p=o.copy();p.location.z=z;ss.collection.objects.link(p)
  elif o.type=='LIGHT' or o.name.startswith(objects):
   if False and ' · 00' in o.name:
    p=o.copy();p.parent=None;p.matrix_world=Matrix.Translation((0,-.238,0))@o.matrix_world;ss.collection.objects.link(p)
   else:ss.collection.objects.link(o)
 return ss
F='Fuzetă și brațe punte față stânga'
R='Brațe suspensie spate stânga'
S='Bielete și legături direcție · '
a=scene('16   Braț și fuzetă','Brat',(-2.02,.16,.805),(-1.418,-.475,.255),43,(F,),.143)
b=scene('17   Multilink','Multilink',(1.95,.28,.875),(1.2,-.471,.322),50,(R,),.14)
cc=scene('18   Direcție','Directie',(-.72,-.292,.545),(-1.29,-.393,.295),51,tuple(S+str(i).zfill(2)+' ' for i in [6,7,8,9]),.229)
dd=scene('19   Punte spate','Ansamblu',(.45,.41,.81),(1.2,-.496,.394),42,(R,'Arc și amortizor spate stânga','Disc și etrier frână spate stânga'),.14)
for txt in bpy.data.texts:
 if 'W201' in txt.name:txt.write('\nV11 • Scenele 16, 17, 18 și 19. Geometrie estimată după EPC 33/030, 35/075 și 46/120. Cotele de prindere sunt preluate din proiect.')
print('UPDATED',len(seen),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V11.blend'),compress=True)
for ss in [b,a,cc,dd]:bpy.ops.render.render(write_still=True,scene=ss.name)
