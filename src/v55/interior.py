"""Izolațiile fonice care lipseau (planșa 68/085) și consola din pasajul roții din spate (63/015:35).

Conturul fiecărei bucăți vine din planșă; așezarea urmărește tabla sau căptușeala din model, la 1–3 mm. Grosimile sunt estimate. Nu am
găsit o fotografie a unui W201 cu izolațiile originale în loc, deci locurile exacte rămân nesigure.
"""
import numpy as np
from bay import area, rbox, turned
from kit import cylinder, hull, union
from manifold3d import Manifold, Mesh
from raza import Rays
from skin import mirror

FELT, FOAM, BITUMEN, PLASTIC, STEEL = 143, 55, 104, 4, 273


def quilt(P, t, flip=False):
    """Placă de grosime `t` peste rețeaua de puncte P (m, n, 3)."""
    P = np.asarray(P, float)
    m, n = P.shape[:2]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2)[..., None]
    if flip:
        P, N = P[:, ::-1], -N[:, ::-1]
    v = np.vstack([P.reshape(-1, 3), (P+N*t).reshape(-1, 3)])
    g = np.arange(m*n).reshape(m, n)
    a, b, c, d = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
    k = m*n
    f = [np.c_[a+k, b+k, c+k], np.c_[a+k, c+k, d+k], np.c_[a, c, b], np.c_[a, d, c]]
    rim = np.r_[g[:, 0], g[-1, 1:], g[-2::-1, -1], g[0, -2:0:-1]]
    r2 = np.roll(rim, -1)
    f += [np.c_[rim, r2, r2+k], np.c_[rim, r2+k, rim+k]]
    s = Manifold(Mesh(v.astype('f4'), np.vstack(f).astype('u4')))
    if s.volume() < 0:
        s = Manifold(Mesh(v.astype('f4'), np.vstack(f)[:, ::-1].astype('u4')))
    assert s.volume() > 0
    return s


def slab(points, x0, x1):
    """Placă plană ⟂ X, contur în (z, y)."""
    from bay import across
    return across(area(points), x0, x1)


def side(points, z0, z1):
    """Placă plană ⟂ Z, contur în (x, y)."""
    return area(points).extrude(z1-z0).translate([0, 0, z0])


def slot(p, size, r=4, axis=0):
    p, size = np.asarray(p, float), np.asarray(size, float)/2
    return rbox(p-size, p+size, r, axis)


def firewall(atlas):
    """11: bucata din mijloc, între tunel și gura ventilatorului; 14: bucata dreapta sus, cu crestăturile ei."""
    mid = slab([(-146, 634), (146, 634), (128, 588), (96, 541), (-96, 541), (-128, 588)], -971.6, -967.6)
    s = slab([(-588, 706), (-588, 768), (-566, 797), (-318, 797), (-300, 780), (-300, 744), (-318, 740), (-318, 700), (-520, 700), (-540, 690), (-560, 690)], -964.8, -961.8)
    for z in (-330, -372, -414, -456, -498):
        s -= slot((-965, 716, z), (30, 26, 7), 3)+cylinder((-985, 733, z), (-940, 733, z), 6, n=20)
    s -= slot((-965, 790, -392), (30, 44, 22), 4)+cylinder((-985, 776, -555), (-940, 776, -555), 8, n=24)
    return mid, s


def pillars():
    """26, 29: bucățile din stâlpul A stânga; 32: bucata din dreapta, dintr-o singură foaie."""
    low = [(-957, 336), (-957, 552), (-926, 556), (-921, 480), (-921, 336)]
    high = [(-956, 590), (-956, 655), (-930, 700), (-916, 786), (-884, 788), (-896, 700), (-908, 640), (-908, 590)]
    a = side(low, 752.6, 754.8)-side([(-940, 336), (-938, 336), (-938, 520), (-940, 520)], 752.5, 753.4)
    tall = side([(-955, 550), (-955, 583), (-928, 583), (-926, 550)], 752.6, 754.8)
    b = side(high, 738, 740.6)-slot((-934, 640, 739), (14, 26, 20), 5, 2)
    step = hull(np.array([(x, y, z) for x in (-955, -928) for y, z in ((581, 753.2), (583, 754.7), (591, 738.1), (593, 740.5))], float))
    return [b, a], [mirror(a+tall+step+b-slot((-932, 625, 745), (10, 18, 40), 3, 2))]


