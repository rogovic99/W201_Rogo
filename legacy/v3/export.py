import struct,gzip
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
data=bytearray()
pack=struct.Struct('<hhhbbbBBBHBB').pack
types=[paint,glass,chrome,alloy,metal,trim,red,amber]
chunks={}
for ob,k,c in objs:
 me=ob.evaluated_get(dg).data;me.calc_loop_triangles()
 verts,faces,cols,smooth=chunks.setdefault(k,([],[],[],[]))
 offset=len(verts);verts.extend([shape(k,v.co) for v in me.vertices])
 idx=list(parts).index(k);rgb=bytes.fromhex(c);m=1+types.index(c) if c in types else 0
 for f in me.polygons:
  faces.append([i+offset for i in f.vertices]);cols.append(c);smooth.append(f.use_smooth)
for ob,k,c in objs:b.data.objects.remove(ob,do_unlink=True)
def envelope(key):
 return 'oglindă' not in key.lower()
V=[v for k,chunk in chunks.items() if envelope(k) for v in chunk[0]]
front=min(v[0] for v in V);rear=max(v[0] for v in V);wide=max(abs(v[1]) for v in V);high=max(v[2] for v in V)
print('BASE',front,rear,wide,high)
def final(k,v):
 x,y,z=v
 if x<-2.165:x+=(-2.224-front)*(x+2.165)/(front+2.165)
 if x>2.161:x+=(2.224-rear)*(x-2.161)/(rear-2.161)
 if parts[k][0]!='Roți':y=math.copysign(abs(y) if abs(y)<.798 else .798+(abs(y)-.798)*.047/(wide-.798),y) if envelope(k) else y
 if not envelope(k) and abs(y)>.788:
  y=math.copysign(.788+(abs(y)-.788)*(.1525/.155488 if y<0 else .1225/.12728),y)
 if z>.924:z+=(1.375-high)*(z-.924)/(high-.924)
 return (x,y,z)
for k,(v,f,cols,sm) in chunks.items():
 v=[final(k,p) for p in v]
 me=b.data.meshes.new(k);me.from_pydata(v,[],f);me.update()
 ob=b.data.objects.new(k,me);b.data.collections[parts[k][0]].objects.link(ob)
 colors=list(dict.fromkeys(cols))
 for c in colors:me.materials.append(mats[c])
 for face,c,s in zip(me.polygons,cols,sm):face.material_index=colors.index(c);face.use_smooth=s
 ob['deplasare']=parts[k][2]
 ob['grupa']=parts[k][0]
 me.update();me.calc_loop_triangles()
 idx=list(parts).index(k)
 for tri in me.loop_triangles:
  c=colors[tri.material_index];rgb=bytes.fromhex(c);m=1+types.index(c) if c in types else 0
  for i in tri.vertices:
   v=me.vertices[i];n=v.normal if tri.use_smooth else tri.normal
   data+=pack(*(round(a*10000) for a in v.co),*(round(a*127) for a in n),*rgb,idx,m,0)
for c,m in mats.items():
 m.metallic=.87 if c in [chrome,metal,alloy] else .38 if c==paint else .04
 m.roughness=.16 if c in [chrome,paint,glass] else .39
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  region=area.spaces.active.region_3d
  region.view_distance=6;region.view_location=(0,0,.65);region.view_rotation=Vector((2.8,3.9,-1.4)).to_track_quat('-Z','Y')
  area.spaces.active.shading.color_type='MATERIAL'
  area.spaces.active.overlay.show_overlays=False
b.context.preferences.filepaths.save_version=0
for ob in sc.objects:
 if ob.type=='MESH':
  mid=sum((Vector(x) for x in ob.bound_box),Vector())/8
  for v in ob.data.vertices:v.co-=mid
  ob.location=mid
b.context.view_layer.update()
for c,m in mats.items():
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Metallic'].default_value=.84 if c in [chrome,alloy,metal] else .46 if c==paint else .04
 p.inputs['Roughness'].default_value=.12 if c in [glass,chrome] else .25 if c in [paint,alloy] else .42
 if c in (paint,glass):p.inputs['Coat Weight'].default_value=.45
b.ops.export_scene.gltf(filepath=os.path.abspath('W201.glb'),export_format='GLB',export_extras=True,export_yup=True)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('W201.blend'),compress=True)
open('scene.js','w',encoding='utf8').write('const parts='+json.dumps(list(parts.values()))+',raw="'+base64.b64encode(gzip.compress(data,5)).decode()+'";')
print(len(parts),len(data)//48)


