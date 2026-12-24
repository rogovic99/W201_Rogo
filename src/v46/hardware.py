"""Balamale, opritoare, broaște, ochi de închidere și tije, pe partea stângă. Dreapta este oglindirea.

Balamale 42765 și 53849; opritoare 36622 și 42763; broaște 53846 (față) și 53848 (spate); ochi 42892; capac 33616.
Scara fotografiilor vine din filetele M6/M8 și din lățimile cunoscute din V8; toate cotele sunt estimate.
"""
import numpy as np
import post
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


def lock(rear=False):
    slot_w, half = 29 if rear else 34, 14                 # ochiul din față intră oblic, deci fanta este mai adâncă
    # Conturul din 54532_05, citit în pixeli; lățimea este strânsă cu o treime, cât încape între panou și tabla ușii din atlas.
    q = np.array([(782, 385), (715, 505), (580, 585), (482, 584), (464, 560), (470, 506), (440, 470), (402, 486), (345, 440), (285, 325), (378, 222), (366, 150), (390, 138), (430, 182), (505, 176), (600, 262),
                  (706, 334), (722, 308), (748, 326)], float)-[653, 285]
    contour = np.c_[np.maximum((-.5*q[:, 0]+.86*q[:, 1])/6.9, 0), (-.86*q[:, 0]-.5*q[:, 1])/4.6]
    face = shape(contour, 1.2)
    opening = CrossSection.batch_hull([disc((slot_w-9, half-9), 9, 32), disc((slot_w-11, 11-half), 11, 32), CrossSection.square([.1, 2*half], True).translate([-1, 0])])
    rim = opening.offset(2.4)-opening
    screws_at = [(26, 32), (22, -24)]
    plate = end_plate(face-opening-joined([disc(p, 3, 24) for p in screws_at]), -1.8, 0)
    plate += end_plate((rim^face), -4, 0)
    # Nervuri presate: trei deasupra fantei, două dedesubt.
    ribs = [bar((2, 19), (21, 18.4), 1.8), bar((2.4, 25), (15, 25), 1.8), bar((3, 31), (13, 31), 1.8), bar((1.4, 17), (1.4, 33), 1.3), bar((5, -19), (13, -19), 1.8), bar((6, -25), (14, -26), 1.8), trail([(29, -30), (32, -26), (31, -19)], 1.6)]
    plate += end_plate(joined(ribs), -.4, .9)
    plate += union([dome([-.4, p[1], p[0]], [1, 0, 0], 6.4, 1.8) for p in screws_at])
    for p in screws_at:
        plate -= cylinder([-4, p[1], p[0]], [1.6, p[1], p[0]], 2.4, 5.4, 28)
    for p, r in (((11, 45), 5.4), ((36.5, 20), 2.6), ((40, -4), 4.4), ((44, 1), 3)):
        plate += dome([-.2, p[1], p[0]], [1, 0, 0], r, 1.2)
    side = shape([(0, -44), (0, 44), (-18, 50), (-36, 44), (-46, 26), (-46, -34), (-34, -50), (-10, -50)], 1.6)
    window = shape([(1, -half), (1, half), (-28, half), (-28, -half)])
    side_holes = joined([disc(p, r, 22) for p, r in (((-38, 0), 2.8), ((-36, -26), 2.8), ((-14, -38), 2.2), ((-12, 34), 4.2))])
    wall = up(side-window-side_holes, 0, 1.8)+up((window.offset(2)-window)^side, 1.8, 4)
    bent = hull([(-2.4, v, w) for v in (-43, 43) for w in (.2, 2.4)]+[(-.2, v, w) for v in (-43, 43) for w in (1.6, 2.4)])-box([-9, -half, -5], [3, half, 9])
    wedge = hull([(-22, v, 0) for v in (14, 40)]+[(-4, v, 0) for v in (14, 40)]+[(-6, v, -1.2) for v in (18, 36)]+[(-18, v, -1.2) for v in (18, 36)])-box([-40, 0, 0], [5, 60, 5])
    zinc = [plate+wall+bent+wedge, *(turned([(0, 3.4), (1, 3.2)], [u, v, 0], [0, 0, -1], 20) for u, v in ((-30, 36), (-26, -42), (-42, 14)))]
    # Corp de plastic, cu fanta în care intră ochiul.
    cavity = box([-28, -half+1, -1], [1, half-1, slot_w])
    body = end_plate(face.offset(-1.2)^CrossSection.square([60, 84]).translate([1.8, -40]), -46, -1.8)-cavity-union([cylinder([-9, p[1], p[0]], [0, p[1], p[0]], 3.4, n=16) for p in screws_at])
    black = [body]
    claw = shape([(4, -12.6), (12, -12), (20, 0), (18, 9), (12, 5), (13, -1), (10, -7.2), (3, -7.2)], .6)
    reach = 0 if rear else 2.4                             # ochiul din față intră înclinat, deci gheara stă mai adânc
    steel = [end_plate(claw, -4.3-reach, -.4-reach)+cylinder([-16, -10.4, 7], [-.4-reach, -10.4, 7], 2.2, n=24)]
    # Tabla galbenă din spate: contur lat, cutie ambutisată cu nervuri spre stradă, găuri răsfrânte și nituri.
    back = shape([(1, -40), (12, -47), (34, -47), (41, -36), (41, 24), (34, 34), (30, 44), (8, 44), (1, 36)], 2.5)
    cover = end_plate(back, -48, -46)
    bulge = lambda k: Manifold.batch_hull([end_plate(shape([(21, -30), (40, -30), (40, 8), (21, 8)], 4).offset(-k), -52, -46), end_plate(shape([(25, -26), (39, -26), (39, 4), (25, 4)], 3).offset(-k), -57+k, -46)])
    cover = cover-bulge(1.4)+(bulge(0)-bulge(1.4))
    cover += union([hull([(-57.8, v, w) for w in (28, 37)]+[(-56, v+q, w) for w in (26, 39) for q in (-1.8, 1.8)]) for v in (-20, -11, -2)])
    cover += union([end_plate(disc(c, 5.4)-disc(c, 3.4), -49.6, -46) for c in ((12, -20), (34, 16))])-union([cylinder([-60, v, w], [-40, v, w], 3.4, n=20) for w, v in ((12, -20), (34, 16))])
    cover += union([end_plate(bar(a, c, 1.7), -49, -47) for a, c in (((8, -10), (17, -12)), ((8, 4), (16, 14)), ((16, 14), (26, 14)), ((18, -40), (30, -38)))])
    yellow = [cover+union([dome([-48, v, w], [-1, 0, 0], r, 1.6) for w, v, r in ((9, 34, 5.4), (22, 36, 3.4), (30, -40, 3.4), (12, -34, 2.4))])]
    zinc += [turned([(0, 6), (3, 6), (3, 4), (8, 4)], [-48, -38, 16], [-1, 0, 0], 24)]
    # Pârghiile: cea curbată a mânerului interior, cea de blocare și rola albă a mânerului exterior.
    arc = [(-49, 28), (-50.4, 40), (-55, 50), (-57, 60), (-54, 69), (-47, 76)]
    lever = band(arc, 1.2, 12, 27)+union([band(arc[1:-1], 2, w-1.2, w+1.2) for w in (15.5, 19.5, 23.5)])
    lever += up(disc((-46, 78), 5.4), 19.9, 22.1)+box([-49, 70, 19.9], [-44, 78, 22.1])-pin((-46, 78), 10, 30, 2.2)
    second = up(joined([bar((-20, 44), (-24, 62), 6), disc((-24, 62), 8)])-disc((-24, 62), 3), 5, 7.2)
    third = shape([(28, 40), (38, 40), (40, 62), (30, 66)], 3).extrude(2.2).transform(np.array([[0, 0, 1, -34], [0, 1, 0, 0], [1, 0, 0, 0]], float))
    yellow += [lever, second]
    zinc.append(third)
    roller_ = turned([(0, 9), (2, 9), (4, 6.4), (9, 6.4), (11, 9), (13, 9)], [-31.6, 60, 33], [1, 0, 0], 36)-cylinder([-40, 60, 33], [-10, 60, 33], 4, n=20)
    clip = rbox([-51, 74, 14.4], [-40, 83, 27.6], 2, 2)-pin((-46, 78), 10, 30, 2)
    clip2 = rbox([-30, 56, 1], [-18, 68, 11], 2.4, 2)-pin((-24, 62), -5, 15, 2.4)
    white = [roller_, clip, clip2]
    if rear:
        # Capacul alb al pârghiilor: coamă rotunjită cu fantă îngustă și un perete lateral evazat.
        profile = [(-62, 34), (-63, 58), (-56, 74), (-40, 79), (-26, 77), (-15, 70), (-11, 60)]
        roof = band(profile, .9, 4, 30)
        flank = up(shape([*profile, (-16, 50), (-40, 40)], 1), 30, 31.8)
        flare = hull([(-62, v, w) for v, w in ((36, 31), (60, 31), (26, 42), (52, 40))]+[(-60.4, v, w) for v, w in ((36, 31), (60, 31), (26, 42), (52, 40))])
        white.append(roof+flank+flare-box([-38, 70, 9], [-20, 90, 16]))
        yellow.append(up(bar((-52, 16), (-58, 44), 6), 38, 40.2)+dome([-52, 16, 40], [0, 0, 1], 5.5, 1.6))
    return {GALV: zinc, BLACKPL: black, STEEL: steel, YELLOW: yellow, AGED: white}