def rear(atlas):
    """71: spatele banchetei și podeaua; 65: bucata de sub banchetă; 63: perna de pe tunel; 74, 77: fâșiile pasajelor roților."""
    F = Rays(atlas, [1113, 1112], 1)
    xs = np.linspace(1016, 1232, 14)
    path = [(x, max(F(x, z) for z in (-500, -300, 0, 150, 300, 500))+3.4) for x in xs]
    y0 = path[-1][1]
    path += [(1232+22*np.sin(a), y0+22-22*np.cos(a)) for a in np.linspace(.25, np.pi/2, 6)]
    path += [(1254+9*k, y) for k, y in zip(np.linspace(.1, 1, 14), np.linspace(y0+34, 884, 14))]
    path = np.array(path)
    wide = np.interp(path[:, 1], [560, 640, 790, 860, 884], [548, 505, 498, 452, 418])
    wide[:14] = np.linspace(566, 512, 14)
    P = np.array([[(x, y, w*q) for q in np.linspace(-1, 1, 31)] for (x, y), w in zip(path, wide)])
    sheet = quilt(P, 4, flip=True)
    if sheet.bounding_box()[1] < F(1100, 150)-60:
        sheet = quilt(P, 4)
    cuts = [slot((1262, 850, s*z), (60, 9, 46), 4) for s in (-1, 1) for z in (232, 296)]+[slot((1262, 664, s*z), (60, 9, 62), 4) for s in (-1, 1) for z in (66, 148)]
    cuts += [slot((1262, 672, -8), (60, 30, 22), 3)]+[slot((1080, 625, s*z), (9, 60, 44), 4, 1) for s in (-1, 1) for z in (250, 322)]
    sheet -= union(cuts)
    G = Rays(atlas, [1113], 1)
    zs = np.linspace(-74, 74, 13)
    small = quilt([[(x, G(x, z)+1.2, z) for z in zs] for x in np.linspace(952, 1006, 8)], 2, flip=True)
    if small.bounding_box()[4] < G(1000, 0)+3:
        small = quilt([[(x, G(x, z)+1.2, z) for z in zs] for x in np.linspace(952, 1006, 8)], 2)
    small -= union([cylinder((x, 500, s*z), (x, 640, s*z), 5, n=20) for s in (-1, 1) for x, z in ((968, 56), (990, 40))])
    T = Rays(atlas, [1191], 1)
    top = [(z, T(850, z)) for z in np.linspace(-70, 70, 25)]
    arch = lambda x: [(x, y+3, z) for z, y in top]
    pad = quilt([arch(x) for x in np.linspace(843, 898, 8)], 9)
    if pad.bounding_box()[4] < max(y for _, y in top)+8:
        pad = quilt([arch(x) for x in np.linspace(843, 898, 8)], 9, flip=True)
    pad -= rbox((875, 380, -44), (910, 500, -34), 3, 1)+rbox((875, 380, 34), (910, 500, 44), 3, 1)
    W = Rays(atlas, [1112, 1103, 1104, 1113], 1)
    strips = []
    for s in (-1, 1):
        P = [[(x, W(x, 640*s)+1.5, z*s) for z in np.linspace(612, 660, 5)] for x in np.linspace(948, 1040, 14)]
        q = quilt(P, 4)
        if q.bounding_box()[4] < P[-1][0][1]+3:
            q = quilt(P, 4, flip=True)
        strips.append(q)
    return sheet, small, pad, strips


def roof(atlas):
    """80: fâșiile de sub longeroanele plafonului, crestate la arcuri; 83: bucata din spate."""
    R = Rays(atlas, [936], 1)
    rails = []
    x0 = next(x for x in range(-420, 0, 10) if all(len(R.all(x, s*z)) for s in (-1, 1) for z in (460, 508)))+6
    for s in (-1, 1):
        P = [[(x, R(x, s*z)-2, s*z) for z in np.linspace(462, 506, 6)] for x in np.linspace(x0, 834, 60)]
        q = quilt(P, 4)
        if q.bounding_box()[4] > np.array(P)[..., 1].max()+1:
            q = quilt(P, 4, flip=True)
        q -= union([rbox((x-14, 1200, min(s*484, s*560)), (x+14, 1400, max(s*484, s*560)), 3, 1) for x in (-20, 220, 560)])
        q -= union([cylinder((x, 1200, s*478), (x, 1400, s*478), 6, n=20) for x in (90, 700)])
        rails.append(q)
    P = [[(x, R(x, z)-2, z) for z in np.linspace(-430, 430, 40)] for x in np.linspace(962, 1036, 8)]
    q = quilt(P, 4)
    if q.bounding_box()[4] > np.array(P)[..., 1].max()+1:
        q = quilt(P, 4, flip=True)
    return rails, q


