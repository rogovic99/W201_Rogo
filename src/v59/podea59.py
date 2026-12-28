"""Podeaua portbagajului și sculele: 1114 (61/045), 507–513 (58/015).

Fotografii: portbagajul unui 190 D 2.5 din 1986 (The MB Market), gol, cu capacul roții ridicat și cu triunghiul pe capac; cricul 25134 (190 D din 1991,
A 124 583 01 15), capacele de portbagaj 54186, 25230, 33840, 36762 și 31823 (Classic Mercedes Parts), toate cu clema 513 („AUF”) în stânga broaștei.

Platforma din stânga stă la nivelul capacului 549, nu la nivelul raftului de deasupra tobei. Cricul stă pe acel raft, între platformă și roată, cu
capul spre față, manivela spre platformă și brațul spre roată. Marginea platformei, nervurile și adânciturile urmează fotografia de sus; în lungime
totul este comprimat după caroseria din model. Locul cheii 509 și al trusei 510 și 511 nu se vede în fotografii și este ales unde au loc.
"""
import numpy as np
from kit import A, at, bead, cylinder, disc, level, raised, sheet, union, unit
from manifold3d import JoinType, Manifold
from bay import rbox, turned
from forms import rod
from tabla import pad, poly
from traversa import prim
from portbagaj import EDGE, half_width, line

BODY, JACK, ZINC, FELT, TOOL, POUCH, TIE = 273, 2, 200, 143, 21, 74, 20
RED, WHITE, RIVET, BLACK, GREY = 224, 146, 21, 185, 4
TOP = 497.                                                   # fața de sus a platformei
SHELF = 378.7                                                 # raftul de deasupra tobei, fața de sus


def outer(x):
    return np.minimum(half_width(x)-3, 546.)


def platform():
    """Tabla din stânga: nervuri frânte, două adâncituri cu șurub, marginea ondulată spre cric și buze îndoite."""
    x = np.r_[np.linspace(1532, 1760, 40), np.linspace(1780, 2094, 28)]
    c = poly([(q, line(q, EDGE)) for q in x]+[(q, outer(max(q, 1592))) for q in x[::-1]])
    ribs = [bead(p, 10, 6.) for p in (
        [(1552, 372), (1628, 442), (1756, 466)], [(1596, 374), (1700, 398), (1738, 374)], [(1742, 410), (1822, 474), (1948, 508)],
        [(1786, 408), (1888, 424), (1944, 386)], [(1922, 440), (2012, 516), (2036, 524)], [(1962, 438), (2060, 450)])]
    cups = [raised(disc(p, 19, 40), -7, 11) for p in ((1632, 345), (1892, 374))]
    top = level(sheet(c, lambda u, v: TOP-1.6+sum(f(u, v) for f in (*ribs, *cups)), 1.6, 4., .06))
    ring = c-c.offset(-1.6, JoinType.Round, 2, 32)
    lip = level(ring.extrude(26).translate([0, 0, TOP-27]))   # buza din afară
    # peretele dintre platformă și raft
    path = np.array([(q, line(q, EDGE)) for q in x])
    wall = poly([*path, *(path+[0, 1.6])[::-1]])
    wall = level(wall.extrude(TOP-SHELF-.4).translate([0, 0, SHELF-1]))
    bolts = [turned([(0, 9), (1.4, 9), (1.4, 5.5), (4.5, 5), (4.5, 0), (0, 0)], (p[0], TOP-8.8, p[1]), (0, 1, 0), 24) for p in ((1632, 345), (1892, 374))]
    return union([top, lip, wall, *bolts])


def ridge():
    """Marginea din dreapta a locașului, pe care stă capacul; în fotografii este o treaptă de tablă între locaș și buzunar."""
    x0, x1 = 1748, 2079
    box_ = rbox((x0, 240, -546), (x1, TOP, -504), 5, 0)-rbox((x0+1.8, 200, -544.2), (x1-1.8, TOP-1.8, -505.8), 4, 0)
    floor = lambda q: 262+(q-1545)*73/560
    under = Manifold.hull_points([(q, y, z) for q in (1500, 2150) for y in (100, floor(q)+.6) for z in (-600, -450)])
    return box_-under