def striker():
    """Ochiul de închidere: talpă cu două urechi, limbă îndoită în U cu fereastră pătrată, capace de plastic. Limba iese spre +w din talpă."""
    ears = shape([(-9, -29), (9, -29), (13, -13), (13, 13), (9, 29), (-9, 29), (-13, 13), (-13, -13)], 2.4)-joined([disc((0, v), 3.6, 24) for v in (-20.5, 20.5)])
    foot = up(ears, 1.4, 4.4)
    for v in (-20.5, 20.5):
        foot -= cylinder([0, v, 1], [0, v, 4.6], 3.6, 6.6, 28)
    shim = up(shape([(-11, -32), (11, -32), (15, -14), (15, 14), (11, 32), (-11, 32), (-15, 14), (-15, -14)], 2.4)-joined([bar((-1, v), (1, v), 3.8) for v in (-20.5, 20.5)])-bar((0, -2.4), (0, 2.4), 1.2), 0, 1.3)
    side = shape([(-13, 4), (13, 4), (10, 33), (-10, 33)], 1.5)
    window = shape([(-6, 14), (6, 13), (6, 27), (-6, 27)], 1.2)
    tongue = lambda c, v0, v1: c.extrude(v1-v0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, v0], [0, 1, 0, 0]], float))
    loop = tongue(side-window, -6.6, 6.6)-tongue(shape([(-20, 0), (20, 0), (20, 32.6), (-20, 30.8)]), -4.3, 4.3)
    caps = [tongue(shape([(-14, 5), (-8, 5), (-7.6, 30), (-11, 30)], 1), -4.2, 4.2), tongue(shape([(14, 5), (8, 5), (7.6, 30), (11, 30)], 1), -4.2, 4.2)]
    screws = [turned([(0, 3), (0.01, 3.2), (3, 6.2), (3.1, 6)], [0, v, 1.4], [0, 0, 1], 24)-union([hull([[a*k*4, v+b*k*4, h] for k in (-1, 1) for h in (3, 6)]+[[a*k*4+b*.6, v+b*k*4+a*.6, h] for k in (-1, 1) for h in (3, 6)]) for a, b in ((1, 0), (0, 1))]) for v in (-20.5, 20.5)]
    return {GALV: [foot+loop, shim], BLACKPL: caps, YELLOW: screws}


