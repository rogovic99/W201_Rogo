"""Piesele mici ale mecanismului motor care nu apăreau în niciun nod: siguranțele bolțurilor de piston (03/030:47), semiinelele axiale și penele
disc ale arborelui cotit (03/015:125 și 17) și variatorul de avans al pompei de injecție (07/060).

Bolțul de 28 mm și fețele palierelor vin din model; grosimea de 2,4 mm a semiinelelor, din denumirea EPC. Palierul axial (al treilea) și
dimensiunile interioare ale variatorului sunt estimate după planșă.
"""
import numpy as np
from bay import pipe, turned
from desen import PUMP, side, tilted
from engine import BORES, engine
from kit import A, cylinder, hull, union
from manifold3d import Manifold

SPRING, STEEL, MACH, WHITE = 10, 3, 182, 231


def snap(c, g):
    """Siguranță din sârmă de 1,6 mm, cu capătul îndoit spre centru."""
    t = np.radians(np.linspace(25, 335, 28))
    p = [tuple(c+A(g*1.1, 14.1*np.cos(q), 14.1*np.sin(q))) for q in t]
    e = p[-1]
    return pipe(p+[tuple(np.asarray(e)*.55+c*.45)], .8, .8, 8, 1)


def axis_of(atlas, i):
    v = engine(np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)]))
    return (v.min(0)+v.max(0))/2, np.ptp(v[:, 0])/2


def washers():
    out = []
    for x0, x1 in ((-1548.2, -1545.8), (-1527.2, -1524.8)):
        ring_ = cylinder((x0, 384, 0), (x1, 384, 0), 41, n=64)-cylinder((x0-1, 384, 0), (x1+1, 384, 0), 30.4, n=64)
        for g in (-1, 1):                                   # sus și jos, cu ciocul care le ține în capac
            half = ring_ ^ Manifold.cube([20, 60, 100]).translate([x0-5, 384+.4 if g > 0 else 324-.4, -50])
            for q in (-.6, 0, .6):
                d = A(0, g*np.cos(q), np.sin(q))
                p = A(x0 if x0 < -1537 else x1, 384, 0)
                half -= hull([tuple(p+d*r+A(0, d[2], -d[1])*w+A(e, 0, 0)) for r in (29, 42) for w in (-1.2, 1.2) for e in (-.7, .7)])
            out.append(half)
    return {MACH: out}


def keys():
    out = []
    for x in (-1787, -1822):
        disc_ = cylinder((x, 404.6, -2.5), (x, 404.6, 2.5), 9.2, n=36)
        out.append(disc_ ^ Manifold.cube([30, 13, 10]).translate([x-15, 395, -5]))
    return {MACH: out}


def advance():
    """Variatorul: discul cu segmente 11, contragreutățile 17, arcurile 20 pe știfturile 26 și cama 23."""
    z, y = PUMP
    c = A(0, y, z)
    P = lambda r, a: np.array([z+r*np.cos(a), y+r*np.sin(a)])
    arc = lambda r, a, b, n=16: [P(r, q) for q in np.radians(np.linspace(a, b, n))]
    x0, x1 = -1775.4, -1773.2
    plate = cylinder((x0, y, z), (x1, y, z), 27, n=48)
    for t in (0, 180):
        plate += side([tuple(p) for p in arc(50, t-34, t+34)+arc(22, t+60, t-60)], x0, x1)
        plate += side([tuple(p) for p in arc(50, t-34, t-26, 5)+arc(38, t-26, t-34, 5)], x1-.1, -1766)
    plate -= cylinder((x0-1, y, z), (x1+1, y, z), 17, n=40)
    cam = turned([(-1773.2, 17.2), (-1773.2, 25), (-1767, 25), (-1767, 17.2)], c, (1, 0, 0), 48)
    weights, springs, pins = [], [], []
    for t in (90, 270):
        w = side([tuple(p) for p in arc(49, t-46, t+46)+arc(28, t+52, t-52)], -1772.9, -1766.2)
        q = P(39, np.radians(t+30))
        w -= cylinder((-1780, q[1], q[0]), (-1760, q[1], q[0]), 4.2, n=24)
        weights.append(w)
        pins.append(cylinder((-1773.2, q[1], q[0]), (-1765.6, q[1], q[0]), 4, n=24))
    for t in (0, 180):                                      # arcurile stau tangent, între brațele discului și contragreutăți
        m, u, n = P(33, np.radians(t)), np.array([-np.sin(np.radians(t)), np.cos(np.radians(t))]), np.array([np.cos(np.radians(t)), np.sin(np.radians(t))])
        k = np.linspace(0, 1, 85)
        h = m+u*((k-.5)*30)[:, None]+n*(2.5*np.cos(k*2*np.pi*7))[:, None]
        springs.append(pipe([(-1769.6+2.5*np.sin(a*2*np.pi*7), p[1], p[0]) for a, p in zip(k, h)], .65, .65, 7, 1))
    return {STEEL: [plate, *weights], MACH: [cam, *pins], SPRING: springs}


def parts():
    import noduri
    T = lambda g: {m: [tilted(s) for s in q] for m, q in g.items()}
    return {noduri.ID[k]: T(g) for k, g in dict(axiale=washers(), pene=keys(), variator=advance()).items()}


def patch(atlas):
    from forms import merge, mesh
    import noduri
    rings = []
    for i in (1243, 1249, 1255, 1261, 1267):
        c, h = axis_of(atlas, i)
        rings += [tilted(snap(c+A(g*h, 0, 0), g)) for g in (-1, 1)]
    atlas.parts(noduri.ID['sigurante'])[:] = [atlas.primitive(SPRING, *merge(*[mesh(s, 34) for s in rings]))]
