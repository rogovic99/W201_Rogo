"""Pedalierul 916–923.

Pedale după 42698 și 33710, suport după 30668 și 26828, accelerație după 42693 și 25178, pompă după 30616,
montajul după Evolution I cu volan pe stânga. Planșele 29/015, 29/030 și 30/015.
"""
import numpy as np
from forms import *

P = np.array([-925., 712.])                    # axa comună a pedalelor, X și Y
Q = np.array([-896., 698.])                    # știftul pompei de ambreiaj
DOWN = np.array([-.26, -.9656])                # direcția pompei, de la furcă spre fund
BRAKE_PAD, CLUTCH_PAD = (-792, 316, 388), (-792, 318, 510)
FACE_UP = (-.34, .94, 0)


def at(p, z):
    return np.array([p[0], p[1], z], float)


def pad(center):
    """Cauciuc trapezoidal cu nervuri în triunghiuri, pe placa sudată a pedalei."""
    m = frame(center, (0, 0, -1), FACE_UP)
    top, low, h = 32., 26.5, 34.
    shape = poly([(-top, h, 11), (top, h, 11), (low, -h, 10), (-low, -h, 10)], 10)
    field = shape.offset(-3.6)
    body = Manifold.batch_boolean([shape.offset(-1.2).extrude(2).translate([0, 0, 6.4]), shape.extrude(7.6)], OpType.Add)
    # Fusta este mai adâncă jos, unde intră brațul.
    skirt = Manifold.hull_points(np.vstack([np.c_[c, np.zeros(len(c))] for c in shape.to_polygons()]
                                           + [np.c_[c*.93, -6-(h-c[:, 1])*.13] for c in shape.to_polygons()]).astype('f4'))
    hollow = Manifold.hull_points(np.vstack([np.c_[c*.86, np.full(len(c), 1.)] for c in shape.to_polygons()]
                                            + [np.c_[c*.82, np.full(len(c), -30.)] for c in shape.to_polygons()]).astype('f4'))
    body = body+skirt-hollow-field.extrude(5).translate([0, 0, 6.2])
    bars = [CrossSection.square([90, 1.9], True).translate([0, y]) for y in np.arange(-27.5, 30, 6.9)]
    for a in (60, -60):
        bars += [CrossSection.square([110, 1.9], True).translate([0, q]).rotate(a) for q in np.arange(-41.4, 42, 13.8)]
    lattice = (CrossSection.batch_boolean(bars, OpType.Add) ^ field.offset(.6)).extrude(2.5).translate([0, 0, 6])
    plate_ = shape.offset(-4).extrude(3).translate([0, 0, -2.4])
    return [(body+lattice).transform(m)], plate_.transform(m)


