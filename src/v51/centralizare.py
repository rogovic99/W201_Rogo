"""Închiderea centralizată pneumatică: pompa în cutia ei de spumă, elementele, capacele, furtunurile și cablajul.

Planșele EPC 80/045 și 82/585 dau piesele, numărul lor, traseele și lungimile furtunurilor. Formele vin din fotografiile pieselor
demontate (classicmercedesparts.co.uk): pompa 30623, elementul din față 25313, cel din spate 25314, capacele 42772 și 36637, capacul din
portbagaj 53932, distribuitoarele 54179, suportul lor 33694, spuma 41960 (de W202, aceeași construcție). Elementul din portbagaj urmează
21568 (W126, aceeași familie), iar cel de la clapeta rezervorului urmează desenul din planșă, cu tija din 43680 (C126).
Scara fotografiilor vine din niplul de Ø5 mm și din tija M6; toate cotele sunt estimate. Pozițiile vin din găurile tablelor interioare,
din pârghiile broaștelor și din tijele butoanelor.
"""
import numpy as np
from kit import *
from kit import A, at, channel, curve, frame, pipe, unit
from bay import letters, rbox, turned

NYLON, NIPPLE, BLACKP, SATINP, BOOT, BRASSY, FOAM, SPECK, HOSE, WIRE, CONTACT, YEL, RED_ = 48, 250, 4, 185, 14, 200, 222, 111, 202, 102, 117, 16, 27
RIGHT = {1416: 1415, 1418: 1417, 1420: 1419}


_box = box


def box(a, b):
    """Cutie între două colțuri, în orice ordine."""
    return _box(np.minimum(a, b).tolist(), np.maximum(a, b).tolist())


def outline(points):
    """Contur plin, în orice sens ar fi date punctele."""
    q = np.asarray(points, float)
    x, y = q.T
    return CrossSection([q[::-1] if (x*np.roll(y, -1)-y*np.roll(x, -1)).sum() < 0 else q])


def place(groups, M):
    return {m: [s.transform(M) for s in items] for m, items in groups.items()}


def add(*many):
    out = {}
    for g in many:
        for m, items in g.items():
            out.setdefault(m, []).extend(items)
    return out


def drum(points, axis='y', n=40, x=0., z=0.):
    """Corp de rotație în jurul axei elementului: perechi (y, rază)."""
    return turned(points, (x, 0, z), (0, 1, 0), n)


def eye(p, r=6., wire=2., stretch=1.25):
    """Ochiul tijei, în planul x, y."""
    t = np.linspace(0, 2*np.pi, 29)
    return pipe(np.c_[p[0]+r*np.cos(t), p[1]+r*stretch*np.sin(t), np.full(29, p[2])], wire, 12)


def tube(a, b, r, hole=0., n=24):
    s = cylinder(a, b, r, n=n)
    if hole:
        d = unit(np.subtract(b, a))*.6
        s -= cylinder(np.asarray(a, float)-d, np.asarray(b, float)+d, hole, n=16)
    return s


# ---------------------------------------------------------------- pompa
def pump():
    """u de-a lungul cutiei (0–170), v pe lățime (0–84), h în sus."""
    body = rbox((0, 0, 4), (170, 84, 68), 8, 2)
    body -= rbox((132, 50, 12), (190, 100, 90), 7, 2)                                   # colțul decupat al conectorului
    cup = rbox((-2.5, -2.5, 0), (172.5, 86.5, 9), 9, 2)                                 # capacul de jos, cu buză
    for a, b in (((8, 8), (162, 76)), ((162, 8), (8, 76)), ((85, 4), (85, 80)), ((4, 42), (166, 42))):
        cup += at(band([a, b], 1.6, 0, 2.2), (0, 0, -2), (1, 0, 0), (0, 1, 0))
    dome = turned([(60, 34), (68, 33.6), (124, 32), (131, 30), (136, 25.5), (138, 19)], (37, 42, 0), (0, 0, 1), 72)
    boss = Manifold.batch_hull([cylinder((x, y, 60), (x, y, 86), r+1.5, r, 32) for x, y, r in ((46, 34, 9), (46, 72, 9), (80, 40, 8), (80, 66, 10))])
    nipple = turned([(84, 5.5), (89, 5), (90, 3.6), (110, 3.2), (112, 2.4)], (79, 62, 0), (0, 0, 1), 24)-cylinder((79, 62, 95), (79, 62, 114), 1.5, n=16)
    case = body+boss
    posts = []
    for x, y in ((8, 8), (76, 8), (8, 76), (76, 76)):
        case -= cylinder((x, y, 54), (x, y, 90), 10.5, n=36)
        posts += [turned([(52, 5.6), (61, 5.6), (65, 4.4), (66.5, 2)], (x, y, 0), (0, 0, 1), 24)]
    case -= box((110, -4, 58), (114.5, 1.4, 65))
    for x in (40, 84, 128):
        cup -= box((x-4, -4, 5), (x+4, -1.2, 11))
    clip = box((27, 84, 30), (49, 88, 108))-box((33.5, 83, 88), (42.5, 90, 109))+box((27, 81, 74), (49, 84.5, 80))
    clip += box((25, 84, 2), (47, 88, 24))+box((112, 84, 2), (131, 88, 22))
    socket = turned([(8, 12), (40, 12)], (152, 66, 0), (0, 0, 1), 40)-turned([(16, 9.8), (42, 9.8)], (152, 66, 0), (0, 0, 1), 40)
    socket += box((149, 53, 22), (155, 57, 36))+box((160, 76, 30), (166, 81, 36))
    lid = at(rounded_plate(24, 15, 6, 2.2), (170, 86, 44), (.86, .5, .1), (-.5, .86, 0))+box((158, 74, 38), (166, 82, 44))
    pins = [cylinder((152+6*np.cos(a), 66+6*np.sin(a), 14), (152+6*np.cos(a), 66+6*np.sin(a), 32), 1.3, n=12) for a in (.5, 2.6, 4.7)]
    text = [at(letters('MERCEDES-BENZ', np.eye(3, 4), 6.2, .5), (99, 25, 68), (1, 0, 0), (0, 1, 0)),
            at(letters('124 800 21 48', np.eye(3, 4), 5.2, .5), (103, 12, 68), (1, 0, 0), (0, 1, 0)),
            at(letters('HELLA', np.eye(3, 4), 5.4, .5), (105, 53.5, 68), (1, 0, 0), (0, 1, 0))]
    t = np.linspace(0, 2*np.pi, 41)
    text.append(at(band(np.c_[115.5+15.5*np.cos(t), 56+6.6*np.sin(t)], .45, -.5, .5), (0, 0, 68), (1, 0, 0), (0, 1, 0)))
    panel = rounded_plate(62, 30, 4, 1.).translate([92+31, 6+15, 67.9])-rounded_plate(60.6, 28.6, 3.4, 3).translate([92+31, 6+15, 67])
    return {SATINP: [case+dome+cup, clip, socket, lid, nipple, *posts], BLACKP: [union(text), panel], CONTACT: pins}


