"""Unelte pentru suprafețele existente. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii."""
import numpy as np
from manifold3d import Manifold, Mesh
from solid import merge, mesh


def weld(v, f, digits=3):
    """Vârfuri unice după poziție. Întoarce poziții, fețe și indicele fiecărui vârf vechi."""
    u, w = np.unique(np.round(v, digits), axis=0, return_inverse=True)
    w = w.ravel()
    g = w[f]
    return u, g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])], w


def body(atlas, i, k):
    """Primitiva k a nodului i ca volum închis."""
    v, n, f, c, t = atlas.data_of(atlas.parts(i)[k])
    u, g, _ = weld(v, f)
    s = Manifold(Mesh(u.astype('f4'), g.astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, (i, k, s.status())
    return s


def warp(solid, fn):
    """Mută vârfurile cu fn(v) → v."""
    return solid.warp_batch(lambda v: np.asarray(fn(np.asarray(v, float).copy()), float))


def mirror(solid):
    return solid.mirror([0, 0, 1])


def ramp(x, *points):
    """Interpolare liniară pe perechi (x, valoare)."""
    a, b = np.array(points, float).T
    return np.interp(x, a, b)


def ease(x, a, b):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def surface(tris, normals, p, q, axes=(0, 1), side=1):
    """Suprafața exterioară pe axa rămasă, prin punctele (p, q). NaN unde lipsește."""
    i, j = axes
    k = 3-i-j
    a, b, c = tris.transpose(1, 0, 2)
    out = np.full(len(p), np.nan)
    e1, e2 = b-a, c-a
    det = e1[:, i]*e2[:, j]-e1[:, j]*e2[:, i]
    ok = (normals[:, k]*side > .2) & (abs(det) > 1e-9)
    a, e1, e2, det = a[ok], e1[ok], e2[ok], det[ok]
    for m, (x, y) in enumerate(zip(p, q)):
        r0, r1 = x-a[:, i], y-a[:, j]
        s, t = (r0*e2[:, j]-r1*e2[:, i])/det, (e1[:, i]*r1-e1[:, j]*r0)/det
        h = (s >= -1e-9) & (t >= -1e-9) & (s+t <= 1+1e-9)
        if h.any():
            z = a[h, k]+s[h]*e1[h, k]+t[h]*e2[h, k]
            out[m] = side*(side*z).max()
    return out


def write(atlas, i, solids, keep=()):
    """Primitive noi din {material: volume}; `keep` sunt primitive gata făcute."""
    new = [atlas.primitive(m, *merge(*[mesh(s, 34) if isinstance(s, Manifold) else s for s in items])) for m, items in solids.items()]
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = list(keep)+new
