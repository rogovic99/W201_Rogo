"""Balamale, opritoare, broaște, ochi de închidere și tije, pe partea stângă. Dreapta este oglindirea.

Balamale 42765 și 53849; opritoare 36622 și 42763; broaște 53846 (față) și 53848 (spate); ochi 42892; capac 33616.
Scara fotografiilor vine din filetele M6/M8 și din lățimile cunoscute din V8; toate cotele sunt estimate.
"""
import numpy as np
from shop import *
from materials import AGED, OLIVE

FACE_PILLAR = -903.
HINGES = {True: ((692., 804.5, -854.6), (440., 811., -848.)), False: ((714., 807., 239.), (500., 816., 239.))}   # Y, Z al bolțului, X al feței ușii
STRAP_Y = 571.


def upright(c, x0, x1):
    """Contur (w, v) → placă în planul YZ: w merge spre habitaclu de la axul balamalei."""
    return c.extrude(abs(x1-x0)).transform(np.array([[0, 0, 1, min(x0, x1)], [0, 1, 0, 0], [-1, 0, 0, 0]], float))


HEX = [(20, -39), (39, -39), (48, -22), (48, 22), (39, 39), (20, 39), (14, 34), (14, 17), (0, 17), (0, -17), (14, -17), (14, -34)]
TIE = [(0, 40), (0, 17), (13, 17), (18, 12), (18, -12), (13, -17), (0, -17), (0, -40), (26, -40), (36, -32), (36, -17), (31, -11), (31, 11), (36, 17), (36, 32), (26, 40)]


def hinge(y, z, face, pillar, weld=False):
    """Două foi ambutisate de 5 mm pe un bolț; foaia hexagonală stă pe stâlp, cea îngustă pe ușă."""
    x0, x1 = pillar, face
    xp = (x0+x1)/2-(0 if weld else 4)
    at = [0, y, z]
    t = 4.8
    hexa = upright(shape(HEX, 2.2), x0, x0+t)
    slim = upright(joined([shape(TIE[:6]+[(31, -12), (31, 12)], 1), shape(TIE, 1.6)]), x1-t, x1)
    for v in (-25, 25):
        hexa -= cylinder([x0-9, v, -33], [x0+t+9, v, -33], 5.2, n=28)
        slim -= cylinder([x1-t-9, v, -24], [x1+9, v, -24], 5.2, n=28)
    hexa -= cylinder([x0-9, 0, -34], [x0+t+9, 0, -34], 8, n=36)
    knuckle = lambda a, b: cylinder([xp, a, 0], [xp, b, 0], 7.4, n=36)
    neck = lambda x, a, b: hull([(x+k*t/2+q, v, w) for k in (-1, 1) for v in (a, b) for q, w in ((0, -13), (0, -6))]+[(xp+7*np.cos(u), v, 7*np.sin(u)) for u in np.linspace(0, 2*np.pi, 13) for v in (a, b)])
    cut = up(shape([(-90, -90), (90, -90), (90, 90), (-90, 90)]), -14, 20)
    hexa = (hexa-box([x0-5, -60, -13], [x0+20, 60, 20]))+neck(x0+t/2, -16.4, 16.4)
    slim = slim-box([x1-20, -60, -13], [x1+5, 60, 20])
    slim += neck(x1-t/2, 17.2, 40)+neck(x1-t/2, -40, -17.2)
    bore = cylinder([xp, -60, 0], [xp, 60, 0], 4.1, n=24)
    if weld:                                               # talpa din spate se oprește pe fața stâlpului
        hexa -= box([x0-5, -60, -90], [x0+20, 60, 768.8-z])
    paint = [s.translate(at) for s in (hexa-bore, slim-bore)]
    steel = [(cylinder([xp, -42.5, 0], [xp, 41, 0], 4, n=24)+dome([xp, 41, 0], [0, 1, 0], 5, 2)).translate(at)]
    bolts = [bolt([x1-t, v, -24], [-1, 0, 0], 13, 7, 20, 4, 9).translate(at) for v in (-25, 25)]
    if weld:
        beads_ = [cylinder([x0+1, v, -46], [x0+1, v+14, -46], 2.4, n=10) for v in (-22, 8)]+[cylinder([x0+1, v, -20], [x0+1, v, -36], 2.4, n=10) for v in (-39, 39)]
        paint += [s.translate(at) for s in beads_]
        paint.append(rbox([x0-13, y-46, 768.8], [x0, y+46, z-9], 5, 1))
    else:
        bolts += [bolt([x0+t, v, -33], [1, 0, 0], 13, 7, 18, 4, 9).translate(at) for v in (-25, 25)]
    return paint, steel, bolts