def rounded_plate(w, h, r, t):
    return CrossSection.square([w-2*r, h-2*r], True).offset(r, JoinType.Round, 2, 32).extrude(t)


# Pompa stă culcată, cu cupola spre față; cutia ei stă pe mocheta podelei, în golul din dreapta de sub banchetă.
CASE = np.array([[634, 208, -578], [800, 334, -366]], float)
PUMP = frame((787., 219., -557.), (0, 0, 1), (0, 1, 0))                                 # u spre stânga, v în sus, h spre față
PUMP_PORT = PUMP@np.array([79, 62, 112, 1.])
PUMP_PLUG = PUMP@np.array([152, 66, 41, 1.])


def foam():
    lo, hi = CASE
    mid = lo[1]+72
    outer = rbox(lo, hi, 13, 1)
    room = box((792, 214, -564), (715, 309, -380))+box((723, 222, -560), (645, 302, -482))   # baza și cupola
    room += box((726, 270, -492), (645, 294, -464))+box((751, 268, -424), (672, 308, -380))   # niplul și conectorul
    shell = outer-room
    shell -= cylinder((lo[0]-5, 281, -478), (700, 281, -478), 5.4, n=24)                # ieșirea furtunului
    shell -= cylinder((lo[0]-5, 285, -405), (700, 285, -405), 5, n=24)                  # ieșirea cablajului
    low = shell ^ box(lo-20, (hi[0]+20, mid-.4, hi[2]+20))
    top = shell ^ box((lo[0]-20, mid+.4, lo[2]-20), hi+20)
    lip = lambda e, y0, y1: rbox((lo[0]+7-e, y0, lo[2]+7-e), (hi[0]-7+e, y1, hi[2]-7+e), 8, 1)
    ring = lambda e, y0, y1: lip(e, y0, y1)-rbox((lo[0]+9.5, y0-1, lo[2]+9.5), (hi[0]-9.5, y1+1, hi[2]-9.5), 6, 1)
    top -= ring(.5, mid-1, mid+4)
    low += ring(0, mid-4, mid+3.4)-room
    hinge = box((hi[0]-60, mid-2, hi[2]-1), (lo[0]+60, mid+2, hi[2]+1.2))               # cele două tăvi sunt legate printr-o fâșie
    rng = np.random.default_rng(51)
    specks = []
    for axis, side, n in ((1, 1, 150), (0, 0, 90), (2, 0, 70), (0, 1, 60), (2, 1, 60)):  # grăuntele negru al spumei, la suprafață
        a, b = [k for k in range(3) if k != axis]
        for _ in range(n):
            p = np.zeros(3)
            p[a], p[b] = rng.uniform(lo[a]+15, hi[a]-15), rng.uniform(lo[b]+12, hi[b]-12)
            p[axis] = (hi if side else lo)[axis]
            if axis != 1 and abs(p[1]-mid) < 3:
                continue
            k = rng.integers(4, 7)
            w = np.sort(rng.uniform(0, 2*np.pi, k)) if k > 9 else np.arange(k)*2*np.pi/k
            r = rng.uniform(.7, 2.2)*rng.uniform(.6, 1.2, k)
            q = np.repeat(p[None], 2*k, 0)
            q[:, a] += np.tile(r*np.cos(w), 2)
            q[:, b] += np.tile(r*np.sin(w), 2)
            q[:, axis] += np.repeat([-.5, .12], k)*(1 if side else -1)
            specks.append(hull(q))
    return {FOAM: [low, top, hinge], SPECK: specks}


