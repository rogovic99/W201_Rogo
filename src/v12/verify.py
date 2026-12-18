exec(open('base.py').read().replace('V11','V12'))
assert len(B)==struct.unpack_from('<I',B,8)[0] and len(buf)==g['buffers'][0]['byteLength']
rows=list(csv.reader(open('Geometrie_V12.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
assert len(rows)==1081 and sum(int(x[11]) for x in rows)==1981090
for row in rows[:66]:
 i=int(row[0]);assert row[-1]=='V12'
 for p in prim(i):
  v=get(p['attributes']['POSITION']);f=get(p['indices']).reshape(-1,3)
  assert f.max()<len(v) and np.isfinite(v).all()
  a,b,c=v[f].transpose(1,0,2);assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14
assert len(d['gallery'])==29
assert sum(v[-1]==12 for L in d['geo9'].values() for v in L)==66
assert 'FORMĂ REVIZUITĂ ÎN V12' in post
for i in range(6):
 x,y=[np.vstack([get(p['attributes']['POSITION'])for p in prim(k)])for k in (942+i,949+i)]
 assert np.allclose(x.min(0)[:2],y.min(0)[:2],atol=.0002)
 assert abs(x.min(0)[2]+y.max(0)[2])<.0002
print('Atlas OK')