def strap(eye, face, y, z):
    """Opritorul: jgheab ambutisat cu trei găuri, urechi, nituri bombate și lama cu ochi. x0 = axul ochiului, `face` = fața ușii."""
    olive, steel, dark = [], [], []
    a, b = face+1, face+118                                # gura și coada jgheabului
    o = np.array([0, y, z])
    base = shape([(a, -20), (a, 20), (b-28, 21), (b-10, 20), (b+4, 6), (b+4, -6), (b-10, -20), (b-28, -21)], 2)
    base -= joined([disc((a+q, 0), 7.2, 32) for q in (42, 63, 84)]+[disc((b-3, 0), 3.2, 20)])
    floor = up(base, 13.5, 15.5)+up(shape([(b-9, -6), (b+2, -6), (b+2, 6), (b-9, 6)]), 9.5, 13.6)-pin((b-3, 0), 8, 20, 2.9)
    walls = []
    for s in (-1, 1):
        side = shape([(a, -15), (a+34, -15), (a+70, -14), (b-22, -10), (b-14, 13), (b-14, 15.5), (a, 15.5)], 1.5)
        wall = side.extrude(2).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 19.3 if s > 0 else -21.3], [0, 1, 0, 0]], float))
        lip = box([a, min(s*13.5, s*21), -15], [b-24, max(s*13.5, s*21), -13])
        walls += [wall, lip-box([a+26, -30, -20], [a+44, 30, -14.9]) if False else wall]
        walls.append(box([a+36, min(s*7, s*20), -15], [a+45, max(s*7, s*20), -13]))
        ear = shape([(s*20, -14), (s*41, -10), (s*41, 6), (s*36, 12), (s*20, 12)], 2)-disc((s*33, 0), 2.6, 18)
        walls.append(ear.extrude(2).transform(np.array([[0, 0, 1, a-1], [1, 0, 0, 0], [0, 1, 0, 0]], float)))
        steel.append(nut([a+1, s*33, 0], [a+5.5, s*33, 0], 10, 2.4))
        for q in (17, 42):
            walls.append(dome([a+q, s*21, -1], [0, s, 0], 9 if q == 17 else 7.5, 5))
    olive.append(union([floor, *walls]))
    # Rola și lama din două bucăți: ochi răsucit pe bolțul de pe stâlp.
    dark.append(cylinder([a+17, -12, -1], [a+17, 12, -1], 8.6, n=36))
    olive.append(union([cylinder([a+17, -11.4, -1], [a+17, 11.4, -1], 11, n=40)-cylinder([a+17, -20, -1], [a+17, 20, -1], 8.6, n=36)]))
    blade = hull([(x, v, w) for x, half, w0, w1 in ((a+14, 11.4, 7.6, 10), (a-4, 11, 3.2, 5.6)) for v in (-half, half) for w in (w0, w1)])
    long = hull([(x, v, w) for x, half, w0, w1 in ((a-3.6, 11, 3.2, 5.6), (eye+3, 9.5, 2.6, 5)) for v in (-half, half) for w in (w0, w1)])
    seam = Manifold.batch_hull([cylinder([a-12+k, k*1.4, 5], [a-12+k, k*1.4, 7], .45, n=8) for k in (-3, 0, 3)])
    olive.append(blade+long-seam)
    olive.append(cylinder([eye, -9.5, 0], [eye, 9.5, 0], 6, n=32)-cylinder([eye, -20, 0], [eye, 20, 0], 3.9, n=24))
    move = lambda s: s.translate(o)
    olive, steel, dark = ([move(s) for s in g] for g in (olive, steel, dark))
    return olive, steel, dark


