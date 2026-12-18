import os,bpy,json,gzip
from mathutils import Vector,Matrix
sc=bpy.data.scenes[0]
for key,vals in json.load(gzip.open('model.gz','rt')).items():
 o=next(o for o in sc.objects if o.name==key or (len(o.name.encode())>=60 and key.startswith(o.name)))
 vv=[];ff=[];ids=[];me=bpy.data.meshes.new(key)
 for j,(m,v,f) in enumerate(vals):
  mat=bpy.data.materials.get(m)
  if not mat:mat=bpy.data.materials.new(m);mat.diffuse_color=(.2,.22,.23,1)
  me.materials.append(mat);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.polygons.foreach_set('use_smooth',[True]*len(ff));me.update()
 o.data=me
def scene(name,fn,at,target,lens,objects,z):
 ss=bpy.data.scenes.new(name);ss.world=sc.world;ss.render.engine='CYCLES';ss.cycles.samples=56;ss.cycles.use_denoising=False;ss.cycles.max_bounces=4;ss.cycles.adaptive_threshold=.014
 ss.view_settings.view_transform='AgX';ss.view_settings.look='AgX - Medium High Contrast';ss.view_settings.exposure=1.48
 ss.render.resolution_x=1100;ss.render.resolution_y=660;ss.render.resolution_percentage=100
 ss.render.filepath='//'+fn+'_V10.jpg';ss.render.image_settings.file_format='JPEG';ss.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;ss.collection.objects.link(cam);ss.camera=cam
 for o in sc.objects:
  if o.name.startswith('Studio • pardoseală'):
   p=o.copy();p.location.z=z;ss.collection.objects.link(p)
  elif o.type=='LIGHT' or o.name.startswith(objects):
   if fn=='Spate' and ' · 00' in o.name:
    p=o.copy();p.parent=None;p.matrix_world=Matrix.Translation((0,-.238,0))@o.matrix_world;ss.collection.objects.link(p)
   else:ss.collection.objects.link(o)
 return ss
F='Disc și etrier frână față stânga'
a=scene('13   Frână față','Frana',(-1.11,-1.30,.541),(-1.44,-.633,.311),55,(F,),.17)
b=scene('14   Punte față','Suspensie',(-.70,.811,.784),(-1.46,-.502,.445),42,('Arc și amortizor față stânga','Fuzetă și brațe punte față stânga',F),.14)
c=scene('15   Frână spate','Spate',(1.98,-1.23,.656),(1.209,-.747,.314),46,('Disc și etrier frână spate stânga',),.166)
for ss in bpy.data.scenes:ss.render.filepath=ss.render.filepath.replace('_V9','_V10')
for txt in bpy.data.texts:
 if 'W201' in txt.name:txt.write('\nV10 • Frâne și suspensii. Scenele 13, 14, 15. Discul spate este detașat în scena 15. Dimensiuni parțiale din catalogul Brembo 201.126. Profile estimate.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V10.blend'),compress=True)
for ss in [a,c,b]:bpy.ops.render.render(write_still=True,scene=ss.name)
