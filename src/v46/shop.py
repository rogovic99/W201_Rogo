"""Unelte pentru mecanismele ușilor. Milimetri, axe glTF. Totul se construiește pe partea stângă (Z pozitiv) și se oglindește."""
import numpy as np
from bay import *
from forms import *
from manifold3d import JoinType

BLACKPL, BLACKST, PAINT, YELLOW, NATURAL, CREAM, WHITE, BLUEPL, CAST_ALU, SHEET, DARKGALV, ROPE, REDPL, PINION, BLACKRUB, ENAMELED = 4, 2, 15, 16, 48, 155, 152, 242, 0, 17, 18, 103, 27, 76, 14, 180


def flipped(groups):
    return {m: [flip(s) for s in items] for m, items in groups.items()}


def plane(points, scale, origin, turn=0., mirror=False, at=(0., 0.)):
    """Puncte citite în pixeli dintr-o fotografie → milimetri în planul X, Y al ușii. `mirror`: fotografia este văzută din habitaclu."""
    q = (np.atleast_2d(np.asarray(points, float))-origin)/scale*[-1 if mirror else 1, -1]
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    return q@np.array([[c, s], [-s, c]])+at


def disc(p, r, n=32):
    return CrossSection.circle(r, n).translate([float(p[0]), float(p[1])])


def bar(a, b, r, r2=None, n=20):
    """Contur convex în jurul unui segment, cu raze diferite la capete."""
    return CrossSection.batch_hull([disc(a, r, n), disc(b, r if r2 is None else r2, n)])


def trail(points, r, n=16):
    return joined(bar(a, b, r, n=n) for a, b in zip(points, points[1:]))


def joined(items):
    return CrossSection.batch_boolean(list(items), OpType.Add)


def shape(points, r=0.):
    """Contur din puncte, cu colțurile rotunjite la raza r."""
    points = [list(map(float, p)) for p in points]
    c = CrossSection([points])
    if c.area() < 1:
        c = CrossSection([points[::-1]])
    return c.offset(-r, JoinType.Round, 2, 24).offset(2*r, JoinType.Round, 2, 24).offset(-r, JoinType.Round, 2, 24) if r else c


def up(c, z0, z1):
    return c.extrude(abs(z1-z0)).translate([0, 0, min(z0, z1)])


def pin(p, z0, z1, r, n=28, r2=None):
    return cylinder([p[0], p[1], z0], [p[0], p[1], z1], r, r2, n)


def dome(p, d, r, h, n=28):
    """Cap de nit bombat; `d` arată spre exterior."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    return turned([(0, r), (h*.45, r*.95), (h*.8, r*.7), (h, r*.3)], p, d, n)


def bolt(p, d, flat, h, length=0, thread=0, washer=0):
    """Șurub hexagonal cu guler; `d` arată de la filet spre cap."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    s = nut(p+d*(1.6 if washer else 0), p+d*h, flat)
    if washer:
        s += cylinder(p, p+d*1.8, washer, washer*.96, 28)
    s -= cylinder(p+d*(h-.6), p+d*(h+1), flat*.33, n=20)
    if length:
        s += cylinder(p-d*length, p+d*.3, thread, n=16)
    return s


def bend(s, f):
    """Mută punctele pe Z după o funcție de X și Y."""
    def warp(v):
        v = np.array(v, float)
        v[:, 2] += f(v[:, 0], v[:, 1])
        return v
    return s.warp_batch(warp)