def strap_group(eye, face, y, z, back, mouth):
    """Opritorul cu capacul de plastic, garnitura de la gură și consola de pe stâlp."""
    olive, steel, dark = strap(eye, face, y, z)
    o = np.array([0, y, z])
    # Capacul 21: pungă de plastic peste jgheab, deschisă spre gură.
    cap = lambda k: hull([(x, v, w) for x, h, w0, w1 in ((face+30, 23+k, -17-k, 17.4+k), (face+122+k, 21+k, -15-k, 17+k)) for v, w in ((-h, w0+3), (-h, w1-3), (h, w0+3), (h, w1-3), (-h+3, w0), (h-3, w0), (-h+3, w1), (h-3, w1))])
    cover = cap(1.4)-cap(.2)-box([face+20, -40, -40], [face+30.6, 40, 40])
    cover = cover.translate(o)
    bellows = (rbox([face-7, -17, -13], [face-1.2, 17, 13], 5, 0)-rbox([face-9, -12, -6], [face+2, 12, 8], 2, 0)).translate(o)
    # Consola: două urechi și talpă pe stâlp.
    plate = rbox([back, -21, -11], [back+3, 21, 11], 4, 0)
    lugs = union([hull([(back+1, v+k, w) for k in (0, 3) for w in (-9, 9)]+[(eye+6.4*np.cos(u), v+k, 6.4*np.sin(u)) for u in np.linspace(0, 2*np.pi, 17) for k in (0, 3)]) for v in (10.4, -13.4)])
    base = (plate+lugs-cylinder([eye, -30, 0], [eye, 30, 0], 3.8, n=24)).translate(o)
    if back > 0:                                           # pe stâlpul B talpa stă pe o consolă sudată
        base += rbox([back-13, y-23, 766.4], [back+.2, y+23, z+10], 4, 1)
    group = {OLIVE: olive, STEEL: steel, DARKGALV: dark, BLACKPL: [cover], RUBBER: [bellows], BLACKST: [base]}
    pinned = cylinder([eye, -18, 0], [eye, 15, 0], 3.7, n=24)+dome([eye, 15, 0], [0, 1, 0], 6, 3)+(cylinder([eye, -15.4, 0], [eye, -14, 0], 8, n=28)-cylinder([eye, -16, 0], [eye, -13, 0], 3, n=16))
    clip = coil([eye, -17, 0], [eye, -16.2, 0], 5, .7, 1.7, 20)
    screws = [bolt([back+3, v, 0], [1, 0, 0], 10, 5, 10, 3) for v in (17.5, -17.5)]
    screws += [bolt([face-2, v, 0], [-1, 0, 0], 10, 5, 8, 2.4, 6.5) for v in (33, -33)]
    tail = [bolt([face+115, 0, 15.6], [0, 0, 1], 10, 4, 6, 2.6, 7)]
    fix = {STEEL: [s.translate(o) for s in (pinned, clip)], YELLOW: [s.translate(o) for s in (*screws, *tail)]}
    return group, fix


# ---------------------------------------------------------------- broaște
# Repere locale: u = spre fața de capăt a ușii (0) → în interiorul ușii (negativ); v = în sus; w = de la fața dinspre habitaclu spre stradă.

def end_plate(c, u0, u1):
    return c.extrude(abs(u1-u0)).transform(np.array([[0, 0, 1, min(u0, u1)], [0, 1, 0, 0], [1, 0, 0, 0]], float))


def torx(p, d, r, depth):
    """Locaș Torx cu șase lobi; `r` este raza la vârful lobilor, `d` privește spre capul șurubului."""
    d = np.asarray(d, float)
    u = np.cross(d, [0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0])
    star = shape([(q*np.cos(t), q*np.sin(t)) for t, q in ((k*np.pi/6, r if k % 2 == 0 else r*.72) for k in range(12))], .25)
    m = np.c_[u, np.cross(d, u), d, np.asarray(p, float)-d*depth]
    return star.extrude(depth+1).transform(m)


