"""Pune modulele peste model. Fiecare modul are parts() și, la nevoie, RIGHT (perechea din dreapta), KEEP, RECOLOR, before() și patch()."""
import importlib
import numpy as np
from forms import merge, mesh
from manifold3d import Manifold
from ducting import flip

MODULES = ('suspension', 'subframe', 'chassis', 'bars', 'evacuare', 'podea', 'conducte', 'ambreiaj', 'cutie', 'bloc', 'frana', 'fata')


def _mirror(s):
    return flip(s) if isinstance(s, Manifold) else (s[0]*[1, 1, -1], s[1]*[1, 1, -1], s[2][:, ::-1])


def _put(atlas, i, groups, kept=()):
    out = list(kept)
    for m, items in groups.items():
        out.append(atlas.primitive(m, *merge(*[mesh(s, 34) if isinstance(s, Manifold) else s for s in items])))
    atlas.parts(i)[:] = out


def apply(atlas, names=MODULES):
    done = []
    for name in names:
        mod = importlib.import_module(name)
        if hasattr(mod, 'before'):
            mod.before(atlas)
        right, keep = getattr(mod, 'RIGHT', {}), getattr(mod, 'KEEP', {})
        for i, groups in mod.parts().items():
            kept = [dict(p, material=keep[i].get(p['material'], p['material'])) for p in atlas.parts(i)] if i in keep else ()
            _put(atlas, i, groups, kept)
            done.append(i)
            if i in right:
                _put(atlas, right[i], {m: [_mirror(s) for s in q] for m, q in groups.items()})
                done.append(right[i])
        for i, table in getattr(mod, 'RECOLOR', {}).items():
            for p in atlas.parts(i):
                p['material'] = table.get(p['material'], p['material'])
            done.append(i)
        if hasattr(mod, 'patch'):
            mod.patch(atlas)
    return sorted(set(done))