def arm(points, widths, z, thick):
    """Braț din platbandă: linie în X, Y, lățime și poziție Z variabile."""
    q = np.asarray(points, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    k = np.linspace(0, s[-1], 34)
    # Interpolare netedă prin puncte.
    c = np.c_[[np.convolve(np.pad(np.interp(k, s, q[:, j]), 3, mode='reflect', reflect_type='odd'), np.ones(7)/7, 'valid') for j in (0, 1)]].T
    zz = np.convolve(np.pad(np.interp(k, s, z), 3, mode='edge'), np.ones(7)/7, 'valid')
    w = np.interp(k, s, widths)/2
    t = np.gradient(c, axis=0)
    t /= np.hypot(*t.T)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    rings = [[(*(p+m*u*(h-1)), a+v*thick/2) for u, v in ((-1, -1), (1, -1))]
             + [(*(p+m*h), a+v*(thick/2-1)) for v in (-1, 1)]
             + [(*(p+m*u*(h-1)), a+thick/2) for u in (1, -1)] + [(*(p-m*h), a+v*(thick/2-1)) for v in (1, -1)] for p, m, h, a in zip(c, n, w, zz)]
    return loft(rings)


def bracket():
    """Suport turnat: flanșă la servofrână, perete cu nervuri, axul comun și brațul comutatorului."""
    side = lambda s, x0, x1: s.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])
    flange = side(poly([(388, 608, 12), (492, 608, 12), (492, 712, 12), (388, 712, 12)], 12), -970, -963.5)
    flange -= cylinder((-980, 660, 440), (-950, 660, 440), 41, n=64)
    corners = [(y, z) for y in (632, 688) for z in (399.5, 480.5)]
    for y, z in corners:
        flange += cylinder((-963.6, y, z), (-961.6, y, z), 8, n=24)
        flange -= cylinder((-980, y, z), (-950, y, z), 4.4, n=20)
    outline = poly([(-969, 712, 2), (-964, 728, 8), (-936, 738, 10), (-908, 730, 14), (-902, 706, 14), (-884, 668, 14), (-872, 622, 8), (-872, 596, 8), (-890, 592, 8),
                    (-934, 604, 30), (-964, 608, 4), (-969, 612, 1)], 4)
    window = poly([(-975, 698, 4), (-948, 690, 24), (-940, 660, 40), (-948, 630, 24), (-975, 624, 4)], 4)
    web = (outline-window).extrude(5).translate([0, 0, 449.5])
    rim = (outline-window-(outline-window).offset(-4)).extrude(9.5).translate([0, 0, 445])
    # Nervuri în X, ca pe 30668.
    ribs = union([hull([(a[0]+d, a[1], z) for d in (-1.6, 1.6) for z in (445.5, 451)]+[(b[0]+d, b[1], z) for d in (-1.6, 1.6) for z in (445.5, 451)])
                  for a, b in (((-932, 700), (-884, 604)), ((-928, 618), (-892, 670)), ((-906, 716), (-934, 636)))])
    ribs = ribs ^ outline.extrude(20).translate([0, 0, 440])
    boss = cylinder(at(P, 442), at(P, 461), 14, n=40)
    ear = hull([(-934, 730, 446), (-912, 726, 446), (-934, 730, 454), (-912, 726, 454), (-934, 744, 440), (-916, 744, 440), (-934, 744, 460), (-916, 744, 460)])
    ear -= cylinder((-925, 720, 455), (-925, 760, 455), 0.1, n=8)
    body = flange+web+rim+ribs+boss+ear
    # Brațul subțire care ține comutatorul de frână, cu fereastra lui.
    body += Manifold.batch_hull([box((-969, 608, 389), (-963.5, 622, 399)), box((-950, 572, 392), (-944, 590, 399))])
    body += Manifold.batch_hull([box((-950, 572, 392), (-944, 590, 399)), box((-905, 532, 391), (-900, 558, 398))])
    body += box((-904.5, 531, 356), (-900.5, 559, 398))
    body -= box((-910, 537.5, 362), (-895, 552.5, 378))
    # Conducta ambreiajului trece pe lângă flanșă.
    pipe = [(-975, 600, 350), (-970, 607, 375), (-964, 620.5, 415), (-959, 629, 440), (-956, 633, 464)]
    body -= union([hull(np.vstack([np.asarray(q)+[0, r*np.cos(a), r*np.sin(a)] for q in s for a in np.linspace(0, 6.28, 12) for r in (8.6,)]
                                  + [np.asarray(q)+[r*np.cos(a), 0, r*np.sin(a)] for q in s for a in np.linspace(0, 6.28, 12) for r in (8.6,)])) for s in zip(pipe, pipe[1:])])
    axle = cylinder(at(P, 401), at(P, 504), 8, n=36)-cylinder(at(P, 395), at(P, 510), 4.5, n=24)
    clips = [cylinder(at(P, z), at(P, z+1.2), 10.5, n=32)-cylinder(at(P, z-1), at(P, z+3), 7.4, n=24)-box((P[0]-2, P[1]+5, z-1), (P[0]+2, P[1]+14, z+3)) for z in (402, 501.5)]
    nuts = [nut((-961.4, y, z), (-955, y, z), 13) + cylinder((-978, y, z), (-951.5, y, z), 3.9, n=16) for y, z in corners]
    return {ALU: [body], STEEL: [axle, *clips, *nuts]}