# Conturul plăcii (w, v) în milimetri, citit pe 54532_05 îndreptată. Scara, 5,1 pixeli pe milimetru în ambele direcții, vine din găurile M6.
FACE = [(0, 60), (6, 60), (11, 56), (15, 53), (25, 54.6), (40, 58), (44, 57), (50, 45), (54, 37), (60, 37), (70, 37), (73, 34.6), (73.6, 30), (70, 25), (62, 23), (57, 22.6), (54.4, 19), (54.6, 13), (57, 9.4), (62, 8),
        (66, 4.4), (66.4, 0), (55, -12), (45, -23.6), (38, -30), (32, -32.6), (6, -32.6), (3, -29), (0, -20), (0, 40), (5, 44), (5, 46), (1, 57)]
SLOT = [(-2, 9.6), (22, 7.8), (28, 5.6), (31, 1.4), (30, -3), (26, -5.6), (18, -7), (-2, -9.8)]
SCREWS = [(34.5, 28.6), (30, -16.4)]                       # M6, EPC 72/030:14 și 73/030:17


def lock(rear=False):
    """Broasca Kiekert: placă de capăt și perete dinspre habitaclu din aceeași tablă, corp negru de 25 mm, tablă galbenă în spate."""
    face, opening = shape(FACE, 1.), shape(SLOT, 1.5)
    rim = opening.offset(3.4, JoinType.Round, 2, 24)-opening
    plate = end_plate(face-opening-joined([disc(p, 3, 24) for p in SCREWS]), -1.8, 0)+end_plate(rim ^ face, -2.4, 0)
    ribs = [bar((5, 15.6), (33.4, 15), 1.7), bar((5, 24.2), (22.6, 23.6), 1.7), bar((5, 32), (21.6, 31.6), 1.7), trail([(2.2, 35), (2.4, 26), (3.8, 17.6)], 1.4), bar((9, -16.8), (20, -16.8), 2),
            trail([(10, -23.4), (18, -23.6), (24, -26.4), (31, -27.6), (36, -26), (39, -22), (39, -18)], 1.6)]
    plate += end_plate(joined(ribs), -.4, .9)
    plate += union([dome([-.4, p[1], p[0]], [1, 0, 0], 7.2, 1.6) for p in SCREWS])
    for p in SCREWS:
        plate -= cylinder([-4, p[1], p[0]], [1.6, p[1], p[0]], 2.5, 6.2, 28)
    for p, r in (((15, 41.4), 4.4), ((50, 18), 2.4), ((55, -2.4), 4.2), ((62, 2.4), 3), ((67.6, 32.6), 2)):
        plate += dome([-.2, p[1], p[0]], [1, 0, 0], r, 1.1)
    # Peretele dinspre habitaclu: fereastra ochiului, umărul cu piulița M6 și urechea rotundă a pârghiei.
    side = joined([shape([(0, -31), (0, 40), (-20, 42), (-30, 30), (-31, 12), (-40, 4), (-46, -8), (-46, -20), (-36, -31), (-14, -32.6)], 1.6), bar((-20, 34), (-30, 41), 7)])
    window = shape([(1, -10), (1, 10), (-28, 10), (-28, -10)])
    holes = joined([disc((-38, -14), 2.6, 22), disc((-38, -3), 1.3, 16)])
    wall = up(side-window-holes, 0, 1.8)+up((window.offset(1.6)-window) ^ side, 1.8, 4)
    bent = hull([(-2.4, v, w) for v in (12, 39) for w in (.2, 2.4)]+[(-.2, v, w) for v in (12, 39) for w in (1.6, 2.4)])+hull([(-2.4, v, w) for v in (-28, -12) for w in (.2, 2.4)]+[(-.2, v, w) for v in (-28, -12) for w in (1.6, 2.4)])
    zinc = [plate+wall+bent, nut([-38, -14, 1.7], [-38, -14, 6.4], 10, 2.5)]
    zinc += [turned([(0, 4.2), (1.1, 3.8)], [u, v, 0], [0, 0, -1], 24) for u, v in ((-20, 22), (-30, 41))]
    # Corpul de plastic și cutia lui ridicată, lângă peretele dinspre habitaclu.
    cavity = end_plate(shape([(-1, 10), (34, 10), (34, -9), (-1, -9)]), -26.6, 1)
    core = face.offset(-1.4) ^ shape([(2, -40), (80, -40), (80, 8), (54, 8), (50, 40), (30, 53), (2, 38)])
    body = end_plate(core, -27, -1.8)+end_plate(shape([(2.4, 8), (27, 8), (27, 37), (2.4, 37)], 1), -36, -25)+end_plate(shape([(27, 24), (33, 24), (33, 37), (27, 37)], .6), -33, -25)
    body += end_plate(bar((8, 12), (8, 33), 1), -36.8, -35)
    black = [body-cavity-union([cylinder([-30, p[1], p[0]], [0, p[1], p[0]], 3.6, n=16) for p in SCREWS])]
    k, d = 6.5, -5.4                                       # mijlocul ferestrei ochiului și adâncimea ei
    claw = shape([(5.6, 9.6), (20, 9.6), (20, 8), (k+3, 7.8), (k+2.4, -8.4), (k-2.4, -8.4), (k-3, 7.8), (5.6, 8)], .5)
    steel = [end_plate(claw, d-3.4, d)+cylinder([-25, 8.9, 18], [d, 8.9, 18], .9, n=20)]
    # Tabla galbenă: cutie ambutisată cu trei nervuri, găuri răsfrânte pentru șuruburi, nituri.
    back = shape([(3, -31), (36, -31), (54, -12), (64, 1), (64, 7), (56, 11), (56, 34), (69, 38), (69, 47), (62, 53), (52, 50), (46, 37), (28, 37), (28, 7.4), (3, 7.4)], 1.6)
    bulge = lambda k: Manifold.batch_hull([end_plate(shape([(5, -27), (25, -27), (25, 2), (5, 2)], 4).offset(-k), -28, -24), end_plate(shape([(6, -25), (23, -25), (23, 0), (6, 0)], 3).offset(-k), -34+k, -24)])
    cover = end_plate(back, -26, -24)-bulge(1.4)+(bulge(0)-bulge(1.4))
    cover += union([hull([(-34.8, v, w) for w in (8, 21)]+[(-33, v+q, w) for w in (7, 22) for q in (-1.6, 1.6)]) for v in (-20, -12.5, -5)])
    cover += union([end_plate(disc(p, 5.6)-disc(p, 3.4), -27.8, -24) for p in SCREWS])-union([cylinder([-40, p[1], p[0]], [-20, p[1], p[0]], 3.4, n=20) for p in SCREWS])
    cover += union([end_plate(trail(q, 1.5), -26.9, -25) for q in ([(43, 12), (43, 2), (37, -4)], [(50, 26), (50, 14)], [(38, -26), (47, -16)])])
    yellow = [cover+union([dome([-26, v, w], [-1, 0, 0], r, 1.5) for w, v, r in ((58, 3, 3.6), (50, -10, 2.6), (60, 42, 4.6), (40, 8, 2.4))])]
    yellow = [s.translate([-3, 0, 0]) for s in yellow]
    # Butonul alb în cruce pentru mânerul exterior și rola cu gât, pe axul din placă.
    knob = turned([(0, 7), (16, 7), (16.2, 8.4), (24.6, 8.4), (25.6, 7.8)], [-26.6, 45, 61.6], [1, 0, 0], 40)-end_plate(joined([bar((57, 45), (66.2, 45), 1.6), bar((61.6, 40.4), (61.6, 49.6), 1.6)]), -5, 2)
    spool = turned([(0, 8), (2, 8), (4, 5.6), (7, 5.6), (9, 8), (11, 8)], [-10, 56, 4], [0, 0, 1], 36)-cylinder([-10, 56, 2], [-10, 56, 20], 3, n=20)
    white = [knob, spool]
    zinc.append(cylinder([-10, 56, 1.6], [-10, 56, 16.4], 2.9, n=20)+up(joined([bar((-1, 52), (-10, 56), 5)]), .2, 2))
    end = LEVER[rear]
    arm = trail([(-30, 41), (-44, 39), (-54, 33), end] if not rear else [(-30, 41), end], 4.6)+disc(end, 6)+bar((-30, 41), KNOB, 5)
    lever = up(arm-joined([disc(end, 2.6), disc(KNOB, 2.6)]), 2.6, 4.8)
    if not rear:
        lever += up(trail([(-45, 39), (-54, 33.4), (-68, 30)], 1.3), 4.4, 6)
    yellow.append(lever)
    white += [rbox([q[0]-4.6, q[1]-4.6, 5], [q[0]+4.6, q[1]+4.6, 11], 1.6, 1)-pin(q, 0, 20, 2.3) for q in (end, KNOB)]
    if not rear:                                           # pârghia curbată a mânerului exterior
        arc = [(-27, 38), (-38, 39.6), (-48, 45), (-55, 56), (-58, 70)]
        yellow.append(band(arc, 1.2, 49, 61)+union([band(arc[1:-1], 2, w-1, w+1) for w in (52, 55, 58)]))
    else:
        # Pârghia de oțel a mânerului exterior, brațul galben și capacul alb al pârghiilor.
        steel.append(up(shape([(-28, -30), (-28, -12), (-42, -4), (-64, 18), (-70, 14), (-46, -14), (-40, -28)], 2), 54, 56.4)+union([dome([-34, v, 56.2], [0, 0, 1], r, 1.4) for v, r in ((-24, 4.4), (-13, 5))]))
        yellow.append(end_plate(trail([(46, -6), (45, 10), (42, 24)], 5), -30, -27.6))
        profile = [(-60, 26), (-62, 50), (-54, 68), (-40, 73), (-26, 71), (-14, 66.6)]
        flank = up(shape([*profile, (-14, 48), (-36, 38), (-40, 28)], 1), 34, 35.8)
        flare = hull([(-60.6, v, w) for v, w in ((28, 35), (50, 35), (24, 42), (44, 40))]+[(-59, v, w) for v, w in ((28, 35), (50, 35), (24, 42), (44, 40))])
        white.append(band(profile, .9, 13, 34.2)+flank+flare-box([-38, 64, 18], [-20, 90, 25]))
    # Șuruburile M6 cu cap înecat, trecute prin cantul ușii.
    fix = [cylinder([.1, p[1], p[0]], [3.2, p[1], p[0]], 3, 5.9, 28)+cylinder([-20, p[1], p[0]], [.4, p[1], p[0]], 2.4, n=20)-torx([3.2, p[1], p[0]], [1, 0, 0], 2.8, 2.2) for p in SCREWS]
    return {GALV: [*zinc, *fix], BLACKPL: black, STEEL: steel, YELLOW: yellow, AGED: white}


