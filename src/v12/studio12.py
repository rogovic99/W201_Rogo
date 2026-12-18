import os,bpy,json
mats=json.load(open('mats.json'));made={}
for ss in list(bpy.data.scenes)[19:]:
 w=ss.world=bpy.data.worlds.new('Studio • '+ss.name);w.use_nodes=True
 bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.42,.45,.51,1);bg.inputs[1].default_value=.65
 for o in ss.objects:
  if o.type!='MESH' or o.name.startswith('Studio'):continue
  for k,m in enumerate(o.data.materials):
   if not m or m.name not in mats:continue
   if m.name not in made:
    p=mats[m.name];t=made[m.name]=bpy.data.materials.new('V12 • '+m.name);t.use_nodes=True
    nd=t.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=p.get('baseColorFactor',[.25,.25,.25,1])
    nd.inputs['Metallic'].default_value=p.get('metallicFactor',1)*.87;nd.inputs['Roughness'].default_value=p.get('roughnessFactor',.4)
   o.data.materials[k]=made[m.name]
 ss.render.filepath='//'+os.path.basename(ss.render.filepath)[3:];ss.cycles.samples=20;ss.view_settings.exposure=.77
print(list(made),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V12.blend'),compress=True)
for j in [21,20,22,23,24,25]:
 ss=list(bpy.data.scenes)[j-1];bpy.ops.render.render(write_still=True,scene=ss.name)
