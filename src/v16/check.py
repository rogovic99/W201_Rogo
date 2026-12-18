exec(open('base.py',encoding='utf8').read().replace('V15','V16'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V16.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
print(len(rows),len(d['gallery']),len(d['registry']))
assert len(rows)==1250 and sum(int(x[11]) for x in rows)==2492786
def points(i):return np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float)*1000
for row in rows[:92]:
 i=int(row[0]);assert row[-1]=='V16'
 assert np.allclose(np.ptp(points(i),axis=0)[[0,2,1]],list(map(float,row[8:11])),atol=.0051)
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14,i
assert len(d['gallery'])==54
info=json.load(open('parts.json'))
assert len(info['names'])==48
for parent in set(info['parents'].values()):
 root=g['nodes'][parent]
 assert len(root['children'])==len(d['geo9'][root['name']])
for side in [-1,1]:
 front,rear,shoes,slides,rollers=(583,601,602,587,1359) if side<0 else (592,607,608,596,1373)
 for i,size in [(front,[262,262,44]),(rear,[258,258,54])]:
  assert np.allclose(np.ptp(points(i),axis=0),size,atol=.03)
 v=points(shoes)
 r=np.hypot(v[:,0]-1209,v[:,1]-305)
 assert abs(r.max()-81.7)<.01 and np.max(np.abs(v[:,2]*side-618))<10.01
 for i in range(rollers+8,rollers+12):
  v=points(i)
  assert np.max(np.hypot(v[:,0]-1209,v[:,1]-305))<82
  assert np.min(v[:,2]*side)>581 and np.max(v[:,2]*side)<640
 v=points(slides)-[-1456,305,627*side]
 x=v[:,0]*np.sin(.365)-v[:,1]*np.cos(.365);y=v[:,0]*np.cos(.365)+v[:,1]*np.sin(.365)
 assert np.hypot(abs(x)-58,y-109).max()<10
 print(side,'shoe OD',round(2*r.max(),2),'guide radius',round(np.hypot(abs(x)-58,y-109).max(),2))
print('OK')