# ---------------------------------------------------------------- elementele
def body(width=39., neck=66., shoulder=44.):
    """Corpul de poliamidă: jumătatea de jos, rama cu cleme, jumătatea de sus cu gâtul rotund. Fața de prindere la z = 0, grosime 42."""
    k = shoulder/44
    s = rbox((-width+3, 2, 6), (width-3, 19*k, 36), 7, 1)
    s += rbox((-width, 17*k, 3.5), (width, 25*k, 38.5), 9, 1)
    top = [rbox((-width+2, 24*k, 6), (width-2, 28*k, 36), 7, 1), rbox((-width+8, shoulder-4, 8), (width-8, shoulder, 34), 6, 1)]
    s += Manifold.batch_hull(top)
    s += turned([(shoulder-8, 18), (shoulder, 15.5), (neck-9, 14), (neck, 14)], (0, 0, 21), (0, 1, 0), 48)
    for x in (-24, 0, 24):
        s -= box((x-5, 19*k, 37.6), (x+5, 22*k, 40))+box((x-5, 19*k, 2), (x+5, 22*k, 4.4))
    for x in (6-width, width-6):
        for y in (7*k, 40*k):
            s += cylinder((x, y, 0), (x, y, 42), 5.6, n=28)
            s += hull([[x*.8, y+d, z] for d in (-3, 3) for z in (9, 33)]+[[x, y+d, z] for d in (-2, 2) for z in (3, 39)])
            s -= cylinder((x, y, -1), (x, y, 43), 2.3, n=18)
    return s+cylinder((0, 32*k, 34), (0, 32*k, 41), 3.8, n=20)-cylinder((0, 32*k, 38), (0, 32*k, 42), 1.6, n=14)


def nipple(side, y, z=12.):
    return turned([(-3, 4), (1.5, 4), (2, 2.6), (12.5, 2.5), (14, 1.9)], (side*38, y, z), (side, 0, 0), 20)-cylinder((side*46, y, z), (side*54, y, z), 1.2, n=12)


def threaded(y0, y1, r=2.9, pitch=1.):
    n = int((y1-y0)/pitch)
    p = [(y0-3, r*.8)]
    for i in range(n):
        p += [(y0+i*pitch, r*.84), (y0+(i+.5)*pitch, r)]
    return drum(p+[(y1, r*.84)], n=16, z=21)


def plug(c, axis, r=12., length=16.):
    """Soclul rotund cu trei știfturi."""
    c, d = np.asarray(c, float), unit(axis)
    s = turned([(-6, r), (length, r)], c, d, 40)-turned([(2, r-2), (length+1, r-2)], c, d, 40)
    u = np.cross(d, (0, 1, 0))
    w = np.cross(d, u)
    return s, [cylinder(c+(u*np.cos(a)+w*np.sin(a))*5.4+d*1, c+(u*np.cos(a)+w*np.sin(a))*5.4+d*(length-3), 1.2, n=10) for a in (.52, 2.62, 4.71)]


def front():
    """Element 25313: soclu electric pe o parte, burduf scurt cu trei inele, tijă M6 cu ochi la 146 mm."""
    shell = body()+hull([[x, y, z] for x, y in ((8, 38), (33, 38), (34, 46), (12, 62)) for z in (18, 24)])
    socket, pins = plug((-34, 54, 21), (-1, 0, 0))
    shell += cylinder((-24, 54, 21), (-36, 54, 21), 11, n=36)+socket
    lid = rounded_plate(21, 24, 8, 2.2).transform(frame((-55, 34, 21), (0, 0, 1), (0, 1, 0)))+box((-56, 43, 17), (-49, 46.5, 25))
    boot = drum([(63, 14.6), (76, 14.6), (77.2, 13.4)], z=21)+drum([(76, 12.2), (82, 11.6), (82.4, 10.4), (90, 9.2)], z=21)
    boot += drum([(88.6, 16.5), (89.2, 16.8), (90, 9)], z=21)
    boot += drum([(89, 8.4), (91, 8.4), (92.2, 9.8), (93.6, 9.8), (94.8, 8), (96, 9.8), (97.4, 9.8), (98.6, 8), (99.8, 9.6), (101, 9.4), (102.4, 6.5), (103, 3.4)], z=21)
    rod = [threaded(101, 116), drum([(114, 2.5), (139.5, 2.5)], n=18, z=21), eye((0, 146, 21), 5., 2.1)]
    return {NYLON: [shell, lid], BOOT: [boot], BRASSY: rod, CONTACT: pins, NIPPLE: [nipple(-1, 13)]}


def rear():
    """Element 25314: fără soclu, manșon lung cu talie și ochiul mic la 187 mm."""
    boot = drum([(47, 14.6), (61, 14.6), (62, 13)], z=21)+drum([(60, 12.4), (70, 9.4), (72, 8.6), (84, 7.8)], z=21)+drum([(82.6, 15.4), (83.4, 15.6), (84.2, 7.6)], z=21)
    boot += drum([(83, 7.4), (92, 6.8), (99, 7.2), (104, 9.2), (105.4, 9.2)], z=21)+drum([(104, 5.4), (113, 4.6)], z=21)
    rod = [threaded(108, 121), drum([(118, 2.4), (182, 2.4)], n=18, z=21), eye((0, 187, 21), 3.9, 1.8, 1.1)]
    return {NYLON: [body(neck=51., shoulder=40.)], BOOT: [boot], BRASSY: rod, NIPPLE: [nipple(1, 15, 14)]}


def tapping(p, d, thin=False):
    """Șurub 44, autofiletant, cu cap hexagonal cu guler; capul este subțire, sub panoul ușii."""
    p, d = np.asarray(p, float), unit(d)
    s = cylinder(p, p+d*1.1, 6.2, 5.6, 28)+nut(p+d*.8, p+d*(2.3 if thin else 3.6), 8)
    return s+cylinder(p-d*15, p+d*.3, 1.7, n=12)+union([cylinder(p-d*(2+i*1.6), p-d*(2.8+i*1.6), 2.2, 1.7, 12) for i in range(7)])


REAR_Z = 762.2
REAR_SHEET = ((359, 757.7), (425, 755.7))
# Fața elementelor calcă pe tabla interioară; sus, găurile ei sunt la aceeași distanță ca bosajele (66 mm).
FRONT_AT, REAR_AT = A(99, 570, 758.4), A(392, 505, REAR_Z)
FRONT_M, REAR_M = np.c_[np.eye(3), FRONT_AT], np.c_[np.eye(3), REAR_AT]


