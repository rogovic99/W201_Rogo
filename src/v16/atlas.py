from base import *
from nodes import parent,extend,names,tags,info
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
extend(g,d)
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(2).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V15.csv',encoding='utf-8-sig'),delimiter=';'))
for i,name in names.items():
 title=g['nodes'][parent(i)]['name'];group=next(r[1] for r in rows if r[2]==title)
 rows.append([str(i),group,title,name]+['']*12)
brake='https://www.bremboparts.com/europe/en/catalogue/mercedes-benz-190-w201-d-2-5-201-126/000000350-1'
sources={'front':('EPC 42/030 • ansamblu Lucas',brake),'rear':('EPC 42/045 • ansamblu Teves',brake),'park':('EPC 42/045 • tambur adaptat la V15',brake),'abs':('Coroană W201 • 48 dinți adoptați','https://www.autoteileprofi.de/ersatzteile-online/abs-sensorring/mercedes-benz-190-w201'),'hub':('SKF VKBA 756 • rulmenți ca reper','https://www.trodo.com/wheel-bearing-kit-skf-vkba-756'),'rearhub':('Rulment cu două rânduri de bile • cote adaptate la fuzetă','https://workshop-manuals.com/mercedesbenz/190d_2.5_%28201.126%29/l5-2.5l_dsl_%28602.911%29/maintenance/wheels_and_tires/wheel_bearing/component_information/service_and_repair/dust_cover_wheel_hub/page_1901/'),'steer':('EPC 46/120 • adaptare la V15',''),'sus':('EPC 32/015, 32/105, 33/030, 35/075 • formă estimată','')}
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V16';r[5]=desc[i];r[7]='Geometrie estimată. Cotele sursei se aplică doar parțial.';r[8:12]=bounds[i]+[faces(i)]
 r[6],r[14]=sources[tags[i]]
with open('Geometrie_V16.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:(-int(r[-1][1:]),int(r[0]))))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],16,{'front':'Etriere față','rear':'Etriere spate','park':'Frână de parcare','hub':'Butuci și rulmenți față','rearhub':'Butuci și rulmenți spate','abs':'Senzori și coroane ABS','sus':'Suspensie și articulații','steer':'Direcție'}[tags[i]]]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===15?","entry[4]===16?'FORMĂ REVIZUITĂ ÎN V16':entry[4]===15?").replace("v[4]===15?v[5]","v[4]===16?v[5]:v[4]===15?'V15 · '+v[5]").replace('ACCESORII V15 · 33 DE COMPONENTE','TREN DE RULARE V16 · 92 DE COMPONENTE').replace('/^V1[234]/','/^V1[2345]/')
pre=pre.replace('ATLAS 3D 15','ATLAS 3D 16').replace('W201 Atlas V15','W201 Atlas V16').replace('Randări V15','Randări V16').replace('Primele șase imagini prezintă accesoriile și răcirea motorului OM602.911. Pozițiile și formele interne sunt estimative. Urmează arhiva V14 și versiunile precedente.','Primele opt imagini prezintă frânele, butucii, suspensia și direcția. Formele interne sunt estimative. Urmează arhiva V15 și versiunile precedente.')
d['gallery']=[dict(t='V16 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V16.jpg').read_bytes()).decode()) for t,f in [('Frână față','FranaFata'),('Suspensie față','SuspensieFata'),('Frână spate','FranaSpate'),('Suspensie spate','SuspensieSpate'),('Frână de parcare','Parcare'),('Butuc față','Butuc'),('Rulment spate','Rulment'),('Direcție','Directie')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V16.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
