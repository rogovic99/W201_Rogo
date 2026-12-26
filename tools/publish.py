"""Pregătește folderul site/ pentru Vercel cu cea mai nouă versiune a atlasului.

Versiunea implicită este cea mai mare N din src/vN/rebuild.py sau
releases/vN/W201_VN.html. Atlasul se ia din releases/vN dacă a fost livrat,
altfel din src/vN/generated, reconstruit cu src/vN/rebuild.py dacă lipsește
sau dacă s-a schimbat ceva din ce îl produce. Versiunile intermediare
nelivrate se reconstruiesc întâi, în ordine, pentru că o versiune poate porni
din cea anterioară.

Lângă fiecare atlas reconstruit rămâne amprenta lui: a codului tuturor
versiunilor până la el, a livrării de bază și a atlasului însuși. Dacă amprenta
corespunde, versiunile dinaintea lui nu mai sunt necesare. Așa păstrează GitHub
numai ultimele două versiuni între publicări. Un atlas făcut direct cu
rebuild.py nu are amprentă; la el contează data fișierelor.

site/ conține index.html, vercel.json, robots.txt și imaginile din atlas:
galerie/ (randările, WebP, plus miniaturi) și epc/ (planșele PNG, neschimbate),
descărcate doar când sunt deschise. Modelul și texturile stau în model/, iar
tools/web/load.js le aduce în bucăți, cu progres și reluare; înglobate în
pagină, cereau o descărcare fără întrerupere în mai puțin de 60 s. Interfața
din tools/web/ui se pune acum, prin tools/ui.py. Modelul este comprimat cu
meshopt și verificat vârf cu vârf de tools/web/optimize.mjs. Limita Vercel se
aplică pe totalul din site/, nu pe atlasul necomprimat. Atlasul din
releases/ sau generated rămâne neatins. Nu copiază Blender, USDZ, EPC brut,
referințe sau fotografii. site/ este ignorat de Git.

Are nevoie de Node 20+ și de Pillow (requirements.txt).

    python tools/publish.py              # cea mai nouă versiune
    python tools/publish.py --versiune 17
    python tools/publish.py --rebuild    # reconstruiește oricum
    python tools/publish.py --indexare   # permite apariția în motoarele de căutare
    npx vercel@latest deploy site --project w201-atlas --prod
"""
import argparse
import base64
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ui
from ui import swap

ROOT = Path(__file__).resolve().parents[1]
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf8')  # consola Windows nu știe ș și ț în cp1252
SITE = ROOT / 'site'
WEB = Path(__file__).resolve().parent / 'web'
MARK = '<script>window.W201='
LIMIT = 100 * 10**6  # Vercel Hobby: 100 MB pentru toate fișierele unei încărcări
PIECE = 2 * 10**6  # o bucată de model; la o întrerupere se cere din nou numai ea