def front_left():
    g = place(front(), FRONT_M)
    e = FRONT_AT+(0, 146, 21)
    # tija scurtă 14: prin ochi, apoi în unghi drept până la ochiul de jos al tijei butonului
    link = pipe(curve([(99, 716, 788), (99, 716, 768), (112, 720, 764), (126, 727, 763), (132, 733.5, 762.5)], 1.5, 5), 1.9, 14)
    clip = cylinder(e+(0, 0, 3), e+(0, 0, 8), 5.4, n=20)+cylinder(e-(0, 0, 8), e-(0, 0, 3), 4.6, n=20)
    screws = [tapping((66, 610, 751.7), (0, 0, -1), True), tapping((132, 610, 751.7), (0, 0, -1), True)]
    sleeves = [cylinder((x, 610, 752.9), (x, 610, 759), 5.2, n=24) for x in (66, 132)]
    return add(g, {BRASSY: [link], NYLON: [clip, *sleeves], YEL: screws})


def rear_left():
    g = place(rear(), REAR_M)
    e = REAR_AT+(0, 187, 21)
    # tija 38: din ochiul elementului la pârghia de sub buton
    link = pipe(curve([(392, 692, 795), (392, 692, 783), (387, 699, 780), (384, 708, 779.4)], 1.5, 5), 1.9, 14)
    clip = cylinder(e+(0, 0, 2.4), e+(0, 0, 7), 4.8, n=20)
    k = 40/44
    lift = [cylinder((x, 505+40*k, z+.1), (x, 505+40*k, REAR_Z+.6), 5.2, n=24) for x, z in REAR_SHEET]
    screws = [tapping((x, 505+40*k, z-1.3), (0, 0, -1)) for x, z in REAR_SHEET]
    return add(g, {BRASSY: [link], NYLON: [clip, *lift], YEL: screws})


def rear_cover():
    """Capacul 201 805 05 90: cutie de 85 mm cu colțurile de jos teșite și gât de 75 mm, deschis spre tabla interioară."""
    def section(e):
        return CrossSection([[(-42.5+e, -5+14), (-28+e*.6, -6+e), (28-e*.6, -6+e), (42.5-e, -5+14), (42.5-e, 60-e), (-42.5+e, 60-e)]])

    def solid(e):
        z1 = 47.4-e
        s = Manifold.batch_hull([section(e).extrude(.1).translate([0, 0, -8]), section(e).extrude(.1).translate([0, 0, z1-7]), section(e+5).extrude(.1).translate([0, 0, z1-.1])])
        neck = [(56-e*2, 21-e, z1-5), (64, 19-e, z1-7), (118, 13.5-e, z1-13), (134-e, 12-e, z1-14)]
        rings = [[(x, y, z) for x, z in ((-w, 4), (w, 4), (w, top-5), (w-5, top), (-w+5, top), (-w, top-5))] for y, w, top in neck]
        return s+hull(np.vstack(rings[:2]))+hull(np.vstack(rings[1:3]))+hull(np.vstack(rings[2:]))
    s = solid(0)-solid(1.8)-box((-60, -20, -20), (60, 70, .4)).translate([0, 0, 0])-box((-30, 60, -20), (30, 128, 5.6))
    s += turned([(131, 7), (140, 6), (141, 5)], (0, 0, 21), (0, 1, 0), 28)
    s -= cylinder((0, 125, 21), (0, 145, 21), 3.4, n=20)
    s -= cylinder((42, 15, 14), (30, 15, 14), 6.5, n=24)+box((30, 8.5, -1), (45, 21.5, 14))       # ieșirea furtunului
    s -= box((-4, -8, 30), (4, -2, 46))                                                           # fanta de jos
    boss = cylinder((0, -10, .6), (0, -10, 14), 5.4, n=24)+box((-5.4, -10, .6), (5.4, -4.6, 14))-cylinder((0, -10, -1), (0, -10, 15), 2.6, n=16)
    clips = [box((x-5, 58, .6), (x+5, 61.8, 9))+box((x-5, 61, -3), (x+5, 64, 2)) for x in (-32, 32)]
    M = np.c_[np.eye(3), REAR_AT+(0, 0, -.4)]
    return place({SATINP: [s, boss, *clips], YEL: [tapping((0, -10, 14), (0, 0, 1))]}, M)


# ---------------------------------------------------------------- portbagajul
# Capacul și elementul stau pe fața dinspre portbagaj a capacului, în dreapta broaștei, cu gura spre ea.
TILT = unit((19.4, 45, 0))
IN = np.cross(TILT, (0, 0, 1))*(-1 if np.cross(TILT, (0, 0, 1))[0] > 0 else 1)
BOOT_AT = A(2098.6, 822.3, 0)
BOOT_M = np.c_[(0, 0, -1), TILT, np.cross((0, 0, -1), TILT), BOOT_AT]                   # s spre dreapta mașinii, a în sus pe tablă, n spre portbagaj
if BOOT_M[:, 2]@IN < 0:
    BOOT_M[:, 2] *= -1


def boot_put(groups):
    """Reperul (s, a, n) este orientat invers, deci corpurile se oglindesc înainte."""
    if np.linalg.det(BOOT_M[:, :3]) > 0:
        return place(groups, BOOT_M)
    F = BOOT_M.copy()
    return {m: [s.transform(F) for s in items] for m, items in groups.items()}


