"""Verifică tools/publish.py pe fișiere mici, fără atlasul real."""
import os, sys, tempfile, time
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
    future = time.time() + 5
    os.utime(root/'src/v17/rebuild.py', (future, future))
    publish.atlas(18)
    assert log.read_text() == '17 18 17 18 ', 'V17 schimbat, trebuiau refăcute V17 și V18'
    publish.check(publish.atlas(18), 18)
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
# indexarea e oprită implicit și pornită doar la cerere
keys = lambda c: [h['key'] for h in c['headers'][0]['headers']]
assert 'X-Robots-Tag' in keys(publish.config()) and 'X-Robots-Tag' not in keys(publish.config(True))
assert 'X-Robots-Tag' not in keys(publish.VERCEL), 'config nu trebuie să modifice VERCEL'
print('publish.py OK •', len(cases), 'controale • alegere și lanț de versiuni')
