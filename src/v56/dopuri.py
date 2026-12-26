"""Dopurile și manșoanele de caroserie din planșa 68/030 care lipseau.

Dopurile Ø40 din podea, cele din lonjeroane, din peretele despărțitor și de la capacele punții erau deja modelate (V46, V48, V49) și rămân.
Diametrele de 13,5, 15 și 20 mm sunt scrise în catalog; celelalte vin din raportul lor cu dopul de 20 mm și din fotografiile podelei.
Locurile din podea se văd la 190 E-ul din 1987 fără interior; cele din portbagaj, lonjeroane și perete sunt estimate după textul planșei.
"""
import numpy as np
from bay import rbox, turned
from kit import cylinder, hull, union
from manifold3d import Manifold
from raza import Rays

RUBBER, PLASTIC, ZINC, WHITE = 14, 4, 233, 136


def disk(d, dish=1.6):
    """Dop de cauciuc rotund: buză subțire, gât cu bordură și adâncitură la mijloc. Axa X, fața tablei la 0, buza spre −X."""
    r, e = d/2, max(2.5, d*.11)
    return [(-2.4, 0), (-2.4, r*.55), (-2.9, r*.72), (-3, r+e*.5), (-1.4, r+e), (0, r+e), (.2, r), (1.6, r-.2), (3.4, r+1), (6.2, r-1.6), (6.2, r-3.2), (-.6, r-3.4), (-.6, 0)]


def stepped(d):
    """Dop înalt cu trepte (68/030:29)."""
    r = d/2
    return [(-3, 0), (-3, r+5), (0, r+5), (.2, r), (4, r), (6, r+1.6), (9, r-.6), (12, r+.8), (15, r-1.6), (18, r-.4), (22, r-3), (22, r-5.5), (0, r-5.5), (0, 0)]


def cone(d, length):
    r = d/2
    return [(-3, 0), (-3, r+3), (0, r+3.4), (.4, r-1), (2.4, r-1), (4.4, r+.6), (length, 1.4), (length+.6, 0)]


def buffer(d):
    r = d/2
    return [(-5, 0), (-5, r-1), (-3.6, r+2.4), (0, r+3), (.3, r-1.2), (2, r-1.2), (3.6, r+1), (7, r-1.8), (7.6, 0)]


def lip(points, r=1.2):
    return union([hull([Manifold.sphere(r, 10).translate(tuple(p)), Manifold.sphere(r, 10).translate(tuple(q))]) for p, q in zip(points, points[1:])])


class Sheet:
    """Punctul și normala tablei unei piese, în dreptul unui punct."""

    def __init__(self, atlas):
        self.atlas, self.cache = atlas, {}

    def at(self, ids, axis, u, v, last=True, step=6.):
        key = (tuple(ids), axis)
        R = self.cache.get(key) or self.cache.setdefault(key, Rays(self.atlas, ids, axis))
        q = []
        for du, dv in ((0, 0), (step, 0), (0, step), (-step, 0), (0, -step)):
            p = np.empty(3)
            p[axis] = R(u+du, v+dv, last)
            p[[k for k in range(3) if k != axis]] = u+du, v+dv
            q.append(p)
        assert np.ptp([p[axis] for p in q]) < 14, (ids, axis, u, v, q)
        n = np.cross(q[1]-q[3], q[2]-q[4])
        n /= np.linalg.norm(n)
        return q[0], n*np.sign(n[axis])


def put(profile, p, d, n=36):
    """Profilul rotit, cu buza în partea opusă direcției `d`."""
    return turned(profile, p, d, n)


# (repere, forme, piesa tablei, axa, u, v, prima/ultima față, direcția gâtului)
def table():
    out = []
    add = lambda key, shape, ids, axis, u, v, last, sign: out.append((key, shape, ids, axis, u, v, last, sign))
    d20, d15, d13 = disk(20), disk(15), disk(13.5)
    # podeaua, văzută de dedesubt
    for x, z in ((-43, -179), (650, -115), (747, -228)):
        add('podea', d20, [960, 961], 1, x, z, False, 1)
    for x, z in ((812, -300), (795, 350), (650, 350)):
        add('podea', disk(38), [960, 961], 1, x, z, False, 1)
    for z in (-300, 300):                                  # sub bancheta spate și peste punte
        add('podea', disk(38), [1113], 1, 1000, z, True, -1)
        add('podea', buffer(11), [1113], 1, 1020, z*1.4, True, -1)
        add('podea', d20, [1113], 1, 1215, z*.6, True, -1)
    for z in (-748, 748):                                  # pasajele roților din spate, afară și înăuntru
        add('spate', d20, [1112], 1, 1060, z, True, -1)
        add('spate', d20, [1112], 1, 1330, z, True, -1)
    for x, z in ((1960, 470), (1960, -560), (1600, -330)):  # orificiile de scurgere a vopselei din podeaua portbagajului
        add('spate', d20, [1114], 1, x, z, True, -1)
    for z in (-620, 620):
        add('spate', cone(24, 9), [1114], 1, 1960, z*1.1, True, -1)
    for z in (-540, 540):                                  # panoul din spate, jos
        add('spate', disk(15), [874], 0, 602, z, True, -1)
    return out


