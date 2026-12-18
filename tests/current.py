"""Verifică fișierele livrate fără a modifica versiunile salvate."""
from pathlib import Path
import tempfile, subprocess, sys, shutil
root = Path(__file__).resolve().parents[1]
for v in range(13,17):
    with tempfile.TemporaryDirectory() as work:
        for name in ('check.py','base.py','parts.json','belt.py'):
            source = root/f'src/v{v}'/name
            if source.is_file():
                shutil.copyfile(source, Path(work)/name)
        for name in (f'W201_V{v}.html',f'Geometrie_V{v}.csv'):
            shutil.copyfile(root/f'releases/v{v}'/name,Path(work)/name)
        subprocess.run([sys.executable,'check.py'],cwd=work,check=True)
