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
   p=mats[m];t=made[m]=bpy.data.materials.new('V14 • '+m);t.use_nodes=True
   nd=t.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=p.get('baseColorFactor',[.25,.25,.25,1])
   nd.inputs['Metallic'].default_value=p.get('metallicFactor',1)*.92;nd.inputs['Roughness'].default_value=max(.24,p.get('roughnessFactor',.4))
  me.materials.append(made[m]);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.update()
 me.set_sharp_from_angle(angle=.75);me.polygons.foreach_set('use_smooth',[True]*len(ff));o.data=me
assert len(byid)==53
def scene(name,fn,at,target,lens,selection,z):
 s=bpy.data.scenes.new(name);s.world=bpy.data.scenes['20   Cutie manuală'].world;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.027
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.44
 s.render.resolution_x=1200;s.render.resolution_y=750;s.render.resolution_percentage=100
 s.render.filepath='//'+fn+'_V14.jpg';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.collection.objects.link(cam);s.camera=cam
 floor=next(o for o in sc.objects if o.name.startswith('Studio • pardoseală')).copy();floor.location.z=z;s.collection.objects.link(floor)
 for i,o in byid.items():
  if i in selection:s.collection.objects.link(o)
 for x,y,z,power,size in [(-.68,.22,.84,77,.9),(.82,.32,.5,59,.63),(-.28,.6,-.33,17,.59),(.2,-.55,.55,62,.64)]:
  ld=bpy.data.lights.new('Softbox','AREA');ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*.47;ld.energy=power
  o=bpy.data.objects.new('Softbox',ld);s.collection.objects.link(o);o.location=Vector(target)+cam.rotation_euler.to_matrix()@Vector((x,z,y));o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return s
pick=lambda *groups:{int(i) for i,k in meta['tags'].items() if k in groups}
pump=pick('pump','control')
inj=pump|pick('jet','tip','pipe')
s1=scene('32   Injecție','Injectie',(-2.04,-1.45,1.05),(-1.54,-.16,.625),49,inj,.397)
s2=scene('33   Pompă','Pompa',(-2.03,-.94,.76),(-1.603,-.19,.529),57,pump,.397)
s3=scene('34   Injector demontat','Injector',(-1.716,-.41,.84),(-1.682,-.10,.734),64,set(),.697)
from mathutils import Matrix
orient=Vector((0,-.52,1)).normalized().rotation_difference(Vector((0,0,1))).to_matrix().to_4x4()
for i,dx,l in zip(meta['jets'][0],[-64,25,53,-15,81],[100,65,64,103,83.5]):
 o=byid[i].copy();o.parent=None;s3.collection.objects.link(o)
 o.matrix_world=Matrix.Translation((-1.682+.001*dx,-.1,.697-.001*l))@orient@Matrix.Translation((1.682,.024,-.621))
s4=scene('35   Admisie','Admisie',(-2.17,-1.11,1.351),(-1.484,-.11,.63),45,{798,820}|pick('jet','tip','pipe')|pump,.397)
s4.collection.objects.link(next(o for o in sc.objects if o.name.startswith(prefix+' · 06 ')))
s5=scene('36   Elemente pompă','Elemente',(-1.98,-.84,.77),(-1.636,-.168,.505),65,pick('pump')-{810,814},.412)
for o in list(s5.objects):
 if o.get('atlas_id') in [int(i) for i,t in meta['names'].items() if t in ['Capac lateral pompă','Plăcuță pompă']]:s5.collection.objects.unlink(o)
txt=bpy.data.texts.new('V14 • Injecție');txt.write('Scenele 32 până la 36 prezintă sistemul de injecție. Scena 34 separă componentele injectorului 1 pentru inspecție. Ansamblu static cu dimensiuni estimate.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V14.blend'),compress=True)
for ss in [s3,s1,s2,s4,s5]:bpy.ops.render.render(write_still=True,scene=ss.name)
