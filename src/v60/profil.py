"""Profil de cauciuc sau tablă tras de-a lungul unui traseu: secțiunea (u, v) urmează linia, cu v spre `up`."""
import numpy as np
from manifold3d import CrossSection


def resample(points, step=6.):
    p = np.asarray(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(int(np.ceil(s[-1]/step)), 1)+1)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1), t


def swept(section, points, up=(0, 1, 0), step=6.):
    """`up` este un vector sau câte unul pentru fiecare punct al traseului; u = up × direcție."""
    p, t = resample(points, step)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.asarray(up, float)
    if up.ndim == 2:
        q = np.asarray(points, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        up = np.stack([np.interp(t, s, up[:, k]) for k in range(3)], 1)
    side = np.cross(np.broadcast_to(up, p.shape), d)
    side /= np.linalg.norm(side, axis=1)[:, None]
    top = np.cross(d, side)

    def move(v):
        z = np.clip(v[:, 2], 0, t[-1])
        f = lambda a: np.stack([np.interp(z, t, a[:, k]) for k in range(3)], 1)
        return f(p)+v[:, :1]*f(side)+v[:, 1:2]*f(top)
    return section.extrude(t[-1], len(t)-2 if len(t) > 2 else 0).warp_batch(move)


def union2(*items):
    out = items[0]
    for s in items[1:]:
        out = out+s
    return out


def ring2(x, y, r, n=24):
    return CrossSection.circle(r, n).translate([x, y])
