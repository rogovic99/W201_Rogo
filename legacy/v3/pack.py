from pathlib import Path
import struct,json,zipfile,base64,gzip,re
source=Path('scene.js').read_bytes()
parts=json.loads(source.split(b'parts=')[1].split(b',raw=')[0])
glb=Path('W201.glb').read_bytes()
magic,version,size,length,kind=struct.unpack_from('<4sIIII',glb)
assert magic==b'glTF' and version==2 and size==len(glb)
model=json.loads(glb[20:20+length])
assert {p[1] for p in parts}=={n['name'] for n in model['nodes'] if 'mesh' in n}
z=zipfile.ZipFile('EPC_W201.zip')
db=json.loads(z.read('Catalog.json'))
def match(n):
 n=n.lower()
 front='față' in n
 left='stânga' in n
 for prefix,ref in [
 ('balama capac|capac portbagaj|cheder portbagaj',106),('balama capotă|capotă|închizătoare',143),('grilă|inserție grilă|baghete grilă|emblemă',144),
 ('talpă oglindă|sticlă oglindă|oglindă (stânga|dreapta)',98 if left else 99),
 ('sticlă far|far |semnalizator|soclu semnalizator|reflector far',120),('stop |suport becuri|garnitură stop|dispersor stop',121),
 ('armătură bară|bară (față|spate)|bandă protecție|suport bară|plăcuță expoziție',141 if front else 142),
 ('panou frontal|traversă superioară',71),('panou spate|suport număr spate',77),('plafon$',78),('bandou|ornament montant',93),('aripă față|ornament sub far',140),('aripă spate|montant spate|clapetă',76),
 ('prag|ramă laterală',75),('ușă |balama ușă',94 if front else 101),('broască|mâner',95 if front else 102),('macara',96 if front else 103),('față interioară',100 if front else 105),('geam ',97 if front else 104),('parbriz',79),('lunetă',80),('ștergător',117),('duză spălător',139),
 ('anvelopă|jantă|capac central|prezoane',23),('traversă față',69),('traversă spate',21),('bară stabilizatoare',15 if front else 17),('disc de frână|etrier|plăcuțe|apărătoare disc',26 if front else 27),('butuc|braț inferior|bielete punte',18 if front else 22),('amortizor (față|spate)|arc elicoidal',14 if front else 16),
 ('console motor|tampon motor|tampon cutie|traversă cutie',1),('radiator|furtunuri radiator',43),('vas de expansiune',44),('rezervor motorină|gât de umplere|sondă nivel',36),('tur și retur',38),('ambreiaj',2),('cutie manuală',5),('arbore cardanic',24),('diferențial',19),('planetară',20),('țeavă de|tobă',41),('podea portbagaj|cuvă roată',67),('podea',66),('perete despărțitor',70),
 ('planșă de bord|consolă centrală',84),('instrumente de bord',58),('volan',34),('schimbător',3),('scaun',145),('banchetă',149),('poliță',89),('acumulator|alternator|demaror',48),('cutie de siguranțe',49),('antenă',124),('pasaj interior|lonjeron',69 if front or 'lonjeron' in n else 76),('coloană',33),('casetă de direcție',31),('bară centrală|bieletă de direcție|amortizor direcție',35),('servofrână|cilindru principal|rezervor lichid',28),('bloc hidraulic',25),('panou sub parbriz',68),('claxoane',51),('pedalier',10),('plafonieră',119),('parasolar',90)]:
  if re.match(prefix,n):return ref
 return -1
refs=[match(p[1]) for p in parts]
pictures={f:base64.b64encode(z.read(f)).decode() for p in db for f in p['files']}
epc=json.dumps([refs,db,pictures],separators=(',',':')).replace('<','\\u003c')
page=Path('index.html').read_text('utf8').replace('/*DATA*/',source.decode()).replace('/*EPC*/','const [refs,catalog,pics]='+epc+';const standard='+json.dumps(base64.b64encode(Path('standard.gif').read_bytes()).decode())+';')
Path('W201_V3.html').write_text(page,'utf8')
print(len(parts),'objects',sum(i>=0 for i in refs),'EPC',len(set(i for i in refs if i>=0)),'groups linked')

