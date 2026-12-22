"""Canale goale cu secțiune variabilă, pentru carcasa de încălzire și conducte.

Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii.
"""
import numpy as np
from forms import *

BOX, DUCT, FOAM, TAN, WHITE, BRASS, GOLD, CORE, GRILLE = 56, 57, 58, 211, 48, 117, 200, 60, 61


def spline(values, n):
    """Interpolare Catmull–Rom centripetă simplă prin valorile date, n pași pe segment."""
    q = np.asarray(values, float)
    p = np.vstack([2*q[0]-q[1], q, 2*q[-1]-q[-2]])
    out = []
    for i in range(1, len(p)-2):
        for t in np.arange(n)/n:
            a, b, c, d = p[i-1:i+3]
            out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[p[-2]])


def section(w, h, r, n=5):
    r = min(r, w/2-.05, h/2-.05)
    return rounded(w, h, r, n)


def duct(stations, steps=6, wall=2., ribs=None, corner=5, solid=False):
    """Canal prin stații (centru, direcția lățimii, lățime, înălțime, rază).

    `ribs` = (început, sfârșit, număr, amplitudine): burduf pe porțiunea dată, ca fracții din lungime.
    Capetele rămân deschise.
    """
    raw = np.array([[*c, *(np.asarray(u, float)/np.linalg.norm(u)), w, h, r] for c, u, w, h, r in stations], float)
    path = spline(raw, steps)
    if ribs:
        a, b, count, amp = ribs
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :3], axis=0), axis=1))]
        s /= s[-1]
        k = a+(b-a)*np.arange(count*4+1)/(count*4)
        t = np.r_[s[s < a-1e-4], k, s[s > b+1e-4]]
        wave = np.where((t >= a) & (t <= b), amp*np.array([0, 1, 1, 0])[np.rint((t-a)/(b-a)*count*4).astype(int) % 4], 0)
        path = np.c_[[np.interp(t, s, path[:, j]) for j in range(path.shape[1])]].T
    else:
        wave = np.zeros(len(path))
    c = path[:, :3]
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    outer, inner = [], []
    for k, (row, t, e) in enumerate(zip(path, d, wave)):
        u = row[3:6]-t*(row[3:6]@t)
        u /= np.linalg.norm(u)
        v = np.cross(t, u)
        w, h, r = row[6:]
        ring = section(w+2*e, h+2*e, r+e, corner)
        outer.append(row[:3]+ring[:, :1]*u+ring[:, 1:]*v)
        if wave[k] == 0 or not ribs:
            hole = section(w-2*wall, h-2*wall, max(r-wall, .6), corner)
            q = row[:3]+t*(-1 if k == 0 else 1 if k == len(path)-1 else 0)
            inner.append(q+hole[:, :1]*u+hole[:, 1:]*v)
    body = loft(outer)
    return body if solid else body-loft(inner)


def collar(center, normal, u, w, h, r, depth, thick, wall=2.):
    """Ramă dreptunghiulară rotunjită la gura unui canal; `normal` arată spre exterior."""
    m = frame(center, u, np.cross(normal, u))
    a = CrossSection([section(w+2*thick, h+2*thick, r+thick, 6)])
    b = CrossSection([section(w-2*wall, h-2*wall, max(r-wall, 1), 6)])
    return (a-b).extrude(depth).transform(m)


def octagon(half, low, high, top, bottom, grow=0.):
    """Conturul gurii dinspre motor, în Z și Y: colțuri mari sus, mici jos."""
    pts = [(-half+bottom, low), (half-bottom, low), (half, low+bottom), (half, high-top), (half-top*.92, high), (-half+top*.92, high), (-half, high-top), (-half, low+bottom)]
    s = poly([(*p, 9) for p in pts], 4)
    return s.offset(grow) if grow else s


def along_x(cs, x0, x1):
    """Extrudează un contur dat în Z, Y de-a lungul lui X."""
    return cs.extrude(x1-x0).transform([[0, 0, -1, x1], [0, 1, 0, 0], [1, 0, 0, 0]])


def ring_hull(*items):
    """Corp convex prin contururi Z, Y la poziții X diferite."""
    pts = []
    for cs, x in items:
        for c in cs.to_polygons():
            pts.append(np.c_[np.full(len(c), x), c[:, 1], c[:, 0]])
    return hull(np.vstack(pts))


def rect(z0, z1, y0, y1, r=6):
    return poly([(z0, y0, r), (z1, y0, r), (z1, y1, r), (z0, y1, r)], r)


def flip(s):
    """Oglindire stânga–dreapta."""
    return s.mirror([0, 0, 1])