LEVER, KNOB = {False: (-78, 28), True: (-49, 45)}, (-33, 57)        # capătul pârghiei pentru tija mânerului; urechea tijei de blocare


EAR = [(-10, -30.5), (10, -30.5), (17, -10), (17, 10), (10, 30.5), (-10, 30.5), (-17, 10), (-17, -10)]


def striker():
    """Ochiul A 124 720 00 04, același la cele patru uși. Talpă cu două urechi, limbă în U care se îngustează de la 19,6 la 11 mm, dopuri de plastic la capete.

    Proporțiile vin din 42892 și din fotografiile montate; scara, din capul de 16 mm al șurubului M8. Capătul îngust este spre +u, limba iese spre +w."""
    foot = up(shape(EAR, 2.6), 0, 3)
    for v in (-20.5, 20.5):
        foot -= cylinder([0, v, -.1], [0, v, 3.1], 4.4, 8.4, 36)
    half = lambda u: 5.5+(20-u)*4.3/40                      # jumătate din înălțimea limbii
    wedge = lambda d, u0=-24., u1=20.: shape([(u0, -half(u0)+d), (u1, -half(u1)+d), (u1, half(u1)-d), (u0, half(u0)-d)])
    tongue = lambda c: c.extrude(40).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -20], [0, 1, 0, 0]], float))
    side = lambda d: tongue(shape([(-17+d, 0), (20-d, 0), (20-d, 33), (-22+d, 33)], .8))
    window = tongue(shape([(-5, 13.5), (10, 13.5), (10, 27), (-5, 27)], 1.2))
    bend = Manifold.batch_hull([up(wedge(d), z-.05, z) for d, z in ((0, .05), (0, 30), (.4, 31.5), (1.5, 32.6), (3, 33))])           # îndoitura cu raza de 3 mm
    loop = (bend ^ side(0))-up(wedge(2.3), -1, 30.7)-window
    foot -= up(wedge(2.3), -1, 4) ^ side(0)
    narrow = up(joined([disc((19.6, 0), 3.6, 28), shape([(15.5, -3.1), (19.6, -3.1), (19.6, 3.1), (15.5, 3.1)])]), .4, 32)
    wide = tongue(shape([(-18.6, .4), (-14.4, .4), (-19, 30.4), (-23.6, 32.6)], .6)) ^ (up(wedge(2.4), 0, 30.4)+up(wedge(.4), 0, 33)-side(0))
    floor = up(wedge(2.5, -15, 16.5), .4, 4)
    screws = [turned([(0, 4), (.01, 4.2), (3, 7.8), (3.5, 7.8), (3.8, 7.4)], [0, v, 0], [0, 0, 1], 36)-torx([0, v, 3.8], [0, 0, 1], 3.4, 2.6) for v in (-20.5, 20.5)]          # M8 × 25, Torx T40, argintii
    return {GALV: [foot+loop, *screws], BLACKPL: [narrow, wide+floor]}


