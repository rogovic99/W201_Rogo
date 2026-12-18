exec(open('base.py',encoding='utf8').read().replace('V12','V13'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V13.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
print(len(rows),len(d['gallery']),len(d['registry']))
assert len(rows)==1144 and sum(int(x[11]) for x in rows)==2195688
def points(i):return np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float)*1000
for row in rows[:69]:
 i=int(row[0]);assert row[-1]=='V13'
 assert np.allclose(np.ptp(points(i),axis=0)[[0,2,1]],list(map(float,row[8:11])),atol=.0051)
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14,i
block=points(793)
for n,x,y,z,X,Y,Z,l,h in json.load(open('parts.json'))['checks']:
 assert np.isclose(np.hypot(y,z),42) and np.isclose(np.hypot(Y-y,Z-z),149)
 v=points(1241+6*(n-1))
 assert np.allclose(np.ptp(v,axis=0),[86.97,74.65,86.97],atol=.001)
 assert np.isclose(v[:,1].max(),384+h,atol=.001)
 r=np.hypot(block[:,0]+1488-x,block[:,2])
 assert (abs(r-43.5)<.001).sum()>=112
print('OK')