def boot_element():
    """Corpul din familia 21568, negru, cu tija spre broască. Local: axa elementului este −s, deci capătul cu tijă privește broasca."""
    shell = body(36.6, neck=60., shoulder=42.)
    boot = drum([(57, 14.2), (68, 14.2), (69, 12.6)], z=21)+drum([(67, 8.4), (75, 7.4), (79, 9.2), (80.5, 9.2)], z=21)
    rod = [threaded(77, 86), drum([(83, 2.4), (99, 2.4)], n=18, z=21), eye((0, 103, 21), 3.9, 1.8, 1.1)]
    turn = np.array([[0, -1, 0, 131], [1, 0, 0, 0], [0, 0, 1, 2.6]], float)              # y local → −s, x local → a
    g = place({BLACKP: [shell], BOOT: [boot], BRASSY: rod, NIPPLE: [nipple(-1, 13)]}, turn)
    # tija 29 cu clema ei: de la ochi la urechea galbenă din dreapta broaștei
    link = pipe(curve([(28, 0, 32), (28, 0, 18), (25.5, -4, 12), (25, -8, 10.5)], 1.5, 4), 1.8, 14)
    clip = cylinder((28, 0, 27.4), (28, 0, 32.5), 5, n=20)
    screws = [tapping((131-y, 30.6, -2.6), (0, 0, -1)) for y in (7*42/44, 40*42/44)]
    lift = [cylinder((131-y, 30.6, 1.5), (131-y, 30.6, 4), 5.4, n=24) for y in (7*42/44, 40*42/44)]
    return boot_put(add(g, {BRASSY: [link], NYLON: [clip], BLACKP: lift, YEL: screws}))


def boot_cover():
    """Capacul 201 805 01 41, 343 mm: cutia elementului, cupola, canalul furtunului și placa lată de deasupra lui."""
    def solid(e):
        ring = lambda s, a0, a1, top, c=9: [(s, a, n) for a, n in ((a0+e, -6), (a1-e, -6), (a1-e, top-e-c), (a1-e-c, top-e), (a0+e+c, top-e), (a0+e, top-e-c))]
        s0 = 47.
        boxy = hull(np.vstack([ring(s0-(2 if e else 0), -40, 40, 50), ring(s0+86, -40, 40, 50)]))
        boxy += hull(np.vstack([ring(s0+86-e, -40, 40, 50), ring(s0+103-e, -36, 26, 37)]))
        mid = hull(np.vstack([ring(s0+101-e, -36, 26, 37, 7), ring(s0+118, -34, 4, 30, 7)]))
        tail = hull(np.vstack([ring(s0+108-e, -34, 0, 30, 7), ring(s0+250, -32, 0, 27, 7)]))+hull(np.vstack([ring(s0+250-e, -32, 0, 27, 7), ring(s0+343+(2 if e else 0), -24, 0, 25, 7)]))
        dome = turned([(-6, 37-e), (12, 37-e), (24-e*.4, 33-e), (31-e, 25-e), (34-e, 14)], (s0+113, 4, 0), (0, 0, 1), 64)
        return boxy+mid+tail+dome
    s = solid(0)-solid(1.9)-box((0, -90, -30), (500, 90, .5))
    s -= box((108, -50, -8), (186, -24, 19))                                              # decupajul furtunului
    s -= cylinder((47, 40, -5), (47, 40, 60), 15, n=40)                                   # scobitura de lângă șurubul broaștei
    plate_ = CrossSection([[(47+130, -1.9), (47+343, -1.9), (47+333, 44), (47+118, 40)]]).extrude(1.9).translate([0, 0, .5])-turned([(-6, 35.4), (12, 35.4)], (47+113, 4, 0), (0, 0, 1), 64)
    ear = cylinder((56, 47, .5), (56, 47, 9), 6.6, n=28)+box((44, 44, .5), (80, 47.5, 9))+box((56, 40, .5), (80, 53.5, 3))
    ear = ear-cylinder((56, 47, -1), (56, 47, 10), 2.8, n=16)-cylinder((47, 40, -5), (47, 40, 60), 15, n=40)
    fingers = box((47+285, -29, 9), (47+352, -27, 17))+box((47+335, -3, 4), (47+350, 1.5, 18))+box((47+300, -34, 10), (47+330, -31, 16))
    text = at(letters('201 805 01 41', np.eye(3, 4), 6, .4), (47+262, -20, 26.7), (-1, 0, 0), (0, -1, 0))
    return boot_put({SATINP: [s, plate_, ear, fingers], BLACKP: [text], YEL: [tapping((56, 47, 9), (0, 0, 1))]})


# ---------------------------------------------------------------- clapeta rezervorului
FLAP_AT = A(1622, 820, -702)


def flap():
    """Corp rotund, nervurat (planșa 80/045, reperul 32); știftul 41 se întoarce pe deasupra lui și intră în spatele limbii clapetei."""
    c = FLAP_AT
    core = turned([(0, 21), (2, 25), (14, 25), (14.5, 27), (19.5, 27), (20, 25), (32, 24), (36, 19), (40, 12), (47, 11), (48, 9)], c, (1, 0, 0), 56)
    ribs = [box((3, 24, -2), (31, 26.6, 2)).rotate([a, 0, 0]).translate(c.tolist()) for a in range(0, 360, 45)]
    ring = turned([(38, 13.6), (46, 13.6)], c, (1, 0, 0), 40)
    port = turned([(0, 4), (16, 2.6), (17.5, 2)], c+(8, -22, 0), (0, -1, 0), 20)
    rod = pipe(curve([(1662, 822, -704), (1686, 822, -704), (1690, 830, -712), (1690, 840, -722), (1682, 844, -727.5), (1650, 844, -731.9), (1549, 844, -745.7)], 2, 7), 2.5, 18)
    tip = turned([(0, 3.4), (10, 3.4)], (1671, 821.4, -703.6), (1, 0, 0), 6)
    sleeve = turned([(-7, 4.6), (-5, 6), (0, 6), (.5, 9), (2.5, 9), (3, 5.6), (11, 5.2)], (1562, 844, -743.9), (1, 0, .1366), 32)-cylinder((1540, 844, -746.9), (1590, 844, -740.1), 2.9, n=20)
    # suport de tablă galbenă cu două șuruburi, ca la 43680; prinderea de aripă este estimată
    M = CrossSection.square([58, 34], True).offset(3, JoinType.Round, 2, 24)
    plate_ = (M-disc((0, 0), 12)).extrude(2).transform(frame(c+(48.4, 0, 0), (0, 1, 0), (0, 0, -1)))
    foot = box((1670, 790, -724), (1672.4, 797, -690))+box((1670, 788, -724), (1700, 790.4, -690))
    screws = [tapping(c+(50.6, y, 0), (1, 0, 0)) for y in (-23, 23)]
    return {BLACKP: [core, *ribs, port], RED_: [ring], BRASSY: [rod, tip], BOOT: [sleeve], YEL: [plate_, foot, *screws]}


