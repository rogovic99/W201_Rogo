from base import *
from nodes import parent,extend,names,tags,info
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
extend(g,d)
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(2).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V14.csv',encoding='utf-8-sig'),delimiter=';'))
for i,name in names.items():
 title=g['nodes'][parent(i)]['name'];group=next(r[1] for r in rows if r[2]==title)
 rows.append([str(i),group,title,name]+['']*12)
drive=('OM602 • configurația B, 2030 mm','https://workshop-manuals.com/mercedesbenz/190d_2.5_%28201.126%29/l5-2.5l_dsl_%28602.911%29/engine_cooling_and_exhaust/engine/drive_belts_mounts_brackets_and_accessories/drive_belt/component_information/diagrams/')
water=('Mercedes • pompă și cuplaj vâscos','https://mb201-124.eu/public/random/service/w201/service_manuals/W201/w201CD1/PDF/70012.pdf#page=27')
sources={'water':water,'fan':water,'belt':drive,'alt':('Alternator cu ventilator exterior • reper de familie','https://www.rareelectrical.com/i-26941215-new-12v-70a-alternator-fits-mercedes-europe-190d-2-5l-1985-94-1995-007-154-54-02.html'),'servo':('Configurația B • corp și interior estimate',drive[1]),'rad':('Radiator cu tuburi și aripioare • spațiu V14','https://eva2.compu85.net/w201/Resources/201Create/PDF/10002.pdf#page=7')}
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V15';r[5]=desc[i];r[7]='Geometrie estimată. Cotele sursei se aplică doar parțial.';r[8:12]=bounds[i]+[faces(i)]
 r[6],r[14]=sources[tags[i]]
with open('Geometrie_V15.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:(-int(r[-1][1:]),int(r[0]))))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],15,{'alt':'Alternator Bosch','belt':'Curea și întinzător','water':'Pompă și termostat','servo':'Pompă de servodirecție','fan':'Ventilator și cuplaj','rad':'Radiator și furtunuri'}[tags[i]]]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===14?","entry[4]===15?'FORMĂ REVIZUITĂ ÎN V15':entry[4]===14?").replace("v[4]===14?v[5]","v[4]===15?v[5]:v[4]===14?'V14 · '+v[5]").replace('INJECȚIE V14 · 53 DE COMPONENTE','ACCESORII V15 · 33 DE COMPONENTE').replace('/^V1[23]/','/^V1[234]/')
pre=pre.replace('ATLAS 3D 14','ATLAS 3D 15').replace('W201 Atlas V14','W201 Atlas V15').replace('Randări V14','Randări V15').replace('Primele cinci imagini prezintă injecția și admisia OM602.911. Traseele și formele interne sunt estimative. Urmează arhiva V13 și versiunile precedente.','Primele șase imagini prezintă accesoriile și răcirea motorului OM602.911. Pozițiile și formele interne sunt estimative. Urmează arhiva V14 și versiunile precedente.')
d['gallery']=[dict(t='V15 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V15.jpg').read_bytes()).decode()) for t,f in [('Accesorii','Accesorii'),('Alternator','Alternator'),('Ventilator','Ventilator'),('Servodirecție','Servo'),('Radiator','Radiator'),('Rotor și stator','Rotor')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V15.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
