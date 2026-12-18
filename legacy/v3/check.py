import json,struct
from pathlib import Path
buf=Path('W201.glb').read_bytes()
d=json.loads(buf[20:20+struct.unpack_from('<I',buf,12)[0]])
b={}
for n in d['nodes']:
 if 'mesh' not in n:continue
 a=[d['accessors'][p['attributes']['POSITION']] for p in d['meshes'][n['mesh']]['primitives']]
 b[n['name']]=[[n.get('translation',[0]*3)[j]+func(p[f][j] for p in a) for j in range(3)] for f,func in [('min',min),('max',max)]]
keys=[n for n in b if 'oglindă' not in n.lower()]
def rng(j):return min(b[n][0][j] for n in keys),max(b[n][1][j] for n in keys)
center=lambda k,j:sum(x[j] for x in b[k])/2
front=center('Anvelopă față stânga',0);rear=center('Anvelopă spate stânga',0)
v=[rng(0)[1]-rng(0)[0],rng(2)[1]-rng(2)[0],rng(1)[1]-rng(1)[0],rear-front,front-rng(0)[0],rng(0)[1]-rear]+[abs(center('Anvelopă '+a+' stânga',2)-center('Anvelopă '+a+' dreapta',2)) for a in ('față','spate')]
v.append(max(q[1][2] for q in b.values())-min(q[0][2] for q in b.values()))
print([round(x*1000,3) for x in v],rng(1),len(b))
print([k for k in keys if b[k][1][1]>1.362])
assert all(abs(x*1000-y)<.12 for x,y in zip(v,[4448,1690,1375,2665,768,1015,1441,1421,1851]))