def shim():
    """Placa de sub ochi, a doua piesă din 42892."""
    return up(shape(EAR, 2.6).offset(-.3)-joined([disc((0, v), 4.6, 24) for v in (-20.5, 20.5)]), -1.5, -.05)


def lock_cover():
    """33616: capac negru în formă de C în jurul gurii broaștei, cu un șurub. Contur (w, v) pe fața de capăt.

    Raporturile vin din fotografie: gura este 0,3 din înălțime și 0,62 din adâncime; mărimea, din gura broaștei."""
    outer = shape([(-1, -42), (55, -42), (55, 42), (-1, 42)], 16)
    c = outer-shape([(-20, -13), (35.4, -13), (35.4, 13), (-20, 13)], 2.5)-shape([(-30, -50), (-1, -50), (-1, 50), (-30, 50)])
    s = union([end_plate(c.offset(-k, JoinType.Round, 2, 16), 3.6, h) for k, h in ((0, 6.6), (.5, 7.8), (1.2, 8.7), (2.2, 9.3))])
    s = s-cylinder([0, -28, 25], [10, -28, 25], 2.4, n=20)-cylinder([5, -28, 25], [10, -28, 25], 5.6, n=28)
    return s, [screw([5, -28, 25], [1, 0, 0], 4.8, 1.8, 6, 2)]


