"""Pregătește folderul site/ pentru Vercel cu cea mai nouă versiune a atlasului.

Versiunea implicită este cea mai mare N din src/vN/rebuild.py sau
releases/vN/W201_VN.html. Atlasul se ia din releases/vN dacă a fost livrat,
altfel din src/vN/generated, reconstruit cu src/vN/rebuild.py dacă lipsește
sau dacă un fișier .py din src/vN e mai nou decât el. Versiunile intermediare
nelivrate se reconstruiesc întâi, în ordine, pentru că o versiune poate porni
din cea anterioară.

site/ conține doar index.html, vercel.json și robots.txt. Nu copiază Blender,
USDZ, EPC brut, referințe sau fotografii. site/ este ignorat de Git.

    python tools/publish.py              # cea mai nouă versiune
    python tools/publish.py --versiune 17
    python tools/publish.py --rebuild    # reconstruiește oricum
    python tools/publish.py --indexare   # permite apariția în motoarele de căutare
    npx vercel@latest deploy site --project w201-atlas --prod
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf8')  # consola Windows nu știe ș și ț în cp1252
SITE = ROOT / 'site'
LIMIT = 100 * 1024 * 1024  # prag prudent pentru un singur fișier încărcat prin CLI

VERCEL = {
    'cleanUrls': True,
    'headers': [
        {'source': '/(.*)', 'headers': [
            {'key': 'Cache-Control', 'value': 'public, max-age=0, must-revalidate'},
            {'key': 'X-Content-Type-Options', 'value': 'nosniff'},
            {'key': 'Referrer-Policy', 'value': 'no-referrer'},
        ]},
    ],
}


def config(index=False):
    """vercel.json; fără indexare, pagina nu apare în motoarele de căutare."""
    result = json.loads(json.dumps(VERCEL))
    if not index:
        result['headers'][0]['headers'].insert(0, {'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'})
    return result


def released(v):
    return ROOT / f'releases/v{v}/W201_V{v}.html'


def generated(v):
    return ROOT / f'src/v{v}/generated/W201_V{v}.html'


def versions():
    found = {int(p.parent.name[1:]) for p in ROOT.glob('src/v*/rebuild.py') if p.parent.name[1:].isdigit()}
    found |= {int(p.parent.name[1:]) for p in ROOT.glob('releases/v*/W201_V*.html') if p.parent.name[1:].isdigit()}
    return sorted(found)


def stale(v):
    atlas = generated(v)
    if not atlas.is_file():
        return True
    return any(p.stat().st_mtime > atlas.stat().st_mtime for p in (ROOT / f'src/v{v}').glob('*.py'))


def atlas(version, force=False):
    """Calea atlasului pentru versiune, reconstruind ce lipsește sau e învechit."""
    if released(version).is_file():  # livrările nu se refac
        return released(version)
    chain = []
    for v in versions():
        if v > version:
            break
        if released(v).is_file():
            chain = []  # o versiune livrată e o bază stabilă
        elif (ROOT / f'src/v{v}/rebuild.py').is_file():
            chain.append(v)
    assert version in chain, f'V{version} nu are nici livrare, nici src/v{version}/rebuild.py'
    dirty = False
    for v in chain:
        dirty = dirty or force or stale(v)
        if dirty:  # dacă o bază s-a schimbat, tot ce urmează se reface
            print(f'Reconstruiesc V{v}…', flush=True)
            subprocess.run([sys.executable, 'rebuild.py'], cwd=ROOT / f'src/v{v}', check=True)
    path = generated(version)
    assert path.is_file(), f'src/v{version}/rebuild.py nu a scris {path.relative_to(ROOT)}'
    return path


def check(html, version):
    """Controale minime înainte de publicare. Ridică AssertionError."""
    size = html.stat().st_size
    assert size < LIMIT, f'atlasul are {size/2**20:.1f} MB, peste pragul de {LIMIT/2**20:.0f} MB'
    text = html.read_text(encoding='utf8')
    assert f'<title>W201 Atlas V{version} ' in text, f'titlul nu indică V{version}'
    assert '<script>window.W201=' in text, 'lipsește modelul înglobat'
    # VIN Mercedes W201: WDB201 urmat de 8 caractere; nu trebuie să apară în clar
    vin = re.findall(r'WDB201[0-9A-HJ-NPR-Z]{8}', text)
    assert not vin, f'atlasul conține {len(vin)} identificatori de vehicul în clar'
    return size


def clean(site):
    """Golește site/, dar păstrează .vercel, legătura cu proiectul de pe Vercel."""
    site.mkdir(exist_ok=True)
    for old in site.iterdir():
        if old.name == '.vercel':
            continue
        shutil.rmtree(old) if old.is_dir() else old.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--versiune', type=int, help='implicit cea mai nouă')
    parser.add_argument('--rebuild', action='store_true', help='reconstruiește versiunile nelivrate')
    parser.add_argument('--indexare', action='store_true',
                        help='permite indexarea; implicit pagina e publică, dar fără Google')
    args = parser.parse_args()
    version = args.versiune or versions()[-1]
    path = atlas(version, args.rebuild)
    size = check(path, version)
    clean(SITE)
    shutil.copyfile(path, SITE / 'index.html')
    (SITE / 'vercel.json').write_text(json.dumps(config(args.indexare), indent=2) + '\n', encoding='utf8')
    (SITE / 'robots.txt').write_text('User-agent: *\n' + ('Allow: /' if args.indexare else 'Disallow: /') + '\n',
                                     encoding='utf8')
    print(f'site/ gata • V{version} din {path.relative_to(ROOT)} • index.html {size/2**20:.1f} MB')
    print('Publicare: npx vercel@latest deploy site --project w201-atlas --prod')


if __name__ == '__main__':
    main()
