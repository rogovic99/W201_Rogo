"""ABS: senzorul de pe diferențial (item 21, nodurile 1072–1076 și bosajul din 568) și mufa unității de comandă (item 20, 1196).

Locul senzorului vine din fotografiile 04_5 și 04_11 ale unui 190 E 2.5-16 Evolution I (thembmarket.com) și din planșa EPC 54/675 (ABS+ASD):
intră orizontal prin peretele din dreapta al nasului punții, spre pinion, cu placă de oțel și un șurub sub el; cablul urcă pe dreapta la
podea. În V8 stătea oblic deasupra carcasei. Poziția pe lungime este măsurată față de flanșa cardanului și de axul planetarelor.
Mufa: conectorul Bosch de 35 de contacte acoperă soclul din V46; planșa 54/075. Forma capacului și traseul scurt până la cutia de
siguranțe sunt estimate, fiindcă nu am o fotografie cu mufa montată pe un diesel.
"""
import numpy as np
from base import module
from kit import *
from forms import mesh
from bay import rbox, sweep
import bay
from vecini import solid

turned = bay.turned
C = np.array([1086., 316, 0])                             # axul senzorului, prin axul pinionului
FACE = -82.                                               # fața bosajului
BOLT = np.array([1087., 291, 0])
CAST_, RUB, PLUG, HARNESS = 280, 14, 6, 7


def pear(d=0.):
    return CrossSection.batch_hull([CrossSection.circle(15+d, 48).translate([C[0], C[1]]), CrossSection.circle(10+d, 32).translate([BOLT[0], BOLT[1]])])


def sensor():
    z = lambda k: np.array([C[0], C[1], k])
    out = (0, 0, -1)
    plate = pear(-.8).extrude(3).translate([0, 0, FACE-3.2])-cylinder(BOLT+[0, 0, FACE-9], BOLT+[0, 0, FACE+2], 3.6, n=24)
    tip = cylinder(z(-22), z(FACE-1), 8.6, n=36)
    rings = turned([(2, 9), (2, 12.6), (7, 12.6), (8, 11.4), (9, 11.4), (10, 12.6), (15, 12.6), (16, 9)], z(FACE), out, 40)
    head = turned([(15.5, 9.4), (31, 9.4), (33, 7.4)], z(FACE), out, 32)+rbox((C[0]-8, C[1]-8, FACE-33), (C[0]+8, C[1]+13, FACE-20), 2.5)
    return {STEELDARK: [tip], bay.STEEL: [union([plate, rings])], bay.BLACK: [head]}


ROUTE = [(1086, 326, FACE-27), (1086, 344, FACE-28), (1090, 390, -121), (1108, 460, -126), (1118, 540, -120), (1134, 600.5, -111), (1192, 600.5, -111), (1214, 603, -99)]
HOLD = np.array([1160., 600.5, -111])


def bracket():
    """1074: șurubul senzorului și colțarul cu inel de cauciuc, prins de podea cu un șurub (80, 89, 92 și 104 din planșă)."""
    s = BOLT+[0, 0, FACE-3.4]
    screw = cylinder(s, s-[0, 0, 1.8], 8, n=28)+nut(s-[0, 0, 1.6], s-[0, 0, 7.4], 10)+cylinder(s+[0, 0, 17], s, 3.4, n=20)
    x, y, z = HOLD
    leg = box((x-1, y-11, z-10), (x+1, 631, z+10))-cylinder((x-5, y, z), (x+5, y, z), 6.4, n=28)
    foot = box((x-1, 629, z-10), (x+25, 631, z+10))-cylinder((x+14, 620, z), (x+14, 640, z), 2.8, n=20)
    tap = nut((x+14, 629, z), (x+14, 623.5, z), 8)+cylinder((x+14, 634, z), (x+14, 626, z), 2.6, n=16)
    ring = turned([(-4, 3.3), (-4, 8), (-1.4, 8), (-1.4, 6.2), (1.4, 6.2), (1.4, 8), (4, 8), (4, 3.3)], HOLD, (1, 0, 0), 28)
    return {bay.STEEL: [screw, union([leg, foot]), tap], RUB: [ring]}


def cable():
    p = smooth_path(ROUTE, 3, 18)
    return {bay.BLACK: [sweep(p, circle(2.9, 14))]}


M = (-1024.5-1072.5)/2                                    # axul soclului din V46
SOCKET = (644+4-45, 644+4+45)


def plug():
    """1196: mufa de 35 de contacte pusă pe soclul unității ABS, cu ieșirea cablului spre cutia de siguranțe."""
    a, b = SOCKET
    skirt = rbox((M-10.4, 723.5, a-3), (M+10.4, 738, b+3), 2, axis=1)-box((M-9, 720, a-.8), (M+9, 734.6, b+.8))
    hood = hull([(M+s*w, y, z) for s in (-1, 1) for y, w in ((736, 14), (750, 14), (757, 9)) for z in (a-2+(6 if y > 755 else 0), b+4-(16 if y > 755 else 0))])
    neck = cylinder((M, 747, a+4), (M, 748.5, a-13), 9.4, 8.4, 28)
    latch = box((M-6, 726, b+3), (M+6, 748, b+5.4))+box((M-6, 745.6, b+2), (M+6, 748, b+12))
    ribs = [box((M-14.7, 739, z-.8), (M+14.7, 750, z+.8)) for z in np.linspace(a+14, b-10, 6)]
    p = smooth_path([(M, 748, a-6), (M-1, 750, a-18), (M-12, 755, a-28), (M-36, 761, a-33), (-1112, 763, 567), (-1119, 763, 566)], 3, 14)
    grommet = turned([(-3, 8), (-3, 12), (2, 12), (4, 9.5), (9, 9)], (-1113, 763, 566.8), (1, 0, .05), 28)
    return {PLUG: [union([skirt, hood, neck, latch]+ribs)], HARNESS: [sweep(p, circle(7, 18))], RUB: [grommet]}


def parts():
    return {1072: sensor(), 1073: {RUB: [turned([(-3, 8.8), (-3, 10), (0, 10), (0, 8.8)], (C[0], C[1], -70), (0, 0, -1), 32)]}, 1074: bracket(), 1075: cable()}


def patch(atlas):
    k = next(k for k, p in enumerate(atlas.parts(568)) if p['material'] == CAST_)
    old = atlas.parts(568)[k]
    boss = (pear().extrude(26)+pear(3).extrude(5).translate([0, 0, 21])).translate([0, 0, FACE])
    bore = cylinder((C[0], C[1], FACE-5), (C[0], C[1], -40), 10.2, n=40)+cylinder(BOLT+[0, 0, FACE-5], BOLT+[0, 0, FACE+18], 3.6, n=20)
    body = solid(atlas, old)
    atlas.parts(568)[k] = atlas.primitive(old['material'], *mesh(body+boss-bore, 34))
    atlas.parts(1076)[:] = [atlas.place(p, atlas.data_of(p)[0]-[0, 0, 198]) for p in atlas.parts(1076)]      # același conector, pe partea dreaptă
    g = plug()
    atlas.parts(1196).extend(atlas.primitive(m, *mesh(union(s), 34)) for m, s in g.items())
