from pathlib import Path
import tempfile,sys,subprocess,shutil
src=Path(__file__).resolve().parent
rel=src.parents[1]/'releases'
out=src/'generated'
out.mkdir(exist_ok=False)
for f in [*src.glob('*.py'),src/'mats.json',*[rel/'v15'/('W201_V15.'+ext) for ext in ['blend','html','usdz']],rel/'v15'/'Geometrie_V15.csv']:
 shutil.copy2(f,out/f.name)
def run(*cmd): subprocess.run(cmd,cwd=out,check=True)
for p in ['geometry','export','usd']:run(sys.executable,p+'.py')
run('blender','-b','W201_V15.blend','--python-exit-code','1','-P','studio.py')
for p in ['atlas','check']:run(sys.executable,p+'.py')
