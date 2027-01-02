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
assert 'immutable' in cache['/(galerie|epc|model|sunet)/(.*)'] and 'must-revalidate' in cache['/(.*)']

# galeria și planșele ies din pagină, iar planșele rămân identice
from PIL import Image
raw = io.BytesIO()
Image.new('RGB', (640, 400), (90, 120, 150)).save(raw, 'PNG')
raw = raw.getvalue()
b64 = base64.b64encode(raw).decode()
data = {'gallery': [{'t': 'A', 'src': 'data:image/png;base64,' + b64}], 'pics': {'Planse/x.png': b64}, 'glbz': ''}
viewer = 'f.href="data:image/png;base64,"+Rt.pics[c];return"data:image/png;base64,"+Rt.pics[e];s.src=i.src'
source = '<p>' + publish.MARK + json.dumps(data) + '</script>' + viewer
head, new, tail, files = publish.split(source)
assert head == '<p>' and 'base64' not in tail + json.dumps(new) and 's.src=i.m||i.src' in tail
assert files[new['pics']['Planse/x.png']] == raw and len(files) == 3
size = lambda name: Image.open(io.BytesIO(files[name])).size
assert size(new['gallery'][0]['src']) == (640, 400) and size(new['gallery'][0]['m']) == (240, 150)
try:
    publish.split(source.replace('s.src=i.src', ''))
    raise SystemExit('un vizualizator schimbat trebuia respins')
except AssertionError as e:
    assert 'vizualizator schimbat' in str(e)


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
report, stages = publish.compress(data)
assert 'glbz' not in data and len(stages) == 1, 'un model care se vede tot are o singură etapă'
assert (report['piese'], report['triunghiuri']) == (1, 1) and report['abatere_mm'] < .05
with tempfile.TemporaryDirectory() as work:
    for name, text in (('a.glb', glb()), ('mutat/0.glb', glb(.001)), ('bun/0.glb', zlib.decompress(stages[0]))):
        (Path(work)/name).parent.mkdir(exist_ok=True)
        (Path(work)/name).write_bytes(text)
    run = lambda b: subprocess.run([shutil.which('node'), publish.WEB/'optimize.mjs', Path(work)/'a.glb', Path(work)/b, '--verifica'],
                                   capture_output=True, encoding='utf8')
    assert run('bun').returncode == 0, run('bun').stderr
    bad = run('mutat')
    assert bad.returncode and 'un vârf s-a mutat' in bad.stderr, bad.stderr
# modelul și sunetele ies din pagină, cu numele legat de conținut; etapele rămân în ordine
head, model = publish.separate('<title>W201</title><style></style>', [b'masina', b'motor'])
assert list(model.values()) == [b'masina', b'motor'] and '__FISIERE__' not in head
assert json.dumps([[name, len(raw)] for name, raw in model.items()]) in head
assert head.index(next(iter(model))) < head.index('<style>'), 'descărcarea pornește înaintea stilului'
js, files = publish.sounds('a="data:audio/wav;base64,UklGRg==";b="data:audio/x-wav;base64,UklGRgA="')
assert sorted(files.values()) == [b'RIFF', b'RIFF\0'] and 'base64' not in js and all(n in js for n in files)
try:
    publish.sounds('fără sunete')
    raise SystemExit('o interfață fără sunete trebuia respinsă')
except AssertionError as e:
    assert 'interfață schimbată' in str(e)


def cubes():
    """Un cub închis într-altul: cel dinăuntru nu se vede, deci vine în etapa a doua."""
    def cube(r):
        v, f = [], []
        for axis in range(3):
            for side in (-1, 1):
                n = [0, 0, 0]
                n[axis] = side
                at = len(v)
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = [0, 0, 0]
                    p[axis], p[axis-1], p[axis-2] = side*r, a*r, b*r
                    v.append((p, n))
                f += [at, at+1, at+2, at, at+2, at+3]
        return v, f
    blob, views, accessors, meshes, nodes = b'', [], [], [], [dict(name='Mașină', children=[1, 2])]
    for name, r in (('Afară', 1), ('Înăuntru', .5)):
        v, f = cube(r)
        keys = []
        for raw, fields in ((struct.pack('<72f', *[x for p, _ in v for x in p]), dict(componentType=5126, count=24, type='VEC3', min=[-r]*3, max=[r]*3)),
                            (struct.pack('<72f', *[x for _, n in v for x in n]), dict(componentType=5126, count=24, type='VEC3')),
                            (struct.pack('<36I', *f), dict(componentType=5125, count=36, type='SCALAR'))):
            views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw)))
            keys.append(len(accessors))
            accessors.append(dict(bufferView=len(views)-1, **fields))
            blob += raw
        nodes.append(dict(name=name, mesh=len(meshes), translation=[0, .6, 0]))
        meshes.append(dict(primitives=[dict(material=0, indices=keys[2], attributes=dict(POSITION=keys[0], NORMAL=keys[1]))]))
    g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], buffers=[dict(byteLength=len(blob))], nodes=nodes,
             materials=[dict(name='Vopsea')], meshes=meshes, bufferViews=views, accessors=accessors)
    text = json.dumps(g).encode()
    text += b' ' * (-len(text) % 4)
    return struct.pack('<4sIIII', b'glTF', 2, 28 + len(text) + len(blob), len(text), 0x4e4f534a) + text + struct.pack('<I4s', len(blob), b'BIN\0') + blob


report, stages = publish.compress({'glbz': base64.b64encode(zlib.compress(cubes())).decode()})
parsed = [json.loads(b[20:20 + struct.unpack_from('<I', b, 12)[0]]) for b in map(zlib.decompress, stages)]
assert (report['piese'], report['triunghiuri'], len(stages)) == (2, 24, 2), report
names = [[n['name'] for n in g['nodes'] if 'mesh' in n] for g in parsed]
assert sorted(names[0]) == ['Afară', 'Înăuntru'] and names[1] == ['Înăuntru'], names
inner = next(n['mesh'] for n in parsed[0]['nodes'] if n.get('name') == 'Înăuntru')
assert parsed[0]['asset']['extras']['asteapta'] == [[inner, 0]] and parsed[1]['asset']['extras']['locuri'] == [[0, 0, inner, 0]]
box = parsed[0]['accessors'][parsed[0]['meshes'][inner]['primitives'][0]['attributes']['POSITION']]
assert all(abs(x + .5) < 1e-4 for x in box['min']) and all(abs(x - .5) < 1e-4 for x in box['max']), 'gabaritul piesei care așteaptă'
print('publish.py OK •', len(cases), 'controale • versiuni și amprente • imagini separate • model comprimat, verificat și separat pe etape, ca sunetele')