def lock_cover(depth=30):
    """33616: capac negru în formă de C în jurul gurii broaștei, cu un șurub. Contur (w, v) pe fața de capăt."""
    outer = shape([(-1, -36), (46, -36), (46, 36), (-1, 36)], 14)
    inner = shape([(-20, -15), (depth, -15), (depth, 15), (-20, 15)], 2.5)
    c = outer-inner-shape([(-30, -40), (-1, -40), (-1, 40), (-30, 40)])
    s = union([end_plate(c.offset(-k, JoinType.Round, 2, 16), 3.6, h) for k, h in ((0, 6.6), (.5, 7.8), (1.2, 8.7), (2.2, 9.3))])
    s = s-cylinder([0, -24, 22], [10, -24, 22], 2.4, n=20)-cylinder([5, -24, 22], [10, -24, 22], 5, n=28)
    return s, [screw([5, -24, 22], [1, 0, 0], 4.4, 1.8, 8, 2)]


PLACES = {True: (np.array([166.5, 675., 783.]), 0.), False: (np.array([1068.2, 723., 782.]), -58.4)}
EYES = {False: (np.array([1069., 721.7, 775.5]), -58.4)}          # ochiul din față stă înclinat pe montantul B: post.tilted


def set_down(s, at, turn):
    return s.rotate([0, 0, turn]).translate(at)


