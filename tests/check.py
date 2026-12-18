"""Read-only V12 checks. Run with Python 3.12 without -O."""
import sys,struct,zipfile,base64,json,csv,zlib
from pathlib import Path
import numpy as np
from pxr import Usd,UsdGeom,UsdUtils
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from viewer import data
r=R/'releases/v12'
_,d,_=data(r/'W201_V12.html')
b=zlib.decompress(base64.b64decode(d['glbz']))
sig,version,size,j=struct.unpack_from('<4sIII',b)
assert (sig,version,size)==(b'glTF',2,len(b))
g=json.loads(b[20:20+j]);buf=b[28+j:]
assert len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader((r/'Geometrie_V12.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))[1:]
assert len(rows)==len(set(x[0] for x in rows))==1081
assert len(d['registry'])==182 and len(d['gallery'])==29
assert len(d['pics'])==191 and len(d['catalog'])==158
for f,s in d['pics'].items():assert (R/'references/epc'/f).read_bytes()==base64.b64decode(s)
def arr(idx):
 a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
 dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
 n={'SCALAR':1,'VEC3':3}[a['type']]
 return np.ndarray((a['count'],n),dtype,buf,v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',n*dtype.itemsize),dtype.itemsize))
total=0
for row in rows:
 node=g['nodes'][int(row[0])];tri=0
 for p in g['meshes'][node['mesh']]['primitives']:
  xyz=arr(p['attributes']['POSITION']);idx=arr(p['indices'])
  assert np.isfinite(xyz).all() and len(idx)%3==0 and idx.max()<len(xyz),node['name']
  tri+=len(idx)//3
 assert tri==int(row[11]),(row[0],tri,row[11])
 total+=tri
assert total==1981090
for name,count in {'W201':1981090,'ASD':83572,'Cardan':30470,'Pinioane':42218,'Cutie':79498}.items():
 p=str(r/(name+'_V12.usdz'))
 with zipfile.ZipFile(p)as z:assert z.testzip() is None
 stage=Usd.Stage.Open(p)
 assert not UsdUtils.ComputeAllDependencies(p)[2]
 assert sum(len(UsdGeom.Mesh(x).GetFaceVertexCountsAttr().Get()) for x in stage.Traverse() if x.IsA(UsdGeom.Mesh))==count
print('V12 OK',len(rows),total,'5 USDZ')
