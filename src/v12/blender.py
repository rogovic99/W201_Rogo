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
 ss=bpy.data.scenes.new(name);ss.world=sc.world;ss.render.engine='CYCLES';ss.cycles.samples=24;ss.cycles.use_denoising=False;ss.cycles.max_bounces=4;ss.cycles.adaptive_threshold=.022
 ss.view_settings.view_transform='AgX';ss.view_settings.look='AgX - Medium High Contrast';ss.view_settings.exposure=1.1
 ss.render.resolution_x=1100;ss.render.resolution_y=660;ss.render.resolution_percentage=100
 ss.render.filepath='//'+fn+'_V12.jpg';ss.render.image_settings.file_format='JPEG';ss.render.image_settings.quality=95
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name));cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;ss.collection.objects.link(cam);ss.camera=cam
 for o in sc.objects:
  if o.name.startswith('Studio • pardoseală'):
   p=o.copy();p.location.z=z;ss.collection.objects.link(p)
  elif o.type=='LIGHT' or o.name.startswith(objects):
   if False and ' · 00' in o.name:
    p=o.copy();p.parent=None;p.matrix_world=Matrix.Translation((0,-.238,0))@o.matrix_world;ss.collection.objects.link(p)
   else:ss.collection.objects.link(o)
 return ss
T='Cutie de viteze 717.412'
G='Diferențial (ASD, SA 211)'
P='Planetară stânga'
a=scene('20   Cutie manuală','Cutie',(-1.68,1.14,.91),(-.935,0,.382),52,(T,),.192)
b=scene('21   Arbori și pinioane','Pinioane',(-.32,1.04,.826),(-.859,0,.358),52,tuple(T+' · '+str(j) for j in range(13,26)),.24)
cc=scene('22   Diferențial ASD','ASD',(.64,-.568,.656),(1.187,0,.315),52,(G,),.193)
dd=scene('23   Planetară','Planetara',(.502,-.667,.563),(1.209,-.416,.31),53,(P,),.253)
ee=scene('24   Cardan','Cardan',(-1.22,-1.7,1.14),(.115,0,.351),46,('Arbore cardanic',),.253)
ff=scene('25   Grup conic','Coroana',(.872,.455,.54),(1.156,0,.315),52,tuple(G+' · '+str(j).zfill(2) for j in range(5,12)),.208)
for txt in bpy.data.texts:
 if 'W201' in txt.name:txt.write('\nV12 • Scenele 20 până la 25. Transmisie manuală, cardan, ASD și planetare. Dantura, rapoartele și cotele sunt ilustrative. Varianta exactă de pe vehicul nu a fost verificată.')
print('UPDATED',len(seen),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V12.blend'),compress=True)
for ss in [a,b,cc,dd,ee,ff]:bpy.ops.render.render(write_still=True,scene=ss.name)
