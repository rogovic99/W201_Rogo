"""Piesele din jurul traversei: mocheta, izolația, covorașele, tubulatura închiderii centralizate, prinderile de pe tunel, frâna de mână, lagărul cardanului.

Tunelul mai jos cu 50–70 mm sub banchetă (vezi traversa.py) cere ca tot ce stă pe el sau imediat sub el să coboare la fel. Cotele sunt estimate.
"""
import numpy as np
from base import module
from bay import across, area, rbox
from croi import ease, turned, warp
from kit import A, cylinder, nut
from manifold3d import Manifold
from raza import Rays
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d, maximum_filter
from skin import mirror
from tailor import clip
from traversa import XT, foot, prim, rail, thick, tunnel

caroserie = module('caroserie', 'v56', 'caroserie_v56')
dopuri = module('dopuri', 'v56', 'dopuri_v56')
strip = caroserie.strip
CARPET, FELT, STEEL, BLACK, RUBBER, ZINC, MACHINED, FLOOR = 69, 104, 3, 2, 14, 233, 182, 273
FAR, EDGE = np.inf, XT-29.
AXLE = 338.                                                 # axa cardanului la lagărul intermediar
_old = {}


# ---------------------------------------------------------------- lagărul intermediar al cardanului, 22–26
def bearing():
    """Burduf, rulment cu capace, inel de cauciuc și suport ambutisat cu două urechi, sub consola din tunel."""
    p, d = (0, AXLE, 0), (1, 0, 0)
    n = 13                                                  # burduful: buză pe piuliță, trei pliuri, buză pe capacul rulmentului
    folds = [(316, 27.5), (321, 27.5), (323, 24)]+[(323+(k+1)*34/n, 26.5 if k % 2 else 20.5) for k in range(n-1)]+[(359, 25), (361, 25)]
    boot = turned([*folds, *[(x, r-1.6) for x, r in folds[::-1]]], p, d, 48)
    boot += turned([(316.6, 27.4), (316.6, 28.6), (320.4, 28.6), (320.4, 27.4)], p, d, 48)
    race = turned([(369, 17.6), (369, 21.6), (386, 21.6), (386, 17.6)], p, d, 64)+turned([(369, 26.6), (369, 31), (386, 31), (386, 26.6)], p, d, 64)
    race += turned([(371.6, 21.2), (371.6, 27), (372.4, 27), (372.4, 21.2)], p, d, 48)+turned([(382.6, 21.2), (382.6, 27), (383.4, 27), (383.4, 21.2)], p, d, 48)
    covers = turned([(364, 18.4), (364, 27), (366.4, 31.6), (368.8, 31.6), (368.8, 29), (367, 27), (366, 18.4)], p, d, 48)
    covers += turned([(392, 18.4), (392, 27), (389.6, 31.6), (386.2, 31.6), (386.2, 29), (388.6, 27), (390, 18.4)], p, d, 48)
    cushion = turned([(365, 31.2), (365, 34), (371, 36), (374, 41), (371, 45.6), (367, 46.2), (392, 46.2), (388, 45.6), (384.6, 41), (386, 36), (391, 34), (391, 31.2)], p, d, 72)
    ring = turned([(366, 46), (366, 48.6), (394, 48.6), (394, 46)], p, d, 72)
    ears = strip([(-101, 371.4), (-60, 371.4), (-53, 366), (-46.6, 352), (-44, 340)], 3, 367, 393)
    ears += strip([(-98, 372.6), (-62, 372.6)], 1, 369, 391)
    for x in (367, 390.2):                                  # nervura de margine a urechilor
        ears += across(area([(-98, 370), (-60, 370), (-50, 362), (-45, 346), (-52, 346), (-62, 361), (-98, 364)]), x, x+2.8)
    ears -= cylinder((379, 355, -77), (379, 385, -77), 5.4, n=24)
    ring += ears+mirror(ears)
    bolt = cylinder((379, 362, 77), (379, 386, 77), 5, n=24)+cylinder((379, 367.6, 77), (379, 369.8, 77), 12, n=36)+nut(A(379, 360, 77), A(379, 367.8, 77), 17)
    return {23: {RUBBER: [boot]}, 24: {STEEL: [covers], MACHINED: [race]}, 25: {RUBBER: [cushion], BLACK: [ring]}, 26: {STEEL: [bolt, mirror(bolt)]}}


