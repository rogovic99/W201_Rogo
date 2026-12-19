"""Pregătește folderul site/ pentru Vercel din atlasul V17 generat local.

Folderul conține doar index.html (atlasul V17) și vercel.json. Nu copiază
Blender, USDZ, EPC brut, referințe sau fotografii. site/ este ignorat de Git,
la fel ca src/v17/generated, deci atlasul rămâne în afara depozitului.

    python tools/publish.py           # reconstruiește V17 dacă lipsește
    python tools/publish.py --rebuild # reconstruiește V17 întotdeauna
    vercel deploy site/            # pe calculatorul proprietarului
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / 'src/v17/generated/W201_V17.html'
SITE = ROOT / 'site'
LIMIT = 100 * 1024 * 1024  # prag prudent pentru un singur fișier încărcat prin CLI

VERCEL = {
    'cleanUrls': True,
    'headers': [
        {'source': '/(.*)', 'headers': [
            # pagina nu apare în motoarele de căutare, chiar dacă linkul e public
            {'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'},
            {'key': 'Cache-Control', 'value': 'public, max-age=0, must-revalidate'},
            {'key': 'X-Content-Type-Options', 'value': 'nosniff'},
            {'key': 'Referrer-Policy', 'value': 'no-referrer'},
        ]},
    ],
}


def check(html):
    """Controale minime înainte de publicare. Ridică AssertionError."""
    size = html.stat().st_size
    assert size < LIMIT, f'atlasul are {size/2**20:.1f} MB, peste pragul de {LIMIT/2**20:.0f} MB'
    text = html.read_text(encoding='utf8')
    assert '<title>W201 Atlas V17' in text, 'titlul nu indică V17'
    assert '<script>window.W201=' in text, 'lipsește modelul înglobat'
    # VIN Mercedes W201: WDB201 urmat de 8 caractere; nu trebuie să apară în clar
    vin = re.findall(r'WDB201[0-9A-HJ-NPR-Z]{8}', text)
    assert not vin, f'atlasul conține {len(vin)} identificatori de vehicul în clar'
    return size


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--rebuild', action='store_true', help='reconstruiește V17 din V16')
    args = parser.parse_args()
    if args.rebuild or not ATLAS.is_file():
        subprocess.run([sys.executable, 'rebuild.py'], cwd=ATLAS.parents[1], check=True)
    size = check(ATLAS)
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copyfile(ATLAS, SITE / 'index.html')
    (SITE / 'vercel.json').write_text(json.dumps(VERCEL, indent=2) + '\n', encoding='utf8')
    (SITE / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf8')
    print(f'site/ gata • index.html {size/2**20:.1f} MB • vercel.json • robots.txt')
    print('Publicare, pe calculatorul proprietarului: vercel deploy site/ (preview) '
          'sau vercel deploy site/ --prod')


if __name__ == '__main__':
    main()
