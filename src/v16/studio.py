import os,bpy,json,gzip
from mathutils import Vector
sc=bpy.data.scenes[0]
meta=json.load(open('parts.json',encoding='utf8'));mats=json.load(open('mats.json',encoding='utf8'));made={};byid={}
prefix='Motor OM602.911'
root=sc.objects[prefix]
def find(key):
 if sc.objects.get(key):return sc.objects[key]
 p=key.split(' · ')[0]+' · '+key.split(' · ')[1].split(' ')[0]+' '
 return next(o for o in sc.objects if o.name.startswith(p))
for key,vals in json.load(gzip.open('model.gz','rt')).items():
 prefix=key.split(' · ')[0];root=sc.objects[prefix]
 if key in meta['keys']:
  i=meta['keys'][key];o=find(key)
 else:
  i=next(int(i) for i,t in meta['names'].items() if t==key.split(' · ')[1].split(' ',1)[1])
  o=bpy.data.objects.new(key,bpy.data.meshes.new(key))
  for col in next(o for o in sc.objects if o.name.startswith(prefix+' · 00 ')).users_collection:col.objects.link(o)
  o.parent=root;o['denumire']=meta['names'][str(i)]
 byid[i]=o;o['atlas_id']=i
 vv=[];ff=[];ids=[];me=bpy.data.meshes.new(key)
 for j,(m,v,f) in enumerate(vals):
  if m not in made:
   p=mats[m];t=made[m]=bpy.data.materials.new('V16 • '+m);t.use_nodes=True
   nd=t.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=p.get('baseColorFactor',[.25,.25,.25,1])
   nd.inputs['Metallic'].default_value=p.get('metallicFactor',1)*.92;nd.inputs['Roughness'].default_value=max(.24,p.get('roughnessFactor',.4))
  me.materials.append(made[m]);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.update()
 me.set_sharp_from_angle(angle=.75);me.polygons.foreach_set('use_smooth',[True]*len(ff));o.data=me
assert len(byid)==92
def scene(name,fn,at,target,lens,selection,z):
 s=bpy.data.scenes.new(name);s.world=bpy.data.scenes['20   Cutie manuală'].world;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.027
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.44
 s.render.resolution_x=1200;s.render.resolution_y=750;s.render.resolution_percentage=100
 s.render.filepath='//'+fn+'_V16.jpg';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.collection.objects.link(cam);s.camera=cam
 floor=next(o for o in sc.objects if o.name.startswith('Studio • pardoseală')).copy();floor.location.z=z;s.collection.objects.link(floor)
 for i,o in byid.items():
  if i in selection:s.collection.objects.link(o)
 for x,y,z,power,size in [(-.68,.22,.84,77,.9),(.82,.32,.5,59,.63),(-.28,.6,-.33,17,.59),(.2,-.55,.55,62,.64)]:
  ld=bpy.data.lights.new('Softbox','AREA');ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*.47;ld.energy=power
  o=bpy.data.objects.new('Softbox',ld);s.collection.objects.link(o);o.location=Vector(target)+cam.rotation_euler.to_matrix()@Vector((x,z,y));o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return s
pick=lambda *groups:{int(i) for i,k in meta['tags'].items() if k in groups}

for group in meta['sets'].values():
 for i,n in group.items():
  if int(i) not in byid:byid[int(i)]=find(n)
def select(n):return set(map(int,meta['sets'][n]))
front=select('FranaFata')
back=select('FranaSpate')
s1=scene('43   Frână față','FranaFata',(-1.09,1.255,.615),(-1.45,.62,.307),49,front,.161)
s2=scene('44   Parcare','Parcare',(1.395,1.12,.455),(1.209,.60,.305),40,select('Parcare'),.169)
s3=scene('45   Butuc','Butuc',(-1.196,.981,.501),(-1.456,.641,.305),60,select('Butuc'),.231)
s4=scene('46   Punte față','SuspensieFata',(-.49,1.82,.964),(-1.43,.493,.472),48,select('SuspensieFata'),.134)
s5=scene('47   Punte spate','SuspensieSpate',(.466,1.664,.9),(1.197,.463,.399),46,select('SuspensieSpate'),.134)
s6=scene('48   Direcție','Directie',(-2.47,.60,1.135),(-1.286,0,.297),42,select('Directie'),.178)
s7=scene('49   Frână spate','FranaSpate',(.841,1.229,.632),(1.196,.608,.305),49,back,.165)
s8=scene('50   Rulment','Rulment',(1.59,.738,.466),(1.209,.583,.305),58,set(),.263)
for i,dy in [(1364,-.052),(1365,.015),(1366,.055)]:
 o=byid[i].copy();s8.collection.objects.link(o);o.location+=Vector((0,dy,0))
for s in (s6,s8):
 for o in s.objects:
  if o.type=='LIGHT':o.visible_glossy=False
txt=bpy.data.texts.new('V16 • Tren de rulare');txt.write('Scenele 43 până la 50 prezintă ansamblurile din dreapta și direcția. Aceleași revizii sunt aplicate pe partea opusă. Geometrie estimativă, poziție statică.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V16.blend'),compress=True)
for ss in [s2,s4,s5,s1,s6,s7,s3,s8]:bpy.ops.render.render(write_still=True,scene=ss.name)
