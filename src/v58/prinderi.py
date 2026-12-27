"""Prinderi, tampoane și contragreutăți: 41/015:11, 32/015:8, 68/420:17–35, 52/045:8, 97/045:56, 50/015:29 și 32, 62/060:53–59, 40/015:130 și 135.

Tamponul oval 29 urmează fotografia traversei radiatorului din setul MB Market (t87_077): flanșă alungită, treaptă și fantă pentru ciotul bazinului.
Restul au numai planșa. Diametrele se iau din piesele vecine ale modelului, iar cotele libere sunt estimate.
"""
import numpy as np
from bay import rbox
from forms import coil, rod, screw
from kit import A, cylinder, nut, union
from skin import mirror
from tabla import *

STEEL, BLACK, RUBBER, DARK, SPRING, LEAD, BODY = 3, 20, 14, 21, 17, 233, 235


def slip_nut():
    """Piulița 11 a îmbinării culisante: hexagon de 55 mm, șanfren la ambele capete și guler pentru burduf."""
    p, d = A(294.8, 338, 0), A(1, 0, 0)
    s = nut(p, p+d*17, 55)
    cone = turned([(0, 0), (0, 28.6), (2, 31.6), (14.6, 31.8), (17, 28.2), (17, 0)], p, d, 72)
    s = (s ^ cone)+cylinder(p+d*16.5, p+d*21.4, 27.4, 26.9, 72)
    return {STEEL: [s-cylinder(p-d*2, p+d*26, 25.9, n=72)]}


def spring_shim():
    """Șaiba 8 de 18 mm, cu trei nervuri: grosimea se recunoaște după numărul lor. Buza din interior centrează arcul."""
    c = A(-1505, 401.4, 440)
    ring = [(0, 45), (0, 55), (3, 58.4), (15.6, 58.4), (18.4, 56), (18.4, 41), (16, 39), (-6, 39), (-9, 40), (-9, 42.6), (-2, 44)]
    s = turned(ring, c, (0, 1, 0), 96)
    for k in range(3):
        q = np.radians(-12+k*12)
        u = A(np.cos(q), 0, np.sin(q))
        s += cylinder(c+u*57.6+A(0, 2.6, 0), c+u*57.6+A(0, 16, 0), 2.6, n=16)
    return {RUBBER: [s]}


def side_panel_screw():
    """Șurub autofiletant 26, clemă 29 și piuliță 35 de pe stâlpul A, în dreapta."""
    p, d = A(-885, 500, -732), A(0, 0, 1)
    s = turned([(0, 6.8), (.8, 7), (2.2, 6), (3.6, 3), (3.9, 0), (0, 0)], p, d, 40)+cylinder(p-d*17, p, 1.9, n=18)+cylinder(p-d*22, p-d*17, .3, 1.9, 18)
    for q in (0, np.pi/2):                                  # locaș în cruce
        u = A(np.cos(q), np.sin(q), 0)
        v = np.cross(d, u)
        s -= rod_box(p+d*3.4, u, v, d, (3, .55, 2))
    thread = coil(p-d*17, p-d*2, 1.95, .42, 8, 6, 14)
    clip = plate(poly([(-7, -9), (7, -9), (7, 9), (-7, 9)], 2), .9, p-d*4.4, (1, 0, 0), (0, 1, 0))-hole(p-d*4.4, d, 2)
    clip += fold([(-9, 0), (-9, -4.4), (3, -4.4)], .9, 13, p-d*4.4, (0, 1, 0), d, 1.4)-hole(p-d*8.8, d, 2.2, 2)
    base = cylinder(p-d*15.4, p-d*13.6, 7.6, n=40)+nut(p-d*21.5, p-d*15.2, 10)-cylinder(p-d*30, p-d*10, 2.6, n=20)
    return {DARK: [s, thread], STEEL: [clip], 41: [base]}


def rod_box(c, u, v, w, half):
    from forms import hull
    return hull([A(*c)+u*i*half[0]+v*j*half[1]+w*k*half[2] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])