def jack():
    """Cricul 124 583 01 15, de pe un 190 D: tub cu cap pătrat, talpă rotundă, manivelă cu mâner și corpul brațului din două table nituite."""
    y, z = 426., 226.
    s = cylinder((1600, y, z), (2086, y, z), 19, n=48)
    s += rbox((1580, y-24, z-23), (1624, y+22, z+23), 5, 2)
    s += turned([(0, 0), (0, 25), (5, 40), (7.5, 42), (9, 42), (9, 39), (6, 24), (6, 0)], (2082, y, z), (1, 0, 0), 64)
    s += union([cylinder((2087, y+31*np.sin(a), z+31*np.cos(a)), (2092.5, y+31*np.sin(a), z+31*np.cos(a)), 3.4, n=16) for a in np.arange(8)*np.pi/4])
    # corpul brațului, spre roată (−z): două foi cu ambutisare și nituri
    leaf = poly([(2002, z-12), (2002, z-88), (2014, z-102), (2056, z-102), (2064, z-90), (2066, z-44), (2078, z-30), (2078, z-12)], 5)
    s += level(pad(leaf, y-9, y+9, 1.2))
    press = poly([(2018, z-24), (2016, z-84), (2052, z-84), (2050, z-24)], 6)
    s += level(pad(press, y-14, y+14, 2.5))
    for q in ((2009, 40), (2009, 62), (2009, 84), (2058, 62), (2058, 84), (2068, 34)):
        s += cylinder((q[0], y-10.6, z-q[1]), (q[0], y+10.6, z-q[1]), 2.4, n=14)
    s += rbox((2026, y-15, z-122), (2058, y+15, z-98), 5, 2)
    arm = rbox((2030, y-11, z-196), (2054, y+11, z-118), 3, 2)
    s += arm-rbox((2038, y-3, z-200), (2046, y+14, z-126), 1, 2)
    # manivela
    s += cylinder((1602, y, z+20), (1602, y, z+31), 12, n=32)
    crank = rod([A(1602, y, z+30), A(1602, y, z+38), A(1622, y, z+42), A(1735, y, z+58)], 4., 10, 14)
    s += crank+cylinder((1735, y, z+50), (1735, y, z+58), 6, n=24)
    grip = turned([(0, 0), (0, 13), (5, 13.5), (14, 10.6), (22, 10.6), (31, 13.5), (34, 13), (34, 0)], (1735, y, z+56), (0, 0, 1), 40)
    return {JACK: [s], BLACK: [grip-s]}


def jack_clip():
    """Arcul galben de la mijlocul tubului, cu piciorul prins de raft, și pâsla de sub cap și de sub talpă."""
    y, z = 426., 226.
    band = turned([(-10, 19.7), (-10, 21.3), (10, 21.3), (10, 19.7)], (1850, y, z), (1, 0, 0), 64)
    band -= rbox((1830, y-2, z-40), (1870, y+40, z-4), 1, 0)
    band += rbox((1840, y+19.8, z-6), (1860, y+23, z-3.6), .5, 0)
    leg = rbox((1840, SHELF+.4, z-1), (1860, y-19.9, z+1), .4, 0)+rbox((1840, SHELF+.4, z-1), (1860, SHELF+2.2, z+20), .4, 1)
    felt = [rbox((1584, SHELF+.4, z-22), (1622, y-24.2, z+22), 2, 1), rbox((2062, SHELF+.4, z-18), (2080, y-19.2, z+18), 2, 1)]
    return {ZINC: [band+leg], FELT: felt}


def wrench():
    """Cheia 32 din planșă: bară cu câte o tubulară hexagonală la fiecare capăt, îndoită la unul dintre ele."""
    y = SHELF+16.
    a, b = A(1768, y, 318), A(2068, y, 282)
    s = rod([a, A(2010, y, 318), b], 8., 24, 16)
    for p, d, r in ((a, A(-1, 0, 0), 14.), (b, unit(b-A(2010, y, 318)), 14.)):
        q = np.asarray(p)-d*14
        s += turned([(0, 8), (5, r), (30, r), (30, 0), (0, 0)], q, d, 40)
        s -= cylinder(q+d*14, q+d*32, 11, n=6)
    return {TOOL: [s]}


def pouch():
    """Husa rulată 23, cu cele două legături; pe marginea dreaptă a locașului, pe panta podelei."""
    d = unit(A(560, 73, 0))
    c = A(1756, 262+(1756-1545)*73/560+35.2, -464)
    s = turned([(0, 0), (0, 25), (3, 31), (257, 31), (260, 25), (260, 0)], c, d, 64)
    s += turned([(12, 31), (12, 33), (248, 33), (248, 31)], c, d, 64) ^ rbox((1700, 200, -470), (2100, 500, -420), 1, 0)
    ties = [turned([(q-3, 30), (q-3, 34), (q+3, 34), (q+3, 30)], c, d, 64) for q in (80, 175)]
    return {POUCH: [s-union(ties)], TIE: ties}


# ---------------------------------------------------------------- triunghiul și clema lui, sub capac
SLOPE = unit(A(1, -.0771, 0))                                # spre spate, pe panta tablei interioare
DOWN = unit(A(-.0771, -1, 0))
APEX = A(2050, 936-(2050-1800)*.0771, 115)+DOWN*.6            # punctul de pe tablă din dreptul vârfului
lid = lambda s: s.transform(np.c_[(0, 0, 1), -SLOPE, DOWN, APEX])     # u spre stânga, v spre față, w în jos