PLACES = {True: (np.array([166.5, 675., 754.4]), 0.), False: (np.array([1068.2, 723., 751.]), -58.4)}
SEAT_EYE = np.array([13.2, .3, 4.])                        # talpa ochiului față de broască (u, v, w): limba intră de-a lungul fantei


def set_down(s, at, turn):
    return s.rotate([0, 0, turn]).translate(at)


def on_pillar(s, front):
    """Pune ochiul pe fața montantului care privește spre față: limba spre broască, capătul îngust spre exterior."""
    return set_down(s.rotate([0, -90, 0]).translate(SEAT_EYE), *PLACES[front])


def world(p, front):
    at, turn = PLACES[front]
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    return np.array([p[0]*c-p[1]*s, p[0]*s+p[1]*c, p[2]])+at


def clip_on(p, d, r=5.):
    """Clemă de plastic care ține tija de tablă."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    return cylinder(p-d*7, p+d*7, r, n=24)-cylinder(p-d*8, p+d*8, 2.3, n=16)+cylinder(p-d*2, p+d*2, r+2, n=24)


def rods(front):
    a, b = world((*KNOB, 8), front), world((*LEVER[not front], 8), front)
    if front:
        lever = [b-[0, 0, 8], b+[0, 0, 5], [b[0]-26, b[1], 786], [30, 703, 804], [-60, 704, 806.5], [-440, 704, 806.5], [-492, 742, 794], [-512, 774, 774], [-518, 786, 768]]
        knob = [a-[0, 0, 8], a+[0, 0, 5], a+[-2, 12, 6], [112, 772, 770], [110, 806, 765], [110, 833, 762], [110, 846, 744], [110, 858, 736]]
        return ({STEEL: [pipe(knob, 2.1, 7)]}, {STEEL: [pipe(lever, 2.1, 14)], BLACKPL: [clip_on([-330, 704, 806.5], [1, 0, 0]), clip_on([-60, 704, 806.5], [1, 0, 0])]})
    crank = np.array([371., 716., 792.])
    knob = [[*(crank+[-9, 0, -5])], [*(crank+[-9, 0, 6])], [366, 742, 794], [370, 800, 775], [371, 833, 768], [371, 846, 744], [371, 858, 736]]
    long = [[*(crank+[4, -13, -5])], [*(crank+[4, -13, 11])], [395, 700, 806], [900, 706, 804], [1030, 750, 798], [a[0]-10, a[1]-6, a[2]+9], a+[0, 0, 5], a-[0, 0, 8]]
    lever = [b-[0, 0, 8], b+[0, 0, 5], [1022, 760, 798], [900, 726, 800], [560, 722, 806], [500, 726, 806], [486, 752, 790], [481, 774, 774], [476, 786, 768]]
    arm = up(joined([bar(crank[:2], crank[:2]+[-9, 0], 6), bar(crank[:2], crank[:2]+[4, -13], 6)])-disc(crank[:2], 3), 790, 793)
    base = rbox([356, 700, 780], [388, 732, 786], 4, 2)+pin(crank[:2], 780, 796, 3)+dome([*crank[:2], 795.5], [0, 0, 1], 5, 1.6)
    return ({STEEL: [pipe(knob, 2.1, 8), pipe(long, 2.1, 12)], BLACKPL: [arm, base, clip_on([620, 702.7, 805.1], [1, .01, 0]), clip_on([800, 704.8, 804.4], [1, .01, 0])]},
            {STEEL: [pipe(lever, 2.1, 14)], BLACKPL: [clip_on([700, 723.6, 803.5], [1, 0, 0]), clip_on([850, 725.4, 800.9], [1, 0, 0])]})


def merge_groups(*items):
    out = {}
    for g in items:
        for m, s in g.items():
            out.setdefault(m, []).extend(s)
    return out


def door(front):
    """{poziție: grupe}. Pozițiile: balamale, șuruburi, opritor, bolț, broască, capac, tijă blocare, tijă mâner, ochi."""
    pillar = FACE_PILLAR if front else 200.
    paint, steel, bolts = [], [], []
    for y, z, face in HINGES[front]:
        a, b, c = hinge(y, z, face, pillar, not front)
        paint += a; steel += b; bolts += c
    face = HINGES[front][0][2]
    group, fix = strap_group(-884. if front else 219., -851.5 if front else 243., STRAP_Y if front else 612., 803. if front else 805., pillar, True)
    at, turn = PLACES[front]
    body = {m: [set_down(s, at, turn) for s in g] for m, g in lock(not front).items()}
    cap, cap_screw = lock_cover()
    cover = {MATTE_BLACK: [set_down(cap, at, turn)], YELLOW: [set_down(s, at, turn) for s in cap_screw]}
    eye = {m: [on_pillar(s, front) for s in g] for m, g in striker().items()}
    knob, handle = rods(front)
    if not front:                                          # pe spate, capacul nu are poziție proprie
        body = merge_groups(body, cover)
    return dict(hinges={PAINT: paint, STEEL: steel}, bolts={YELLOW: bolts}, strap=group, fix=fix, lock=body, cover=cover, knob=knob, handle=handle, eye=eye)


MATTE_BLACK = 125
