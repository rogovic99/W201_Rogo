from base import *
from nodes import extend,names,tags,info
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
extend(g,d)
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(2).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V12.csv',encoding='utf-8-sig'),delimiter=';'))
for i,name in names.items():rows.append([str(i),'Motor și răcire','Motor OM602.911',name]+['']*12)
sources={
 'case':('OM602.911 • alezaj și cursă','https://vdh.mercedesclubs.de/index.php/fahrzeugtypen/baureihen/w-201/694-190d25'),
 'piston':('NE 130010003200 • piston standard','https://www.kmotorshop.com/en/article-detail/view/439366/piston-with-rings-and-pin-130010003200-ne-a6010302117-a6010302217-0029300'),
 'crank':('OM602 • manual 03/318','https://w124performance.com/service/OM602_603_Print/03-318.pdf#page=2'),
 'rod':('Bielă din familia OM60x • 149 mm adoptat','https://eva2.compu85.net/w201/Resources/201Create/PDF/60004.pdf#page=5'),
 'chain':('Familia OM602 • configurație vizuală','https://www.chin-ying.com/images/content/Chain%20kit%20pdf/MERCEDES%20BENZ%20Timing%20Chain%20Kit-202103-.pdf#page=1'),
 'head':('Freccia • profilul supapelor','https://bastion.com.ua/imgbank/Freccia2014.pdf#page=314')}
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V13';r[5]=desc[i];r[7]='Geometrie estimată. Cotele sursei se aplică doar parțial.';r[8:12]=bounds[i]+[faces(i)]
 r[6],r[14]=sources[tags[i]]
 if i in (794,795,796,797,1271):r[6]='Adaptare la V12 și blocul V13';r[14]=''
with open('Geometrie_V13.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:(-int(r[-1][1:]),int(r[0]))))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],13,{'crank':'Arbore cotit și paliere','piston':'Pistoane și segmenți','rod':'Biele și cuzineți','chain':'Distribuție','case':'Bloc, chiulasă și baie','head':'Supape și ax cu came'}[tags[i]]]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===12?","entry[4]===13?'FORMĂ REVIZUITĂ ÎN V13':entry[4]===12?").replace("v[4]===12?p.name:'Arhivă V9, V10 și V11'","v[4]===13?v[5]:v[4]===12?'V12 · '+p.name:'Arhivă V9, V10 și V11'").replace("v[4]===12?'':","v[4]>=12?'':").replace('TRANSMISIE V12 · 66 DE COMPONENTE','MOTOR V13 · 69 DE COMPONENTE').replace("Number(a[0].startsWith('Arhivă'))-Number(b[0].startsWith('Arhivă'))","(a[0].startsWith('Arhivă')?2:+a[0].startsWith('V12'))-(b[0].startsWith('Arhivă')?2:+b[0].startsWith('V12'))")
pre=pre.replace('ATLAS 3D 12','ATLAS 3D 13').replace('W201 Atlas V12','W201 Atlas V13').replace('Randări V12','Randări V13').replace('Primele șase imagini prezintă transmisia V12. Dantura și dimensiunile sunt orientative. Urmează arhiva V11, V10, V9, V8 și V4.','Primele șase imagini prezintă OM602.911 în V13. Componentele sunt statice și au dimensiuni parțial estimate. Urmează arhiva V12 și versiunile precedente.')
d['gallery']=[dict(t='V13 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V13.jpg').read_bytes()).decode()) for t,f in [('Ansamblu mobil','Mecanism'),('Bloc motor','Bloc'),('Distribuție și supape','Distributie'),('Chiulasă','Chiulasa'),('Piston cu bielă','Piston'),('Baie de ulei','Baie')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V13.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
