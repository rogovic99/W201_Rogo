"""Panourile ușilor la broaște (punctul 30 din GRESELI.md): panoul ajunge până la marginea ornamentului, deasupra și sub el.

Fotografiile 3, 46 și 109 ale unui 190 E 2.5-16 Evolution I (thembmarket.com) arată de aproape cele două broaște: marginea panoului pleacă din
colțul dinspre cant al ornamentului, are o buză rotunjită și merge pe lângă cant; între ea și cant rămâne doar o fâșie de tablă vopsită, iar
garnitura ușii nu se vede. În V50 marginea era cu 15–50 mm mai în interior, așa că se vedeau tabla și garnitura.
Racordul pornește din panoul vechi, cu panta lui, și coboară lin până la buză. Garnitura de sub el este turtită mai mult. Cotele sunt estimate.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
from base import module
from forms import mesh                                     # noqa: F401  (aceeași cale de module ca ornamentul)

orn = module('ornament', 'v49', 'ornament_v51')
FRONT, REAR, UP, DOWN = orn.FRONT, orn.REAR, orn.UP, orn.DOWN
LIP, THICK = 6., 1.2

# a = de-a lungul cantului, b = spre interiorul panoului, față de mijlocul gurii broaștei
# edge: marginea nouă (a, b); cut: până unde se taie panoul vechi (la primul și la ultimul a); z: cota feței la margine; blend: capătul unde
# racordul devine panoul vechi
PATCHES = [
    dict(k=FRONT, edge=[(UP+.4, 2.5), (48, 3.5), (62, 8), (78, 15), (92, 19)], cut=(62, 40), z=[(35, 742.), (60, 741.), (92, 739)], end=1),
    dict(k=FRONT, edge=[(-105, 19), (-88, 15), (-70, 8), (-52, 3.5), (DOWN-.4, 2.5)], cut=(35.5, 35.5), z=[(-105, 747), (-39, 746.)], end=0),
    dict(k=REAR, edge=[(UP+.4, 2.5), (44, 5), (58, 15), (72, 29), (85, 44), (94, 56), (101, 65.5)], cut=(61, 84), z=[(35, 735.5), (60, 730), (85, 722), (101, 716)], end=1),
    dict(k=REAR, edge=[(-92, 9.4), (-74, 6.2), (-55, 3.5), (DOWN-.4, 2.5)], cut=(21, 47), z=[(-92, 737), (-39, 739)], end=0),
]


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def axes(k):
    return (np.array(k[q]) for q in 'etd')


def cut(atlas, i, ring, k):
    """Scoate din panou ce cade în poligonul convex `ring` (a, b); triunghiurile se taie pe laturile lui. Celelalte primitive rămân."""
    old = orn.rect
    rest = atlas.parts(i)[1:]
    atlas.parts(i)[:] = atlas.parts(i)[:1]
    s = orn.CrossSection([[tuple(q) for q in ring]])
    s = s if s.area() > 1 else orn.CrossSection([[tuple(q) for q in ring[::-1]]])
    try:
        orn.rect = lambda *_: s
        orn.notch(atlas, i, k)
    finally:
        orn.rect = old
    atlas.parts(i).extend(rest)


def heights(tri, a, b):
    """Fața dinspre habitaclu a panoului vechi (z minim) în punctele (a, b)."""
    x, y = a.ravel(), b.ravel()
    out = np.full(len(x), np.inf)
    lo, hi = tri[:, :, 0].min(1), tri[:, :, 0].max(1)
    for q in np.unique(x):
        t = tri[(lo <= q) & (hi >= q)]
        k = np.nonzero(x == q)[0]
        t = t[(t[:, :, 1].min(1) <= y[k].max()) & (t[:, :, 1].max(1) >= y[k].min())]
        A, B, C = t[:, 0], t[:, 1], t[:, 2]
        det = (B[:, 0]-A[:, 0])*(C[:, 1]-A[:, 1])-(B[:, 1]-A[:, 1])*(C[:, 0]-A[:, 0])
        ok = abs(det) > 1e-6
        A, B, C, det = A[ok], B[ok], C[ok], det[ok]
        if not len(A):
            continue
        w = y[k][:, None]-A[:, 1]
        m = ((q-A[:, 0])*(C[:, 1]-A[:, 1])-w*(C[:, 0]-A[:, 0]))/det
        n = (w*(B[:, 0]-A[:, 0])-(q-A[:, 0])*(B[:, 1]-A[:, 1]))/det
        z = A[:, 2]+m*(B[:, 2]-A[:, 2])+n*(C[:, 2]-A[:, 2])
        out[k] = np.where((m > -1e-5) & (n > -1e-5) & (m+n < 1+1e-5), z, np.inf).min(1)
    return out.reshape(a.shape)


def brim(tri, a, lim):
    """Marginea panoului vechi (b) la fiecare a, căutată de la `lim` spre cant."""
    s = np.arange(0, 80, .5)
    B = lim[:, None]-s
    solid = np.isfinite(heights(tri, np.repeat(a[:, None], len(s), 1), B))
    solid[:, 0] = True
    n = np.where(solid.all(1), len(s), solid.argmin(1))
    return lim-s[np.maximum(n-1, 0)]


def surface(tri, g, seal):
    """Grila racordului: a, b și z pe fața dinspre habitaclu."""
    E = np.array(g['edge'], float)
    a = np.linspace(E[0, 0], E[-1, 0], 61)
    dense = np.linspace(E[0, 0]-20, E[-1, 0]+20, 400)
    # marginea netezită, prelungită la capete ca buza să nu se închidă acolo
    lim = np.interp(a, [a[0], a[-1]], g['cut'])
    old = brim(tri, a, lim)
    E[-1 if g['end'] else 0, 1] = old[-3:].mean() if g['end'] else old[:3].mean()
    k0, k1 = (E[1, 1]-E[0, 1])/(E[1, 0]-E[0, 0]), (E[-1, 1]-E[-2, 1])/(E[-1, 0]-E[-2, 0])
    path = np.interp(dense, np.r_[dense[0], E[:, 0], dense[-1]], np.r_[E[0, 1]-20*k0, E[:, 1], E[-1, 1]+20*k1])
    path = gaussian_filter1d(path, 22, mode='nearest')
    edge = np.interp(a, dense, path)
    z0 = heights(tri, a, lim+.01)
    z1 = heights(tri, a, lim+5)
    good = np.isfinite(z0) & np.isfinite(z1)
    assert good.mean() > .85, (g['edge'][0], good.mean())
    slope = np.interp(a, a[good], ((z0-z1)/5)[good])
    slope = np.clip(gaussian_filter1d(slope, 3, mode='nearest'), -.6, .6)
    z0 = np.interp(a, a[good], z0[good])
    u = np.r_[np.linspace(0, .88, 34), .88+.12*np.sin(np.linspace(0, np.pi/2, 12))[1:]]
    U, A = np.meshgrid(u, a, indexing='ij')
    B = lim+(edge-lim)*U
    L = lim-edge
    ze = np.interp(a, *np.array(g['z']).T)
    h00, h10, h01 = 2*U**3-3*U**2+1, U**3-2*U**2+U, 3*U**2-2*U**3
    Z = h00*z0+h10*slope*L+h01*ze
    curve = np.c_[dense, path]
    d = np.sqrt(((np.c_[A.ravel(), B.ravel()][:, None]-curve[None])**2).sum(2).min(1)).reshape(A.shape)
    Z = Z+LIP-np.sqrt(np.clip(LIP**2-(LIP-np.clip(d, 0, LIP))**2, 0, None))
    # peste garnitură panoul trece cu 1,8 mm mai spre habitaclu
    need = heights(seal, A, B)-1.8
    lift = np.where(np.isfinite(need) & (d > LIP), np.clip(Z-need, 0, 12), 0)
    lift = gaussian_filter(maximum_filter(lift, (9, 9)), (2.5, 2.5))
    Z = Z-lift*ease(d/LIP)
    # la capătul îndepărtat racordul devine chiar panoul vechi; la fel lângă latura dinspre interior a ornamentului
    last, first = (a[-1], a[0]) if g['end'] else (a[0], a[-1])
    w = ease(1-abs(A-last)/18)
    was = heights(tri, A, lim+(old+.3-lim)*U)
    Z = np.where(np.isfinite(was), (1-w)*Z+w*np.where(np.isfinite(was), was, 0), Z)
    deep = g['k']['depth']
    w = ease(1-abs(A-first)/34)*ease((B-deep-3)/24)
    was = heights(tri, A, B)
    return A, B, np.where(np.isfinite(was), (1-w)*Z+w*np.where(np.isfinite(was), was, 0), Z), 9*ease(1-abs(a-last)/22)


def build(A, B, Z, deep, k, side):
    """Pânza de 1,2 mm: fața, spatele și cantul buzei. (vârfuri, normale, triunghiuri)"""
    e, t, d = axes(k)
    xy = e+A.ravel()[:, None]*t+B.ravel()[:, None]*d
    m, q = A.shape
    top = np.c_[xy, Z.ravel()]
    back = top+[0, 0, THICK]
    g = np.arange(m*q).reshape(m, q)
    a, b, c, s = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
    f = np.vstack([np.c_[a, b, c], np.c_[a, c, s]])
    G = np.cross(top[f[:, 1]]-top[f[:, 0]], top[f[:, 2]]-top[f[:, 0]])
    if G[:, 2].sum() > 0:
        f, G = f[:, ::-1], -G
    n = np.zeros_like(top)
    for j in range(3):
        np.add.at(n, f[:, j], G)
    n /= np.linalg.norm(n, axis=1)[:, None]
    V, N, F = [top, back], [n, -n], [f, f[:, ::-1]+m*q]
    base = 2*m*q
    for w0, rim in ((deep, g[-1]), (0, g[:, 0]), (0, g[:, -1])):
        r = len(rim)
        run = np.gradient(top[rim], axis=0)
        out = np.c_[run[:, 1], -run[:, 0], 0*run[:, 0]]
        inner = top[g[m//2, q//2]]
        out *= np.sign((out*(top[rim]-inner)).sum(1).sum())
        out /= np.linalg.norm(out, axis=1)[:, None]
        V += [top[rim], back[rim]+np.c_[0*rim, 0*rim, 0*rim+w0]]
        N += [out, out]
        j = np.arange(r-1)
        w = np.vstack([np.c_[j, j+1, r+j+1], np.c_[j, r+j+1, r+j]])+base
        P = np.vstack(V)
        turn = (np.cross(P[w[:, 1]]-P[w[:, 0]], P[w[:, 2]]-P[w[:, 0]])*np.vstack(N)[w[:, 0]]).sum(1) < 0
        w[turn] = w[turn][:, ::-1]
        F.append(w)
        base += 2*r
    V, N, F = np.vstack(V)*[1, 1, side], np.vstack(N)*[1, 1, side], np.vstack(F)
    F = F[:, ::-1] if side < 0 else F
    keep = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1) > 1e-4
    return V, N, F[keep]


def seal_front(v, side):
    """Garnitura 117/110 sub racordul de deasupra broaștei: turtită, lipită de tablă."""
    e, t, d = axes(FRONT)
    a, b, z = (v[:, :2]-e)@t, (v[:, :2]-e)@d, v[:, 2]*side
    m = ease((a-UP+8)/10)*(1-ease((a-70)/22))*(1-ease((abs(b)-90)/30))        # numai lângă broască
    return np.c_[v[:, :2], side*np.where(z < 748.5, 748.5-(748.5-z)*(1-.5*m), z)]


def seal_rear(v, side):
    """Garnitura 129/123: V46 o ridicase cu 8 mm de pe tablă în dreptul colțului; acum stă pe ea, turtită, sub panou."""
    e, t, d = axes(REAR)
    a, b, z = (v[:, :2]-e)@t, (v[:, :2]-e)@d, v[:, 2]*side
    m = ease((a-UP+10)/14)*(1-ease((a-88)/26))*(1-ease((abs(b)-90)/30))        # numai lângă broască
    low = np.interp(a, [34, 50, 75, 100], [745.5, 744, 740.5, 739])          # talpa pe tabla interioară
    band, here = np.round(a/3), abs(b) < 90
    if not here.any():
        return v
    rows = np.unique(band[here])
    top = np.interp(a, rows*3, gaussian_filter1d(np.array([z[here & (band == q)].max() for q in rows]), 1.5))
    new = low-(top-z)*.5
    return np.c_[v[:, :2], side*(z+(new-z)*m)]


def patch(atlas):
    for j, side in enumerate((1, -1)):
        for k in (FRONT, REAR):
            i, s = k['panel'][j], k['strip'][j]
            e, t, d = axes(k)
            fn = seal_front if k is FRONT else seal_rear
            atlas.parts(s)[:] = [atlas.place(q, fn(atlas.data_of(q)[0], side)) for q in atlas.parts(s)]
            local = lambda v: np.c_[(v[:, :2]-e)@t, (v[:, :2]-e)@d, v[:, 2]*side]
            seal = np.vstack([local(q[0])[q[2]] for q in map(atlas.data_of, atlas.parts(s))])
            seal = seal[(abs(seal[:, :, 0]).max(1) < 130) & (seal[:, :, 1].min(1) < 100)]
            v, n, f, c, uv = atlas.data_of(atlas.parts(i)[0])
            assert c is None
            T = local(v)[f]
            done = []
            for g in PATCHES:
                if g['k'] is not k:
                    continue
                a0, a1 = g['edge'][0][0], g['edge'][-1][0]
                near = T[(T[:, :, 0].max(1) > a0-8) & (T[:, :, 0].min(1) < a1+8) & (T[:, :, 1].min(1) < 100)]
                done.append(build(*surface(near, g, seal), k, side))
                cut(atlas, i, [(a0, -40), (a1, -40), (a1, g['cut'][1]), (a0, g['cut'][0])], k)
            p, rest = atlas.parts(i)[0], atlas.parts(i)[1:]
            v, n, f, c, uv = atlas.data_of(p)
            fit = None if uv is None else np.linalg.lstsq(np.c_[v, np.ones(len(v))], uv, rcond=None)[0]
            for V, N, F in done:
                f = np.vstack([f, F+len(v)])
                v, n = np.vstack([v, V]), np.vstack([n, N])
                if uv is not None:
                    uv = np.vstack([uv, np.c_[V, np.ones(len(V))]@fit])
            atlas.parts(i)[:] = [atlas.primitive(p['material'], v, n, f, None, uv), *rest]


def parts():
    return {}
