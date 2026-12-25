"""Volanta cu masă dublă, discul, placa de presiune și electromotorul. EPC 25/015, 26/517 și 54/030.

Volanta urmează secțiunea P03-0129-15 din manualul 602 (03-410): din 09/88 motorul 602.91 cu cutie manuală are volantă cu masă dublă.
Scara secțiunii vine din coroană, 144 de dinți la modulul 25,4/12; flanșa arborelui iese atunci de 93 mm, cât simeringul din spate.
Pinionul și coroana stau la distanța de angrenare, iar electromotorul la mijlocul urechilor din flanșa blocului. Reperele sunt în flansa.py."""
from kit import *
from conducte import BLACKPL
from flansa import *

S = C+A(0, 58.1, 22.3)                                     # axa solenoidului, din 42928
EAR = tuple((float(STUD[k][2]-C[2]), float(STUD[k][1]-C[1])) for k in ('H4', 'H5'))
TEETH = 144
MODULE = 25.4/12
TIP = (TEETH+2)*MODULE/2                                   # 154,5 mm
F = CRANK_FACE


def spur(tip, root, teeth):
    p = []
    for k in range(teeth):
        q = 2*np.pi*k/teeth
        w = 2*np.pi/teeth
        for r, d in ((root, -.33), (tip, -.14), (tip, .14), (root, .33)):
            p.append(polar(r, q+d*w))
    return area(np.array(p))


def flywheel():
    at = lambda q: [(F+x, r) for x, r in q]
    primary = round_(at([(0, 24), (0, 102.5), (5, 103), (5, 136), (11.7, 137.4), (25, 137.4), (25, 143.6), (37.5, 143.6), (37.5, 137.5), (34.5, 135.5), (16, 133.7), (14.3, 131),
                         (14.3, 113), (12, 111), (12, 99), (7.7, 97), (7.7, 49), (12, 46.2), (41.3, 46.2), (41.3, 28), (31.4, 27), (31.4, 24)]), n=144)
    for k in range(3):                                      # ferestrele rotunde din masa primară
        z, y = polar(69, 2*np.pi*k/3)
        primary -= rod(F-5, F+12, 7.5, SHAFT+[0, y, z], n=28)
    secondary = round_(at([(43.6, 47.6), (43.6, 122.3), (62.6, 122.3), (62.6, 140), (69.9, 141.5), (69.9, 146.6), (53.4, 146.6), (47, 137), (43, 134), (34.7, 134), (34.7, 104),
                           (31.5, 100), (31.5, 74), (19.5, 65), (19.5, 58.2), (41.3, 58.2), (41.3, 47.6)]), n=144)
    heads = []
    for k in range(8):                                      # M10×1×57, opt bucăți
        z, y = polar(36, 2*np.pi*k/8+.2)
        primary -= rod(F-5, F+50, 5.4, SHAFT+[0, y, z], n=20)
        c = SHAFT+[0, y, z]
        heads.append(rod(F-1, F+43, 5, c, n=20)+rod(F+41.3, F+46, 8.6, c, n=28)+across(spur(6.6, 5.8, 12), F+45.5, F+54.7, c)-rod(F+48, F+60, 3.4, c, n=16))
    for k in range(6):
        z, y = polar(131, 2*np.pi*k/6+.26)
        secondary -= rod(F+52, F+75, 4, SHAFT+[0, y, z], n=16)
    for k in range(9):                                      # niturile masei secundare
        z, y = polar(69.7, 2*np.pi*k/9+.2)
        heads.append(rod(F+41, F+44.6, 4.2, SHAFT+[0, y, z], n=16))
    for k in range(12):                                     # bolțurile distanțiere ale masei primare
        z, y = polar(119.5, 2*np.pi*k/12+.1)
        heads.append(rod(F+2.5, F+14.5, 4.4, SHAFT+[0, y, z], n=16))
    plates = [round_(at([(x, 60), (x, 128), (x+2.4, 128), (x+2.4, 60)])) for x in (16.4, 28)]+[round_(at([(21.2, 74), (21.2, 131), (25.6, 131), (25.6, 74)]))]
    springs = []
    for k in range(6):                                      # arcurile amortizorului de torsiune
        q = 2*np.pi*k/6
        z, y = polar(88, q)
        t, m = A(0, -np.sin(q), np.cos(q)), A(F+23.4, AXIS+y, z)
        window = cylinder(m-t*22, m+t*22, 8.6, n=20)
        plates = [p-window for p in plates]
        springs.append(coil(m-t*21, m+t*21, 6.3, 1.6, 6, 10, 8))
    bearing = [round_(at([(20.5, 46.4), (20.5, 50), (40.5, 50), (40.5, 46.4)])), round_(at([(20.5, 54.4), (20.5, 58), (40.5, 58), (40.5, 54.4)])),
               round_(at([(19.8, 8.15), (19.8, 11), (31, 11), (31, 8.15)]), n=48), round_(at([(19.8, 14.6), (19.8, 23.9), (31, 23.9), (31, 14.6)]), n=64)]
    for r, n, x, b in ((52.2, 24, 25.5, 3.4), (52.2, 24, 35.5, 3.4), (12.8, 9, 25.4, 2.9)):
        for k in range(n):
            z, y = polar(r, 2*np.pi*k/n)
            bearing.append(Manifold.sphere(b, 12).translate([F+x, AXIS+y, z]))
    ring = across(spur(TIP, TIP-2.25*MODULE, TEETH)-disc((0, 0), 137.5, 144), F+11.7, F+24.2, SHAFT)
    return {8: {3: [primary, *plates], 28: [secondary], 10: [ring, *springs], STEEL: heads, 17: bearing}}


