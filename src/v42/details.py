"""Detalii după fotografiile mașinii proprietarului: locașurile mânerelor, bagheta ușilor spate, capacele de roți, mânerul hayonului.

Cotele sunt estimate din fotografii, prin raport cu piesele vecine din model.
"""
import numpy as np
from manifold3d import CrossSection, triangulate
from skin import surface, weld, write
from solid import loft

SILVER, RIM, SATIN_BLACK, PAINT = 100, 189, 185, 'Vopsea 355'
CUPS = {1200: (-1, 37.5, 822.), 1201: (1, 37.5, 822.), 1202: (-1, 958., 844.), 1203: (1, 958., 844.)}
HALF = 59., 40.5                                               # semiaxele locașului, ca în V41
PROFILE = [(1.035, 0), (1.01, .5), (.985, 2), (.96, 5), (.925, 11), (.87, 18.5), (.79, 25), (.67, 29.5), (.5, 32), (.3, 33), (.12, 33.4)]


def outline(cx, cy, s, n=72, power=2.7):
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    c, q = np.cos(t), np.sin(t)
    return np.c_[cx+s*HALF[0]*np.sign(c)*abs(c)**(2/power), cy+s*HALF[1]*np.sign(q)*abs(q)**(2/power)]


def signed(p):
    """Aria cu semn a unui contur, în planul X-Y."""
    return .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])


def loops(f, u):
    """Cea mai mare buclă de margine a unui petic. Buclele mici sunt goluri vechi din tablă, acoperite de locașul nou."""
    e = {(a, b) for t in f for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    nxt = {}
    for a, b in e:
        if (b, a) not in e:
            nxt.setdefault(a, []).append(b)
    rings, path = [], [next(iter(nxt))]
    while True:
        if nxt.get(path[-1]):
            b = nxt[path[-1]].pop()
            if b in path:                                      # închide o buclă simplă
                k = path.index(b)
                rings.append(path[k:])
                path = path[:k+1]
            else:
                path.append(b)
        else:
            left = [a for a, q in nxt.items() if q]
            if not left:
                break
            path = [left[0]]
    return np.array(max(rings, key=lambda r: abs(signed(u[r]))))


def cup(atlas, i):
    """Înlocuiește locașul cu fațete printr-unul rotunjit, cusut pe marginea tablei rămase."""
    side, cx, cy = CUPS[i]
    parts = atlas.parts(i)
    k = max((k for k, p in enumerate(parts) if atlas.g['materials'][p['material']]['name'] == PAINT),
            key=lambda k: len(atlas.data_of(parts[k])[2]))
    v, n, f, c, t = atlas.data_of(parts[k])
    assert t is None
    u, _, w = weld(v, f)
    g = w[f]
    q = np.linspace(0, 1, 9)
    bary = np.array([(x, y, 1-x-y) for x in q for y in q if x+y < 1+1e-9])
    p = np.einsum('sj,fjk->sfk', bary, v[f])                   # și triunghiurile mari care doar traversează locașul
    lip = CrossSection([outline(cx, cy, PROFILE[0][0]+.004)])
    for grow in (1.05, 1.08, 1.11, 1.14, 1.17, 1.2, 1.24, 1.28):   # crăpăturile vechi din tablă nu trebuie să taie buza
        r = (abs(p[:, :, 0]-cx)/(HALF[0]*grow))**2.7+(abs(p[:, :, 1]-cy)/(HALF[1]*grow))**2.7
        gone = ((r < 1) & (abs(p[:, :, 2]) > 735)).any(0)
        ring = loops(g[gone], u)
        hole = u[ring]                                         # ordinea păstrează orientarea fețelor
        if (lip-CrossSection([hole[::1 if signed(hole) > 0 else -1, :2]])).area() < 1e-6:
            break
    else:
        raise ValueError(f'{i}: tabla nu lasă loc buzei')
    area = signed(hole)
    e = v[f]
    m = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    p = np.vstack([outline(cx, cy, q) for q in (1.05, 1.08)])
    z = surface(e, m, p[:, 0], p[:, 1], side=side)
    ok = np.isfinite(z) & (abs(z-np.nanmedian(z)) < 25)
    assert ok.mean() > .7, (i, ok.mean())
    plane = np.linalg.lstsq(np.c_[p, np.ones(len(p)), p[:, 1]**2][ok], z[ok], rcond=None)[0]   # tabla din jur, ușor curbată
    depth = lambda p: np.c_[p, np.ones(len(p)), p[:, 1]**2]@plane
    inner = [outline(cx, cy, s) for s, d in PROFILE]
    rows = [np.c_[p, depth(p)-side*d] for p, (s, d) in zip(inner, PROFILE)]
    # inelul dintre tablă și buză
    a, b = hole[:, :2], inner[0]
    flat = np.vstack([a, b])
    tri = triangulate([a if area > 0 else a[::-1], b[::-1]])
    index = np.r_[np.arange(len(a)) if area > 0 else np.arange(len(a))[::-1], len(a)+np.arange(len(b))[::-1]]
    tri = index[np.asarray(tri)]
    q = flat[tri]
    total = abs(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])).sum()/2
    lip = abs(signed(b))
    assert abs(total-(abs(area)-lip)) < 1, (i, 'inelul nu umple exact spațiul dintre tablă și buză', total, abs(area)-lip)
    m = len(b)
    pts = np.vstack([hole]+rows+[[[cx, cy, rows[-1][:, 2].mean()]]])
    faces = [tri]
    q = np.arange(m)
    for j in range(len(rows)-1):
        o, s = len(a)+j*m+q, len(a)+j*m+(q+1) % m
        faces += [np.c_[o, s, s+m], np.c_[o, s+m, o+m]]
    o = len(a)+(len(rows)-1)*m
    faces.append(np.c_[o+q, o+(q+1) % m, np.full(m, len(pts)-1)])
    faces = np.vstack(faces)
    e = pts[faces]
    normal = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0])
    flip = normal[:, 2]*side < 0
    faces[flip] = faces[flip][:, ::-1]
    size = np.linalg.norm(normal, axis=1)
    faces, normal = faces[size > 1e-6], (normal*np.where(flip, -1, 1)[:, None])[size > 1e-6]
    acc = np.zeros(pts.shape)
    for j in range(3):
        np.add.at(acc, faces[:, j], normal)
    acc /= np.maximum(np.linalg.norm(acc, axis=1), 1e-9)[:, None]
    gx, gy = plane[0], plane[1]+2*plane[3]*cy
    base = np.array([-gx, -gy, 1.])*side
    acc[:len(a)+m] = base/np.linalg.norm(base)                 # buza rămâne tangentă la tablă
    for j, x in enumerate(ring):                               # pe cusătură, normalele tablei din jur
        near = n[np.unique(f[~gone][g[~gone] == x])] if (g[~gone] == x).any() else acc[j:j+1]
        near = near[near@(base/np.linalg.norm(base)) > .8]
        if len(near):
            acc[j] = near.mean(0)/np.linalg.norm(near.mean(0))
    keep = f[~gone]
    used, back = np.unique(keep, return_inverse=True)
    vv, nn = np.vstack([v[used], pts]), np.vstack([n[used], acc])
    cc = None if c is None else np.vstack([c[used], np.tile(np.median(c[used], axis=0), (len(pts), 1))])
    ff = np.vstack([back.reshape(-1, 3), faces+len(used)])
    parts[k] = atlas.primitive(parts[k]['material'], vv, nn, ff, cc)


