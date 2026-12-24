"""Potrivirea traseelor flexibile după așezarea motorului înclinat și a pieselor mutate.

Furtunurile, cablurile și conductele subțiri au capetele fixe, dar drumul dintre ele este liber. Unde trec printr-o piesă rigidă,
sunt împinse lin în afara ei, cu câțiva milimetri, fără să li se schimbe diametrul sau capetele.
"""
from time import time

import numpy as np
from scipy.spatial import cKDTree


def cloud(atlas, i, step=2.5, box=None, materials=None):
    """Puncte pe fețe la cel mult `step` mm și normalele fețelor."""
    out, normals = [], []
    for p in atlas.parts(i):
        if materials and p['material'] not in materials:
            continue
        v, _, f, *_ = atlas.data_of(p)
        t = v[f]
        if box is not None:
            t = t[((t.max(1) >= box[0]) & (t.min(1) <= box[1])).all(1)]
        if not len(t):
            continue
        n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
        size = np.linalg.norm(n, axis=1)
        t, n = t[size > 1e-9], n[size > 1e-9]/size[size > 1e-9][:, None]
        k = np.clip(np.ceil(np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1)/step), 1, 90).astype(int)
        for m in np.unique(k):
            a, b = np.meshgrid(np.arange(m+1), np.arange(m+1), indexing='ij')
            w = a+b <= m
            q = np.einsum('wj,tjk->twk', np.c_[a[w], b[w], m-a[w]-b[w]]/m, t[k == m])
            out.append(q.reshape(-1, 3))
            normals.append(np.repeat(n[k == m], w.sum(), axis=0))
    if not out:
        return np.zeros((0, 3)), np.zeros((0, 3))
    q, n = np.vstack(out), np.vstack(normals)
    if box is not None:
        m = ((q >= box[0]) & (q <= box[1])).all(1)
        q, n = q[m], n[m]
    _, k = np.unique(np.c_[(q/(step*.6)).round(), n.round()].astype(int), axis=0, return_index=True)
    return q[k], n[k]


def signed(p, tree, q, n, deep=10.):
    """Distanța până la suprafață, negativă în interior, și direcția de ieșire."""
    d, k = tree.query(p, distance_upper_bound=deep)
    hit = np.isfinite(d)
    out, way = np.full(len(p), deep), np.zeros((len(p), 3))
    r = p[hit]-q[k[hit]]
    s = (r*n[k[hit]]).sum(1)
    dist = np.maximum(d[hit], 1e-6)
    inside = s < -.45*dist
    out[hit] = np.where(inside, -dist, dist)
    way[hit] = np.where((inside | (dist < .8))[:, None], n[k[hit]], r/dist[:, None])
    return out, way


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def bump(v, w, c, push, sigma):
    return (np.exp(-((v-c)**2).sum(1)/(2*sigma**2))*w)[:, None]*push