# ---------------------------------------------------------------- prinderile de pe tunel, sub spinarea coborâtă
def tunnel_fixings():
    brake = caroserie.tunnel_top()[0]
    arch = [(-101, 376.4), (-66, 376.4), (-61, 390), (-46, 398), (0, 402.4), (46, 398), (61, 390), (66, 376.4), (101, 376.4)]
    saddle = strip(arch, 2.4, 350, 406)
    for x in (350, 403.6):
        saddle += across(area([*[(z, y+.8) for z, y in arch[2:-2]], *[(z*.93, y-6) for z, y in arch[2:-2][::-1]]]), x, x+2.4)
    for z in (-77, 77):
        saddle -= cylinder((379, 365, z), (379, 385, z), 5.2, n=20)
        saddle += nut(A(379, 377, z), A(379, 386, z), 17, 10.2)
    guide = strip([(28, 394), (36, 394), (42, 370), (52, 370), (60, 392), (68, 391)], 2, 440, 460)
    lever = strip([(-10, 382.2), (40, 382.2), (43, 378)], 2.2, 556, 666)
    clips = [strip([(s*50, 381), (s*64, 379.6), (s*68, 372), (s*68, 354)], 2, 752, 772)-cylinder((762, 359, s*68-9), (762, 359, s*68+9), 4, n=20) for s in (1, -1)]
    return {1464: {FLOOR: [brake, saddle, guide, lever, *clips]}}


def cable(p):
    x = p[:, 0]
    q = p.copy()
    w = ease(225, 345, x)*(1-ease(760, 1010, x))
    q[:, 1] -= 24*w
    q[:, 2] += 5*w*ease(470, 500, x)                        # piulițele egalizatorului trec pe lângă tubul cardanului
    return q


# ---------------------------------------------------------------- mocheta urcă pe fața traversei
def riser(t, gap, reach):
    z = np.unique(np.r_[np.arange(104, 690, 5.), 598., 689.])
    x0, _, y, _ = rail(z)
    y0 = np.maximum(foot(z)+(9 if t < 4 else 13), 200)
    rows = [np.c_[x0-gap, y0+(y-4-y0)*k, z] for k in np.linspace(0, 1, 6)]
    rows += [np.c_[x0-gap+2, y+gap-1, z]]+[np.c_[x0+4+(reach-4)*k, y+gap, z] for k in (0, 1)]
    s = thick(np.array(rows).transpose(1, 0, 2), t)
    return [s, mirror(s)]


def carpet(atlas, solids):
    """Primitivă de mochetă, cu aceeași scară a țesăturii ca plasa veche."""
    from forms import merge, mesh
    p = atlas.primitive(CARPET, *merge(*[mesh(s, 34) for s in solids]))
    v, n, f, _, _ = atlas.data_of(p)
    return atlas.primitive(CARPET, v, n, f, np.tile([.55, .55, .55, 1.], (len(v), 1)), np.c_[v[:, 2]+700, v[:, 0]-v[:, 1]+1200]*3e-5)


def cover():
    """Mocheta tunelului la capătul consolei (X 180–296): plasa veche era încrețită acolo, din V48."""
    a = np.array([(0, 451), (56, 446), (74, 436), (90, 402), (112, 352), (126, 312), (152, 256), (191, 205.8)], float)
    b = np.array([(0, 470.4), (60, 462.4), (84, 447), (101, 432), (113, 368), (125, 300), (158, 253), (191, 205.8)], float)
    rows = []
    for x in np.arange(180, 300, 6.):
        w = ease(186, 262, x)
        q = a*(1-w)+b*w
        q = np.vstack([q[::-1]*[-1, 1], q[1:]])
        rows.append(tunnel(np.c_[np.full(len(q), min(x, 297)), q[:, 1], q[:, 0]]))
    return thick(np.array(rows), 2.)


def flipped(atlas, p):
    v, n, f, color, uv = atlas.data_of(p)
    m = np.array([1, 1, -1])
    return atlas.primitive(p['material'], v*m, n*m, f[:, ::-1], color, uv)