VERCEL = {
    'cleanUrls': True,
    'headers': [
        {'source': '/(.*)', 'headers': [
            {'key': 'Cache-Control', 'value': 'public, max-age=0, must-revalidate'},
            {'key': 'X-Content-Type-Options', 'value': 'nosniff'},
            {'key': 'Referrer-Policy', 'value': 'no-referrer'},
        ]},
        # numele conține amprenta fișierului, deci conținutul nu se schimbă niciodată
        {'source': '/(galerie|epc|model)/(.*)', 'headers': [
            {'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'},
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
    """Fără amprentă, după data fișierelor."""
    atlas = generated(v)
    if not atlas.is_file():
        return True
    return any(p.stat().st_mtime > atlas.stat().st_mtime for p in (ROOT / f'src/v{v}').glob('*.py'))


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fingerprints(chain):
    """Amprenta codului pentru fiecare versiune din lanț; include tot ce este înaintea ei."""
    def add(folder):
        for p in sorted(folder.rglob('*'), key=lambda p: p.relative_to(folder).as_posix()):
            inside = p.relative_to(folder).parts
            if p.is_file() and not {'generated', '__pycache__'} & set(inside):
                total.update(f'{folder.name}/{"/".join(inside)} {digest(p)}\n'.encode())

    total, result = hashlib.sha256(), {}
    for p in (ROOT / 'requirements.txt', *(released(v) for v in versions() if v < chain[0])):
        if p.is_file():
            total.update(f'{p.name} {digest(p)}\n'.encode())
    for folder in sorted(p for p in (ROOT / 'src').iterdir() if p.is_dir()):
        if folder.name not in {f'v{v}' for v in versions() if v >= chain[0]}:
            add(folder)
    for v in chain:
        add(ROOT / f'src/v{v}')
        result[v] = total.copy().hexdigest()
    return result


def stamp(v):
    return generated(v).with_name('amprenta.json')


def current(v, print_):
    """Adevărat sau fals după amprentă; None dacă lipsește ori atlasul a fost refăcut separat."""
    if not generated(v).is_file() or not stamp(v).is_file():
        return None
    saved = json.loads(stamp(v).read_text(encoding='utf8'))
    if saved['atlas'] != digest(generated(v)):
        return None
    return saved['cod'] == print_


def skeleton(v):
    """Pagina fără model, pentru tests/ui.py, când atlasul versiunii nu mai este păstrat."""
    head, body = generated(v).read_text(encoding='utf8').split(MARK, 1)
    tail = body[json.JSONDecoder().raw_decode(body)[1]:] if body.startswith('{') else body
    generated(v).with_name('schelet.html').write_text(head + MARK + '{}' + tail, encoding='utf8', newline='')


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
    prints = fingerprints(chain)
    known = {} if force else {v: current(v, prints[v]) for v in chain}
    good = [v for v in chain if known.get(v)]
    if good:  # se pornește de la cea mai nouă versiune cu amprenta bună
        print(f'V{good[-1]} are amprenta bună, nu se reface', flush=True)
        chain = chain[chain.index(good[-1]) + 1:]
    dirty = False
    for v in chain:
        dirty = dirty or force or known[v] is False or stale(v)
        if dirty:  # dacă o bază s-a schimbat, tot ce urmează se reface
            print(f'Reconstruiesc V{v}…', flush=True)
            stamp(v).unlink(missing_ok=True)
            subprocess.run([sys.executable, 'rebuild.py'], cwd=ROOT / f'src/v{v}', check=True)
            skeleton(v)
            stamp(v).write_text(json.dumps({'cod': prints[v], 'atlas': digest(generated(v))}) + '\n', encoding='utf8')
    path = generated(version)
    assert path.is_file(), f'src/v{version}/rebuild.py nu a scris {path.relative_to(ROOT)}'
    return path


def check(html, version):
    """Controale minime înainte de publicare. Ridică AssertionError.

    Mărimea nu se verifică aici: atlasul necomprimat nu se încarcă. Vezi weigh.
    """
    text = html.read_text(encoding='utf8')
    assert f'<title>W201 Atlas V{version} ' in text, f'titlul nu indică V{version}'
    assert '<script>window.W201=' in text, 'lipsește modelul înglobat'
    # VIN Mercedes W201: WDB201 urmat de 8 caractere; nu trebuie să apară în clar
    vin = re.findall(r'WDB201[0-9A-HJ-NPR-Z]{8}', text)
    assert not vin, f'atlasul conține {len(vin)} identificatori de vehicul în clar'


def weigh(site):
    """Octeții din site/ care ajung pe Vercel. Ridică AssertionError peste limita planului."""
    size = sum(p.stat().st_size for p in site.rglob('*')
               if p.is_file() and p.relative_to(site).parts[0] != '.vercel')
    assert size < LIMIT, f'site/ are {size/1e6:.1f} MB, peste limita Vercel de {LIMIT/1e6:.0f} MB'
    return size


def picture(raw, width=None):
    """Randare în WebP; cu `width`, miniatură."""
    from PIL import Image
    image = Image.open(io.BytesIO(raw)).convert('RGB')
    if width:
        image.thumbnail((width, width))
    out = io.BytesIO()
    image.save(out, 'WEBP', quality=75 if width else 85, method=4)
    return out.getvalue()


def named(folder, raw, ext):
    return f'{folder}/{hashlib.sha256(raw).hexdigest()[:16]}.{ext}'


def split(text):
    """Scoate galeria, planșele și texturile din pagină. Întoarce pagina, datele și fișierele."""
    head, body = text.split(MARK, 1)
    data, end = json.JSONDecoder().raw_decode(body)
    tail, files = body[end:], {}

    def add(folder, raw, ext):
        name = named(folder, raw, ext)
        files[name] = raw
        return name

    for i, src in enumerate(data['imgs']):
        kind, raw = re.fullmatch(r'data:image/(jpeg|png);base64,(.+)', src).groups()
        raw = base64.b64decode(raw)
        data['imgs'][i] = [add('model', raw, {'jpeg': 'jpg'}.get(kind, kind)), len(raw)]
    for item in data['gallery']:
        raw = base64.b64decode(item['src'].split(',', 1)[1])
        item.update(src=add('galerie', picture(raw), 'webp'), m=add('galerie', picture(raw, 240), 'webp'))
    for name, raw in data['pics'].items():
        data['pics'][name] = add('epc', base64.b64decode(raw), 'png')
    tail = swap(tail, '"data:image/png;base64,"+Rt.pics[', 'Rt.pics[', 2)
    tail = swap(tail, 's.src=i.src', 's.src=i.m||i.src', 1)
    return head, data, tail, files


def compress(data):
    """Comprimă modelul; optimize.mjs oprește publicarea dacă forma se abate."""
    ui.install()
    node = shutil.which('node')
    with tempfile.TemporaryDirectory() as work:
        source, target = Path(work) / 'in.glb', Path(work) / 'out.glb'
        source.write_bytes(zlib.decompress(base64.b64decode(data['glbz'])))
        done = subprocess.run([node, str(WEB / 'optimize.mjs'), str(source), str(target)],
                              check=True, stdout=subprocess.PIPE, encoding='utf8')
        data['glbz'] = base64.b64encode(zlib.compress(target.read_bytes(), 9)).decode()
    return json.loads(done.stdout)


def detach(head, data, tail):
    """Scoate modelul comprimat din pagină, în bucăți, și pune încărcătorul. Întoarce pagina și fișierele."""
    raw = base64.b64decode(data.pop('glbz'))
    pieces = [raw[i:i + PIECE] for i in range(0, len(raw), PIECE)]
    names = [named('model', piece, 'bin') for piece in pieces]
    data['model'] = [[name, len(piece)] for name, piece in zip(names, pieces)]
    head = swap(head, "setTimeout(function(){var l=document.getElementById('loading');if(l&&!l.classList.contains('err'))"
                "window.__w201fail('timp de încărcare depășit (60 s)')},60000);\n", (WEB / 'load.js').read_text(encoding='utf8'))
    head = swap(head, 'Dacă fișierul e deschis într-o previzualizare (aplicație, e-mail, telefon), descarcă-l și '
                'deschide-l direct într-un browser: Chrome, Edge, Firefox sau Safari.',
                'Închide alte pagini deschise și reîncarcă atlasul. Dacă se repetă, deschide-l pe un calculator.')
    tail = swap(tail, 'return Rt.glbz?new Response(new Blob([Dp(Rt.glbz)]).stream().pipeThrough('
                'new DecompressionStream("deflate"))).arrayBuffer():', 'return Rt.model?window.__w201load(Rt):')
    return head, tail, dict(zip(names, pieces))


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
    check(path, version)
    size = path.stat().st_size
    head, data, tail, files = split(path.read_text(encoding='utf8'))
    head, tail = ui.dress(head, tail, *ui.build())
    report = compress(data)
    head, tail, model = detach(head, data, tail)
    page = head + MARK + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + tail
    clean(SITE)
    (SITE / 'index.html').write_text(page, encoding='utf8', newline='')
    check(SITE / 'index.html', version)
    for name, raw in (files | model).items():
        (SITE / name).parent.mkdir(exist_ok=True)
        (SITE / name).write_bytes(raw)
    (SITE / 'vercel.json').write_text(json.dumps(config(args.indexare), indent=2) + '\n', encoding='utf8')
    (SITE / 'robots.txt').write_text('User-agent: *\n' + ('Allow: /' if args.indexare else 'Disallow: /') + '\n',
                                     encoding='utf8')
    total = weigh(SITE)
    print(f'site/ gata • V{version} din {path.relative_to(ROOT)} • index.html '
          f'{size/1e6:.1f} → {(SITE / "index.html").stat().st_size/1e6:.1f} MB • '
          f'{len(files)} imagini separate, {sum(map(len, files.values()))/1e6:.1f} MB • '
          f'model în {len(model)} bucăți, {sum(map(len, model.values()))/1e6:.1f} MB')
    print(f'Model verificat: {report["piese"]} piese, {report["triunghiuri"]} triunghiuri, '
          f'abatere maximă {report["abatere_mm"]} mm și {report["normala_grade"]}° la normale')
    print(f'Total de încărcat: {total/1e6:.1f} din {LIMIT/1e6:.0f} MB')
    print('Publicare: npx vercel@latest deploy site --project w201-atlas --prod')


if __name__ == '__main__':
    main()