def hub(z0, z1, r=12.5):
    return cylinder(at(P, z0), at(P, z1), r, n=36)-cylinder(at(P, z0-1), at(P, z1+1), 8.4, n=28)


BRAKE = [P, (-916, 664), (-899, 600), (-887, 545), (-872, 480), (-852, 415), (-834, 368), (-820, 332), (-806, 314)]
CLUTCH = [(-893, 690), (-894, 640), (-888, 580), (-880, 520), (-866, 450), (-848, 392), (-832, 354), (-818, 330), (-806, 322)]


def brake():
    rubber, steel = pad(BRAKE_PAD)
    body = arm(BRAKE, [26, 28, 28, 28, 27, 25, 23, 21, 18], [411, 411, 411, 407, 401, 394, 390, 388, 388], 6.5)
    body -= cylinder(at(P, 400), at(P, 420), 12, n=32)
    body += hub(404, 440)+steel
    body += box((-868.4, 534, 362), (-865, 556, 406))        # clapeta comutatorului
    body += box((-896, 551, 402), (-866, 554, 409))-box((-870, 545, 402), (-860, 550, 409))
    # Tija servofrânei cu furcă și știft.
    a, b = np.array([-977, 660, 440.]), np.array([-917, 660, 421.])
    d = (b-a)/np.linalg.norm(b-a)
    link = cylinder(a, b-d*10, 4.4, n=20)+nut(b-d*24, b-d*18, 13)
    fork = Manifold.batch_hull([cylinder((-917, 660, 416), (-917, 660, 425), 8.5, n=28), cylinder(b-d*18, b-d*14, 6, n=20)])
    pin = cylinder((-917, 660, 405), (-917, 660, 428), 4, n=20)+cylinder((-917, 660, 426), (-917, 660, 428), 6, n=20)
    return {DARK: [body], RUBBER: rubber+[cylinder(at(P, 440), at(P, 441.8), 12, n=30)-cylinder(at(P, 439), at(P, 444), 8.6, n=24)], STEEL: [link+fork, pin]}


def clutch():
    rubber, steel = pad(CLUTCH_PAD)
    body = arm(CLUTCH, [22, 27, 28, 28, 27, 25, 23, 21, 18], [490, 490, 490, 491, 498, 506, 510, 510, 510], 6.5)
    crank = Manifold.batch_hull([cylinder(at(P, 486.8), at(P, 493.2), 14, n=36), cylinder(at(Q, 486.8), at(Q, 493.2), 12, n=30)])
    body = body+crank-cylinder(at(P, 480), at(P, 500), 12, n=32)
    body += hub(466, 499)+steel
    # Tija de asistență cu arc, prinsă de braț jos și de suport sus.
    low, top = np.array([-840, 398., 468]), np.array([-868, 556., 463])
    d = (top-low)/np.linalg.norm(top-low)
    s = lambda q: low+d*q
    body += cylinder((low[0]-9, low[1], 504), (low[0]-9, low[1], 460), 4.4, n=20)
    eye = cylinder((low[0]-9, low[1], 463), (low[0]-9, low[1], 474), 9, n=28)
    low = low+[-9, 0, 0]
    s = lambda q: low+d*q
    strut = eye+cylinder(s(6), s(84), 4.2, n=8)+cylinder(s(84), s(150), 3, n=14)+cylinder(s(84), s(88), 9.5, n=24)
    strut += union([hull([s(8)+[u, 0, w] for u in (-5.5, 5.5) for w in (-1.2, 1.2)]+[s(84)+[u, 0, w] for u in (-4, 4) for w in (-1.2, 1.2)])])
    seat = cylinder(s(148), s(155), 10, 7, 24)
    pin = cylinder(at(Q, 463), at(Q, 488), 4, n=20)
    mount = Manifold.batch_hull([cylinder(s(153), s(157), 7, n=20), box((-892, 594, 452), (-876, 604, 460))])
    return {DARK: [body, strut+seat], RUBBER: rubber, STEEL: [pin, mount], SPRING: [coil(s(89), s(148), 7, 1.5, 8)]}