# ---------------------------------------------------------------- ce trece peste cupole
class Surface:
    """Suprafața pieselor date, văzută de sus, pe o rețea în X și Z."""

    def __init__(self, atlas, ids, wide=1):
        R = Rays(atlas, ids, 1)
        self.x, self.z = np.r_[np.arange(470, 832, 18.), 832.], np.arange(-690, 691, 12.)
        h = np.array([[(lambda q: q[-1] if len(q) else np.nan)([e for e in R.all(x, z) if e < 480]) for z in self.z] for x in self.x])
        for r in h:
            ok = np.isfinite(r)
            r[~ok] = np.interp(self.z[~ok], self.z[ok], r[ok])
        self.f = RegularGridInterpolator((self.x, self.z), gaussian_filter1d(maximum_filter(h, wide), 1., axis=1), bounds_error=False, fill_value=None)

    def __call__(self, x, z):
        return self.f(np.c_[np.clip(x, 470, 832), np.clip(z, -690, 690)])


def before(atlas):
    _old['s'] = Surface(atlas, [773])


def parts():
    out = bearing()
    out.update(tunnel_fixings())
    return out


def patch(atlas):
    for z0, z1 in ((-FAR, -60), (60, FAR)):
        clip(atlas, 771, (192, 211, max(z0, -196)), (296, FAR, min(z1, 196)))
    clip(atlas, 771, (192, 420, -70), (296, FAR, 70))
    for i in (771, 772, 773):
        clip(atlas, i, (EDGE, -FAR, -FAR), (FAR, FAR, FAR))
        warp(atlas, i, tunnel, ((200, 185, -200), (880, 480, 200)), 12.)
    atlas.parts(772).append(carpet(atlas, riser(4., 8.4, 30)))
    atlas.parts(771).append(carpet(atlas, [cover()]))
    atlas.parts(773).append(prim(atlas, FELT, riser(3., 3.6, 26)))
    clip(atlas, 1103, (-FAR, -FAR, -805), (FAR, 345, 805))  # dublura din fața peretelui podelei
    front = lambda p: np.c_[np.where(p[:, 0] > 204, 204+(p[:, 0]-204)*(404-204)/348, p[:, 0]), p[:, 1:]]
    warp(atlas, 775, front)
    atlas.parts(777)[:] = [flipped(atlas, p) for p in atlas.parts(775)]
    for i in (663, 665, 666, 667):
        warp(atlas, i, cable)
    was, now = _old['s'], Surface(atlas, [960, 961, 1191], 3)

    def drop(p):
        x, y, z = p.T
        s = was(x, z)
        near = 1-ease(50, 90, np.abs(y-s))
        d = (now(x, z)-s+1)*ease(455, 475, x)*(1-ease(840, 870, x))*(1-ease(670, 690, np.abs(z)))*near
        w = ease(700, 730, x)*(1-ease(790, 820, x))*ease(-460, -430, z)*(1-ease(-375, -350, z))*(z < 0)
        return np.c_[x, y+d*(1-w)-7*w, z]                   # lângă pompa de vid, cablul coboară odată cu ea
    for i in (1424, 1425, 1426):
        warp(atlas, i, drop)
    for i in (1413, 1414):
        warp(atlas, i, lambda p: p-[0, 7, 0])
    # perna de pe tunel, dinaintea peretelui
    warp(atlas, 1481, lambda p: np.where(p[:, 1:2] < 490, np.c_[843-20+(p[:, 0]-843)*(44/55), p[:, 1]-73, p[:, 2]], p), only=[k for k, p in enumerate(atlas.parts(1481)) if atlas.data_of(p)[0][:, 1].min() < 490 and atlas.data_of(p)[0][:, 1].max() < 490])
    # pragurile de plastic se termină înaintea curbei tablei
    for i in (783, 785):
        warp(atlas, i, lambda p: np.c_[np.where(p[:, 0] > 337, 337+(p[:, 0]-337)*(765-337)/(865-337), p[:, 0]), p[:, 1:]])
    plugs(atlas)


def plugs(atlas):
    """Dopurile din podeaua de sub banchetă stau acum în cupole."""
    move = {(650, -115): (700, -133), (747, -228): (747, -215), (812, -300): (812, -290), (795, 350): (795, 410), (650, 350): (650, 410)}
    table = dopuri.table
    rows = []
    for r in table():
        r = list(r)
        r[4:6] = move.get((r[4], r[5]), (r[4], r[5]))
        if r[0] == 'podea':
            rows.append(r)
    S, solids = dopuri.Sheet(atlas), []
    for key, shape, ids, axis, u, v, last, sign in rows:
        p, n = S.at(ids, axis, u, v, last)
        solids.append(dopuri.put(shape, p, n*sign))
    atlas.parts(1472)[:] = [prim(atlas, RUBBER, solids, 40)]