def stay():
    """Contrafișa 11: tablă cu două brațe decalate, muchii întoarse și talpă perforată la șurubul 17."""
    z = 750.4
    c = poly([(-960, 520), (-926, 520), (-921, 505), (-927, 474), (-921, 446), (-905, 436), (-903, 422), (-930, 420), (-946, 430), (-952, 462), (-958, 484)], 5)
    c -= poly([(-949, 506), (-936, 506), (-936, 484), (-949, 484)], 4)
    s = c.extrude(1.4).translate([0, 0, z-.7])
    rib = rod([(-944, 474, z-.2), (-938, 456, z-.2), (-926, 442, z-.2)], 2.6, 10, 12, 3)
    s += rib-rbox((-980, 400, z), (-880, 530, z+9), .1, 2)
    s += fold([(0, 0), (5, 0), (5, -9)], 1.4, 26, (-951.6, 505, z), (-1, 0, 0), (0, 0, 1), 2)
    s -= hole((-913, 429, z), (0, 0, 1), 2.4)
    p = A(-913, 429, z-.7)
    bolt = screw(p-A(0, 0, .9), (0, 0, -1), 5.6, 3, 11, 2.1)+cylinder(p, p-A(0, 0, 1), 7.4, n=36)
    return {BLACK: [s], DARK: [bolt]}


def keder():
    """Profilul 8 din fața capsulei: 648 mm în catalog, din care 460 mm pe muchia dreaptă; tub moale și canal strâns pe margine."""
    r, c = 6.6, (-1941.4, 237.6)
    tube = CrossSection([[(c[0]+r*np.cos(a), c[1]+r*np.sin(a)) for a in np.linspace(0, 2*np.pi, 40, endpoint=False)]])
    tube -= CrossSection([[(c[0]+4.6*np.cos(a), c[1]+4.6*np.sin(a)) for a in np.linspace(0, 2*np.pi, 40, endpoint=False)]])
    return {RUBBER: [(tube).extrude(460).translate([0, 0, -230])]}


def plugs():
    """Dopurile 56 ale ancorajelor pentru scaunul de copil: cap de 19 mm cu locaș în cruce, șaibă și filet scurt M8."""
    out, caps = [], []
    for z in (-350, 0, 350):
        p = A(1330, 944.4, z)
        s = turned([(0, 9.6), (.9, 9.6), (2.4, 8.2), (3, 6), (3.1, 0), (0, 0)], p, (0, 1, 0), 48)
        s -= rbox(p+A(-4.6, 1.2, -.9), p+A(4.6, 5, .9), .1, 1)
        s += cylinder(p-A(0, 7.4, 0), p+A(0, .2, 0), 4, n=24)+coil(p-A(0, 6.8, 0), p-A(0, 1.6, 0), 4, .5, 4.1, 6, 14)
        out.append(s)
    return {BLACK: out}


# ---------------------------------------------------------------- radiatorul: tampoane și console
def oval(a, b, n=48):
    """Contur alungit pe Z: semilungimea a, semilățimea b."""
    q = np.linspace(0, 2*np.pi, n, endpoint=False)
    return CrossSection([[(b*np.cos(t), (a-b)*np.sign(np.sin(t))+b*np.sin(t)) for t in q]])


def radiator_pads():
    out = []
    T = lambda x, y, z: np.array([[1, 0, 0, x], [0, 0, 1, y], [0, 1, 0, z]], float)
    for z in (-250, 250):                                   # 29: oval, în traversa de sus
        s = pad(oval(30, 14.6), -1, 5, 1.6)-pad(oval(22, 8.4), 2.4, 9, .8)
        s += pad(oval(17.5, 6), 0, 5.4, .8)-oval(14, 2.9).extrude(12).translate([0, 0, -1.4])
        out.append(s.transform(T(-2011, 774.6, z)))
    for z in (-310, 310):                                   # 32: bobină de cauciuc sub ciotul bazinului, în consola 53
        c = A(-1955, 281, z)
        out.append(turned([(-17, 5.6), (-17, 13.4), (-15, 15), (-11, 15), (-9.4, 12), (-9.4, 10.4), (-6.8, 10.4), (-6.8, 12), (-5, 16.6), (4, 16.6), (6.4, 14), (6.4, 10), (2, 9.2), (0, 5.6)], c, (0, 1, 0), 56))
    return {RUBBER: out}