def pump():
    """Pompa de ambreiaj stă în habitaclu, lângă pedală, nu în compartimentul motor."""
    z = 471.
    side = np.array([-DOWN[1], DOWN[0]])       # spre spate
    p = lambda s, o=0., dz=0.: np.array([*(Q+DOWN*s+side*o), z+dz])
    body = cylinder(p(62), p(68), 15, n=40)+cylinder(p(68), p(146), 12, n=40)+cylinder(p(146), p(162), 12, 7.5, 40)
    lugs = union([Manifold.batch_hull([cylinder(p(s, 21, -9), p(s, 21, 7), 6.5, n=24), box(*np.sort([p(s-6, 8, -6), p(s+6, 10, 5)], axis=0))]) for s in (72, 94)])
    port = cylinder(p(116, 8), p(116, 22), 7, n=24)
    end = cylinder(p(160), p(168), 5.5, n=6)
    body = body+lugs+port+end-union([cylinder(p(s, 21, -12), p(s, 21, 12), 3.6, n=16) for s in (72, 94)])
    bolts = [cylinder((*p(s, 21)[:2], 446), (*p(s, 21)[:2], 484), 3.3, n=16)+nut((*p(s, 21)[:2], 478.2), (*p(s, 21)[:2], 483.5), 11)+nut((*p(s, 21)[:2], 440.5), (*p(s, 21)[:2], 445.2), 11) for s in (72, 94)]
    # Burduf cu cinci pliuri și capul furcii.
    pleats = [cylinder(p(s), p(s+3.7), r0, r1, 32) for k, s in enumerate(np.arange(26, 62, 3.7)) for r0, r1 in [((7, 11) if k % 2 == 0 else (11, 7))]]
    clevis = Manifold.batch_hull([cylinder(at(Q, 465.5), at(Q, 476.5), 9.5, n=30), cylinder(p(13), p(18), 5.5, n=20)])+cylinder(p(12), p(28), 4, n=18)
    clevis -= cylinder(at(Q, 460), at(Q, 482), 4.2, n=20)
    # Conducta spre cutia de viteze se leagă de capătul existent (nodul 524), furtunul vine de la rezervor.
    tail = p(166)
    pipe = rod([tail, tail+[-5, -14, 0], [-956, 545, 470], [-957, 600, 466], [-956.5, 633, 461.5]], 2.6, 14, 10)
    nipple = cylinder(p(116, 20), p(116, 34), 3.6, n=18)
    hose = rod([p(116, 26), p(118, 42), p(140, 44, 8), p(178, 26, 9), [-950, 526, 481], [-974, 530, 481]], 4.4, 14, 12)
    return {ALU: [body], BLACK: [union(pleats), clevis, hose], NATURAL: [nipple], STEEL: [pipe, *bolts]}


GAS_FOOT = np.array([-684., 238., 323.])
GAS_UP = np.array([-128., 175., -25.])/np.linalg.norm([-128., 175., -25.])


