from base import *
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(1).tolist() for i in desc}
for i in [583,592,601,607]:print(i,bounds[i],desc[i])
h,*rows=list(csv.reader(open('Geometrie_V9.csv',encoding='utf-8-sig'),delimiter=';'))
h[5:7]=['Geometrie','Referință'];h[12]='Triunghiuri eliminate în V9';h.append('Versiune geometrie')
for r in rows:
 i=int(r[0]);r.append('V8' if 'din V8' in r[5] else 'V9')
 if i not in desc:continue
 r[-1]='V10';r[5]=desc[i];r[7]='Profil estimat';r[8:12]=bounds[i]+[faces(i)]
 if i<63:r[6]='EPC 32/015 • SUPLEX 19046 și SACHS 115 071' if i<52 else 'EPC 32/105 • SACHS 996 069'
 elif 583<=i<=611:
  r[6]='EPC 42/030 și 42/045 • Brembo 201.126'
  r[14]='https://www.bremboparts.com/europe/en/catalogue/mercedes-benz-190-w201-d-2-5-201-126/000000350-1'
  if i in (583,592,601,607):r[7]='Diametru, grosime, înălțime și centrare din catalog. Profil estimat.'
 else:r[6]='Adaptare la discul modelat'
with open('Geometrie_V10.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:-int(r[-1][1:])))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],10]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[3]?'FORMĂ REVIZUITĂ ÎN V9'","entry[4]===10?'FORMĂ REVIZUITĂ ÎN V10':entry[3]?'FORMĂ REVIZUITĂ ÎN V9'").replace("Geometrie V9 · 40 de componente","Geometrie V10 și V9 · 94 de componente").replace("panel.append(b)","if(v[4]===10)panel.insertBefore(b,panel.children[1]||null);else panel.append(b)")
pre=pre.replace('ATLAS 3D 09','ATLAS 3D 10').replace('W201 Atlas V9','W201 Atlas V10').replace('Randări V9','Randări V10').replace('Primele cinci imagini prezintă V9. Urmează arhiva V8 și V4.','Primele trei imagini prezintă V10, apoi V9, V8 și V4. Discul spate este detașat pentru vizibilitate.')
d['gallery']=[dict(t='V10 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V10.jpg').read_bytes()).decode()) for t,f in [('Frână față','Frana'),('Suspensie față','Suspensie'),('Frână spate','Spate')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V10.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
