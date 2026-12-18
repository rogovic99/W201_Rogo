from base import *
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(1).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V10.csv',encoding='utf-8-sig'),delimiter=';'))
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V11';r[5]=desc[i];r[7]='Profil estimat';r[8:12]=bounds[i]+[faces(i)]
 r[6]='EPC 46/120' if i<200 else 'EPC 35/075' if i<300 else 'EPC 33/030'
 if 216<=i<=246:r[14]='https://eva2.compu85.net/w201/Resources/201Create/PDF/10021.pdf#page=11'
with open('Geometrie_V11.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:-int(r[-1][1:])))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],11]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===10?","entry[4]===11?'FORMĂ REVIZUITĂ ÎN V11':entry[4]===10?").replace("Geometrie V10 și V9 · 94 de componente","Geometrie · 148 de componente revizuite").replace("if(v[4]===10)","if(v[4]===11)")
pre=pre.replace('ATLAS 3D 10','ATLAS 3D 11').replace('W201 Atlas V10','W201 Atlas V11').replace('Randări V10','Randări V11').replace('Primele trei imagini prezintă V10, apoi V9, V8 și V4.','Primele patru imagini prezintă V11. Urmează arhiva V10, V9, V8 și V4.')
d['gallery']=[dict(t='V11 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V11.jpg').read_bytes()).decode()) for t,f in [('Suspensie multilink','Multilink'),('Braț și fuzetă față','Brat'),('Bieletă de direcție','Directie'),('Suspensie spate stânga','Ansamblu')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V11.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