def gas():
    # frame() îndreaptă al doilea vector; aici trebuie păstrată axa lungă, deci reperul este calculat direct.
    b = GAS_UP
    a = np.array([0, 0, -1.])-b*(b@np.array([0, 0, -1.]))
    a /= np.linalg.norm(a)
    n = np.cross(a, b)
    if n[0] < 0:
        a, n = -a, -n
    m = np.c_[a, b, n, GAS_FOOT].tolist()
    put_ = lambda s: s.transform(m)
    length = 212.
    top = poly([(-25, 12, 2), (25, 12, 2), (23, length, 9), (-23, length, 9)], 4)
    body = Manifold.hull_points(np.vstack([np.c_[c, np.full(len(c), h)] for c, h in ((top.offset(-1.4).to_polygons()[0], 14.), (top.to_polygons()[0], 12.4), (top.to_polygons()[0], 2.))]
                                          + [[[-24, 5, 2], [24, 5, 2], [-24, 5, 4], [24, 5, 4]]]).astype('f4'))
    body -= Manifold.hull_points(np.array([(x, y, z) for x in (-20, 20) for y, z in ((24, -5), (24, 6), (length-6, 9), (length-6, -5))], 'f4'))
    ribs = [box((x-1.25, 34, 11.6), (x+1.25, length+4, 20)) for x in np.linspace(-19.2, 19.2, 9)]
    ribs = [r+cylinder((x, 34, 11.6), (x, 34, 20), 1.25, n=12) for r, x in zip(ribs, np.linspace(-19.2, 19.2, 9))]
    body -= union(ribs)
    frame_ = box((-19, 22, 2), (-16.5, length-8, 6))+box((16.5, 22, 2), (19, length-8, 6))
    frame_ += union([hull([(s*16, y, 3), (s*12, y, 3), (-s*16, y+34, 3), (-s*12, y+34, 3), (s*16, y, 6), (s*12, y, 6), (-s*16, y+34, 6), (-s*12, y+34, 6)]) for y in (40, 84, 128) for s in (-1, 1)])
    foot = beads([(x, y, z) for x in (-19, 19) for y, z in ((-20, -3), (6, -3), (-20, 3), (6, 5))], 2)-box((-9, -14, 2), (9, -5, 12))
    cup = box((-14, 160, -10), (14, 163, 8))+box((-14, 184, -10), (14, 187, 8))+box((-14, 160, -12), (-11, 187, 8))+box((11, 160, -12), (14, 187, 8))
    clip = box((-8.4, -13.4, -1), (8.4, -5.6, 5.4))
    world = lambda x, y, z: (np.array(m)@[x, y, z, 1.])
    # Pârghia: lagăr pe peretele despărțitor, braț scurt spre cablu și braț lung sub pedală.
    c = np.array([-944., 482., 272.])
    ball = world(0, 173, -4)
    low = rod([c+[0, 0, 26], c+[14, -14, 30], ball+[-34, 26, 2], ball+[-7, 4, 0], ball], 5, 16, 14)
    up = rod([c+[0, 0, -26], c+[10, 22, -31], [-908, 540, 241], CABLE], 5, 18, 14)
    lever = low+up+cylinder(c-[0, 0, 28], c+[0, 0, 28], 7, n=28)
    lever += cylinder(ball-[0, 0, 9], ball+[0, 0, 9], 6, n=24)+cylinder(CABLE-[0, 0, 5], CABLE+[0, 0, 7], 7.5, n=24)
    bearing = cylinder(c-[0, 0, 20], c+[0, 0, 20], 12.5, n=32)+Manifold.batch_hull([box((-966, 462, 254), (-962, 502, 290)), box((-952, 472, 256), (-946, 492, 288))])
    bearing += box((-971, 452, 254), (-966, 512, 290))
    bearing -= cylinder(c-[0, 0, 22], c+[0, 0, 22], 7.4, n=28)
    screws = [screw((-966, y, z), (1, 0, 0), 5, 3, 14, 2.4) for y in (457, 507) for z in (264, 280)]
    spring = coil(c+[8, 14, -22], CABLE+np.array([-14, -18, 6]), 4, .9, 12)
    return {RUBBER: [put_(body)], BLACK: [put_(frame_+foot+cup)], NATURAL: [put_(clip), bearing], DARK: [lever], STEEL: screws, SPRING: [spring]}