# ---------------------------------------------------------------- distribuitoarele
def star(p, dirs, plane, r=3.4, length=24):
    """54179: brațe cu nervuri și butuc cu gheruțe, în planul cu normala dată."""
    p, w = np.asarray(p, float), unit(plane)
    s = cylinder(p-w*4, p+w*4, 5.6, n=24)
    for d in dirs:
        d = unit(d)
        s += turned([(0, r+.4), (length, r-.2)]+[], p, d, 20)
        for h in (9, 15):
            s += turned([(h, r-.2), (h+.8, r+.9), (h+1.6, r-.2)], p, d, 20)
        s -= cylinder(p+d*(length-7), p+d*(length+1), 1.6, n=12)
    u = unit(np.cross(w, dirs[0]))
    v = np.cross(w, u)
    for a in np.arange(0, 360, 45)+22:
        e = u*np.cos(np.radians(a))+v*np.sin(np.radians(a))
        s += hull([p+e*q+np.cross(w, e)*t*.8+w*z for q in (4, 9.5) for t in (-1, 1) for z in (-.8, .8)])
    return s


DIST_R, DIST_L, DIST_F = A(640, 224, -654), A(640, 224, 654), A(1330, 676, -676)
TEE = A(612, 281, -478)


def distributors():
    tee = star(TEE, [(1, 0, 0), (0, 0, -1), (0, -1, 0)], (0, 0, 1), length=20)
    right = star(DIST_R, [(0, 0, 1), (-1, 0, -.5), (-1, 0, .35), (.3, 0, -1)], (0, 1, 0), length=20)
    left = star(DIST_L, [(-1, 0, .5), (-1, 0, -.35), (.3, 0, 1)], (0, 1, 0), length=20)
    fuel = star(DIST_F, [(-1, -.1, 0), (1, .35, 0), (.35, 1, 0)], (0, 0, 1), length=20)
    # suportul curbat 201 805 02 14, cu trei găuri, ține brațele distribuitorului din dreapta
    t = np.linspace(-.42, .42, 9)
    arc = [(-80+80*np.cos(a), 80*np.sin(a)) for a in t]
    wall = band(arc, 1, 0, 28)
    for a in (-.27, 0, .27):
        q = np.array([np.cos(a), np.sin(a)])
        wall -= cylinder([-80+q[0]*74, q[1]*74, 15], [-80+q[0]*86, q[1]*86, 15], 4.3, n=24)
    foot = (CrossSection([[(-80+80*np.cos(a), 80*np.sin(a)) for a in t]+[(-22, 18), (-22, -18)]])).extrude(1.8)-cylinder([-14, 0, -1], [-14, 0, 3], 3.2, n=20)
    holder = (wall+foot).transform(frame(DIST_R+(-26, -14.6, -2), (-1, 0, 0), (0, 0, 1)))
    return {BLACKP: [tee, right, left, fuel, holder]}


# ---------------------------------------------------------------- furtunurile și cablajul
def reflect(p):
    return np.asarray(p, float)*(1, 1, -1)


def arm(p, d, k=17):
    """Capătul brațului unui distribuitor."""
    return np.asarray(p, float)+unit(d)*k


# În ușa din față: prin stâlpul A, între balamale, apoi pe sub macara până la element (planșele 80/045 și 82/585).
def door_front(d=0., e=0.):
    """d: distanța față de furtun pe verticala stâlpului; e: înălțimea față de furtun în rest."""
    return [(-700, 216+e, 720.4), (-745, 218+e, 722), (-785, 233+e, 727), (-840+d, 251+e*.6, 734), (-900+d, 284, 738), (-926+d, 304, 748), (-932+d, 336, 764), (-932+d, 420, 766), (-930+d, 497, 773),
            (-917+d*.4, 514+e, 786.6), (-855, 508+e, 783.5), (-830, 505+e, 785), (-806, 467+e, 789), (-780, 380+e, 787), (-740, 340+e, 785), (-600, 338+e, 784), (-40, 338+e, 784), (10, 350+e, 784)]


# În ușa din spate: peste marginea pragului, prin stâlpul B pe sub rolele centurii, apoi peste motorul macaralei.
DOOR_REAR = [(330, 220.6, 720.4), (302, 226, 717.4), (292, 262, 717), (286, 280.2, 727), (270, 280, 741), (246, 292, 750), (228, 330, 751), (225, 396, 752), (230, 424, 759),
             (240, 431, 768), (251, 434, 780), (261, 441, 789), (266, 474, 792), (300, 479, 792), (430, 478, 789), (461, 500, 782), (461, 519.5, 778.6)]
