"""Rebuild V10 through V12 in a disposable, isolated directory."""
import argparse,sys,subprocess,shutil,os,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--to',choices=[10,11,12],type=int,default=12)
 ap.add_argument('--usd',action='store_true')
 ap.add_argument('--blender',help='Blender executable name or absolute path')
 ap.add_argument('--render',action='store_true',help='also render the Blender scenes')
 args=ap.parse_args()
 if args.render and not args.blender:ap.error('--render requires --blender')
 w=R/'build'/'replay'
 w.mkdir(parents=True,exist_ok=True)
 def run(*cmd):
  print('>',*cmd,flush=True)
  subprocess.run(cmd,cwd=w,check=True,env={**os.environ,'PWD':str(w),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'})
 def py(n):run(sys.executable,'-B',n+'.py')
 def blender(src,script):run(args.blender,'-b',str(w/src),'-t','8','--python-exit-code','1','-P',str(w/(script+'.py')))
 for f in (R/'releases/v9').glob('*'):
  if f.name.startswith(('W201_', 'Geometrie_')):shutil.copyfile(f,w/f.name)
 for v in range(10,args.to+1):
  print('V'+str(v),flush=True)
  for f in (R/'src'/f'v{v}').glob('*'):shutil.copyfile(f,w/f.name)
  for f in (R/'releases'/f'v{v}').glob('*.jpg'):shutil.copyfile(f,w/f.name)
  base=(R/'src/common/base.py').read_text(encoding='utf8').replace('W201_V11.html',f'W201_V{v-1}.html')
  (w/'base.py').write_text(base,encoding='utf8')
  shutil.copyfile(R/'src/common/export.py',w/'export.py')
  py('geometry');py('export')
  if args.usd:py('usd')
  if args.blender:
   for n in (['blender','light','studio12','end12'] if v==12 else ['blender']):
    p=w/(n+'.py')
    s=p.read_text(encoding='utf8')
    if not args.render:s=s.replace('bpy.ops.render.render(', 'False and bpy.ops.render.render(')
    p.write_text(s,encoding='utf8')
   blender(f'W201_V{v-1}.blend','blender')
   if v==12:
    blender('W201_V12.blend','light');blender('lit.blend','studio12');blender('W201_V12.blend','end12')
    blender('end.blend','finalize')
    if args.render:
     for jpg in w.glob('end*_V12.jpg'):shutil.copyfile(jpg,w/jpg.name[3:])
  py('atlas');py('verify')
  for stem in [f'Geometrie_V{v}.csv',f'W201_V{v}.html']:
   ref=R/'releases'/f'v{v}'/stem
   if ref.is_file():print(stem,'identical' if (w/stem).read_bytes()==ref.read_bytes() else 'different bytes, inspect before use')
 print(w)
if __name__=='__main__':main()
