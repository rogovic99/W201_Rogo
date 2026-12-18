import bpy as b, math, json, os, base64, array
from math import sin,cos,pi
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
paint='829eb6'; black='20252b'; rubber='16191f'; chrome='dde5eb'; trim='4d6071'; glass='273841'; metal='767e84'; red='ae322b'; amber='ef9337'
mats={}; groups={}; parts={}; objs=[]
def group(g):
 global col
 col=b.data.collections.new(g);sc.collection.children.link(col)
def part(n,x=0,y=0,z=0):
 global key
 key=n;parts[n]=[col.name,n,[x,y,z]]
def mesh(v,f,c,r=0):
 me=b.data.meshes.new(key);me.from_pydata(v,[],f);me.update()
 ob=b.data.objects.new(key,me);col.objects.link(ob)
 if c not in mats:
  m=b.data.materials.new(c);m.diffuse_color=[(i/255)**2.2 for i in bytes.fromhex(c)]+[1];mats[c]=m
 me.materials.append(mats[c])
 if r:
  mod=ob.modifiers.new('Rază','BEVEL');mod.width=r;mod.segments=5
 objs.append((ob,key,c))
def loft(rows,c,r=0):
 n=len(rows[0]);f=[list(range(n))[::-1],list(range(len(rows)*n-n,len(rows)*n))]
 for i in range(len(rows)-1):
  for j in range(n):
   a=i*n+j;d=i*n+(j+1)%n;f.append([a,d,d+n,a+n])
 mesh(sum(rows,[]),f,c,r)
def box(x,y,z,l,w,h,c,r=.006):
 loft([[(x+i*l/2,y+j*w/2,z+k*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],c,min(r,l*.4,w*.4,h*.4))
def rod(a,d,r,c,N=20):
 a,d=Vector(a),Vector(d);u=(d-a).normalized();v=u.orthogonal().normalized();w=u.cross(v)
 loft([[p+r*(v*cos(i*2*pi/N)+w*sin(i*2*pi/N)) for i in range(N)] for p in (a,d)],c)
def panel(points,s,c,depth=.014):
 loft([[(x,s*(y+k*depth),z) for x,y,z in points] for k in [-1,0]],c)
def slab(xa,xb,za,zb,wa,wb,c,t=.035):
 loft([[(x,y*w,z+k*t) for y,k in [(-1,-1),(1,-1),(1,0),(-1,0)]] for x,z,w in [(xa,za,wa),(xb,zb,wb)]],c,.006)
for unit in ['body','chassis','interior','detail','bay','refine','blueprint','export']:
 path=os.path.join(os.path.dirname(__file__),unit+'.py')
 exec(compile(open(path,encoding='utf8').read(),path,'exec'))


