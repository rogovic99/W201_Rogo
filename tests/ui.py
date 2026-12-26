"""Verifică interfața pusă de tools/ui.py: ID-urile, înlocuirile și lipsa resurselor externe."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import ui

subprocess.run([shutil.which('node'), str(ROOT / 'tests/motor.mjs')], check=True)  # mișcarea motorului și linkurile
css, js = ui.build()
checked = []
pages = {p.parent.parent.name: p for p in sorted(ROOT.glob('src/v*/generated/schelet.html'))}   # versiuni din care s-a păstrat numai pagina
pages |= {p.parent.parent.name: p for p in sorted(ROOT.glob('src/v*/generated/W201_V*.html'))}
for path in (ROOT / 'releases/v16/W201_V16.html', *(pages[v] for v in sorted(pages))):
    head, body = path.read_text(encoding='utf8').split(ui.MARK, 1)
    end = json.JSONDecoder().raw_decode(body)[1]
    old = body[end:]
    new_head, tail = ui.dress(head, old, css, js)  # dress oprește totul dacă o înlocuire nu se potrivește
    title = re.search('<title>.*?</title>', head).group()
    assert title in new_head, f'{path.name}: titlul s-a pierdut'
    ids = re.findall(r'\bid="([\w-]+)"', re.sub(r'<style>.*?</style>|<script>.*?</script>', '', new_head, flags=re.S))
    assert len(ids) == len(set(ids)), f'{path.name}: ID-uri duble {sorted(i for i in set(ids) if ids.count(i) > 1)}'
    used = set(re.findall(r'''(?:\$|getElementById)\(["']([\w-]+)["']\)''', old))
    assert len(used) > 50 and used <= set(ids), f'{path.name}: lipsesc {sorted(used - set(ids))}'
    assert tail.index('window.__w201=') < tail.index(js), 'interfața trebuie să pornească după codul 3D'
    loads = re.findall(r'<(?:script|link|img|iframe)[^>]+(?:src|href)=[^>]*>', new_head + tail[-len(js) - 100:])
    assert not loads and not re.search(r'@import|url\(\s*["\']?(?:https?:)?//', css), f'resurse externe: {loads}'
    checked.append(re.search(r'V\d+', title).group())

head, tail = '<style></style></head><body></body>', '</body>'
try:
    ui.dress(head, tail, css, js)
    raise SystemExit('un atlas fără structura așteptată trebuia respins')
except AssertionError as e:
    assert 'vizualizator schimbat' in str(e)
print('interfață OK •', ', '.join(checked), '•', f'{len(used)} elemente legate • {len(js)/1e3:.0f} kB JS, {len(css)/1e3:.0f} kB CSS')
