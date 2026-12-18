import os,bpy
assert len(bpy.data.scenes)==25
bpy.context.preferences.filepaths.save_version=0
for scene in list(bpy.data.scenes)[19:]:
 scene.render.filepath=scene.render.filepath.replace('//end','//')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201_V12.blend'),compress=True)