def world(p, front):
    at, turn = PLACES[front]
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    return np.array([p[0]*c-p[1]*s, p[0]*s+p[1]*c, p[2]])+at


def clip_on(p, d, r=5.):
    """Clemă de plastic care ține tija de tablă."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    return cylinder(p-d*7, p+d*7, r, n=24)-cylinder(p-d*8, p+d*8, 2.3, n=16)+cylinder(p-d*2, p+d*2, r+2, n=24)


def rods(front):
    if front:
        a, b = world((-24, 62, 6), True), world((-46, 78, 21), True)
        lever = [[*b[:2], b[2]-10], b, [b[0]-22, b[1]-3, 806], [50, 712, 806.5], [-440, 704, 806.5], [-492, 742, 794], [-512, 774, 774], [-518, 786, 768]]
        knob = [[a[0], a[1], a[2]-7], a+[0, 0, 7], a+[0, 10, 6], [112, 772, 784], [110, 806, 773], [110, 833, 768], [110, 846, 744], [110, 858, 736]]
        return ({STEEL: [pipe(knob, 2.1, 7)], BLACKPL: [rbox([a[0]-5, a[1]-5, a[2]+5], [a[0]+5, a[1]+8, a[2]+11], 2, 2)]},
                {STEEL: [pipe(lever, 2.1, 14)], BLACKPL: [clip_on([-330, 704, 806.5], [1, 0, 0]), clip_on([-60, 704, 806.5], [1, 0, 0])]})
    a, b = world((-24, 62, 6), False), world((-46, 78, 21), False)
    crank = np.array([371., 716., 792.])
    knob = [[*(crank+[-9, 0, -5])], [*(crank+[-9, 0, 6])], [366, 742, 794], [370, 800, 775], [371, 833, 768], [371, 846, 744], [371, 858, 736]]
    long = [[*(crank+[4, -13, -5])], [*(crank+[4, -13, 11])], [395, 700, 806], [900, 706, 808], [a[0]-46, a[1]-22, 806], [a[0]-4, a[1]-1, a[2]+9], a, a-[0, 0, 7]]
    lever = [b-[0, 0, 8], b, [b[0]-34, b[1]-24, 803], [880, 722, 803], [560, 722, 806], [500, 726, 806], [486, 752, 790], [481, 774, 774], [476, 786, 768]]
    arm = up(joined([bar(crank[:2], crank[:2]+[-9, 0], 6), bar(crank[:2], crank[:2]+[4, -13], 6)])-disc(crank[:2], 3), 790, 793)
    base = rbox([356, 700, 780], [388, 732, 786], 4, 2)+pin(crank[:2], 780, 796, 3)+dome([*crank[:2], 795.5], [0, 0, 1], 5, 1.6)
    return ({STEEL: [pipe(knob, 2.1, 8), pipe(long, 2.1, 12)], BLACKPL: [arm, base, clip_on([620, 702.7, 806.9], [1, .01, 0]), clip_on([800, 704.8, 807.6], [1, .01, 0])]},
            {STEEL: [pipe(lever, 2.1, 14)], BLACKPL: [clip_on([700, 722, 803], [1, 0, 0]), clip_on([850, 722, 803], [1, 0, 0])]})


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
    cap, cap_screw = lock_cover(34 if front else 30)
    if front:                                              # teșit pe partea dinspre ochiul înclinat
        cap -= hull([(2.2, v, -4) for v in (-33, 33)]+[(12, v, -4) for v in (-33, 33)]+[(12, v, 11.4) for v in (-33, 33)]+[(2.2, v, 1.6) for v in (-33, 33)])
    cover = {MATTE_BLACK: [set_down(cap, at, turn)], YELLOW: [set_down(s, at, turn) for s in cap_screw]}
    eye = {m: [post.tilted(s) if front else set_down(s, *EYES[front]) for s in g] for m, g in striker().items()}
    knob, handle = rods(front)
    if not front:                                          # pe spate, capacul nu are poziție proprie
        body = merge_groups(body, cover)
    return dict(hinges={PAINT: paint, STEEL: steel}, bolts={YELLOW: bolts}, strap=group, fix=fix, lock=body, cover=cover, knob=knob, handle=handle, eye=eye)


MATTE_BLACK = 125
