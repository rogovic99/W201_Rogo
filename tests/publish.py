"""Verifică controalele din tools/publish.py pe fișiere mici, fără atlasul real."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import publish

ok = '<title>W201 Atlas V17 · 190 D 2.5</title><script>window.W201={}</script>'
cases = {
    'bun': (ok, None),
    'versiune greșită': (ok.replace('V17', 'V16'), 'titlul'),
    'fără model': (ok.replace('window.W201=', ''), 'modelul'),
    'cu VIN': (ok + 'WDB2011261A123456', 'identificatori'),
}
with tempfile.TemporaryDirectory() as work:
    for name, (text, error) in cases.items():
        path = Path(work)/'a.html'
        path.write_text(text, encoding='utf8')
        try:
            publish.check(path)
            assert error is None, f'{name}: trebuia respins'
        except AssertionError as e:
            assert error and error in str(e), f'{name}: {e}'
print('publish.py OK •', len(cases), 'cazuri')
