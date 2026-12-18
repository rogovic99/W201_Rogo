import bpy,os
from mathutils import Vector
for n in ['Aluminiu turnat','Oțel pinioane','Oțel','Fontă turnată','Alamă sincron']:
 m=bpy.data.materials.get(n)
 if m:print(n,list(m.diffuse_color),[(o.name,list(o.inputs[0].default_value)[:3]) for o in m.node_tree.nodes if o.type=='BSDF_PRINCIPLED'] if m.node_tree else '',flush=True)
for ss in list(bpy.data.scenes)[19:]:
 cam=ss.camera
 center=Vector([(-.935,0,.382),(-.859,0,.358),(1.187,0,.315),(1.209,-.416,.31),(.115,0,.351),(1.156,0,.315)][int(ss.name[:2])-20])
 if ss.name[:2]=='20':
  for o in list(ss.objects):
   if ' · 09 ' in o.name:ss.collection.objects.unlink(o)
  cam.location=(-1.72,1.22,.96)
  cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 for k,(x,y,z,power,size) in enumerate([(-.66,.35,.82,35,.95),(.81,.23,.38,23,.66),(-.22,.53,-.23,9,.53)]):
  ld=bpy.data.lights.new('Softbox '+str(k),'AREA');ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*.42;ld.energy=power
  o=bpy.data.objects.new('Softbox',ld);ss.collection.objects.link(o);o.location=center+cam.rotation_euler.to_matrix()@Vector((x,z,y));o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 ss.cycles.samples=24
 ss.render.filepath='//lit'+os.path.basename(ss.render.filepath)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('lit.blend'),compress=True)
for j in [21,20,22,23,24,25]:
 ss=list(bpy.data.scenes)[j-1];bpy.ops.render.render(write_still=True,scene=ss.name)
