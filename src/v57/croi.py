"""Deformări netede pe plasele vechi: pozițiile trec prin `fn`, iar normalele prin derivata ei, deci muchiile vii rămân vii."""
import numpy as np
from tailor import pack, unpack


def ease(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def _split(t, size, inside):
    """Împarte muchiile lungi din zona dată; punctele noi cad la fel pe ambele triunghiuri vecine."""
    for _ in range(16):
        e = np.linalg.norm(t[:, :, :3]-np.roll(t[:, :, :3], -1, 1), axis=2)
        big = (e.max(1) > size) & inside(t[:, :, :3])
        if not big.any():
            break
        a, b, c = t[big].transpose(1, 0, 2)
        j = e[big].argmax(1)[:, None]
        q0, q1, q2 = np.where(j == 0, a, np.where(j == 1, b, c)), np.where(j == 0, b, np.where(j == 1, c, a)), np.where(j == 0, c, np.where(j == 1, a, b))
        m = (q0+q1)/2
        t = np.concatenate([t[~big], np.stack([q0, m, q2], 1), np.stack([m, q1, q2], 1)])
    return t


def warp(atlas, i, fn, box=None, size=None, only=None):
    """`fn(p)` primește și întoarce poziții N×3 în mm. `box` și `size` cer întâi împărțirea triunghiurilor mari din zonă."""
    for k, p in enumerate(atlas.parts(i)):
        if only is not None and k not in only:
            continue
        v, n, f, color, uv = atlas.data_of(p)
        if size:
            lo, hi = np.asarray(box, float)
            t = _split(pack(v, n, color, uv)[f], size, lambda q: ((q.max(1) > lo) & (q.min(1) < hi)).all(1))
            data, f = np.unique(t.reshape(-1, t.shape[2]).round(6), axis=0, return_inverse=True)
            f = f.reshape(-1, 3)
            v, n, color, uv = unpack(data, color, uv)
        v, n = np.asarray(v, float), np.asarray(n, float)
        w = fn(v)
        moved = np.abs(w-v).max(1) > 1e-4
        if not moved.any():
            if size:                                        # numai împărțirea triunghiurilor
                atlas.parts(i)[k] = atlas.primitive(p['material'], v, n, f, color, uv)
            continue
        J = np.stack([(fn(v[moved]+e)-fn(v[moved]-e))/1. for e in np.eye(3)*.5], 2)
        c = np.linalg.inv(J+np.eye(3)*1e-6).transpose(0, 2, 1)@n[moved][:, :, None]
        c = c[:, :, 0]*np.sign(np.linalg.det(J))[:, None]
        n = n.copy()
        n[moved] = c/np.maximum(np.linalg.norm(c, axis=1), 1e-9)[:, None]
        atlas.parts(i)[k] = atlas.primitive(p['material'], w, n, f, color, uv)


def turned(profile, origin, axis, n=72):
    """Corp de rotație; un profil care începe și se termină în afara axei dă un inel cu gaura liberă, nu un disc plin."""
    from bay import turned as solid
    from kit import circle, loft
    if min(profile[0][1], profile[-1][1]) < .01:
        return solid(profile, origin, axis, n)
    m = np.asarray(axis, float)/np.linalg.norm(axis)
    x = np.cross(m, [0, 1, 0] if abs(m[1]) < .9 else [1, 0, 0])
    x /= np.linalg.norm(x)
    y, c = np.cross(m, x), circle(1, n)
    rings = [np.asarray(origin, float)+m*h+(c[:, :1]*x+c[:, 1:]*y)*r for h, r in profile]
    s = loft(rings, closed=True)
    return s if s.volume() > 0 else loft(rings[::-1], closed=True)
