"""Lossless atlas unpack/repack. No external packages."""
import argparse,base64,json,re,zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
master=root/'releases/v12/W201_V12.html'
def data(p):
 raw=p.read_bytes().decode('utf8')
 pre,payload=raw.split('<script>window.W201=',1)
 payload,post=payload.split('</script>',1)
 return pre,json.loads(payload),post
def encode(d):
 return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(x if isinstance(x,bytes) else x.encode())
def split(out):
 pre,d,post=data(master)
 write(out/'head.html',pre)
 write(out/'body.html',post)
 write(out/'W201_V12.glb',zlib.decompress(base64.b64decode(d['glbz'])))
 write(out/'studio.rgbe',zlib.decompress(base64.b64decode(d['hdri'])))
 for k in ['registry','catalog','vehicle','geo9']:
  write(out/(k+'.json'),json.dumps(d[k],ensure_ascii=False,indent=2))
 for k,v in d['pics'].items():
  p=(out/'epc'/k).resolve()
  assert p.is_relative_to((out/'epc').resolve())
  write(p,base64.b64decode(v))
 for key,values in [('gallery',[v['src'] for v in d['gallery']]),('textures',d['imgs'])]:
  for i,s in enumerate(values):
   header,src=s.split(',',1)
   ext='png' if 'png' in header else 'jpg'
   write(out/key/f'{i:02}.{ext}',base64.b64decode(src))
def build(src,output,mesh=None):
 _,d,_=data(master)
 for k in ['registry','catalog','vehicle','geo9']:
  p=src/(k+'.json')
  if p.exists():d[k]=json.loads(p.read_bytes())
 if mesh:d['glbz']=base64.b64encode(zlib.compress(mesh.read_bytes(),4)).decode()
 pre=(src/'head.html').read_bytes().decode();post=(src/'body.html').read_bytes().decode()
 write(output,pre+'<script>window.W201='+encode(d)+'</script>'+post)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('action',choices=['extract','pack'])
 p.add_argument('--dir',type=Path)
 p.add_argument('--mesh',type=Path)
 a=p.parse_args()
 if a.action=='extract':split(a.dir or root/'build/assets')
 else:build(a.dir or root/'viewer',root/'build/atlas.html',a.mesh)
