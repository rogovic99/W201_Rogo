"""Verifică tools/publish.py pe fișiere mici, fără atlasul real."""
import base64, io, json, os, shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import publish


def page(v):
    return f'<title>W201 Atlas V{v} · 190 D 2.5</title><script>window.W201={{}}</script>'


# controalele de publicare
cases = {
    'bun': (page(17), None),
    'versiune greșită': (page(16), 'titlul'),
    'V1 nu trece drept V17': (page(17).replace('V17', 'V1'), 'titlul'),
    'fără model': (page(17).replace('window.W201=', ''), 'modelul'),
    'cu VIN': (page(17) + 'WDB2011261A123456', 'identificatori'),
}
with tempfile.TemporaryDirectory() as work:
    path = Path(work)/'a.html'
    for name, (text, error) in cases.items():
        path.write_text(text, encoding='utf8')
        try:
            publish.check(path, 17)
            assert error is None, f'{name}: trebuia respins'
        except AssertionError as e:
            assert error and error in str(e), f'{name}: {e}'

# alegerea versiunii și lanțul de reconstrucție, într-un depozit fals
with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    log = root/'ordine.txt'
    (root/'releases/v16').mkdir(parents=True)
    (root/'releases/v16/W201_V16.html').write_text(page(16), encoding='utf8')
    for v in (17, 18):
        (root/f'src/v{v}').mkdir(parents=True)
        (root/f'src/v{v}/rebuild.py').write_text(
            'from pathlib import Path\n'
            f'Path("generated").mkdir(exist_ok=True)\n'
            f'Path("generated/W201_V{v}.html").write_text({page(v)!r}, encoding="utf8")\n'
            f'open({str(log)!r}, "a").write("{v} ")\n', encoding='utf8')
    publish.ROOT = root
    assert publish.versions() == [16, 17, 18]
    assert publish.atlas(16) == root/'releases/v16/W201_V16.html'
    assert publish.atlas(18) == root/'src/v18/generated/W201_V18.html'
    assert log.read_text() == '17 18 ', log.read_text()
    publish.atlas(18)
    assert log.read_text() == '17 18 ', 'nimic schimbat, nu trebuia refăcut'
    def built():
        """Ce s-a reconstruit la o nouă chemare."""
        log.write_text('')
        publish.check(publish.atlas(18), 18)
        return log.read_text()

    def edit(name):
        with (root/name).open('a', encoding='utf8') as f:
            f.write('\n# schimbat\n')

    old, new = root/'src/v17/generated', root/'src/v18/generated'
    future = time.time() + 5
    os.utime(root/'src/v17/rebuild.py', (future, future))
    assert built() == '', 'numai data s-a schimbat, codul este același'
    edit('src/v17/rebuild.py')
    assert built() == '17 18 ', 'V17 schimbat, trebuiau refăcute V17 și V18'
    edit('src/v18/rebuild.py')
    assert built() == '18 ', 'V18 schimbat, V17 este bun'
    (root/'src/v17/modul.py').write_text('')
    assert built() == '17 18 ', 'un fișier nou în V17'
    (root/'src/v17/modul.py').unlink()
    assert built() == '17 18 ', 'un fișier șters din V17'
    # GitHub păstrează numai ultimele versiuni
    shutil.rmtree(old)
    assert built() == '', 'V18 are amprenta bună, V17 nu mai este necesar'
    edit('src/v17/rebuild.py')
    assert built() == '17 18 ', 'V17 lipsește și s-a schimbat'
    (root/'releases/v16/W201_V16.html').write_text(page(16) + ' ', encoding='utf8')
    assert built() == '17 18 ', 'livrarea de bază s-a schimbat'
    (new/'W201_V18.html').unlink()
    assert built() == '18 ', 'atlasul lipsește'
    # un atlas stricat sau făcut direct cu rebuild.py nu trece după amprentă; acolo contează data
    (new/'W201_V18.html').write_text(page(18) + ' ', encoding='utf8')
    os.utime(new/'W201_V18.html', (1, 1))
    assert built() == '18 ', 'atlas diferit de amprentă și mai vechi decât codul'
    subprocess.run([sys.executable, 'rebuild.py'], cwd=root/'src/v18', check=True)
    edit('src/v17/rebuild.py')
    (new/'amprenta.json').unlink()
    assert built() == '17 18 ', 'V17 schimbat, iar V18 este fără amprentă'
    publish.atlas(18, force=True)
    assert log.read_text() == '17 18 17 18 ', 'cu --rebuild se refac toate'
    assert '<title>W201 Atlas V18 ' in (new/'schelet.html').read_text(encoding='utf8')
