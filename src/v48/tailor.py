"""Croitorie pe plasele vechi: tăiere cu plane și ridicare locală, cu păstrarea culorilor și a coordonatelor de textură."""
import numpy as np


def _split(poly, axis, at, sign):
    """Împarte un poligon; prima parte are sign·(coordonată − at) ≥ 0."""
    keep, rest = [], []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        da, db = sign*(a[axis]-at), sign*(b[axis]-at)
        if da >= 0:
            keep.append(a)
        if da <= 0:
            rest.append(a)
        if da*db < 0:
            q = a+(b-a)*(da/(da-db))
            keep.append(q), rest.append(q)
    return keep, rest


def carve(data, f, lo, hi):
    """Scoate din triunghiuri cutia [lo, hi]. `data` are pozițiile pe primele trei coloane."""
    t = data[f]
    hit = (t[:, :, :3].max(1) > lo).all(1) & (t[:, :, :3].min(1) < hi).all(1)
    out = []
    for tri in t[hit]:
        poly = list(tri)
        for axis in range(3):
            for at, sign in ((lo[axis], 1), (hi[axis], -1)):
                if len(poly) < 3 or not np.isfinite(at):
                    continue
                poly, rest = _split(poly, axis, at, sign)
                out += [(rest[0], rest[j], rest[j+1]) for j in range(1, len(rest)-1)]
    return t[~hit], out


def join(kept, new, width):
    soup = np.concatenate([kept.reshape(-1, 3, width), np.array(new, float).reshape(-1, 3, width)]).reshape(-1, width)
    data, index = np.unique(soup.round(6), axis=0, return_inverse=True)
    return data, index.reshape(-1, 3)


def pack(v, n, color, uv):
    return np.hstack([q for q in (v, n, color, uv) if q is not None])


def unpack(data, color, uv):
    v, n = data[:, :3], data[:, 3:6]
    n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    k = 6+(0 if color is None else color.shape[1])
    return v, n, None if color is None else data[:, 6:k], None if uv is None else data[:, k:]


def clip(atlas, i, lo, hi):
    """Scoate dintr-o piesă tot ce cade în cutia [lo, hi], tăind triunghiurile la margine."""
    atlas.parts(i)[:] = [q for p in atlas.parts(i) for q in [outside(atlas, p, lo, hi)] if q is not None]


def outside(atlas, p, lo, hi, material=None):
    """Bucata din primitiva p rămasă în afara cutiei [lo, hi], sau None."""
    v, n, f, color, uv = atlas.data_of(p)
    kept, new = carve(pack(v, n, color, uv), f, np.asarray(lo, float), np.asarray(hi, float))
    if not len(kept) and not new:
        return None
    data, g = join(kept, new, 6+sum(q.shape[1] for q in (color, uv) if q is not None))
    a, b, c, d = unpack(data, color, uv)
    return atlas.primitive(p['material'] if material is None else material, a, b, g, c, d)


def bump(atlas, i, box, rise, size=14.):
    """Ridică local o piesă: `rise(x, y, z)` dă noua înălțime. Muchiile din jurul zonei se împart la fel pe ambele părți."""
    (x0, z0), (x1, z1) = box
    inside = lambda t: (t[:, :, 0].max(1) > x0) & (t[:, :, 0].min(1) < x1) & (t[:, :, 2].max(1) > z0) & (t[:, :, 2].min(1) < z1)
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, color, uv = atlas.data_of(p)
        if not inside(v[f]).any():
            continue
        t = pack(v, n, color, uv)[f]
        for _ in range(14):
            e = np.linalg.norm(t[:, :, :3]-np.roll(t[:, :, :3], -1, 1), axis=2)
            big = (e.max(1) > size) & inside(t[:, :, :3])
            if not big.any():
                break
            a, b, c = t[big].transpose(1, 0, 2)
            j = e[big].argmax(1)[:, None]
            q0, q1, q2 = np.where(j == 0, a, np.where(j == 1, b, c)), np.where(j == 0, b, np.where(j == 1, c, a)), np.where(j == 0, c, np.where(j == 1, a, b))
            m = (q0+q1)/2
            t = np.concatenate([t[~big], np.stack([q0, m, q2], 1), np.stack([m, q1, q2], 1)])
        w = t.shape[2]
        data, index = np.unique(t.reshape(-1, w).round(6), axis=0, return_inverse=True)
        g = index.reshape(-1, 3)
        y = rise(data[:, 0], data[:, 1], data[:, 2])
        moved = np.abs(y-data[:, 1]) > .01
        data[:, 1] = y
        if moved.any():                                     # normale noi doar unde s-a mișcat ceva
            c = np.cross(data[g[:, 1], :3]-data[g[:, 0], :3], data[g[:, 2], :3]-data[g[:, 0], :3])
            pos, same = np.unique(data[:, :3].round(2), axis=0, return_inverse=True)
            s = np.zeros((len(pos), 3))
            face = data[g[:, 0], 3:6]
            c *= np.where((c*face).sum(1) < 0, -1, 1)[:, None]
            np.add.at(s, same.ravel()[g].ravel(), np.repeat(c, 3, 0))
            new = s[same.ravel()]/np.maximum(np.linalg.norm(s[same.ravel()], axis=1), 1e-9)[:, None]
            flip = (new*data[:, 3:6]).sum(1) < 0
            data[moved, 3:6] = np.where(flip[:, None], -new, new)[moved]
        a, b, c, d = unpack(data, color, uv)
        atlas.parts(i)[k] = atlas.primitive(p['material'], a, b, g, c, d)
