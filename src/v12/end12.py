import os,bpy
for ss in list(bpy.data.scenes)[19:]:
 for o in list(ss.objects):
  if o.type=='LIGHT' and not o.name.startswith('Softbox'):ss.collection.objects.unlink(o)
  elif o.type=='LIGHT':o.data.energy*=2.6
 ss.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
 ss.cycles.samples=30;ss.view_settings.exposure=-.25
 ss.render.filepath='//end'+os.path.basename(ss.render.filepath)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('end.blend'),compress=True)
for j in [21,20,22,23,24,25]:
 ss=list(bpy.data.scenes)[j-1];bpy.ops.render.render(write_still=True,scene=ss.name)