# republicarea scoate fișierele vechi, dar păstrează legătura cu proiectul Vercel
with tempfile.TemporaryDirectory() as work:
    site = Path(work)/'site'
    publish.clean(site)
    (site/'.vercel').mkdir()
    (site/'.vercel/project.json').write_text('{}')
    (site/'vechi').mkdir()
    (site/'vechi/a.txt').write_text('x')
    (site/'index.html').write_text('x')
    publish.clean(site)
    assert [p.name for p in site.iterdir()] == ['.vercel'] and (site/'.vercel/project.json').is_file()
# limita se aplică pe tot ce se încarcă din site/, nu pe atlasul necomprimat
with tempfile.TemporaryDirectory() as work:
    site, limit = Path(work)/'site', publish.LIMIT
    for name, count in {'index.html': 60, 'epc/a.png': 39, '.vercel/project.json': 50}.items():
        (site/name).parent.mkdir(parents=True, exist_ok=True)
        (site/name).write_bytes(b'x'*count)
    (Path(work)/'brut.html').write_text(page(17) + 'x'*200, encoding='utf8')
    try:
        publish.LIMIT = 100
        assert publish.weigh(site) == 99, 'se numără tot, în afară de .vercel'
        publish.check(Path(work)/'brut.html', 17)  # atlasul brut poate depăși limita
        (site/'epc/b.png').write_bytes(b'x')
        try:
            publish.weigh(site)
            raise SystemExit('un site prea mare trebuia respins')
        except AssertionError as e:
            assert 'peste limita Vercel' in str(e), e
    finally:
        publish.LIMIT = limit
# indexarea e oprită implicit și pornită doar la cerere
keys = lambda c: [h['key'] for h in c['headers'][0]['headers']]
assert 'X-Robots-Tag' in keys(publish.config()) and 'X-Robots-Tag' not in keys(publish.config(True))
assert 'X-Robots-Tag' not in keys(publish.VERCEL), 'config nu trebuie să modifice VERCEL'
# numai imaginile cu amprentă în nume se păstrează în cache
cache = {r['source']: h['value'] for r in publish.config()['headers'] for h in r['headers'] if h['key'] == 'Cache-Control'}
assert 'immutable' in cache['/(galerie|epc|model)/(.*)'] and 'must-revalidate' in cache['/(.*)']

# galeria și planșele ies din pagină, iar planșele rămân identice
from PIL import Image
raw = io.BytesIO()
Image.new('RGB', (640, 400), (90, 120, 150)).save(raw, 'PNG')
raw = raw.getvalue()
b64 = base64.b64encode(raw).decode()
data = {'gallery': [{'t': 'A', 'src': 'data:image/png;base64,' + b64}], 'pics': {'Planse/x.png': b64}, 'glbz': '',
        'imgs': ['data:image/png;base64,' + b64, 'data:image/jpeg;base64,' + base64.b64encode(b'jpeg').decode()]}
viewer = 'f.href="data:image/png;base64,"+Rt.pics[c];return"data:image/png;base64,"+Rt.pics[e];s.src=i.src'
source = '<p>' + publish.MARK + json.dumps(data) + '</script>' + viewer
head, new, tail, files = publish.split(source)
assert head == '<p>' and 'base64' not in tail + json.dumps(new) and 's.src=i.m||i.src' in tail
assert files[new['pics']['Planse/x.png']] == raw and len(files) == 5
assert [(name.split('.')[1], size, files[name]) for name, size in new['imgs']] == [('png', len(raw), raw), ('jpg', 4, b'jpeg')]
size = lambda name: Image.open(io.BytesIO(files[name])).size
assert size(new['gallery'][0]['src']) == (640, 400) and size(new['gallery'][0]['m']) == (240, 150)
try:
    publish.split(source.replace('s.src=i.src', ''))
    raise SystemExit('un vizualizator schimbat trebuia respins')
