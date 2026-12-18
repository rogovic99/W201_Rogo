import bpy as b, os
from mathutils import Vector
sc=b.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=22;sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.world=b.data.worlds.new("Studio")
sc.world.color=(.29,.34,.42)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x=2048;sc.render.resolution_y=1280;sc.render.resolution_percentage=100
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(-7.3,-9.6,3.39))
sc.camera=b.context.object;aim(sc.camera,(0,0,.644));sc.camera.data.lens=78
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
m=b.data.materials.new('Gri');m.diffuse_color=(.045,.055,.07,1);m.roughness=.37;m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.041,.051,.07,1);p.inputs['Roughness'].default_value=.36
b.context.object.data.materials.append(m)
m=b.data.materials['273841'];tree=m.node_tree
p=tree.nodes.get('Principled BSDF')
mix=tree.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.42
trans=tree.nodes.new('ShaderNodeBsdfTransparent')
trans.inputs[0].default_value=(.71,.83,.88,1)
tree.links.new(p.outputs[0],mix.inputs[1]);tree.links.new(trans.outputs[0],mix.inputs[2])
tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
for loc,w,h,pwr,c in [((-2,-3,6),5,2,520,(1,.96,.93)),((1.2,3,3.8),6,.85,720,(.83,.91,1)),((4,-2,2.4),2,3,230,(.87,.94,1)),((-5,1,1.9),2.6,.78,275,(1,.99,.94)),((0,-5,1.4),5,.46,110,(.92,.94,1))]:
 b.ops.object.light_add(type='AREA',location=loc);l=b.context.object;l.data.shape='RECTANGLE';l.data.size=w;l.data.size_y=h;l.data.energy=pwr;l.data.color=c;aim(l,(0,0,.6))
sc.render.filepath=os.path.abspath('W201.png')
b.ops.render.render(write_still=True)
