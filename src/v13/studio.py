import os,bpy,json,gzip
from mathutils import Vector
sc=bpy.data.scenes[0]
meta=json.load(open('parts.json',encoding='utf8'));mats=json.load(open('mats.json',encoding='utf8'));made={};byid={}
prefix='Motor OM602.911'
root=sc.objects[prefix]
for key,vals in json.load(gzip.open('model.gz','rt')).items():
 ix=int(key.split(' · ')[1].split(' ')[0]);i=793+ix if ix<36 else 1238+ix-36
 if ix<36:o=next(o for o in sc.objects if o.name==key or (len(o.name.encode())>=60 and key.startswith(o.name)))
 else:
  o=bpy.data.objects.new(key,bpy.data.meshes.new(key))
  for col in sc.objects[prefix+' · 00 Bloc motor'].users_collection:col.objects.link(o)
  o.parent=root;o['denumire']=meta['names'][str(i)]
 byid[i]=o;o['atlas_id']=i
 vv=[];ff=[];ids=[];me=bpy.data.meshes.new(key)
 for j,(m,v,f) in enumerate(vals):
  if m not in made:
   p=mats[m];t=made[m]=bpy.data.materials.new('V13 • '+m);t.use_nodes=True
   nd=t.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=p.get('baseColorFactor',[.25,.25,.25,1])
   nd.inputs['Metallic'].default_value=p.get('metallicFactor',1)*.92;nd.inputs['Roughness'].default_value=max(.24,p.get('roughnessFactor',.4))
  me.materials.append(made[m]);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.update()
 me.set_sharp_from_angle(angle=.75);me.polygons.foreach_set('use_smooth',[True]*len(ff));o.data=me
assert len(byid)==69
def scene(name,fn,at,target,lens,selection,z):
 s=bpy.data.scenes.new(name);s.world=bpy.data.scenes['20   Cutie manuală'].world;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.027
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.44
 s.render.resolution_x=1200;s.render.resolution_y=750;s.render.resolution_percentage=100
 s.render.filepath='//'+fn+'_V13.jpg';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.collection.objects.link(cam);s.camera=cam
 floor=next(o for o in sc.objects if o.name.startswith('Studio • pardoseală')).copy();floor.location.z=z;s.collection.objects.link(floor)
 for i,o in byid.items():
  if i in selection:s.collection.objects.link(o)
 for x,y,z,power,size in [(-.68,.22,.84,77,.9),(.82,.32,.5,59,.63),(-.28,.6,-.33,17,.59),(.2,-.55,.55,62,.64)]:
  ld=bpy.data.lights.new('Softbox','AREA');ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*.47;ld.energy=power
  o=bpy.data.objects.new('Softbox',ld);s.collection.objects.link(o);o.location=Vector(target)+cam.rotation_euler.to_matrix()@Vector((x,z,y));o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return s
pick=lambda *groups:{int(i) for i,k in meta['tags'].items() if k in groups}
bottom=pick('crank','piston','rod')-{1239,1240}
a=scene('26   Ansamblu mobil','Mecanism',(-2.01,-1.06,.88),(-1.51,0,.465),55,bottom,.30)
b=scene('27   Bloc motor','Bloc',(-2.22,-.95,1.34),(-1.49,0,.45),45,{793,794,795,1271,1239,1240},.16)
c=scene('28   Distribuție și supape','Distributie',(-2.41,.94,.991),(-1.53,-.045,.535),45,bottom|pick('head','chain')-{801,1274},.297)
d=scene('29   Chiulasă','Chiulasa',(-2.08,-.864,1.17),(-1.485,0,.686),54,pick('head')|{797,796},.615)
e=scene('30   Piston și bielă','Piston',(-1.999,-.495,.658),(-1.681,0,.505),44,set(range(1241,1247)),.38)
f=scene('31   Baie ulei','Baie',(-2.07,.75,1.03),(-1.486,0,.246),54,{794,795,1271},.16)
txt=bpy.data.texts.new('V13 • OM602.911');txt.write('Scenele 26 până la 31 izolează mecanismul motor, blocul, distribuția, chiulasa, pistonul și baia de ulei. Geometrie ilustrativă, poziție statică. Alezaj 87 mm, cursă 84 mm, fazare 1 2 4 5 3. Restul cotelor sunt documentate separat.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V13.blend'),compress=True)
for ss in [a,c,b,d,e,f]:bpy.ops.render.render(write_still=True,scene=ss.name)
