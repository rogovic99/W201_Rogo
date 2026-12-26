"""Etichetele și plăcuțele din planșa 58/015 care lipseau.

59 este copiată după fotografia piesei A 601 584 00 40 (Niemöller): fond roșu, desen argintiu. Celelalte au numai conturul din planșă.
Plăcuța de tip rămâne goală: nu are serie de șasiu și nici date ale mașinii. Locurile de pe mașină sunt estimate; planșa nu le arată.
"""
import numpy as np
from manifold3d import CrossSection
from bay import rbox
from dopuri import Sheet
from forms import band
from kit import cylinder, union
from kit import circle
from raza import Rays

RED, SILVER, YELLOW, BLACK, WHITE, STEEL, ZINC = 38, 177, 226, 255, 152, 161, 233


def plate(w, h, t, r):
    return rbox((-w/2, -h/2, 0), (w/2, h/2, t), r, 2)


def ring(c, r, n=28):
    return [(c[0]+r*np.cos(a), c[1]+r*np.sin(a)) for a in np.linspace(0, 2*np.pi, n+1)]


def oil():
    """Conturul în milimetri, citit din fotografie: 240 × 262 px pentru 52 × 57 mm."""
    k, c = 52/240, np.array([295., 301.])
    q = lambda *p: [((x-c[0])*k, (c[1]-y)*k) for x, y in p]
    line = lambda p, w=1.1: band(p, w/2, .1, .55)
    art = [line(q((258, 296), (258, 246), (262, 236), (276, 236), (278, 230), (304, 230), (306, 236), (322, 236), (326, 246), (326, 300))),
           line(q((258, 332), (258, 362), (228, 372), (222, 392), (226, 408), (352, 408), (358, 392), (352, 372), (330, 362), (326, 330))),
           line(q((338, 404), (368, 296)), .9), line(ring(q((370, 290))[0], 1.4), .8)]
    blades, fan = [], [extrude(ring(q(p)[0], (d+3)*k)) for p, d in (((291, 307), 14), ((291, 361), 16), ((236, 316), 14))]
    for a, b in (((282, 296), (238, 270)), ((300, 296), (344, 270)), ((282, 318), (240, 344)), ((300, 318), (342, 344))):   # paletele
        a, b = np.array(a, float), np.array(b, float)
        n = np.array([-(b-a)[1], (b-a)[0]])/np.linalg.norm(b-a)*6.5
        blades.append(line(q(tuple(a-n), tuple(b-n), tuple(b+n), tuple(a+n))))
        fan.append(extrude(q(*map(tuple, (a-n, b-n*1.3+(b-a)*.06, b+n*1.3+(b-a)*.06, a+n)))))
    art = [s-union(fan) for s in art[:2]]+art[2:]+blades
    for p, r in (((291, 307), 14), ((291, 307), 7), ((291, 361), 16), ((291, 361), 7), ((236, 316), 14), ((236, 316), 7)):
        art.append(line(ring(q(p)[0], r*k)))
    for y in (390, 396):
        art += [line(q((x, y), (x+14, y)), .7) for x in range(230, 346, 19)]
    for s, y in ((1, 214), (1, 384), (-1, 399)):           # săgețile
        art.append(line(q((284, y-6*s), (284, y+2*s), (276, y+2*s), (290, y+12*s), (304, y+2*s), (296, y+2*s), (296, y-6*s), (284, y-6*s)), .8))
    art += [line([(q((255, 195.5))[0][0]+3.6*np.cos(t), q((255, 195.5))[0][1]+2.*np.sin(t)) for t in np.linspace(0, 2*np.pi, 33)], 1.4), line(q((284, 187), (284, 204)), 1.6), line(q((297, 187), (297, 204), (313, 204)), 1.5)]
    art.append(line(q((324, 192), (328, 186), (336, 186), (341, 192), (339, 197), (333, 200), (333, 203)), 1.2))
    art.append(line(q((333, 206), (333, 207.5)), 1.3))
    return {RED: [plate(52, 57, .3, 3)], SILVER: art}


def extrude(points):
    c = CrossSection([[tuple(p) for p in points]])
    return (c if c.area() > 0 else CrossSection([[tuple(p) for p in points[::-1]]])).extrude(2).translate([0, 0, -.5])


def tyre():
    """44 și 45: instrucțiunile și trimiterea la tabelul presiunilor."""
    a = [band([(x0, y), (x1, y)], .35, .1, .5) for y, x0, x1 in ((7, -18, -8), (7, -2, 18), (3, -18, 16), (0, -18, 18), (-3, -18, 10), (-7, -18, -4), (-7, 2, 18))]
    b = [band([(-19, y), (19, y)], .35, .1, .5) for y in (2, 0, -2)]
    return {STEEL: [plate(42, 20, .3, 1.5)], BLACK: a}, {WHITE: [plate(44, 8.5, .3, 1)], BLACK: b}


def model():
    """53: plăcuța de tip cu câmpuri goale; 56: două nituri."""
    f = lambda x0, x1, y0, y1: band([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], .3, .3, .8)
    art = [f(-25, -9, 8, 15), f(-5, 25, 9, 15), f(-5, 25, -2, 6), f(-5, 25, -15, -5)]+[band([(-25, y), (-9, y)], .3, .3, .8) for y in (3, -1, -5, -9, -13)]
    rivets = [cylinder((s*28.5, 0, .4), (s*28.5, 0, 1.4), 2.4, n=20)+cylinder((s*28.5, 0, 1), (s*28.5, 0, 2), 1.4, n=20) for s in (-1, 1)]
    return {STEEL: [plate(64, 36, .6, 2)], BLACK: art, ZINC: rivets}


def coolant():
    art = [band([(-15, y), (x, y)], .4, .1, .5) for y, x in ((5, 15), (2, 9), (-1, 15), (-4, 4))]
    return {YELLOW: [plate(40, 18, .3, 1.5)], BLACK: [*art, band([(-18, -7.3), (18, -7.3), (18, 7.3), (-18, 7.3), (-18, -7.3)], .3, .1, .5)]}


def parts():
    return {}


def patch(atlas):
    import noduri
    from forms import mesh
    S = Sheet(atlas)

    def frame(p, n, right):
        n, u = np.asarray(n, float), np.asarray(right, float)
        u = u-n*(u@n)
        u /= np.linalg.norm(u)
        return np.c_[u, np.cross(n, u), n, np.asarray(p)+n*.15]

    def write(key, *pieces):
        groups = {}
        for look, M in pieces:
            for m, s in look.items():
                groups.setdefault(m, []).append(union(s).transform(M))
        atlas.parts(noduri.ID[key])[:] = [atlas.primitive(m, *mesh(union(s), 30)) for m, s in groups.items()]
    p, n = S.at([1101, 1170, 1171], 1, -1948, 520, True, 18.)
    write('eticheta_ulei', (oil(), frame(p, n, (0, 0, 1))))
    p, n = S.at([1101, 1170, 1171], 1, -1948, -520, True, 18.)
    write('placuta_tip', (model(), frame(p, n, (0, 0, 1))))
    p, n = S.at([1204], 1, -1500, -590, True, 6.)
    write('eticheta_racire', (coolant(), frame(p, n, (0, 0, 1))))
    a, b = tyre()
    out = []
    for look, y in ((a, 470), (b, 445)):                   # fața din față a stâlpului B stânga
        p, n = S.at([308], 0, y, 730, False, 5.)
        out.append((look, frame(p, -n, (0, 0, 1))))
    write('etichete_presiune', *out)