def friction():
    a, b = F+43.8, F+52.2                                   # fețele garniturilor
    lining = []
    for x in (a, b-3.4):
        s = round_([(x, 75), (x, 114), (x+3.4, 114), (x+3.4, 75)])
        for k in range(20):
            z, y = polar(1, 2*np.pi*k/20)
            face = x if x == a else x+3.4
            s -= Manifold.batch_hull([rod(face-.7, face+.7, .9, SHAFT+[0, y*r, z*r], n=8) for r in (70, 118)])
        lining.append(s)
    m = F+63.2                                              # butucul stă în spatele capetelor de șurub ale volantei, deci discul este bombat
    wave = round_([(a+3.4, 73), (a+3.4, 112), (a+5, 112), (a+5, 73.6), (m-1.2, 67), (m-1.2, 56), (m-2.8, 56), (m-2.8, 66)])
    hub = round_([(m-4, 40), (m-4, 66), (m-2.6, 66), (m-2.6, 40)])+round_([(m+2, 36), (m+2, 66), (m+3.6, 66), (m+3.6, 36)])
    core = across(disc((0, 0), 19, 48)-spur(15, 13.8, 26), m-8, m+14, SHAFT)+round_([(m-1.8, 18), (m-1.8, 60), (m+1.8, 60), (m+1.8, 18)])
    springs = []
    for k in range(6):
        q = 2*np.pi*k/6
        z, y = polar(50, q)
        t, c = A(0, -np.sin(q), np.cos(q)), A(m, AXIS+y, z)
        window = cylinder(c-t*13, c+t*13, 7.2, n=16)
        hub, core, wave = hub-window, core-window, wave-window
        springs.append(coil(c-t*12, c+t*12, 5.6, 1.6, 5, 10, 8))
    rivets = [rod(m-5.2, m+4.8, 3, SHAFT+[0, *polar(62.5, 2*np.pi*k/9)[::-1]], n=12) for k in range(9)]
    return {9: {71: lining, 3: [wave, hub, core], 10: springs, 17: rivets}}