CABLE = np.array([-893., 566., 238.])


def cable():
    """Cablul păstrează capătul dinspre motor al nodului vechi."""
    start = np.array([-1001., 728., 304.])
    path = [CABLE+[0, 6, 0], CABLE+[-6, 34, 6], [-930, 640, 254], [-968, 694, 291], start]
    q = smooth_path(path, 6, 40)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    p = lambda k: np.array([np.interp(k, s, q[:, j]) for j in range(3)])
    piece = lambda a, b, r, n=16: sweep(np.array([p(k) for k in np.linspace(a, b, max(int((b-a)/7), 2)+1)]), circle(r, n))
    e = s[-1]
    wire = piece(0, 40, 1.1, 10)
    outer = piece(38, e, 3.5)
    fork = box(CABLE+[-6, -8, -7.4], CABLE+[6, 8, -5.4])+box(CABLE+[-6, -8, 7.4], CABLE+[6, 8, 9.4])+box(CABLE+[-6, 7, -7.4], CABLE+[6, 10, 9.4])
    fork += cylinder(CABLE-[0, 0, 8.6], CABLE+[0, 0, 11], 2.6, n=18)
    thread = piece(32, 58, 4.8, 20)+union([cylinder(p(k), p(k+3), 8.6, n=6) for k in (40, 50)])
    boot = union([cylinder(p(a), p(a+4), r0, r1, 28) for a, r0, r1 in ((e-80, 6, 10), (e-76, 12, 8), (e-72, 8, 12), (e-68, 14, 9), (e-64, 9, 14), (e-60, 14, 14))])
    return {BLACK: [outer], RUBBER: [boot], STEEL: [wire, fork, thread]}


def update(atlas):
    put(atlas, 916, bracket())
    put(atlas, 917, brake())
    y, z = 545, 370
    # Comutatorul: corp, gulerul cu baionetă în fereastra brațului, tijă deschisă la culoare.
    body = box((-910.4, y-7, z-7.4), (-899, y+7, z+7.4))+cylinder((-899.6, y, z), (-884, y, z), 7, n=28)
    body += cylinder((-900.4, y, z), (-897.4, y, z), 11, n=32)-box((-905, y-3, z-14), (-890, y+3, z-9))
    body += cylinder((-885, y, z), (-880, y, z), 5.6, n=24)
    put(atlas, 918, {41: [body], NATURAL: [cylinder((-880, y, z), (-868.6, y, z), 3.7, n=20)]})
    a, b = np.array([-900., 590, 416]), np.array([-930., 634, 444])
    hooks = [rod([a, a+[-1, -3, -5], a+[-3, -4, -9]], .8, 2, 8, 2), rod([b, b+[-1, 2, 4], b+[-2, 3, 8]], .8, 2, 8, 2)]
    put(atlas, 919, {SPRING: [coil(a, b, 4.4, .8, 17), *hooks]})
    put(atlas, 920, clutch())
    put(atlas, 921, pump())
    put(atlas, 922, gas())
    put(atlas, 923, cable())
    return {
        916: 'Suport turnat cu flanșă la servofrână, perete cu nervuri, ax comun și braț pentru comutator',
        917: 'Braț curbat din platbandă, cauciuc trapezoidal cu nervuri în triunghiuri, tijă la servofrână',
        918: 'Comutator cu corp dreptunghiular, guler cu baionetă și tijă deschisă la culoare',
        919: 'Arc de întindere cu cârlige între pedala de frână și suport',
        920: 'Braț cu manivelă, cauciuc trapezoidal și tijă de asistență cu arc',
        921: 'Pompă turnată cu burduf, prinsă pe suport lângă pedală, conductă și furtun de alimentare',
        922: 'Pedală lungă cu caneluri, articulată jos, cu pârghie și lagăr',
        923: 'Cablu cu furcă, filet de reglaj și burduf la perete',
    }