SILL = [(495, 214, 720.4), (-560, 214, 720.4)]


def hoses():
    out, tight, rings = [], [], []
    tubes = lambda pts, r=2.9, rad=22: out.append(pipe(curve(pts, 7, rad), r, 12))
    nf = FRONT_AT+(-52, 13, 12)
    nr = REAR_AT+(52, 15, 14)
    # ușile din față: 1950 mm fiecare, cu cotul 59 la element; ușile din spate: 1300 mm, prin stâlpul B
    for m, d in ((lambda q: tuple(q), DIST_L), (lambda q: tuple(reflect(q)), DIST_R)):
        d = reflect(d) if d[2] < 0 else d
        tubes([m(p) for p in [arm(d, (-1, 0, .5)), (596, 212, 699), (560, 210, 701), (530, 211, 706), *SILL, *door_front(), (26, 400, 780), (30, 560, 776), (34, 582.5, 767.5), tuple(nf+(3, 0, 0))]])
        tubes([m(p) for p in [arm(d, (.3, 0, 1)), (648, 220, 686), (630, 212, 704), (600, 211, 709.5), (560, 211.5, 710.5), (530, 216, 712), (495, 220.6, 720.4), *DOOR_REAR, tuple(nr-(3, 0, 0))]], rad=14)
    # pompa → racord 68 → distribuitorul din dreapta (1150) și cel de la clapetă (1150)
    tubes([tuple(PUMP_PORT), tuple(PUMP_PORT-(18, 0, 0)), arm(TEE, (1, 0, 0))])
    tubes([arm(TEE, (0, -1, 0)), (612, 246, -479), (614, 214, -500), (628, 213, -590), (640, 218, -606), arm(DIST_R, (0, 0, 1))])
    tubes([arm(TEE, (0, 0, -1)), (612, 280, -540), (640, 286, -600), (700, 300, -650), (760, 305, -690), (820, 320, -706), *REAR_R, arm(DIST_F, (-1, -.1, 0))], rad=30)
    # dreapta → stânga pe podea: 1950 mm
    tubes([arm(DIST_R, (-1, 0, .35)), (604, 218, -630), (603, 212, -580), (603, 212, -400), (603, 239.5, -352), (603, 244.5, -300), *HUMP(-1), (603, 474, 0), *HUMP(1)[::-1], (603, 213, 272), (603, 212, 580), (604, 218, 630), arm(DIST_L, (-1, 0, -.35))], rad=26)
    # clapeta rezervorului (350 + 50 mm) și portbagajul (1050 mm)
    port = FLAP_AT+(8, -36, 0)
    tubes([arm(DIST_F, (1, .35, 0)), (1400, 704, -676), (1520, 716, -684), (1610, 726, -698), (1630, 750, -702), tuple(port)])
    tubes([arm(DIST_F, (.35, 1, 0)), (1354, 764, -654), (1400, 858, -640), (1430, 868, -606), (1452, 846, -576), *ARM(-569.8), *LID, *BOOT_RUN(-6)], rad=24)
    # cleme în ușile din față, patru de fiecare parte, plus coliere și inele
    for x in (-560, -400, -240, -80):
        for s in (1, -1):
            tight.append((box((x-6, 330, 779), (x+6, 352, 789))-box((x-7, 334.6, 780.8), (x+7, 341.4, 790))-box((x-7, 343.6, 780.8), (x+7, 350, 790))).transform(np.diag((1, 1, s, 1))[:3].astype(float)) if s > 0 else
                         (box((x-6, 330, 779), (x+6, 352, 789))-box((x-7, 334.6, 780.8), (x+7, 341.4, 790))-box((x-7, 343.6, 780.8), (x+7, 350, 790))).mirror([0, 0, 1]))
    for x in (-420, -160, 120, 420):
        for s in (1, -1):
            c = box((x-5, 209.5, 716), (x+5, 231, 725.8))-box((x-6, 211.4, 717.6), (x+6, 229.4, 723.4))
            tight.append(c if s > 0 else c.mirror([0, 0, 1]))
    for x, y, z, d, w in GROMMETS:                                                        # inelele 108: trecerea prin stâlpi și prin marginea ușilor
        for s in (1, -1):
            def disk(r0, t0, t1):
                f = CrossSection.square([.02, w+.02], True).offset(r0, JoinType.Round, 2, 32).extrude(t1-t0).translate([0, 0, t0])
                u = unit(np.cross(d, (0, 1, 0)))
                return f.transform(frame((x, y, z), u, np.cross(d, u)))
            g = disk(8.6, -2.6, -.9)+disk(6.2, -1, 1)+disk(8.6, .9, 2.6)+disk(6.4, 2.4, 5)-disk(2.7, -9, 9)
            rings.append(g if s > 0 else g.mirror([0, 0, 1]))
    return {HOSE: out, BLACKP: tight, BOOT: rings}


# De la cutia pompei în spate, pe lângă pasajul roții din dreapta: oglinda cablajului 275 de pe stânga, mai sus cu 14 mm.
REAR_R = [(852, 360, -715), (878, 436, -714), (902, 528, -709), (942, 580, -709), (1000, 634, -704), (1064, 668, -686), (1144, 684, -680), (1240, 684, -677)]
# Pe brațul curbat al balamalei din dreapta: furtunul pe fața dinafară, cablul pe cea dinăuntru, apoi prin canalul suportului și sub marginea capacului.
def ARM(z):
    return [(x, y, z) for x, y in ((1461, 816), (1475, 790), (1508.6, 780), (1545, 788), (1593, 822), (1626.5, 859), (1652, 898))]


