"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for v in ('v18', 'v26', 'v36', 'v35', 'v40', 'v41', 'v42', 'v43', 'v45', 'v46', 'v47', 'v48', 'v49', 'v50', 'v51', 'v52', 'v56', 'v57', 'v58', 'v59', 'v60'):   # atlas, compactare, contururi, plăci, forme, canale, unelte
    sys.path.append(str(HERE.parent/v))
from atlas import Atlas

BASE = HERE.parent/'v60/generated'
OUT = HERE/'generated'


def module(name, version, alias=None):
    """Modul dintr-o versiune anume: unele nume se repetă de la o versiune la alta."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(alias or f'{name}_{version}', HERE.parent/version/f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
