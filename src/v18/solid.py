"""Corpuri și suprafețe comune. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii."""
import numpy as np
from manifold3d import CrossSection, Manifold, Mesh


def mesh(solid, angle=38):
    """Vârfuri, normale și fețe. Muchiile peste `angle` grade rămân vii."""
    m = solid.to_mesh()
    return shade(np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(int), angle)


def shade(v, f, angle=38):
    """Normale pe colț: media ponderată cu unghiul a fețelor vecine sub pragul de muchie."""
    key, w = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    w = w.ravel()[f]
    f = f[(w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 2] != w[:, 0])]
    w = w[(w[:, 0] != w[:, 1]) & (w[:, 1] != w[:, 2]) & (w[:, 2] != w[:, 0])]
    p = v[f]
    cross = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    size = np.linalg.norm(cross, axis=1)
    good = size > 1e-9
    f, w, p, cross = f[good], w[good], p[good], cross[good]/size[good, None]
    e1, e2 = np.roll(p, -1, 1)-p, np.roll(p, 1, 1)-p
    e1, e2 = (e/np.maximum(np.linalg.norm(e, axis=2), 1e-12)[..., None] for e in (e1, e2))
    weight = np.arccos(np.clip((e1*e2).sum(2), -1, 1)).ravel()
    corner, face = w.ravel(), np.repeat(np.arange(len(f)), 3)
    order = np.argsort(corner, kind='stable')
    start = np.searchsorted(corner[order], np.arange(len(key)+1))
    normals, limit = np.zeros((len(corner), 3)), np.cos(np.radians(angle))
    for a, b in zip(start[:-1], start[1:]):
        c = order[a:b]
        if len(c):
            m = cross[face[c]]
            normals[c] = ((m@m.T > limit)*weight[c]) @ m
    normals /= np.maximum(np.linalg.norm(normals, axis=1), 1e-12)[:, None]
    data, index = np.unique(np.round(np.c_[p.reshape(-1, 3), normals], 5), axis=0, return_inverse=True)
    return data[:, :3], data[:, 3:]/np.linalg.norm(data[:, 3:], axis=1)[:, None], index.reshape(-1, 3)


def merge(*items):
    v, n, f, k = [], [], [], 0
    for a, b, c in items:
        v.append(a); n.append(b); f.append(c+k); k += len(a)
    return np.vstack(v), np.vstack(n), np.vstack(f)


def hull(points):
    return Manifold.hull_points(np.asarray(points, 'f4'))


def box(lo, hi):
    return Manifold.cube(np.subtract(hi, lo).tolist()).translate(list(lo))


def cylinder(a, b, r1, r2=None, n=48):
    """Con sau cilindru între două puncte."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    h = np.linalg.norm(d)
    z = d/h
    x = np.cross([0, 1, 0] if abs(z[1]) < .9 else [1, 0, 0], z)
    x /= np.linalg.norm(x)
    return Manifold.cylinder(h, r1, r1 if r2 is None else r2, n).transform(np.c_[x, np.cross(z, x), z, a].tolist())


def smooth_path(points, step=6, radius=45):
    """Polilinie cu coturi rotunjite, la pas aproape constant."""
    p = [np.asarray(q, float) for q in points]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        r = min(radius, .48*np.linalg.norm(b-a), .48*np.linalg.norm(c-b))
        q0, q1 = b+(a-b)/np.linalg.norm(a-b)*r, b+(c-b)/np.linalg.norm(c-b)*r
        t = np.linspace(0, 1, 9)[:, None]
        out.extend((1-t)**2*q0+2*t*(1-t)*b+t**2*q1)
    out.append(p[-1])
    out = np.array(out)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    k = np.linspace(0, s[-1], max(int(s[-1]/step), 2)+1)
    return np.c_[[np.interp(k, s, out[:, j]) for j in range(3)]].T


def sweep(path, profile, closed=False, up=(0, 1, 0)):
    """Profil 2D (u, w) purtat pe traseu, cu reper transportat paralel. Întoarce un Manifold."""
    path, profile = np.asarray(path, float), np.asarray(profile, float)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(up, t[0])
    u /= np.linalg.norm(u)
    rings = []
    for q, d in zip(path, t):
        u = u-d*(u@d)
        u /= np.linalg.norm(u)
        rings.append(q+profile[:, :1]*u+profile[:, 1:]*np.cross(d, u))
    return loft(rings)


def loft(rings, closed=False):
    """Leagă inele cu același număr de puncte. Deschis: capete plate; închis: ultimul inel se leagă de primul."""
    rings = np.asarray(rings, float)
    m, k = rings.shape[:2]
    v, f = rings.reshape(-1, 3), []
    for i in range(m if closed else m-1):
        for j in range(k):
            a, b, c, d = i*k+j, i*k+(j+1) % k, ((i+1) % m)*k+j, ((i+1) % m)*k+(j+1) % k
            f += [(a, b, c), (b, d, c)]
    if not closed:
        v = np.vstack([v, rings[0].mean(0), rings[-1].mean(0)])
        for j in range(k):
            f += [(m*k, (j+1) % k, j), (m*k+1, (m-1)*k+j, (m-1)*k+(j+1) % k)]
    f = np.array(f)
    p = v[f]
    if np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() < 0:
        f = f[:, ::-1]
    s = Manifold(Mesh(np.asarray(v, 'f4'), f.astype('u4')))
    assert s.status().name == 'NoError', s.status()
    return s


def circle(r, n=32):
    a = np.linspace(0, 2*np.pi, n, endpoint=False)
    return np.c_[r*np.cos(a), r*np.sin(a)]


def rounded(w, h, r, n=6):
    """Dreptunghi cu colțuri rotunjite, centrat."""
    out = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        a = np.radians(np.linspace(a0, a0+90, n))
        out.append(np.c_[cx+r*np.cos(a), cy+r*np.sin(a)])
    return np.vstack(out)


def ray_depth(triangles, axis, u, w, outward):
    """Prima suprafață din exterior pe `axis`, la coordonatele (u, w) ale celorlalte două axe. NaN dacă lipsește."""
    i, j = [k for k in range(3) if k != axis]
    a, b, c = triangles.transpose(1, 0, 2)
    p = np.array([u, w])
    e1, e2, r = b[:, [i, j]]-a[:, [i, j]], c[:, [i, j]]-a[:, [i, j]], p-a[:, [i, j]]
    det = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        s = (r[:, 0]*e2[:, 1]-r[:, 1]*e2[:, 0])/det
        t = (e1[:, 0]*r[:, 1]-e1[:, 1]*r[:, 0])/det
        hit = (s >= -1e-9) & (t >= -1e-9) & (s+t <= 1+1e-9)
    if not hit.any():
        return np.nan
    q = a[hit, axis]+s[hit]*(b-a)[hit, axis]+t[hit]*(c-a)[hit, axis]
    return q.max() if outward > 0 else q.min()