LID = [(1682, 915.4, -567.6), (1740, 911, -567.6), (1800, 907, -567.6), (1836, 904, -567), (1880, 901, -562), (1960, 894, -552), (2010, 888, -530), (2050, 880, -490), (2074, 868, -444)]
LID2 = [(1682, 915.6, -541.6), (1740, 911.4, -541.6), (1800, 907.4, -541.6), (1860, 904, -541), (1960, 896, -537), (2008, 891, -516), (2046, 885, -480), (2070, 875, -436)]


# Peste tunel, lipit de mochetă: (|z|, y).
def HUMP(s):
    return [(603, y, z*s) for z, y in ((222, 244), (164, 254), (139, 291), (124.5, 330), (107, 428), (96, 450), (62, 466.4))]


# Locurile inelelor: pe tabla stâlpului A, pe marginea ușii din față, pe stâlpul B și pe marginea ușii din spate (x, y, z, axă, distanța dintre cele două treceri).
GROMMETS = [(-905, 518.5, 787, (1, 0, 0), 9.), (-850, 512.5, 783.8, (1, 0, .1), 9.), (236.9, 429.5, 765.4, (.72, .2, .66), 0.), (248, 433.4, 777, (.66, .2, .72), 0.)]


def BOOT_RUN(a, tail=True):
    """Canalul din capac: (s, a, n) → mașină."""
    q = [(420, -14+a*.5, 14), (380, -11+a, 12), (300, -17+a, 13), (200, -20+a, 13)]
    q += [(150, -30+a*.5, 10), (138, -46, 11), (120, -53, 13), (118, -50, 13.4)] if tail else []
    return [tuple(BOOT_M@np.array([*p, 1.])) for p in q]


def wiring():
    lines, plugs, clips, tabs = [], [], [], []
    wire = lambda pts, r=2.6, rad=20: lines.append(pipe(curve(pts, 7, rad), r, 10))
    up_ = [(18, 420, 786), (14, 560, 786), (14, 612, 782), (24, 624, 776), (38, 624, 775.4)]

    def connector(p, d, r=10.6, length=17):
        p, d = np.asarray(p, float), unit(d)
        plugs.append(turned([(-length-6, 3.4), (-length, 6), (-length+3, r-1), (-length+4, r+1), (-2, r+1), (-1.6, r-1.4), (6, r-1.4)], p, d, 32))
    for s in (1, -1):
        m = (lambda q: tuple(q)) if s > 0 else (lambda q: tuple(reflect(q)))
        wire([m((470, 227.2, 720.8)), m((-560, 223, 720.8)), *map(m, door_front(10, 9)), *map(m, up_)])
        connector(m((47, 624, 775.4)), (1, 0, 0))
    # legătura dintre stânga și dreapta trece prin piciorul din față, pe perete (planșa 82/585)
    left = [(-850, 256, 733), (-880, 290, 731), (-930, 370, 706), (-958, 420, 660), (-974, 440, 600), (-976, 442, 540), (-979, 424, 272), (-972, 425, 218), (-967, 470, 198), (-966, 500, 192), (-964, 560, 170)]
    right = [(-964, 560, -420), (-960, 500, -640), (-940, 400, -706), (-880, 290, -731), (-850, 256, -733)]
    wire(left+right, rad=26)
    # din pragul din dreapta în cutia pompei
    q = PUMP_PLUG
    wire([(470, 227.2, -720.8), (510, 226.6, -718), (545, 221, -701), (590, 220.6, -698), (612, 236, -676), (606, 262, -600), (600, 300, -500), (604, 300, -430), (622, 285, -405), (680, 285, -405), tuple(q-(24, 0, 0))])
    connector(q-(2, 0, 0), (1, 0, 0), 9.6)
    # spre portbagaj, cu conectorul dreptunghiular 8 lângă pompă
    base = [(599, 303, -440), (598, 305, -500), (618, 298, -600), (690, 310, -650), (756, 315, -690), (814, 331, -706), *(tuple(A(*p)+(3, 9, 0)) for p in REAR_R[:1]), *(tuple(A(*p)+(9, 7, .5)) for p in REAR_R[1:]), (1330, 690, -684), (1346, 770, -676), (1384, 846, -626), (1420, 859, -576), (1443, 843, -540), *ARM(-539.6), *LID2]
    end = [tuple(BOOT_M@np.array([*p, 1.])) for p in ((420, -6, 17), (380, -7, 15), (300, -9, 15), (200, -9, 16), (165, 2, 20), (152, 9, 25), (142, 10, 32), (131, 10.5, 43.4), (86, 11, 44.2), (68, 26, 36))]
    wire(base+end, rad=24)
    plugs.append(rbox((597, 292, -560), (613, 312, -530), 3, 2))
    plug_b = BOOT_M@np.array([56, 27, 31, 1.])
    plugs.append(rbox(plug_b-(8, 9, 12), plug_b+(8, 9, 10), 2.5, 2))
    for p in ((1144, 693, -684), (1508.6, 780, -540.2), (1593, 822, -540.2)):
        r = turned([(-4, 6), (4, 6)], p, (1, 0, 0), 24)-cylinder(A(*p)-(6, 0, 0), A(*p)+(6, 0, 0), 2.7, n=12)
        clips.append(r+box(A(*p)+(-3, 4, -2), A(*p)+(3, 9, 2)))
    return {WIRE: lines, BLACKP: plugs+clips}


def parts():
    return {1413: place(pump(), PUMP), 1414: foam(), 1416: front_left(), 1418: rear_left(), 1420: rear_cover(), 1421: boot_element(), 1422: boot_cover(),
            1423: flap(), 1424: hoses(), 1425: distributors(), 1426: wiring()}
