import os,bpy,json,gzip
from mathutils import Vector
sc=bpy.data.scenes[0]
meta=json.load(open('parts.json',encoding='utf8'));mats=json.load(open('mats.json',encoding='utf8'));made={};byid={}
prefix='Motor OM602.911'
root=sc.objects[prefix]
for key,vals in json.load(gzip.open('model.gz','rt')).items():
 prefix=key.split(' · ')[0];root=sc.objects[prefix]
 if key in meta['keys']:
  i=meta['keys'][key];o=next(o for o in sc.objects if o.name==key or (len(o.name.encode())>=60 and key.startswith(o.name)))
 else:
  i=next(int(i) for i,t in meta['names'].items() if t==key.split(' · ')[1].split(' ',1)[1])
  o=bpy.data.objects.new(key,bpy.data.meshes.new(key))
  for col in next(o for o in sc.objects if o.name.startswith(prefix+' · 00 ')).users_collection:col.objects.link(o)
  o.parent=root;o['denumire']=meta['names'][str(i)]
 byid[i]=o;o['atlas_id']=i
 vv=[];ff=[];ids=[];me=bpy.data.meshes.new(key)
 for j,(m,v,f) in enumerate(vals):
  if m not in made:
   p=mats[m];t=made[m]=bpy.data.materials.new('V15 • '+m);t.use_nodes=True
   nd=t.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=p.get('baseColorFactor',[.25,.25,.25,1])
   nd.inputs['Metallic'].default_value=p.get('metallicFactor',1)*.92;nd.inputs['Roughness'].default_value=max(.24,p.get('roughnessFactor',.4))
  me.materials.append(made[m]);q=len(vv)
  ff.extend([[a+q,b+q,c+q]for a,b,c in f]);vv.extend([(x,-z,y)for x,y,z in v]);ids.extend([j]*len(f))
 me.from_pydata(vv,[],ff);me.polygons.foreach_set('material_index',ids);me.update()
 me.set_sharp_from_angle(angle=.75);me.polygons.foreach_set('use_smooth',[True]*len(ff));o.data=me
assert len(byid)==33
def scene(name,fn,at,target,lens,selection,z):
 s=bpy.data.scenes.new(name);s.world=bpy.data.scenes['20   Cutie manuală'].world;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.027
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.44
 s.render.resolution_x=1200;s.render.resolution_y=750;s.render.resolution_percentage=100
 s.render.filepath='//'+fn+'_V15.jpg';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.collection.objects.link(cam);s.camera=cam
 floor=next(o for o in sc.objects if o.name.startswith('Studio • pardoseală')).copy();floor.location.z=z;s.collection.objects.link(floor)
 for i,o in byid.items():
  if i in selection:s.collection.objects.link(o)
 for x,y,z,power,size in [(-.68,.22,.84,77,.9),(.82,.32,.5,59,.63),(-.28,.6,-.33,17,.59),(.2,-.55,.55,62,.64)]:
  ld=bpy.data.lights.new('Softbox','AREA');ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*.47;ld.energy=power
  o=bpy.data.objects.new('Softbox',ld);s.collection.objects.link(o);o.location=Vector(target)+cam.rotation_euler.to_matrix()@Vector((x,z,y));o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return s
pick=lambda *groups:{int(i) for i,k in meta['tags'].items() if k in groups}
acc=pick('belt','water','servo','alt')
s1=scene('37   Accesorii','Accesorii',(-3.14,-.38,.954),(-1.78,-.02,.512),53,acc,.28)
s2=scene('38   Alternator','Alternator',(-2.154,.44,.705),(-1.75,.225,.502),51,pick('alt')-{827},.409)
s3=scene('39   Ventilator','Ventilator',(-2.76,.39,.825),(-1.866,0,.585),47,pick('fan','water'),.379)
s4=scene('40   Servodirecție','Servo',(-2.157,-.57,.745),(-1.791,-.26,.62),37,pick('servo'),.505)
s5=scene('41   Radiator','Radiator',(-3.23,.599,1.103),(-1.93,0,.53),50,pick('rad'),.28)
s6=scene('42   Rotor și stator','Rotor',(-2.11,.47,.674),(-1.752,.225,.497),59,{1350,1351,1352,1353},.425)
txt=bpy.data.texts.new('V15 • Accesorii');txt.write('Scenele 37 până la 42 izolează accesoriile, alternatorul, ventilatorul, pompa de servodirecție, radiatorul și rotorul. Configurație statică fără climatizare. Centre estimate.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V15.blend'),compress=True)
for ss in [s1,s2,s3,s4,s5,s6]:bpy.ops.render.render(write_still=True,scene=ss.name)