def trim(atlas, i, side):
    """Bagheta ușii spate ajunge la marginea ușii, iar bandoul aripii primește capătul ei scurt."""
    cover = [p for p in atlas.parts(i) if p['material'] == 22][0]
    v, _, f, *_ = atlas.data_of(cover)
    t = v[f]
    m = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    z = lambda x, y: surface(t, m, x, y, side=side)
    parts = atlas.parts(i)
    for k, p in enumerate(parts):
        if p['material'] in (177, 178):
            v, n, f, c, uv = atlas.data_of(p)
            far = v[:, 0] > 800
            x = np.where(far, 800+(v[:, 0]-800)*(896-800)/(837-800), v[:, 0])
            y = v[:, 1]
            xs = np.linspace(800, 897, 60)
            line = lambda q: np.interp(q, xs, z(xs, np.full(60, 505.)))
            assert np.isfinite(line(xs)).all(), i
            v[far, 2] += (line(x)-line(v[:, 0]))[far]
            v[:, 0] = x
            parts[k] = atlas.primitive(p['material'], v, n, f, c, uv)


def update(atlas):
    changed = {}
    for i in CUPS:
        cup(atlas, i)
    for i, side in ((143, -1), (144, 1)):
        trim(atlas, i, side)
    # Capacele de roți: disc gri mat, buză și stea satinate.
    tone = {326: (SILVER, RIM), 327: (SILVER, RIM)}
    for base in (326, 330, 334, 338):
        for i, kind in ((base, 326), (base+1, 327)):
            disc, edge = tone[kind]
            for p in atlas.parts(i):
                p['material'] = {189: disc, 177: edge, 52: edge}.get(p['material'], p['material'])
            changed[i] = 'Discul este gri mat, iar buza și steaua sunt satinate, ca pe mașina proprietarului.'
    # Mânerul lat de deasupra numărului și locul liber pentru banda decorativă.
    prof = [(2160, 767), (2172, 767), (2180, 764), (2184, 759), (2183, 753), (2177, 749), (2160, 749)]
    rows = []
    for z in np.r_[-298, -294, np.linspace(-285, 285, 21), 294, 298]:
        s = np.interp(abs(z), (285, 294, 298), (1, .85, .5))
        rows.append([(2160+(x-2160)*s-1.2e-5*z*z, 758+(y-758)*(.5+.5*s), z) for x, y in prof])
    parts = []
    for p in atlas.parts(874):
        v, n, f, c, uv = atlas.data_of(p)
        if p['material'] in (178, 180, 185):                   # cele trei șnururi continue din V17 fac loc benzii
            u, g, w = weld(v, f)
            root = np.arange(len(u))
            while True:                                        # componente conexe
                low = root[g].min(1)
                new = root.copy()
                for j in range(3):
                    np.minimum.at(new, g[:, j], low)
                if (new == root).all():
                    break
                root = new
            drop = np.zeros(len(u), bool)
            for r in np.unique(root):
                q = u[root == r]
                drop[root == r] = np.ptp(q[:, 2]) > 1000 and 755 < q[:, 1].min() and q[:, 1].max() < 790
            f = f[~drop[w[f]].any(1)]
            if not len(f):
                continue
            use, back = np.unique(f, return_inverse=True)
            v, n, f = v[use], n[use], back.reshape(-1, 3)
            c, uv = (None if q is None else q[use] for q in (c, uv))
            p = atlas.primitive(p['material'], v, n, f, c, uv)
        parts.append(p)
    write(atlas, 874, {SATIN_BLACK: [loft(rows)]}, parts)
    changed[874] = 'Banda din două linii continuă pe portbagaj, iar mânerul lat stă deasupra numărului.'
    return changed
