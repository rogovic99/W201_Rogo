"""Pedalierul 916–923 așezat în bosajul adânc al peretelui nou.

Forma: suportul 30668 (201 290 22 19), pedala 42698, pompa 30616, accelerația 42693; montajul din planșele 29/015, 29/030, 30/015 și din
fotografia 207 a unui 190 E Evolution I cu volan pe stânga. Pernele, talpa accelerației și covorașul din aceeași fotografie dau poziția;
adâncimea axului față de flanșă (93 mm) și distanța dintre urechile pompei (41 mm) vin din fotografia laterală a suportului, cu flanșa
de 104 mm ca etalon. Toate cotele sunt estimate.
"""
import importlib.util
from pathlib import Path

import numpy as np
from routes import material_of, respan
from shop import *

spec = importlib.util.spec_from_file_location('pedals_v41', Path(__file__).resolve().parent.parent/'v41/pedals.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from forms import ALU, BLACK as BLACK41, DARK, NATURAL, RUBBER as RUBBER41, SPRING, STEEL as STEEL41, beads, box, coil, cylinder, hull, nut, poly, rod, screw, smooth_path, sweep, circle  # noqa: E402

X0, Y0, Z0 = -1088.7, 668., 430.                # fața flanșei și axul servofrânei
P = np.array([-996., 755.])                     # axa comună a pedalelor
Q = P+[29, -14]                                 # știftul pompei de ambreiaj
DOWN = np.array([-.62, -.7846])                 # axa pompei, de la furcă în jos și în față
BRAKE_PAD, CLUTCH_PAD = np.array([-905., 453, 386]), np.array([-916., 437, 501])
FACE_UP = (-.515, .857, 0)
WALL = 480.                                     # fața dinspre ușă a peretelui suportului
CLUTCH_Z, PUMP_Z, BRAKE_Z = 510.5, 494.5, 436.5

W = lambda d, h: (X0+d, Y0+h)
at = lambda p, z: np.array([p[0], p[1], z], float)


def stem(points, widths, z, thick):
    return old.arm(points, widths, z, thick)


def chord(a, b, rows):
    """Puncte pe un braț curbat: fracția din coardă și abaterea spre motor."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b-a)/np.linalg.norm(b-a)
    n = np.array([-u[1], u[0]])
    n *= -np.sign(n[0])
    return [a+(b-a)*t+n*o for t, o in rows]


def bracket():
    side = lambda s, d0, d1: s.extrude(d1-d0).transform([[0, 0, 1, X0+d0], [0, 1, 0, 0], [1, 0, 0, 0]])
    corners = [(Y0+a, Z0+b) for a in (-39, 39) for b in (-39, 39)]
    flange = side(poly([(378, 616, 14), (482, 616, 14), (482, 720, 14), (378, 720, 14)], 12), 0, 7)
    for y, z in corners:
        flange += cylinder((X0+6, y, z), (X0+9, y, z), 8.5, n=24)
    flange -= cylinder((X0-9, Y0, Z0), (X0+20, Y0, Z0), 36, n=64)
    flange -= union([cylinder((X0-9, y, z), (X0+20, y, z), 4.4, n=20) for y, z in corners])
    flat = lambda s, z0, z1: s.extrude(z1-z0).translate([0, 0, z0])
    outline = poly([(*W(0, -52), 2), (*W(0, 52), 6), (*W(70, 92), 24), (*W(92, 101), 12), (*W(112, 100), 8), (*W(117, 86), 8), (*W(108, 58), 24), (*W(101, 26), 22), (*W(106, 2), 11), (*W(92, -18), 12), (*W(76, -40), 12), (*W(48, -49), 30)], 6)
    wall = flat(outline, WALL-14, WALL-9)
    edge = flat(outline-outline.offset(-4.5), WALL-14, WALL-1)
    # Nervurile în X de pe fața dinspre ușă și ferestrele adâncite dintre ele.
    bar = lambda a, b, w=1.7: hull([(X0+q[0]+e, Y0+q[1]+g, z) for q in (a, b) for e in (-w, w) for g in (-w, w) for z in (WALL-13, WALL-1.5)])
    ribs = union([bar((8, 42), (72, -26)), bar((10, -44), (94, 70)), bar((30, -44), (96, 6)), bar((96, 6), (84, 88)), bar((40, 70), (97, 30))]) ^ flat(outline, 440, 500)
    # Blocul axului, tras spre interior, și urechea lui de sus.
    b = poly([(*W(76, 66), 10), (*W(70, 90), 8), (*W(92, 101), 10), (*W(112, 100), 8), (*W(117, 86), 8), (*W(110, 66), 10)], 6)
    block = flat(b, 441.5, WALL-1)-flat(b.offset(-4), 446, WALL+5)
    block += cylinder(at(P, 441.5), at(P, WALL-1), 13.5, n=40)
    ear = hull([(*W(d, h), z) for d, h in ((92, 101), (118, 88), (92, 97), (118, 84)) for z in (441.5, 478)])-cylinder((*W(98, 80), 459), (*W(112, 108), 459), 5.6, n=24)
    lugs = union([cylinder((*W(d, h), WALL-14), (*W(d, h), 485.4), 8, n=28) for d, h in LUGS])
    body = flange+wall+edge+ribs+block+ear+lugs
    body -= union([cylinder((*W(d, h), WALL-30), (*W(d, h), 500), 4.2, n=18) for d, h in LUGS])
    # Colțarul dintre flanșă și perete.
    body += hull([(X0+a, y, z) for a, z in ((6, 440), (6, WALL-10), (44, WALL-10)) for y in (717, 720)])
    # Brațul comutatorului de frână: bandă curbată de la marginea de jos a flanșei, cu fereastra lui.
    c = np.array([(1, -51), (28, -62), (60, -71), (90, -72), (111, -66)], float)
    k = smooth_path(np.c_[c, 0*c[:, 0]], 6, 60)[:, :2]
    t = np.gradient(k, axis=0)
    t /= np.hypot(*t.T)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    ring = lambda a, b, z0, z1: loft([[(*W(*(p+q*a)), z0), (*W(*(p+q*b)), z0), (*W(*(p+q*b)), z1), (*W(*(p+q*a)), z1)] for p, q in zip(k, n)])
    band = ring(-2, 2, 442, 468)+ring(-2, 9, 464.5, 468)+ring(-2, 9, 442, 445)
    gate = box((X0+109, Y0-70, 442), (X0+113.5, Y0-38, 468))
    gate -= box((X0+100, Y0-61.5, 444.5), (X0+120, Y0-46.5, 459.5))
    body += band+gate
    # Urechea tijei de asistență și opritorul de cauciuc.
    seat = hull([(X0+d, Y0+h, z) for d, h in ((99, -19), (103, -19), (99, -36), (103, -36)) for z in (WALL-14, 476)])+cylinder((X0+99, Y0-27.5, 476), (X0+103, Y0-27.5, 476), 9, n=32)
    seat -= cylinder((X0+90, Y0-27.5, 476), (X0+110, Y0-27.5, 476), 4.6, n=20)
    body += seat+hull([(X0+d, Y0+h, z) for d in (86, 103) for h in (-20, -15) for z in (WALL-14, WALL-9)])
    stop = cylinder((*W(96, -24), WALL-10), (*W(96, -24), WALL+2), 6.5, n=28)
    axle = cylinder(at(P, 401), at(P, 516), 8, n=36)-cylinder(at(P, 395), at(P, 520), 4.5, n=24)
    clips = [cylinder(at(P, z), at(P, z+1.2), 10.5, n=32)-cylinder(at(P, z-1), at(P, z+3), 7.4, n=24)-box((P[0]-2, P[1]+5, z-1), (P[0]+2, P[1]+14, z+3)) for z in (402, 514)]
    nuts = [nut((X0+9.2, y, z), (X0+16, y, z), 13)+cylinder((X0-4, y, z), (X0+19, y, z), 3.9, n=16) for y, z in corners]
    return {ALU: [body], STEEL41: [axle, *clips, *nuts], NATURAL: [stop]}


# Urechile pompei pe perete, d și h față de axul flanșei.
AXIS = lambda s, o=0.: Q+DOWN*s+np.array([-DOWN[1], DOWN[0]])*o
LUGS = [tuple(AXIS(s, 25)-[X0, Y0]) for s in (78, 118)]


def tube(z0, z1, r=12.5):
    return cylinder(at(P, z0), at(P, z1), r, n=36)-cylinder(at(P, z0-1), at(P, z1+1), 8.4, n=28)


BRAKE = chord(P, BRAKE_PAD[:2]+[-9, -5], ((0, 0), (.143, 10), (.283, 27), (.425, 46), (.565, 59), (.685, 65), (.8, 62), (.9, 47), (.97, 26), (1, 12)))


def brake():
    rubber, steel = old.pad(tuple(BRAKE_PAD))
    body = stem(BRAKE, [26, 28, 28, 28, 27, 26, 25, 24, 22, 18], [BRAKE_Z, BRAKE_Z, BRAKE_Z+1, BRAKE_Z, 424, 406, 395, 388, 386, 386], 6.5)
    body -= cylinder(at(P, 430), at(P, 441), 12, n=32)
    body += tube(403.6, 440.8)+steel
    # Tija servofrânei cu furcă și știft, la o treime din braț.
    c = np.array([BRAKE[2][0]-1, Y0, 0])
    a, b = np.array([X0-1, Y0, Z0]), np.array([c[0]-10, Y0, Z0])
    link = cylinder(a, b-[12, 0, 0], 4.4, n=20)+nut(b-[24, 0, 0], b-[18, 0, 0], 13)
    fork = Manifold.batch_hull([cylinder((*c[:2], 425.5), (*c[:2], 432.8), 8.5, n=28), cylinder(b-[18, 0, 0], b-[14, 0, 0], 6, n=20)])
    pin = cylinder((*c[:2], 423), (*c[:2], 446), 4, n=20)+cylinder((*c[:2], 441.4), (*c[:2], 443), 6.5, n=20)
    body -= cylinder((*c[:2], 420), (*c[:2], 450), 4.1, n=20)
    # Clema pe care apasă comutatorul.
    x = SWITCH_X
    body += box((x-3, SWITCH_Y-10, BRAKE_Z-3), (x, SWITCH_Y+10, 463))+box((x-30, SWITCH_Y-10, BRAKE_Z+2.6), (x, SWITCH_Y+10, BRAKE_Z+5))
    return {DARK: [body], RUBBER41: rubber, STEEL41: [link+fork, pin]}


SWITCH_X, SWITCH_Y = X0+97.5, Y0-54.               # fața clemei de pe braț și axa comutatorului


def switch():
    """Comutatorul intră pe la spate în fereastra brațului; tija lui atinge clema pedalei."""
    y, z, x = SWITCH_Y, 452., X0+113.5
    body = cylinder((x-9, y, z), (x+2, y, z), 7, n=28)+cylinder((x, y, z), (x+3, y, z), 11, n=32)+box((x+3, y-7.4, z-8), (x+17, y+7.4, z+8))
    body += box((x+17, y-5.6, z-6.6), (x+27, y+5.6, z+6.6))
    return {41: [body], NATURAL: [cylinder((SWITCH_X, y, z), (x-9, y, z), 3.7, n=20)]}


CLUTCH = [P+q for q in ((32, -18), (27, -60), (23, -107), (22, -155), (27, -212), (38, -256), (52, -287), (62, -303), (71, -312))]


def clutch():
    rubber, steel = old.pad(tuple(CLUTCH_PAD))
    z = CLUTCH_Z
    body = stem(CLUTCH, [22, 27, 28, 28, 27, 25, 23, 21, 18], [z, z, z, z, z-1, 505, 502, 501, 501], 6.5)
    crank = Manifold.batch_hull([cylinder(at(P, z-3.2), at(P, z+3.2), 14, n=36), cylinder(at(Q, z-3.2), at(Q, z+3.2), 12, n=30)])
    body = body+crank-cylinder(at(P, z-9), at(P, z+9), 12, n=32)+tube(480.4, z+3.2)+steel
    # Tija de asistență cu arc: știft pe braț jos, urechea suportului sus.
    low, top = np.array([*(P+[43, -226]), 478]), np.array([X0+101, Y0-29., 476])
    size = np.linalg.norm(top-low)
    d = (top-low)/size
    s = lambda q: low+d*q
    body += cylinder((*low[:2], z), (*low[:2], 470), 4.4, n=20)
    strut = cylinder((*low[:2], 472), (*low[:2], 484), 9, n=28)+cylinder(s(6), s(size*.5), 4.2, n=12)+cylinder(s(size*.5), s(size-4), 3, n=14)+cylinder(s(size*.5), s(size*.5+4), 9.5, n=24)
    seat = cylinder(s(size-10), s(size-3), 10, 7, 24)
    pin = cylinder(at(Q, PUMP_Z-9), at(Q, z+6), 4, n=20)
    return {DARK: [body, strut+seat], RUBBER41: rubber, STEEL41: [pin], SPRING: [coil(s(size*.5+5), s(size-10), 7, 1.5, 8)]}


OUT = np.array([-1034., 612., 535.])                  # trecerea furtunului de la rezervor, prin peretele lateral al bosajului


def pump():
    z = PUMP_Z
    p = lambda s, o=0., dz=0.: np.array([*AXIS(s, o), z+dz])
    body = cylinder(p(62), p(68), 14, n=40)+cylinder(p(68), p(146), 11.4, n=40)+cylinder(p(146), p(162), 11.4, 7.5, 40)
    lugs = union([Manifold.batch_hull([cylinder(p(s, 25, -9), p(s, 25, 7), 6.8, n=24), cylinder(p(s-6, 7, -7), p(s-6, 7, 5), 4, n=16), cylinder(p(s+6, 7, -7), p(s+6, 7, 5), 4, n=16)]) for s in (78, 118)])
    port = cylinder(p(98, -8), p(98, -20), 7, n=24)
    end = cylinder(p(160), p(168), 5.5, n=6)
    body = body+lugs+port+end-union([cylinder(p(s, 25, -12), p(s, 25, 12), 3.6, n=16) for s in (78, 118)])
    body -= hull([at(q, h) for q in (P+[-14, 0], P+[14, 0], P+[0, -13.6]) for h in (470, 520)])
    bolts = [cylinder(p(s, 25, -34), p(s, 25, 12.6), 3.3, n=16)+nut(p(s, 25, 7.2), p(s, 25, 12), 11)+nut(p(s, 25, -34), p(s, 25, -29), 11) for s in (78, 118)]
    pleats = [cylinder(p(s), p(s+3.7), r0, r1, 32) for k, s in enumerate(np.arange(26, 62, 3.7)) for r0, r1 in [((7, 11) if k % 2 == 0 else (11, 7))]]
    clevis = Manifold.batch_hull([cylinder(at(Q, z-6), at(Q, z+6), 9.5, n=30), cylinder(p(13), p(18), 5.5, n=20)])+cylinder(p(12), p(28), 4, n=18)
    clevis -= cylinder(at(Q, z-10), at(Q, z+10), 4.2, n=20)
    a = p(98, -19)
    nipple = cylinder(a, p(98, -31), 3.6, n=18)
    hose = rod([p(98, -23), p(100, -38, 4), a+[-14, -30, 14], [-1058, 634, 512], OUT+[-6, 2, -14], OUT+[0, 0, 1]], 4.4, 14, 12)
    ring = turned_ring(OUT, (0, 0, 1))
    return {ALU: [body], BLACK41: [union(pleats), clevis, hose], NATURAL: [nipple], STEEL41: bolts, RUBBER41: [ring]}


def turned_ring(at_, axis, r=4.6, wide=13):
    a, n = np.asarray(at_, float), np.asarray(axis, float)
    q = lambda s0, s1, r0, r1=None: cylinder(a+n*s0, a+n*s1, r0, r0 if r1 is None else r1, 28)
    return q(-3, -.1, wide-2, wide)+q(-.2, 1.9, wide-3.4)+q(1.8, 5, wide, r+2.4)-q(-9, 9, r)


GAS_FOOT = np.array([-950., 240., 237.])
GAS_UP = np.array([-.482, .874, -.05])
CABLE = np.array([-927., 622., 246.])
PIVOT = np.array([-944., 546., 226.])


def gas():
    old.GAS_FOOT, old.GAS_UP = GAS_FOOT, GAS_UP/np.linalg.norm(GAS_UP)
    g = old.gas()
    b = old.GAS_UP
    a = np.array([0, 0, -1.])-b*(b@np.array([0, 0, -1.]))
    a /= np.linalg.norm(a)
    n = np.cross(a, b)
    if n[0] < 0:
        a, n = -a, -n
    ball = np.c_[a, b, n]@[0, 173, -4]+GAS_FOOT
    c = PIVOT
    low = rod([c+[0, 0, 26], c+[1, -18, 27], [-941, 494, 250], [-952, 452, 244], ball+[24, 28, 4], ball+[7, 6, 0], ball], 5, 18, 14)
    up = rod([c+[0, 0, -26], c+[2, 18, -28], [-934, 596, 214], CABLE+[0, -12, -22], CABLE], 5, 18, 14)
    lever = low+up+cylinder(c-[0, 0, 28], c+[0, 0, 28], 7, n=28)
    lever += cylinder(ball-[0, 0, 9], ball+[0, 0, 9], 6, n=24)+cylinder(CABLE-[0, 0, 5], CABLE+[0, 0, 7], 7.5, n=24)
    back = -965.
    bearing = cylinder(c-[0, 0, 20], c+[0, 0, 20], 12.5, n=32)+hull([(x, y, z) for x, a_, b_ in ((back+3, 22, 19), (c[0]-4, 11, 15)) for y in (c[1]-a_, c[1]+a_) for z in (c[2]-b_, c[2]+b_)])
    bearing += box((back, c[1]-31, c[2]-19), (back+4.5, c[1]+31, c[2]+19))
    bearing -= cylinder(c-[0, 0, 22], c+[0, 0, 22], 7.4, n=28)
    screws = [screw((back+4.5, y, z), (1, 0, 0), 5, 3, 14, 2.4) for y in (c[1]-26, c[1]+26) for z in (c[2]-11, c[2]+11)]
    spring = coil(c+[4, 14, 22], CABLE+np.array([2, -10, 12]), 4, .9, 12)
    return {RUBBER41: g[RUBBER41], BLACK41: g[BLACK41], NATURAL: [g[NATURAL][0], bearing], DARK: [lever], STEEL41: screws, SPRING: [spring]}


def engine_cable(atlas):
    """Capătul nodului 1134 și locul unde el trece prin fața bosajului."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1134)])
    tail = v[v[:, 0] > v[:, 0].max()-6].mean(0)
    gate = v[np.abs(v[:, 0]+1090) < 12].mean(0)
    return tail, gate, (gate-tail)/np.linalg.norm(gate-tail)


def gates(atlas):
    """Trecerile prin bosaj: centru, axă, raza găurii."""
    _, gate, away = engine_cable(atlas)
    return [(gate, away, 9.6), (OUT, (0, 0, 1), 9.6), ((-1061, 602, 257), PIPE, 8)]


PIPE = np.array([-.25, .4, .88])/np.linalg.norm([-.25, .4, .88])


def cable(end, away):
    """Cablul păstrează capătul dinspre motor al nodului vechi și iese prin peretele bosajului."""
    old.CABLE = CABLE
    path = [CABLE+[0, 6, 0], CABLE+[-12, 26, 5], [-967, 678, 266], [-974, 708, 286], end-away*46, end]
    q = smooth_path(np.array(path, float), 6, 40)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    p = lambda k: np.array([np.interp(k, s, q[:, j]) for j in range(3)])
    piece = lambda a, b, r, n=16: sweep(np.array([p(k) for k in np.linspace(a, b, max(int((b-a)/7), 2)+1)]), circle(r, n))
    wire, outer = piece(0, 40, 1.1, 10), piece(38, s[-1], 3.5)
    c = CABLE
    fork = box(c+[-6, -8, -7.4], c+[6, 8, -5.4])+box(c+[-6, -8, 7.4], c+[6, 8, 9.4])+box(c+[-6, 7, -7.4], c+[6, 10, 9.4])+cylinder(c-[0, 0, 8.6], c+[0, 0, 11], 2.6, n=18)
    thread = piece(32, 58, 4.8, 20)+union([cylinder(p(k), p(k+3), 8.6, n=6) for k in (40, 50)])
    return {BLACK41: [outer], STEEL41: [wire, fork, thread]}


def update(atlas, text):
    tail, gate, away = engine_cable(atlas)
    put(atlas, 916, bracket())
    put(atlas, 917, brake())
    put(atlas, 918, switch())
    a, b = np.array([BRAKE[3][0]+6, BRAKE[3][1], BRAKE_Z+5]), np.array([X0+46, Y0+66, WALL-17])
    hooks = [rod([q, q+e*3, q+e*8], .8, 2, 8, 2) for q, e in ((a, (a-b)/np.linalg.norm(a-b)), (b, (b-a)/np.linalg.norm(a-b)))]
    put(atlas, 919, {SPRING: [coil(a, b, 4.4, .8, 17), *hooks]})
    put(atlas, 920, clutch())
    put(atlas, 921, pump())
    put(atlas, 922, gas())
    put(atlas, 923, cable(tail, away))
    # Conducta de la pompă la cilindrul receptor: pe fața bosajului, prin peretele lui interior, apoi spre cutia de viteze.
    m = material_of(atlas, 524, 'Cauciuc')
    s = np.array([*AXIS(166), PUMP_Z])
    respan(atlas, 524, m, [(-998, 552, 203), (-993, 560, 228), (-986, 575, 262), (-976, 582, 294), (-972, 609, 316), (-967, 618, 342), (-965, 618, 362), (-969, 611, 384), (-968, 617, 405), (-954, 635, 460)],
           [(-1004, 548, 192), (-1022, 552, 214), (-1050, 583, 230), (-1061, 602, 257), (-1068, 603, 284), (-1068, 598, 330), (-1068, 598, 440), (*(s+np.array([*DOWN, 0])*10)[:2], PUMP_Z-12), s], 3, 16)
    # Furtunul rezervorului intra în habitaclu fără să ajungă la pompă: se oprește la garnitura din peretele bosajului.
    from footwell import cut
    cut(atlas, 1081, ([(0, -987)], lambda x, y, z: (x > -987) & (y < 660)))
    m = material_of(atlas, 1081, 'Izolație')
    respan(atlas, 1081, m, [(-1130, 619.6, 552), (-1090, 620.7, 552), (-1050, 622.3, 552), (-1030, 625, 552), (-1010, 629, 552), (-990, 632.4, 552)], [(-1130, 619.6, 552), (-1090, 619, 555), (-1052, 614, 554), OUT+[0, 0, 12], OUT], 4.6, 14)
    text.update({916: 'Suport nou după 30668, cu flanșa pe servofrână în fundul bosajului', 917: 'Braț nou după 42698, lângă suport', 918: 'Intră pe la spate în fereastra suportului', 919: 'Mutat cu pedala', 920: 'Pedala urmează suportul nou',
                 921: 'Pompa stă oblic, pe cele două urechi ale suportului', 922: 'Talpa și pârghia mutate după fotografie', 923: 'Traseu nou până la pârghie', 524: 'Trece prin bosaj până la pompă'})
