"""Forme comune pentru V41. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii."""
import importlib.util
from pathlib import Path

import numpy as np
from cabin import beads, plate, prism
from doors import poly
from manifold3d import CrossSection, Manifold, OpType
from solid import box, circle, cylinder, hull, loft, merge, mesh, rounded, smooth_path, sweep

spec = importlib.util.spec_from_file_location('controls_v37', Path(__file__).resolve().parent.parent/'v37/controls.py')
controls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(controls)
punch = controls.punch

BLUE, MATTE, BLACK, SATIN, STEEL, DARK, ALU = 43, 35, 30, 185, 21, 20, 132
RUBBER, FELT, LENS, SPRING, NATURAL, VELOUR, BINDING = 47, 104, 83, 73, 133, 105, 106


def union(items):
    return Manifold.batch_boolean(list(items), OpType.Add)


def slot(lo, hi):
    """Planele unei cutii, pentru punch()."""
    return [(s*np.eye(3)[k], s*(hi if s > 0 else lo)[k]) for k in range(3) for s in (1, -1)]


def band(points, r, z0, z1):
    """Perete subțire care urmează o linie frântă în X, Y."""
    disc = CrossSection.circle(r, 12)
    parts = [CrossSection.batch_hull([disc.translate(list(map(float, p))) for p in q]) for q in zip(points, points[1:])]
    return CrossSection.batch_boolean(parts, OpType.Add).extrude(z1-z0).translate([0, 0, z0])


def soft(contour, z0, z1, r):
    """Prismă de-a lungul lui Z cu toate muchiile rotunjite la raza r."""
    core = poly(contour, 4).offset(-r).extrude(z1-z0-2*r).translate([0, 0, z0+r])
    return core.minkowski_sum(Manifold.sphere(r, 16))


def rod(points, r, radius=30, n=16, step=5):
    return sweep(smooth_path(points, step, radius), circle(r, n))


def coil(a, b, r, wire, turns, n=14, k=7):
    """Arc elicoidal între două puncte."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b-a)/np.linalg.norm(b-a)
    x = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])
    x /= np.linalg.norm(x)
    y, t = np.cross(d, x), np.linspace(0, 1, int(turns*n)+1)[:, None]
    q = 2*np.pi*turns*t
    return sweep(a+(b-a)*t+r*(np.cos(q)*x+np.sin(q)*y), circle(wire, k), up=tuple(d))


def nut(a, b, flat, hole=0):
    """Piuliță sau cap hexagonal între două puncte, cu deschiderea de cheie dată."""
    s = cylinder(a, b, flat/3**.5, n=6)
    if hole:
        d = (np.asarray(b, float)-a)*.05
        s -= cylinder(a-d, b+d, hole, n=24)
    return s


def screw(p, d, r, h, length, thread):
    """Șurub cu cap bombat și locaș în cruce. `d` arată de la filet spre cap."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    x = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    s = cylinder(p, p+d*h, r, r*.72, 20)+cylinder(p-d*length, p+d*.2, thread, n=12)
    for u, v in ((x, y), (y, x)):
        s -= hull([p+d*q+u*i*r*.55+v*j*r*.12 for q in (h*.35, h*1.3) for i in (-1, 1) for j in (-1, 1)])
    return s


def frame(origin, a, b):
    """Matrice 3×4 pentru un reper local: a și b în plan, normala a×b."""
    a = np.asarray(a, float)/np.linalg.norm(a)
    b = np.asarray(b, float)-a*(a@np.asarray(b, float))
    b /= np.linalg.norm(b)
    return np.c_[a, b, np.cross(a, b), np.asarray(origin, float)]


def put(atlas, i, groups, keep=None):
    """Scrie geometria nodului; `keep` păstrează primitive vechi."""
    new = [atlas.primitive(m, *merge(*[mesh(s, 34) if isinstance(s, Manifold) else s for s in items])) for m, items in groups.items()]
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = list(keep or [])+new
