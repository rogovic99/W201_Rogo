from base import *
from nodes import extend,names,tags,info
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
extend(g,d)
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(2).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V13.csv',encoding='utf-8-sig'),delimiter=';'))
for i,name in names.items():rows.append([str(i),'Motor și răcire','Motor OM602.911',name]+['']*12)
pump=('Bosch 0400075986 • reper de formă','https://www.german-spob.com/start.php?Baugruppe=9&artikel_id=15698&seite=details_suche_gebrteile1')
sources={'pump':pump,'control':pump,'pipe':('Conducte OM602 • configurație orientativă','https://dmt-onlineshop.de/KFZ-NFZ-Technik/Einspritztechnik/Einspritzleitungen-Geweihe/Einspritzleitungs-Satz-Mercedes-W-124%3A%3A9072.html'),'air':('Potrivire la chiulasa V13',''),'jet':('Portinjector • 201.126','https://www.piecesdiscount24.fr/mercedes-benz-pieces/190-w201/350/12899/soupape-dinjection-injecteur-porte-injecteur-upi'),'tip':('Principiu de lucru • geometrie schematică','https://mb201-124.eu/public/random/service/w201/service_manuals/mb-diesel-injection-system.pdf#page=3')}
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V14';r[5]=desc[i];r[7]='Geometrie estimată. Cotele sursei se aplică doar parțial.';r[8:12]=bounds[i]+[faces(i)]
 r[6],r[14]=sources[tags[i]]
with open('Geometrie_V14.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:(-int(r[-1][1:]),int(r[0]))))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],14,{'jet':'Portinjectoare și arcuri','tip':'Duze și ace','pipe':'Conducte și retur','air':'Admisie și capac','control':'Comenzi și alimentare','pump':'Pompă de injecție'}[tags[i]]]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===13?","entry[4]===14?'FORMĂ REVIZUITĂ ÎN V14':entry[4]===13?").replace("v[4]===13?v[5]","v[4]===14?v[5]:v[4]===13?'V13 · '+v[5]").replace('MOTOR V13 · 69 DE COMPONENTE','INJECȚIE V14 · 53 DE COMPONENTE')
for key in 'ab':post=post.replace("+"+key+"[0].startsWith('V12')","+/^V1[23]/.test("+key+"[0])")
pre=pre.replace('ATLAS 3D 13','ATLAS 3D 14').replace('W201 Atlas V13','W201 Atlas V14').replace('Randări V13','Randări V14').replace('Primele șase imagini prezintă OM602.911 în V13. Componentele sunt statice și au dimensiuni parțial estimate. Urmează arhiva V12 și versiunile precedente.','Primele cinci imagini prezintă injecția și admisia OM602.911. Traseele și formele interne sunt estimative. Urmează arhiva V13 și versiunile precedente.')
d['gallery']=[dict(t='V14 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V14.jpg').read_bytes()).decode()) for t,f in [('Injecție','Injectie'),('Pompă','Pompa'),('Injector demontat','Injector'),('Admisie','Admisie'),('Elemente pompă','Elemente')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V14.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