except AssertionError as e:
    assert 'vizualizator schimbat' in str(e)

# modelul iese din pagină în bucăți care, puse cap la cap, dau aceiași octeți
blob = bytes(range(256)) * 20
stock = (Path(__file__).resolve().parents[1]/'viewer/head.html').read_text(encoding='utf8')
code = 'return Rt.glbz?new Response(new Blob([Dp(Rt.glbz)]).stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer():x'
data, piece = {'glbz': base64.b64encode(blob).decode()}, publish.PIECE
try:
    publish.PIECE = 2000
    head, tail, files = publish.detach(stock, data, code)
finally:
    publish.PIECE = piece
assert 'glbz' not in data and [size for _, size in data['model']] == [2000, 2000, 1120]
assert b''.join(files[name] for name, _ in data['model']) == blob
assert '60000)' not in head and 'window.__w201load = ' in head and tail == 'return Rt.model?window.__w201load(Rt):x'


def glb(shift=0):
    """O piesă cu un triunghi; `shift` mută un vârf, în metri."""
    blob = struct.pack('<9f', 0, 0, 0, 1 + shift, 0, 0, 0, 1, 0) + struct.pack('<9f', *[0, 0, 1]*3) + struct.pack('<3I', 0, 1, 2)
    g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], buffers=[dict(byteLength=len(blob))],
             nodes=[dict(name='Piesă', mesh=0, extras=dict(epc='88/015'))], materials=[dict(name='Vopsea')],
             meshes=[dict(primitives=[dict(material=0, indices=2, attributes=dict(POSITION=0, NORMAL=1))])],
             bufferViews=[dict(buffer=0, byteOffset=0, byteLength=36), dict(buffer=0, byteOffset=36, byteLength=36),
                          dict(buffer=0, byteOffset=72, byteLength=12)],
             accessors=[dict(bufferView=0, componentType=5126, count=3, type='VEC3', min=[0, 0, 0], max=[1 + shift, 1, 0]),
                        dict(bufferView=1, componentType=5126, count=3, type='VEC3'),
                        dict(bufferView=2, componentType=5125, count=3, type='SCALAR')])
    text = json.dumps(g).encode()
    text += b' ' * (-len(text) % 4)
    return struct.pack('<4sIIII', b'glTF', 2, 28 + len(text) + len(blob), len(text), 0x4e4f534a) + text + struct.pack('<I4s', len(blob), b'BIN\0') + blob


# compresia păstrează piesa, iar verificarea respinge un model modificat
data = {'glbz': base64.b64encode(zlib.compress(glb())).decode()}
report = publish.compress(data)
assert (report['piese'], report['triunghiuri']) == (1, 1) and report['abatere_mm'] < .05
with tempfile.TemporaryDirectory() as work:
    (Path(work)/'a.glb').write_bytes(glb())
    (Path(work)/'b.glb').write_bytes(glb(.001))
    run = lambda b: subprocess.run([shutil.which('node'), publish.WEB/'optimize.mjs', Path(work)/'a.glb', Path(work)/b, '--verifica'],
                                   capture_output=True, encoding='utf8')
    (Path(work)/'c.glb').write_bytes(zlib.decompress(base64.b64decode(data['glbz'])))
    assert run('c.glb').returncode == 0, run('c.glb').stderr
    bad = run('b.glb')
    assert bad.returncode and 'un vârf s-a mutat' in bad.stderr, bad.stderr
subprocess.run([shutil.which('node'), Path(__file__).with_name('load.mjs')], check=True)  # descărcarea modelului
print('publish.py OK •', len(cases), 'controale • versiuni și amprente • imagini separate • model comprimat și verificat')