def relax(atlas, soft, mates, hard, clear=2., sigma=26., hold=26., rounds=160, most=14.):
    """Împinge nodurile din `soft` în afara celor din `hard`; punctele care ating `mates` rămân pe loc."""
    pts = np.vstack([cloud(atlas, i)[0] for i in soft])
    box = pts.min(0)-20, pts.max(0)+20
    grab = lambda ids: tuple(map(np.vstack, zip(*(cloud(atlas, i, 2.5, box) for i in ids)))) if ids else (np.zeros((0, 3)),)*2
    q, n = grab(hard)
    if not len(q):
        return 0., 0., []
    tree = cKDTree(q)
    fixed = np.zeros((0, 3))
    if mates:
        m, _ = grab(mates)
        if len(m):
            fixed = pts[cKDTree(m).query(pts, distance_upper_bound=1.6)[0] < 1.6]
    ties = cKDTree(fixed) if len(fixed) else None
    mask = lambda v: ease(ties.query(v)[0]/hold) if ties else np.ones(len(v))
    free = mask(pts)
    start, bumps, stuck = pts.copy(), [], np.zeros(len(pts), bool)
    s, way = signed(pts, tree, q, n)
    for _ in range(rounds):
        lack = np.where(free > .35, clear-s, 0)
        lack[stuck] = 0
        k = int(lack.argmax())
        if lack[k] < .35:
            break
        if np.linalg.norm(pts[k]-start[k]) > most:                      # nu are loc: rămâne pentru corectarea traseului
            stuck |= ((pts-pts[k])**2).sum(1) < 144
            continue
        push = way[k]*min(lack[k]+.3, 5.)/free[k]
        c = pts[k].copy()
        bumps.append((c, push))
        m = np.flatnonzero(((pts-c)**2).sum(1) < (3.2*sigma)**2)          # numai punctele mișcate se măsoară din nou
        pts[m] += bump(pts[m], free[m], c, push, sigma)
        s[m], way[m] = signed(pts[m], tree, q, n)
    if bumps:
        for i in soft:
            fresh = []
            for p in atlas.parts(i):
                v = atlas.data_of(p)[0].copy()
                w = mask(v)
                for c, push in bumps:
                    m = np.flatnonzero(((v-c)**2).sum(1) < (3.2*sigma)**2)
                    v[m] += bump(v[m], w[m], c, push, sigma)
                fresh.append(atlas.place(p, v))
            atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = fresh
    lack = np.where(free > .35, clear-s, 0)
    k = int(lack.argmax())
    return float(lack[k]), float(np.linalg.norm(pts-start, axis=1).max()), pts[k].round().astype(int).tolist()


# (traseele împinse, piesele la care capetele rămân prinse, piesele ocolite, distanța cerută)
ROUTES = [
    ((816,), (815, 1305, 1311, 1317, 1323), (797, 798, 1273, 1274), 1.5),
    ((800,), (657,), (820, 797, 798, 819), 1.5),
    ((1322, 1328), (1317, 1323, 810, 1329, 1330, 1331, 1332, 1333, 1334, 1335, 1336, 1337, 1338, 1339, 1340, 1341, 1342), (820, 797, 800), 2),
    ((817, 1310, 1316), (815, 1305, 1311, 810, 1332, 818), (800, 797, 820), 1.5),
    ((816,), (815, 1305, 1311, 1317, 1323), (800, 797, 798), 1),
    ((284,), (986,), (820, 798, 803, 821, 822, 800, 797, 1316), 2),
    ((1196,), (1192, 1193, 984, 542), (65, 66, 93), 1.5),
    ((288,), (542, 984), (65, 66, 93, 1196), 1.2),
    ((985,), (819, 983, 984), (348, 653, 655, 656, 1322, 817, 1310, 470, 824), 2),
    ((968,), (1082, 967), (814, 470, 651), 1.5),
    ((1082,), (967, 968), (655, 651, 1196, 1061), 2, 26, 26, 160, 22),
    ((427,), (), (933, 932), 2),
    ((1010,), (1009,), (1204, 1006, 932, 933, 1098, 70), 2),
    ((395,), (383,), (400,), 2),
    ((1207,), (803, 1412, 976), (1205, 1411, 1006, 972), 1.5, 26, 26, 160, 20),
    ((1069, 1070, 1071, 1067), (34,), (1411, 1204, 1207), 1.5, 26, 26, 160, 22),
    ((473,), (1192, 1080), (66, 71, 68, 73), 1.2, 14, 26, 200, 20),
    ((472, 475), (1192, 1080), (66, 398), 1.5),
    ((656,), (653,), (1192, 1193), 2),
    ((286,), (), (823, 1412), 1.5),
]


def update(atlas):
    for soft, mates, hard, *how in ROUTES:
        t = time()
        left, far, place = relax(atlas, soft, mates, hard, *how)
        LOG.append((soft, round(left, 1), round(far, 1), round(time()-t, 1), place))
    return {}


LOG = []