CAP = (1640., -215.)


def drain():
    """71: manșonul de scurgere, buză lată și tub prin orificiul de 16 mm."""
    return [(-1.8, 5.4), (-1.8, 11), (0, 14), (.3, 7.4), (24, 6.8), (26, 7.1), (26, 5.4)]


def cap():
    """104: capacul orificiului de scurgere a vopselei."""
    return [(-1.2, 0), (-1.2, 20), (-4.2, 22), (-4.2, 25), (-1.8, 28), (-1.8, 32), (0, 33), (0, 24), (3, 22.6), (3, 20.6), (.8, 0)]


def oblong(p, d, up, w, h):
    """Dop alungit (68/030:23, 26), cu buză și adâncitură."""
    x = np.asarray(d, float)
    y = np.asarray(up, float)-x*(np.asarray(up, float)@x)
    y /= np.linalg.norm(y)
    s = rbox((-3, -w/2-4, -h/2-4), (0, w/2+4, h/2+4), h/2+3.9, 0)+rbox((-1, -w/2, -h/2), (6, w/2, h/2), h/2-.1, 0)
    s += rbox((2.4, -w/2-1, -h/2-1), (4.4, w/2+1, h/2+1), h/2+.9, 0)
    s -= rbox((-8, -w/2+4, -h/2+4), (-1, w/2-4, h/2-4), h/2-4.1, 0)
    return s.transform(np.c_[x, y, np.cross(x, y), p])


def parts():
    return {}                                              # locurile se află pe tabla din model: vezi patch


def patch(atlas):
    import noduri
    from forms import mesh
    N, S = noduri.ID, Sheet(atlas)
    groups = {k: [] for k in ('podea', 'spate')}
    for key, shape, ids, axis, u, v, last, sign in table():
        p, n = S.at(ids, axis, u, v, last)
        groups[key].append(put(shape, p, n*sign))
    hole = (1514., 270.2, -112.)                            # scurgerea din locașul roții de rezervă
    groups['spate'].append(put(drain(), hole, (0, -1, 0))-cylinder((1514, 240, -112), (1514, 280, -112), 5.4, n=24))
    p, n = S.at([1114], 1, *CAP, True, 20.)
    groups['spate'].append(put(cap(), p, -n, 60))
    front, up = [], (1, 0, 0)
    for ids, z in (([68], 420), ([73], -420)):             # lonjeroanele: găuri alungite sus și dop de 13,5 / 15 mm
        p, n = S.at(ids, 1, -1500, 428 if z > 0 else z, True)      # în stânga trece conducta de frână
        front.append(oblong(p, -n, up, 46, 20))
        p, n = S.at(ids, 1, -1620, z, True)
        front.append(put(disk(13.5 if z > 0 else 15), p, -n))
    for ids, z in (([957], 390), ([957], -390)):
        p, n = S.at(ids, 1, -890, z, False)
        front.append(oblong(p, n, up, 50, 22))
        p, n = S.at(ids, 1, -960, z, False)
        front.append(put(disk(20), p, n))
    wall = []
    for y, z, shape in ((760, -640, disk(20)), (640, -560, buffer(12)), (790, 640, buffer(14)), (560, 180, cone(16, 14)), (700, -160, disk(24))):
        p, n = S.at([925], 0, y, z, False)
        wall.append(put(shape, p, n))
    for key, solids in (('dopuri_podea', groups['podea']), ('dopuri_spate', groups['spate']), ('dopuri_fata', front), ('dopuri_perete', wall)):
        atlas.parts(N[key])[:] = [atlas.primitive(RUBBER, *mesh(union(solids), 40))]
