import os,json,zlib,base64,struct,numpy as np,csv,copy
from pathlib import Path
s=Path('W201_V10.html').read_text();pre,b=s.split('<script>window.W201=');d=json.JSONDecoder().raw_decode(b)[0];post=b.split('</script>',1)[1]
B=zlib.decompress(base64.b64decode(d['glbz']));k=struct.unpack_from('<I',B,12)[0];g=json.loads(B[20:20+k]);buf=bytearray(B[28+k:])
def prim(i):return g['meshes'][g['nodes'][i]['mesh']]['primitives']
def get(a):
 ac=g['accessors'][a];v=g['bufferViews'][ac['bufferView']]; dt={5126:'f',5120:'b',5121:'B',5122:'h',5123:'H',5125:'I'}[ac['componentType']]
 return np.ndarray((ac['count'],dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[ac['type']]),dt,buf,v.get('byteOffset',0)+ac.get('byteOffset',0),strides=(v['byteStride'],np.dtype(dt).itemsize) if 'byteStride'in v else None)
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
for i in [583,592,601,607]:
 v=get(next(p for p in prim(i) if p['material']==85)['attributes']['POSITION'])*1000
 a=v[:,0:2];r=np.linalg.norm(a-(a.min(0)+a.max(0))/2,axis=1)
 print(i, np.ptp(v[r>120,2]))
print(len(d['gallery']))