def consoles():
    """53: consolă ambutisată, cu platou găurit, aripă pe traversă și nervură; 56 și 59 o strâng pe traversa de jos."""
    s = poly([(-1970.5, -24), (-1941, -20), (-1936.5, 0), (-1941, 20), (-1970.5, 24)], 7)
    top = s.extrude(2).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 271.8], [0, 1, 0, 310]], float))-hole((-1955, 272, 310), (0, 1, 0), 10.6)
    wing = fold([(0, 0), (0, -20), (0, -21)], 2, 48, (-1968.9, 273, 310), (1, 0, 0), (0, 1, 0))
    wing += plate(poly([(18, 272), (45, 272), (45, 256), (38, 252), (18, 252)], 4), 2, (-1968.9, 0, 310), (0, 0, 1), (0, 1, 0))
    web = union([plate(poly([(-1968.6, 272.6), (-1943, 272.6), (-1966, 253), (-1968.6, 253)]), 1.8, (0, 0, z), (1, 0, 0), (0, 1, 0)) for z in (288.6, 331.4)])
    p = A(-1967.9, 262, 346)
    one = top+wing+web-hole(p, (1, 0, 0), 4.2)
    bolt = flange_bolt(p, (1, 0, 0), 10, 16, 3, 5)
    back = flange_nut(p-A(5.4, 0, 0), (-1, 0, 0), 10, 2.9, 5)
    return {BODY: [one, mirror(one)], STEEL: [bolt+back, mirror(bolt+back)]}


# ---------------------------------------------------------------- contragreutățile, 40/015:130 și 135
def weight(c, q, z, side, grams):
    """Greutate curbată după talonul jantei, cu patru segmente și șanț, și arcul 135 petrecut peste muchia de 201 mm.

    `q` este unghiul pe jantă, `z` fața exterioară a talonului și `side` sensul spre exterior.
    """
    half = grams*.62/201                                    # 40 g ≈ 50 mm
    c = A(*c)
    n = 9
    def arc(prof, a0, a1, m=n):
        """Profil (r, h) închis, măturat pe arc; h iese din planul talonului."""
        from forms import loft
        rings = [np.array([A(c[0]+r*np.cos(t), c[1]+r*np.sin(t), z+side*h) for r, h in prof]) for t in np.linspace(a0, a1, m)]
        s = loft(rings)
        return s if s.volume() > 0 else loft(rings[::-1])
    prof = [(199.4, .3), (199.4, 4.6), (197.6, 6.2), (189.4, 6.2), (187.6, 4.8), (187.6, -3.6), (190.6, -5.2), (191.4, .3)]
    slim = [(198.2, .2), (198.2, 3.6), (196.8, 5), (190, 5), (188.8, 4), (188.8, -2.8), (190.9, -4), (191.6, .2)]
    s = arc(slim, q-half, q+half)
    step = 2*half/4
    for k in range(4):
        s += arc(prof, q-half+k*step+.004, q-half+(k+1)*step-.004, 4)
    w = 7.4/201
    path = [(192, 6.1), (199.6, 6.1), (203, 3.4), (203.4, -3), (202.6, -7), (201.6, -7), (202.2, -3), (202, 2.6), (199.2, 5), (192, 5)]
    path = [(r, h+.9) if h > 3 else (r, h) for r, h in path]
    clip = arc(path, q-w, q+w, 4)
    return s, clip


def weights():
    out = {}
    # în model, capacul mare al roții acoperă talonul din afară, așa că ambele greutăți stau pe cel dinăuntru
    for i, c, z1, a, b in ((728, (-1456, 305), 634.5, -126.9, -35.5), (723, (-1456, 305), -634.5, -53.1, -144.5),
                           (738, (1209, 305), 623.5, -125.6, -35.6), (733, (1209, 305), -623.5, -54.4, -144.4)):
        s = -np.sign(z1)
        w = [weight(c, np.radians(a), z1, s, 40), weight(c, np.radians(b), z1, s, 30)]
        out[i] = {LEAD: [w[0][0], w[1][0]], STEEL: [w[0][1], w[1][1]]}
    return out


def parts():
    return {22: slip_nut(), 43: spring_shim(), 212: side_panel_screw(), 214: stay(), 350: keder(), 419: plugs(), 973: radiator_pads(), 1174: consoles(), **weights()}
