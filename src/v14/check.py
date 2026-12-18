exec(open('base.py',encoding='utf8').read().replace('V13','V14'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V14.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
print(len(rows),len(d['gallery']),len(d['registry']))
assert len(rows)==1186 and sum(int(x[11]) for x in rows)==2240154
def points(i):return np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float)*1000
for row in rows[:53]:
 i=int(row[0]);assert row[-1]=='V14'
 assert np.allclose(np.ptp(points(i),axis=0)[[0,2,1]],list(map(float,row[8:11])),atol=.0051)
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14,i
assert len(d['gallery'])==40
info=json.load(open('parts.json'))
paths=[];sep=1000
for k,p in enumerate(np.array(info['lines'])):
 a=np.array([0,.52,1]);a=a/np.linalg.norm(a)
 assert np.allclose(p[-1],[(k-2)*97,24,237]+177*a)
 assert np.allclose(p[0],[-200+33*k,177,183])
 for i in info['jets'][k]:
  v=points(i)[:,0]
  assert abs((v.min()+v.max())*.5+1488-(k-2)*97)<.1
 q=np.vstack([np.linspace(u,v,1+int(np.linalg.norm(u-v)*2),endpoint=False) for u,v in zip(p,p[1:])]+[p[-1:]])
 for w in paths:sep=min(sep,np.linalg.norm(w[:,None]-q,axis=2).min())
 paths.append(q)
assert sep>6.5
print('OK',sep)
