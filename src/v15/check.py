exec(open('base.py',encoding='utf8').read().replace('V14','V15'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V15.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
print(len(rows),len(d['gallery']),len(d['registry']))
assert len(rows)==1202 and sum(int(x[11]) for x in rows)==2399826
def points(i):return np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float)*1000
for row in rows[:33]:
 i=int(row[0]);assert row[-1]=='V15'
 assert np.allclose(np.ptp(points(i),axis=0)[[0,2,1]],list(map(float,row[8:11])),atol=.0051)
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14,i
from belt import route
info=json.load(open('parts.json'))
C,R=np.array(info['C']),np.array(info['R'])
P,N,length,arcs=route(C,R)
assert len(d['gallery'])==46 and len(info['names'])==16
assert abs(length-2030)<.001
Q=np.roll(P,-1,0);D=Q-P
def orient(a,b,c):return (b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0])
prod=orient(P,Q,P[:,None])*orient(P,Q,Q[:,None])
assert not ((prod<0)&(prod.T<0)).any()
for center,r in zip(C,R):
 t=(((center-P)*D).sum(1)/(D*D).sum(1)).clip(0,1)
 sep=np.linalg.norm(P+t[:,None]*D-center,axis=1).min()
 assert abs(sep-abs(r))<.04,(sep,r)
for parent in [829,402,7,977]:
 root=g['nodes'][parent]
 assert len(root['children'])==len(d['geo9'][root['name']])
print(length,arcs,'OK')