def triangle():
    """Triunghiul 17: placă albă cu fantă, trei benzi reflectorizante nituite și două picioare; latura de circa 440 mm este cea obișnuită."""
    h, w = 440*.866, 220.
    outline = lambda e, r: poly([(0, 2+2*e), (w-1.732*e, h-e), (-w+1.732*e, h-e)], r)
    z0 = 3.8
    white = outline(0, 14)-poly([(-16, 150), (16, 150), (16, 280), (-16, 280)], 15.9)
    base = pad(white, z0, z0+5, .8)
    band = outline(4, 11)-outline(50, 2)
    red = pad(band, z0+4.6, z0+8, .8)
    cuts = [rbox((-400, h-51, z0+7), (400, h-49.8, z0+9), .3, 0)]
    red -= union(cuts)
    pts = []
    for a, b in ((A(0, 58), A(w-52, h-28)), (A(0, 58), A(-w+52, h-28))):
        n = np.array([(b-a)[1], -(b-a)[0]])/np.linalg.norm(b-a)
        n = n if n[0]*(b-a)[0] > 0 else -n
        pts += [a+(b-a)*t+n*2 for t in (.16, .42, .68)]
    pts += [A(q, h-27) for q in (-165, -85, 0, 85, 165)]
    rivets = [turned([(z0+7, 3.4), (z0+8.6, 3.2), (z0+9, 2), (z0+9, 0), (z0+7, 0)], (p[0], p[1], 0), (0, 0, 1), 16) for p in pts]
    feet = [rbox((s*150-15, h-3, z0), (s*150+15, h+9, z0+5), 1.5, 2) for s in (1, -1)]+[rbox((-14, h-2, z0+1), (14, h+5, z0+3), .6, 2)]
    return {WHITE: [lid(base+union(feet))], RED: [lid(red-union(rivets))], RIVET: [lid(r) for r in rivets]}


def clamp():
    """Clema 20, cu pârghia „AUF”: placă nervurată cu două șuruburi și pârghie în evantai, care apasă pe banda triunghiului."""
    c = poly([(-29, -8), (-20, -10), (22, -10), (33, -4), (33, 40), (28, 44), (-14, 44), (-24, 36)], 3)
    s = pad(c, .2, 3.4, .5)
    s -= rbox((-4, 6, 2.2), (8, 18, 5), .5, 2)+rbox((-18, 4, 2.2), (-13, 15, 5), .5, 2)
    s += cylinder((-35, 10, .2), (-35, 10, 14.6), 6.4, n=32)+rbox((-36, 3, .2), (-20, 17, 3.4), 1, 2)
    s += union([cylinder((u, v, w), (u, v, .6), 6, n=28) for u, v, w in ((25, -2, -9.3), (-18, -2, -21), (-35, 10, -5.4))])   # distanțiere până la tabla din model
    fan = poly([(-41, 5), (-29, 5), (-24, 14), (-4, 50), (-8, 56), (-18, 61), (-30, 63), (-36, 60), (-42, 14)], 4)
    lever = pad(fan, 14.4, 18.4, 1.2)
    lever += pad(fan, 14.4, 20.4, 1.)-pad(fan.offset(-2.4, JoinType.Round, 2, 24), 17, 22, .2)
    lever += turned([(14.4, 0), (14.4, 10), (21, 10), (22, 9), (22, 0)], (-35, 10, 0), (0, 0, 1), 36)
    pin = turned([(20, 0), (20, 6), (23, 5.6), (23.4, 4), (23.4, 0)], (-35, 10, 0), (0, 0, 1), 28)
    bolts = [cylinder((u, v, -1), (u, v, 3.4), 5.2, n=6) for u, v in ((25, -2), (-18, -2))]
    stroke = lambda *q: Manifold.hull_points([(x+i, y+j, z) for x, y in q for i in (-.5, .5) for j in (-.5, .5) for z in (0, .8)])
    text = union([stroke((0, 0), (2.5, 8)), stroke((2.5, 8), (5, 0)), stroke((1, 3), (4, 3)), stroke((8, 8), (8, 1)), stroke((8, 1), (9.5, 0), (11, 0)), stroke((11, 0), (12.5, 1)),
                  stroke((12.5, 1), (12.5, 8)), stroke((16, 0), (16, 8)), stroke((16, 8), (20, 8)), stroke((16, 4.4), (19, 4.4))])
    text = at(text, (-10, 53, 18.2), unit((-1, .3, 0)), unit((-.3, -1, 0)))
    lever += text
    return {BLACK: [lid(s), lid(lever-pin)], TOOL: [lid(pin), *map(lid, bolts)]}


def parts():
    return {507: jack(), 508: jack_clip(), 509: wrench(), 510: pouch(), 512: triangle(), 513: clamp()}


def patch(atlas):
    """1114 primește platforma și marginea din dreapta; vechile nervuri ale raftului dispar sub ele. 511 trece în colțul din dreapta spate."""
    atlas.parts(1114)[:] = [*atlas.parts(1114), prim(atlas, BODY, [platform(), ridge()])]
    atlas.parts(511)[:] = [atlas.move(p, np.eye(3), np.array([30., -50., -890.])) for p in atlas.parts(511)]
