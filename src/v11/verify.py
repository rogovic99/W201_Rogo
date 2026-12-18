exec(open('base.py').read().replace('V10','V11'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V11.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
assert len(rows)==1081 and sum(int(x[11]) for x in rows)==1841551
for row in rows[:54]:
 i=int(row[0]);assert row[-1]=='V11'
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14
for a,b in [(685,673),(232,216),(174,178)]:
 for j in range({685:8,232:15,174:4}[a]):
  if a+j==233:continue
  for x,y in zip(prim(a+j),prim(b+j)):
   assert np.allclose(get(x['attributes']['POSITION'])*[1,1,-1],get(y['attributes']['POSITION']))
print('OK',len(d['gallery']),sum(v[-1]==11 for L in d['geo9'].values() for v in L))
