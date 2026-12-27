"""Pune modulele peste model, în ordinea dependențelor dintre ele."""
import numpy as np
from base import module

MODULES = ('traversa_bord', 'scaune', 'rezervor', 'electrice', 'prinderi', 'bare', 'panouri58', 'vecini58')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    done = _apply.apply(atlas, names)
    for i, n in enumerate(atlas.g['nodes']):
        if 'mesh' in n and n['mesh'] is not None and i in HEAL:
            heal(atlas, i)
    return done


HEAL = (550, 1221, 1109)


def heal(atlas, i):
    """La tăiere și împărțire, un vârf poate rămâne fără normală sau un triunghi fără arie; se refac din fețe."""
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, uv = atlas.data_of(p)
        v = v.astype('f4').astype(float)
        face = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
        good = np.linalg.norm(face, axis=1) > 1e-5
        bad = np.abs(np.linalg.norm(n, axis=1)-1) > .015
        if good.all() and not bad.any():
            continue
        total = np.zeros((len(v), 3))
        np.add.at(total, f.ravel(), np.repeat(face, 3, axis=0))
        n = n.copy()
        size = np.linalg.norm(total[bad], axis=1)
        n[bad] = np.where(size[:, None] > 1e-9, total[bad]/np.maximum(size, 1e-9)[:, None], [0, 1, 0])
        used, g = np.unique(f[good], return_inverse=True)
        atlas.parts(i)[k] = atlas.primitive(p['material'], v[used], n[used], g.reshape(-1, 3), None if c is None else c[used], None if uv is None else uv[used])