def pressure():
    g = F+62.6+1161                                         # talpa stă pe umărul masei secundare; profilul este cel din 42725
    w = lambda r: float(np.interp(r, [0, 76, 98, 113, 130, 140], [0, 76, 102, 121, 138, 140]))
    turn_ = lambda q: round_([(x+g, w(r)) for x, r in q], n=144)
    cover = turn_([(-1156, 121), (-1156, 117), (-1139, 113.5), (-1132, 107), (-1130, 98), (-1130.6, 76), (-1129, 66), (-1131, 55), (-1133.4, 55), (-1131.6, 66), (-1133.2, 76),
                   (-1132.6, 97), (-1134.6, 105), (-1141, 111), (-1158.4, 115), (-1158.4, 121)])
    pads, rivets, bolts = [], [], []
    wedge = lambda q, u, r: area(np.array([(0, 0), *[polar(r, q+t*u) for t in (-1, -.5, 0, .5, 1)]]))
    low, high_ = disc((0, 0), 138, 144)-disc((0, 0), w(114), 120), disc((0, 0), 134, 144)-disc((0, 0), w(114), 120)
    for k in range(6):
        q = 2*np.pi*k/6+.26
        pad = across(low ^ wedge(q, .27, 170), g-1161, g-1158.6, SHAFT)
        ramps = []
        for d in (-1, 1):
            a, b = across(low ^ wedge(q+d*.262, .012, 170), g-1161, g-1158.6, SHAFT), across(high_ ^ wedge(q+d*.32, .012, 170), g-1158.4, g-1156, SHAFT)
            ramps.append(Manifold.batch_hull([a, b]))
        high = across(high_ ^ wedge(q+np.pi/6, .21, 170), g-1158.4, g-1156, SHAFT)
        for d in (-.15, .15):
            z, y = polar(131, q+d)
            pad -= rod(g-1170, g-1150, 4, SHAFT+[0, y, z], n=20)
        z, y = polar(131, q)
        bolts.append(bolt([g-1158.6, AXIS+y, z], [1, 0, 0], 13, 5.5, 0, 0, 6.6))
        pads += [pad, high, *ramps]
        z, y = polar(125, q+np.pi/6)
        cover -= rbox([g-1152, AXIS+y-7, z-7], [g-1143, AXIS+y+7, z+7], 3, 0)
    for k in range(9):
        z, y = polar(84, 2*np.pi*k/9)
        rivets.append(rod(g-1134, g-1128, 3.6, SHAFT+[0, y, z], n=16))
    fingers = []
    for k in range(18):
        q = 2*np.pi*k/18
        f = []
        for r, x, u in ((70, -1137, 10.4), (53, -1135, 7.6), (20, -1129.4, 2.6)):
            z, y = polar(r, q)
            t = A(0, -np.sin(q), np.cos(q))
            f += [A(x+g+e, AXIS+y, z)+t*d*u for e in (0, 2.2) for d in (-1, 1)]
        fingers.append(hull(f))
    b = F+52.4
    plate = round_([(b, 76), (b, 114), (g-1150, 114), (g-1144, 96), (g-1144, 82), (g-1150, 76)])
    return {10: {3: [cover+union(pads)], 28: [plate], 10: fingers, 17: rivets, STEEL: bolts}}


FLANGE = -1219.
SHIFT = -2.                                                # talpa electromotorului pe peretele blocului, la −1221


