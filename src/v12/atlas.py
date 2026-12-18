from base import *
import base,pickle,re
g,buf,desc=pickle.load(open("finaldata","rb"));base.g=g;base.buf=buf
def faces(i):return sum(g['accessors'][p['indices']]['count']//3 for p in prim(i))
bounds={i:(np.ptp(np.vstack([get(p['attributes']['POSITION'])for p in prim(i)]).astype(float),axis=0)[[0,2,1]]*1000).round(1).tolist() for i in desc}
h,*rows=list(csv.reader(open('Geometrie_V11.csv',encoding='utf-8-sig'),delimiter=';'))
for r in rows:
 i=int(r[0])
 if i not in desc:continue
 r[-1]='V12';r[5]=desc[i];r[7]='Profil estimat';r[8:12]=bounds[i]+[faces(i)]
 r[6]='EPC '+(r[4].split(':')[0] or ('35/015' if i<600 else '35/030'))
 if i==21:r[6]='Poziție preluată din V11 • arbore 41/015'
 if i in (568,581):
  r[6]='Schemă funcțională ASD Mercedes • referință W124 și R129, adaptare W201' if i==581 else 'EPC 35/015 • cilindri ASD estimați'
  r[14]='https://mercedes-bulgaria.com/Download/repairs/Diagnostic/Chassis%20and%20Drivetrain/Automatic%20Locking%20Differential-ASD/Models%20124.128%2C%20129.061%2C%2005-92.pdf#page=31'
 r[7]='Profil și poziții estimate. Dantură ilustrativă.' if 528<=i<=539 or i in [575,576,577] else 'Reconstrucție vizuală. Dimensiuni estimate.'
with open('Geometrie_V12.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f,delimiter=';').writerows([h]+sorted(rows,key=lambda r:-int(r[-1][1:])))
for root in g['scenes'][0]['nodes']:
 n=g['nodes'][root];children=n.get('children',[root]);reg=next(x for x in d['registry'] if x['name']==n['name']);reg['faces']=sum(faces(i) for i in children)
 for k,i in enumerate(children):
  if i in desc:d['geo9'][n['name']][k]=[*bounds[i],desc[i],12]
print(sum(x['faces'] for x in d['registry']),sum(bool(v[3]) for L in d['geo9'].values() for v in L))
post=post.replace("entry[4]===11?","entry[4]===12?'FORMĂ REVIZUITĂ ÎN V12':entry[4]===11?").replace("Geometrie · 148 de componente revizuite","Geometrie · 214 componente revizuite").replace("if(v[4]===11)","if(v[4]===12)")
u=post.index('function inspect9(n)');v=post.index('function Px()',u)
post=post[:u]+"""function inspect9(n){
 const sections=new Map();
 for(const p of Ce){
  const list=Rt.geo9[p.name]||[];
  list.forEach((v,k)=>{
   if(!v[3])return;
   const title=v[4]===12?p.name:'Arhivă V9, V10 și V11';
   if(!sections.has(title))sections.set(title,[]);
   const b=document.createElement('button');b.className='plink';
   b.textContent=(v[4]===12?'':p.name+' · ')+(p.subs[k]?.name||p.name);
   b.onclick=()=>{sr(Ce.indexOf(p),p.subs.length?k:undefined);Ox(true);const vol=UA();if(vol)Fx(vol,[-.6,.8,1],1.1);$('info').scrollTop=0;rr()};
   sections.get(title).push(b)
  })
 }
 const title=document.createElement('small');title.textContent='TRANSMISIE V12 · 66 DE COMPONENTE';n.append(title);
 for(const [name,buttons] of [...sections].sort((a,b)=>Number(a[0].startsWith('Arhivă'))-Number(b[0].startsWith('Arhivă')))){
  const panel=document.createElement('details');panel.className='geo9';
  const label=document.createElement('summary');label.textContent=name+' · '+buttons.length;
  panel.append(label,...buttons);n.append(panel)
 }
}
""" +post[v:]
pre=pre.replace('ATLAS 3D 11','ATLAS 3D 12').replace('W201 Atlas V11','W201 Atlas V12').replace('Randări V11','Randări V12').replace('Primele patru imagini prezintă V11. Urmează arhiva V10, V9, V8 și V4.','Primele șase imagini prezintă transmisia V12. Dantura și dimensiunile sunt orientative. Urmează arhiva V11, V10, V9, V8 și V4.')
d['gallery']=[dict(t='V12 · '+t,src='data:image/jpeg;base64,'+base64.b64encode(Path(f+'_V12.jpg').read_bytes()).decode()) for t,f in [('Cutie manuală','Cutie'),('Arbori și pinioane','Pinioane'),('Diferențial ASD','ASD'),('Grup conic','Coroana'),('Planetară','Planetara'),('Cardan','Cardan')]]+d['gallery']
g['buffers'][0]['byteLength']=len(buf)
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
blob=struct.pack('<4sIIII',b'glTF',2,len(j)+len(buf)+28,len(j),0x4e4f534a)+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
d['glbz']=base64.b64encode(zlib.compress(blob,4)).decode()
html=pre+'<script>window.W201='+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+post;Path('W201_V12.html').write_text(html)
for i,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',html,re.S)):Path(f'test{i}.mjs').write_text(x)
