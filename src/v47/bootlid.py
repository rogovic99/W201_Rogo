"""Rama interioară a capacului (324): marginea din spate stă sub tabla exterioară.

În V46 rama ieșea cu până la 5 mm prin tablă, la colțurile din spate, și se vedea ca niște cute.
"""
import numpy as np
from scipy.spatial import cKDTree

GAP = 1.                                                    # cât rămâne între ramă și fața văzută a tablei
OUT = np.array([1, 1, 0])/2**.5


def depth(p, tri):
    """Distanța până la tablă de-a lungul direcției OUT; negativă pentru punctele ieșite în afară, NaN unde nu e tablă."""
    a, e, g = tri[:, 0], tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]
    h = np.cross(OUT, g)
    det = np.einsum('ij,ij->i', e, h)
    ok = abs(det) > 1e-6
    a, e, g, h, det = a[ok], e[ok], g[ok], h[ok], det[ok]
    out = np.full(len(p), np.nan)
    for i, q in enumerate(p):
        s = q-a
        u = np.einsum('ij,ij->i', s, h)/det
        c = np.cross(s, e)
        w = c@OUT/det
        t = np.einsum('ij,ij->i', g, c)/det
        t = t[(u > -1e-6) & (w > -1e-6) & (u+w < 1+1e-6) & (abs(t) < 40)]
        if len(t):
            out[i] = t[abs(t).argmin()]
    return out


def update(atlas):
    mesh = atlas.g['meshes'][atlas.g['nodes'][324]['mesh']]
    skin = []
    for p in [mesh['primitives'][0], *(q for q in atlas.parts(874) if q['material'] == 15)]:
        v, _, f, *_ = atlas.data_of(p)
        t = v[f]
        skin.append(t[(t[:, :, 0].max(1) > 2040) & (t[:, :, 1].min(1) > 780)])
    frame = mesh['primitives'][1]
    v, n, f, *rest = atlas.data_of(frame)
    near = np.where(v[:, 0] > 2060)[0]
    key, back = np.unique(v[near].round(2), axis=0, return_inverse=True)
    need = np.nan_to_num(np.maximum(GAP-depth(key, np.vstack(skin)), 0))
    tree = cKDTree(key)
    top = np.array([need[k].max() for k in tree.query_ball_point(key, 9)])      # cele două fețe ale tablei se mută împreună
    move = np.array([top[k].mean() for k in tree.query_ball_point(key, 8)])
    move = np.maximum(move, need)
    v = np.array(v, float)
    v[near] -= OUT*move[back.ravel()][:, None]
    mesh['primitives'][1] = atlas.primitive(frame['material'], v, n, f, *rest)
    seam(atlas)


def seam(atlas, nodes=(324, 874, 78, 79), paint=15):
    """Normalele comune pe cusăturile dintre capac, panoul din spate și aripi: fără ele lumina face o treaptă pe tablă continuă."""
    items = []
    for i in nodes:
        mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
        for j, p in enumerate(mesh['primitives']):
            if p['material'] == paint and (i != 324 or j == 0):
                items.append((mesh, j, p, i, atlas.data_of(p)))
    v, n = (np.vstack([d[k] for *_, d in items]) for k in (0, 1))
    own = np.concatenate([np.full(len(d[0]), k) for k, (*_, d) in enumerate(items)])
    new = n.copy()
    for a, b in cKDTree(v[:, :3]).query_pairs(.06):
        if own[a] != own[b] and n[a]@n[b] > .8:
            new[a] += n[b]
            new[b] += n[a]
    new /= np.maximum(np.linalg.norm(new, axis=1), 1e-9)[:, None]
    k = 0
    for mesh, j, p, _, (w, m, f, *rest) in items:
        mesh['primitives'][j] = atlas.primitive(p['material'], w, new[k:k+len(w)], f, *rest)
        k += len(w)