def starter():
    def rod(x0, x1, r, c=C, r1=None, n=48):                # în electromotor axa implicită este a lui
        return cylinder([x0, c[1], c[2]], [x1, c[1], c[2]], r, r if r1 is None else r1, n)
    outer = round_([(FLANGE-1, 0), (FLANGE-1, 41), (-1208, 40), (-1190, 35), (-1168, 26), (-1154, 18), (-1150, 14), (-1146, 13), (-1146, 0)], C, 72)
    ribs = []
    for q in np.radians([20, 60, 100, 140, 180]):            # nervurile dintre flanșă și bot, în afara ferestrei
        z, y = polar(1, q)
        o = lambda x, r: A(x, C[1]+y*r, C[2]+z*r)
        t = A(0, -z, y)*1.8
        ribs.append(hull([p+g for p in (o(FLANGE, 38), o(FLANGE, 45), o(-1192, 36), o(-1192, 32)) for g in (-t, t)]))
    window = shape([(-1213, -32), (-1184, -32), (-1164, -12), (-1164, 12), (-1184, 32), (-1213, 32)], 4)
    turn = np.arctan2(C[1]-AXIS, C[2])                      # fereastra se deschide spre coroană
    u, v = A(0, np.cos(turn), -np.sin(turn)), A(0, np.sin(turn), np.cos(turn))
    cut = window.extrude(60).transform(np.c_[[1, 0, 0], u, v, C-v*68])
    nose = outer+union(ribs)-round_([(FLANGE-20, 0), (FLANGE-20, 34), (-1208, 34), (-1190, 29), (-1168, 20), (-1160, 12), (-1160, 0)], C, 60)-cut-rod(F+8.7-SHIFT, F+27.2-SHIFT, TIP+2.6, SHAFT, n=144)-rod(F+24-SHIFT, F+41-SHIFT, 146.2, SHAFT, n=144)
    plate = joined([disc((0, 0), 46, 72), *[CrossSection.batch_hull([disc((0, 0), 26, 40), disc(e, 12, 32)]) for e in EAR]])
    flange = across(plate, FLANGE-8, FLANGE, C)-rod(FLANGE-20, FLANGE+2, 33)
    for e in EAR:
        flange -= rod(FLANGE-20, FLANGE+5, 5.4, C+[0, e[1], e[0]], n=24)
    barrel = rod(-1283, FLANGE-7, 38.4, n=72)-rod(-1290, FLANGE, 33)
    barrel -= rbox([-1262, C[1]-6, C[2]-50], [-1240, C[1]+6, C[2]-20], 2, 2)
    neck = Manifold.batch_hull([rod(-1288, -1240, 24.5, S), rod(-1286, -1236, 30, C)])-rod(-1300, FLANGE, 37)
    neck += rod(-1240, FLANGE-7, 15, S-[0, 2, 0], n=36)+rod(-1290, -1284, 27.5, S)
    for e in ((-22, 17), (22, 17), (0, -27)):                # prinderile solenoidului
        neck += rod(-1290, -1262, 6, S+[0, e[1], e[0]], n=20)
    body = rod(-1419, -1283, 37.2, n=80)
    for q, x in ((.4, -1300), (1.6, -1300), (2.6, -1360)):
        z, y = polar(37, q)
        body -= rbox([x-2, C[1]+y-4, C[2]+z-4], [x+2, C[1]+y+4, C[2]+z+4], .6, 0)
    seam = rod(-1284, -1282, 37.8, n=80)+rod(-1420, -1418, 37.8, n=80)
    end = round_([(-1419, 0), (-1419, 36.8), (-1425, 36), (-1427, 33), (-1427, 0)], C, 72)+rod(-1437, -1426, 11, r1=12)
    for k in range(6):                                       # steaua de nervuri de pe capac
        z0, y0 = polar(33, np.pi*k/3)
        z1, y1 = polar(33, np.pi*k/3+1.9)
        end += hull([A(x, C[1]+y+d, C[2]+z+d) for x in (-1429.4, -1426) for y, z in ((y0, z0), (y1, z1)) for d in (-1, 1)])
    screws = [bolt([-1427, C[1]+y, C[2]+z], [-1, 0, 0], 8, 5, 0, 0, 6) for z, y in (polar(27, .5), polar(27, .5+np.pi))]
    shaft = [rod(-1230, -1152, 6, n=24), rod(-1168, -1163, 9, n=24), round_([(-1232, 0), (-1232, 25), (-1212, 27), (-1209, 14), (-1209, 0)], C, 48)]
    pinion = [across(spur(MODULE*6, MODULE*6-2.25*MODULE, 10), -1209, -1193, C), rod(-1193, -1191, 11)]
    sole = rod(-1371, -1290, 26, S, n=72)+rod(-1372.5, -1368, 26.8, S, n=72)
    cap = rod(-1386, -1371, 25, S, 25.6, 64)+rbox([-1392, S[1]-3, S[2]-20], [-1380, S[1]+3, S[2]+20], 1, 0)+rod(-1392, -1384, 9, S+[0, 9, 9], n=28)
    strap = pipe([(-1388, S[1]-6, S[2]-14.6), (-1408, S[1]-8, S[2]-12.6), (-1421, S[1]-20, S[2]-14), (-1420, C[1]+30, C[2]+6.4)], 4.2, n=16, step=4, radius=9)
    main = A(0, 9, 9)
    out = {613: {0: [nose, flange, barrel, neck], 18: [body, seam], BLK: [end, strap], STEEL: screws}, 614: {STEEL: [*shaft, *pinion]},
           615: {17: [sole], BLACKPL: [cap], STEEL: [bolt([-1283+17, S[1]+y, S[2]+z], [1, 0, 0], 8, 4, 0, 0, 0) for z, y in ((-22, 17), (22, 17), (0, -27))]},
           616: {STEEL: [rod(-1408, -1390, 4, S+main, n=20), nut(A(-1398, *(S+main)[1:]), A(-1392, *(S+main)[1:]), 13)]},
           617: {STEEL: [rod(-1402, -1384, 2.5, S+[0, -12, 11], n=16), nut(A(-1396, S[1]-12, S[2]+11), A(-1392, S[1]-12, S[2]+11), 8)], RUBBER: [rbox([-1397, S[1]-7, S[2]+16.5], [-1386, S[1]+.5, S[2]+24], 2, 0)]}}
    return {i: {m: [s.translate([SHIFT, 0, 0]) for s in q] for m, q in g.items()} for i, g in out.items()}


def parts():
    out = {**flywheel(), **friction(), **pressure(), **starter()}
    return {i: {m: [lean(q) for q in items] for m, items in g.items()} for i, g in out.items()}
