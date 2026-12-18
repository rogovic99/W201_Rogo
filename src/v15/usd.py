from base import *
from pxr import Usd,UsdGeom,UsdUtils,Sdf,Vt
import zipfile,pickle
from collections import defaultdict
g,buf,desc=pickle.load(open('finaldata','rb'))
import base;base.g=g;base.buf=buf
old=zipfile.ZipFile('W201_V14.usdz');old.extractall('usd')
from shutil import copyfile
def write(name,selection=None):
 copyfile('usd/W201_V14.usdc','usd/'+name+'.usdc')
 stage=Usd.Stage.Open('usd/'+name+'.usdc')
 stage.GetRootLayer().documentation=stage.GetRootLayer().documentation.replace('V14','V15')
 groups=defaultdict(list)
 for i,n in enumerate(g['nodes']):
  if 'mesh'in n and (selection==None or i in selection):
   for p in prim(i):groups[p['material']].append(p)
 v=np.vstack([get(p['attributes']['POSITION'])for L in groups.values()for p in L]);cen=(v.min(0)+v.max(0))/2;cen[1]=v[:,1].min()
 count=0
 for o in list(stage.Traverse()):
  if not o.IsA(UsdGeom.Mesh):continue
  m=int(o.GetName()[4:])
  if m not in groups:stage.RemovePrim(o.GetPath());continue
  L=groups.pop(m);me=UsdGeom.Mesh(o);vv=[];ff=[];nn=[];q=0
  for p in L:
   a=p['attributes'];v=get(a['POSITION']);n=get(a['NORMAL']).astype('f');n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True));vv.append(v-cen);nn.append(n);ff.append(get(p['indices']).ravel().astype('i')+q);q+=len(v)
  v=np.vstack(vv);f=np.concatenate(ff);count+=len(f)//3
  me.GetPointsAttr().Set(Vt.Vec3fArray.FromNumpy(v));me.GetNormalsAttr().Set(Vt.Vec3fArray.FromNumpy(np.vstack(nn)))
  me.GetFaceVertexIndicesAttr().Set(Vt.IntArray.FromNumpy(f));me.GetFaceVertexCountsAttr().Set(Vt.IntArray.FromNumpy(np.full(len(f)//3,3,'i')))
  me.GetExtentAttr().Set(Vt.Vec3fArray.FromNumpy(np.array([v.min(0),v.max(0)])))
  uv=UsdGeom.PrimvarsAPI(me).GetPrimvar('st')
  if uv:assert len(uv.Get())==len(v)
 assert not groups,groups.keys()
 if selection:
  for p in list(stage.GetPrimAtPath('/Model/Looks').GetChildren()):
   if not any(rel.GetTargets()==[p.GetPath()] for o in stage.Traverse() if o.IsA(UsdGeom.Mesh) for rel in o.GetRelationships()):stage.RemovePrim(p.GetPath())
 stage.GetRootLayer().Export('usd/clean'+name+'.usdc');stage=None;os.replace('usd/clean'+name+'.usdc','usd/'+name+'.usdc')
 assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(os.path.abspath('usd/'+name+'.usdc')),name+'.usdz')
 stage=Usd.Stage.Open(name+'.usdz');assert sum(len(UsdGeom.Mesh(p).GetFaceVertexCountsAttr().Get()) for p in stage.Traverse() if p.IsA(UsdGeom.Mesh))==count
 assert not UsdUtils.ComputeAllDependencies(name+'.usdz')[2];print(name,count)
from nodes import tags
write("W201_V15")
write("OM602_V15",set(g['nodes'][829]['children'])|{i for i in tags if tags[i] in ('alt','servo')}|{2,3,4})
for fn,groups in [('Accesorii',['alt','belt','water','servo']),('Alternator',['alt']),('Ventilator',['fan','water']),('Radiator',['rad'])]:
 write(fn+'_V15',{i for i in tags if tags[i] in groups}|({2,3,4} if 'alt'in groups else set()))