def quarter(atlas):
    """86: izolația stâlpului C, pe spatele ornamentului."""
    R = Rays(atlas, [863], 2)
    cols = []
    for x in np.linspace(985, 1225, 25):
        ys = [y for y in np.arange(940, 1284, 3.) if len(R.all(x, y))]
        lo, hi = max(ys[0]+17, 964), ys[-1]-16
        cols.append([(x, y, R(x, y)+1.5) for y in np.linspace(lo, hi, 26)])
    P = np.array(cols)
    k = np.array([1, 2, 1.])/4                             # netezire ușoară a treptelor
    for _ in range(3):
        P[1:-1, :, 1:] = P[:-2, :, 1:]*k[0]+P[1:-1, :, 1:]*k[1]+P[2:, :, 1:]*k[2]
    q = quilt(P, 4)
    if q.bounding_box()[5] < P[..., 2].max()+2:
        q = quilt(P, 4, flip=True)
    mid = lambda i, j: P[int(i*24), int(j*25)]
    q -= union([cylinder(mid(i, j)-[0, 0, 40], mid(i, j)+[0, 0, 40], 7, n=20) for i, j in ((.12, .8), (.3, .85), (.6, .5))])
    a = mid(.8, .4)
    return [q-rbox(a-[22, 11, 40], a+[22, 11, 40], 3, 2)]


def fasteners(atlas):
    """53: patru nituri expandabile; 56: trei piulițe de plastic pe știfturile podelei."""
    R = Rays(atlas, [773], 1)
    rivets, nuts = [], []
    for x, z in ((-150, 300), (60, 480)):
        for s in (-1, 1):
            y = R(x, s*z)
            rivets.append(turned([(-7, 0), (-7, 3), (0, 3.4), (.2, 9), (1.6, 8.6), (2, 4), (3, 3.6), (3, 0)], (x, y, s*z), (0, 1, 0), 28))
    for x, z in ((-470, 300), (-470, -300), (-250, 560)):
        y = R(x, z)
        nuts.append(turned([(0, 3.2), (0, 14), (1, 14), (2, 8), (4, 7), (4, 3.2)], (x, y, z), (0, 1, 0), 6)+turned([(0, 3.2), (0, 14), (1, 14), (1.4, 10), (1.4, 3.2)], (x, y, z), (0, 1, 0), 36))
    return rivets, nuts


def brackets(atlas):
    """63/015:35: consolele îndoite de pe pasajele roților din spate, în dreptul spătarului."""
    W = Rays(atlas, [1112], 1)
    y = W(1062, 640)
    s = hull(np.array([(x, y+h, z) for x in (1044, 1080) for h, z in ((1.2, 622), (3.4, 622), (1.2, 660), (3.4, 660))], float))
    s += rbox((1044, y+1.2, 622), (1080, y+38, 624.2), 5, 2)+rbox((1044, y+36, 622), (1080, y+38.2, 646), 5, 1)
    s -= rbox((1054, y+12, 610), (1070, y+28, 640), 3, 2)+cylinder((1062, y+20, 634), (1062, y+50, 634), 4.5, n=20)
    return [s, mirror(s)]


def parts():
    return {}


def patch(atlas):
    import noduri
    from forms import mesh
    N = noduri.ID

    def write(key, *groups):
        atlas.parts(N[key])[:] = [atlas.primitive(m, *mesh(union(s), 40)) for m, s in groups]
    mid, top = firewall(atlas)
    left, right = pillars()
    sheet, small, pad, strips = rear(atlas)
    rails, back = roof(atlas)
    quarters = quarter(atlas)
    rivets, nuts = fasteners(atlas)
    write('izol_perete', (BITUMEN, [mid, top]))
    write('izol_stalpi_a', (FELT, [*left, *right]))
    write('izol_prag', (FOAM, [q for s in (1,) for q in (lambda b: [b, mirror(b)])(rbox((-60, 205, 778.5), (60, 262, 789), 4, 2))]))
    write('izol_spate', (FELT, [sheet]))
    write('izol_bancheta', (FELT, [small]), (FOAM, [pad]))
    write('izol_roti', (FOAM, strips))
    write('izol_plafon', (FOAM, [*rails, back]))
    write('izol_stalpi_c', (FELT, [*quarters, *map(mirror, quarters)]))
    write('nituri_izol', (PLASTIC, [*rivets, *nuts]))
    write('console_roti', (STEEL, brackets(atlas)))
