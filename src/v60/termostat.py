"""Termostatul de motorină A 601 070 01 26, schimbătorul de căldură și furtunurile lor.

Corpul, capacul verde și cele trei racorduri urmează cele opt fotografii classicmercedesparts 25393 (dintr-un 190 D); scara vine din racordurile
de 8 mm, deci toate cotele sunt estimate. Furtunul în U dintre prefiltru și capac este desenat în planșa 47/045 (reperul 14, 180 mm).
Schimbătorul nu are nicio fotografie și nicio planșă în proiect: locul (ieșirea din chiulasă, spre caloriferul habitaclului) și cele două racorduri
de motorină vin din manualul 07.1, iar forma lui este o ipoteză.
"""
import numpy as np
from base import module
from bay import turned
from forms import mesh, rod
from kit import A, curve, cylinder, frame, nut, unit, union
from litere import letters
from materiale60 import GREENCAP
from noduri import ID
from solid import box
from tabla import flange_bolt, poly

routes = module('routes', 'v46')
ALU, GREEN, YELLOW, RUBBER, CLAMP, STEEL, ZINC = 199, GREENCAP, 183, 14, 17, 3, 233

C, X = A(0, 465, 143.5), A(1, 0, 0)
N, L = A(0, .2588, .9659), A(0, .9659, -.2588)                     # normala blocului (motorul înclinat 15°) și verticala lui
END, OPEN = -1505., -1583.                                       # capătul închis și gura capacului
SPOUT = unit(.35*L+.94*N)


def at(x, l=0., n=0.):
    return A(x, 0, 0)+C+L*l+N*n


NIPPLES = {'pompa': (at(END-43, 13, 12), N), 'a': (at(END-8, 11, 10), unit(N*.866+L*.5)), 'b': (at(END-8, -11, 10), unit(N*.866-L*.5))}
TIP = {k: p+d*27 for k, (p, d) in NIPPLES.items()}
CAP_AT = OPEN-13.
CAN = A(-1306, 622, 148), A(-1190, 622, 148)
FUEL = {'a': A(-1290, 622, 148), 'b': A(-1205, 622, 148)}
DOWN = unit(A(0, -1, .08))


def nipple(p, d):
    """Racord galben cu umflătură la capăt, presat în bosajul lui."""
    s = turned([(0, 4), (20, 4), (21.6, 4.7), (23.4, 4.7), (25, 4), (27, 3.7)], p, d, 32)
    return s-cylinder(p-d, p+d*30, 2.7, n=24)


def housing():
    s = turned([(0, 9), (1.2, 12.6), (4, 15.4), (8, 16.5), (30, 16.5), (30.6, 17), (58, 17.4), (60, 18.4), (62, 20.2), (78, 20.6)], A(END, *C[1:]), -X, 96)
    # umărul comun al racordurilor și bosajele lor
    for k, (p, d) in NIPPLES.items():
        s += turned([(-10, 8.8), (4, 8.8), (6.6, 7.8), (7.4, 6.4)], p, d, 40)
    b = at(END-27, 23)
    s += turned([(-46, 6.9), (-45.4, 7.5), (15.4, 7.5), (16, 6.9)], b, N, 48)
    s += union([cylinder(b-L*k+N*-14, b-L*k+N*12, 7.2, n=32) for k in (4, 9)])                                       # legătura bosajului cu corpul
    rib = poly([(-40, -9.6), (8, -9.6), (8, 0), (-40, 0)], 1.2).extrude(3).translate([0, 0, -1.5]).transform(frame(b, N, L))
    s += rib
    d = unit(N*.62+L*.79)                                           # urechea de lângă guler: axa ei face circa 52° cu bosajul lung
    e = at(OPEN+10, -16.4, 20.9)
    s += turned([(-10, 7), (-9.4, 7.6), (9.4, 7.6), (10, 7)], e, d, 44)+cylinder(e, at(OPEN+10, -8, 10), 6.6, n=32)
    s -= turned([(20, 15), (79, 15)], A(END, *C[1:]), -X, 72)+turned([(66, 17.6), (79, 17.6)], A(END, *C[1:]), -X, 72)+turned([(73, 18.6), (74.6, 18.6)], A(END, *C[1:]), -X, 72)
    s -= cylinder(b-N*60, b+N*30, 4.2, n=28)+cylinder(e-d*20, e+d*20, 3.4, n=24)
    for p, d in NIPPLES.values():
        s -= cylinder(p-d*16, p+d*9, 2.7, n=20)
    # inscripțiile turnate, pe partea opusă bosajului lung
    u = -X
    text = []
    for t, x, n, r in (('MERCEDES-BENZ', END-31.5, 2.6, 17), ('601 070 01 26', END-31.5, -2.2, 17), ('2728', END-11, 2.6, 16.5), ('DPM 2', END-11, -2.2, 16.5)):
        w = unit(N*-n*1.6/r-L)                                       # fiecare rând stă pe planul tangent
        v = np.cross(w, u)
        text.append(letters(t, frame(A(x, 0, 0)+C+w*(r+.1)+v*-1.4, u, v), 2.45, .7))
    text = union(text)
    nip = [nipple(p, d) for p, d in NIPPLES.values()]
    return {ALU: [s, text], YELLOW: nip}


def cap():
    """Cotul din plastic verde-măsliniu: tijă de 17,5 mm cu fund bombat, flanșă în gură, ștuț de 9 mm; inel O și siguranță."""
    c = A(OPEN, *C[1:])
    s = turned([(-9, 17.4), (-6.2, 17.4), (-6, 12), (0, 9.6), (1, 8.75), (16.6, 8.75), (18.4, 7.6), (19.2, 5.6)], c, -X, 72)
    for k in range(4):
        d = unit(L*np.cos(k*np.pi/2+.6)+N*np.sin(k*np.pi/2+.6))
        s += cylinder(c+X*6+d*9, c+X*6+d*16, 2, n=16)
    p = A(CAP_AT, *C[1:])
    s += turned([(4, 5), (12, 4.7), (28, 4.5), (28.6, 4.1)], p, SPOUT, 40)
    s -= cylinder(p, p+SPOUT*40, 2.8, n=28)+cylinder(c+X*12, c-X*13, 5.4, n=32)
    ring = turned([(-10.8, 17.5), (-9.2, 17.5)], c, -X, 72)-turned([(-12, 14), (-8, 14)], c, -X, 72)
    clip = turned([(-4.9, 18.5), (-3.5, 18.5)], c, -X, 72)-turned([(-6, 15.6), (-2, 15.6)], c, -X, 72)
    gap = unit(L)
    clip -= poly([(8, -4), (24, -4), (24, 4), (8, 4)]).extrude(12).translate([0, 0, -6]).transform(frame(c+X*4, gap, N))
    for q in (-1, 1):
        clip += cylinder(c+X*3.5+gap*14.4+N*q*6, c+X*4.9+gap*14.4+N*q*6, 2.5, n=20)-cylinder(c+gap*14.4+N*q*6, c+X*8+gap*14.4+N*q*6, .9, n=12)
    return {GREEN: [s], RUBBER: [ring], STEEL: [clip]}


def fixing():
    b = at(END-27, 23)
    return {ZINC: [flange_bolt(b+N*16, N, 13, 82, 4, 7, 9.5)]}


def clamp(p, d, r):
    """Colier cu bandă și șurub mic, ca la furtunurile vechi din nodul 468."""
    s = turned([(-3.5, r+.9), (3.5, r+.9)], p, d, 40)-turned([(-5, r), (5, r)], p, d, 40)
    u = unit(np.cross(d, X if abs(d@X) < .8 else L))
    w = np.cross(d, u)
    s += cylinder(p+u*(r+2.6)-w*5, p+u*(r+2.6)+w*5, 2.6, n=20)+nut(p+u*(r+2.6)+w*5, p+u*(r+2.6)+w*8, 6)
    return s


# traseele furtunurilor de motorină, alese prin locurile libere din model
PATH = {
    'u': [(-1481, 436, 260), (-1500, 438, 258), (-1535, 462, 244), (-1572, 500, 222), (-1595, 512, 200), A(CAP_AT, *C[1:])+SPOUT*30, A(CAP_AT, *C[1:])+SPOUT*17],
    'a': [TIP['a']-NIPPLES['a'][1]*10, TIP['a'], (-1508, 502, 196), (-1480, 534, 204), (-1440, 574, 207), (-1366, 591, 208), (-1310, 590, 184), (-1290, 588, 156), (-1290, 598, 150)],
    'b': [TIP['b']-NIPPLES['b'][1]*10, TIP['b'], (-1500, 470, 196), (-1468, 516, 214), (-1440, 540, 206), (-1380, 550, 190), (-1300, 558, 180), (-1215, 574, 165), (-1205, 588, 152), (-1205, 598, 150)],
}


def tube(path, r, bore):
    """Furtun gol la capete."""
    p = curve(path, 4, 18)
    s = rod(p, r, 1, 20, 4)
    for a, b in ((p[0], p[2]), (p[-1], p[-3])):
        d = unit(b-a)
        s -= cylinder(a-d*2, a+d*9, bore, n=20)
    return s, p


def hoses():
    out, rings = [], []
    for k, path in PATH.items():
        s, p = tube(path, 6.4, 3.9)
        out.append(s)
        rings += [clamp(p[0]+unit(p[2]-p[0])*5, unit(p[2]-p[0]), 6.4), clamp(p[-1]+unit(p[-3]-p[-1])*5, unit(p[-3]-p[-1]), 6.4)]
    p, d = NIPPLES['pompa']
    rings.append(clamp(p+d*16, d, 4.8))
    return {RUBBER: out, CLAMP: rings}


ELBOW = [(-1335, 653.1, 31.4), (-1335, 662, 88), (-1331, 657, 126), (-1320, 636, 146), (-1300, 622, 148)]


def exchanger():
    """Tub dublu: apa trece prin mijloc, motorina prin manta. Capătul cu inel O intră în chiulasă și este ținut de o clemă cu șurub."""
    a, b = CAN
    s = turned([(-8, 9), (0, 13), (5, 16.4), (8, 17), (108, 17), (111, 16.4), (116, 13), (124, 9), (140, 8.4), (141.6, 9.5), (143.6, 9.5), (145, 8.2)], a, X, 72)
    for x in (14, 102):
        s += turned([(-1.4, 17.8), (1.4, 17.8)], a+X*x, X, 72)                                                    # bordurile de lipire ale mantalei
    s += rod(ELBOW, 9, 24, 28, 4)
    p, d = A(-1335, 656, 42), unit(A(0, .2643, .9644))
    s += turned([(-2, 9), (0, 11), (4, 11), (6, 9)], p+d*6, d, 48)
    s -= cylinder(b+X*22, b+X*32, 6.6, n=32)
    fuel = []
    for q in FUEL.values():
        s += turned([(12, 7.4), (18.6, 7), (20, 5.8)], q, DOWN, 36)
        fuel.append(nipple(q+DOWN*13, DOWN))
    # clema de pe chiulasă
    u = X
    strap = poly([(-13, -9), (25, -7), (25, 7), (-13, 9)], 4).extrude(2.4).translate([0, 0, 10.2]).transform(frame(p, u, np.cross(d, u)))
    strap -= cylinder(p-d*5, p+d*20, 9.2, n=40)
    neck = turned([(-42, 13), (-7, 13), (-3.4, 11.4)], p, d, 48)+cylinder(p+u*19-d*42, p+u*19+d*8, 6.4, n=32)
    neck += box((-1334, 648, 0), (-1317, 664, 34)).trim_by_plane((d*1).tolist(), float((p-d*36)@d))       # ștuțul de pe chiulasă cu urechea șurubului
    neck -= cylinder(p-d*44, p+d*2, 8.2, n=40)
    bolt = flange_bolt(p+u*19+d*12.6, d, 10, 20, 3, 5.6, 7.5)
    seal = turned([(-3, 9.8), (-.6, 9.8)], p, d, 40)-turned([(-4, 8), (1, 8)], p, d, 40)
    return {ALU: [s, neck], YELLOW: fuel, ZINC: [strap, bolt], RUBBER: [seal]}


WATER = [(-1184, 622, 148), (-1160, 621.6, 148), (-1130, 607, 142), (-1098, 588, 135), (-1060, 578, 133), (-1038, 580, 143), (-1032, 592, 168), (-1018, 610, 195), (-990, 623, 207)]


def heater_hose():
    """670: furtunul caloriferului pleacă acum din schimbător; traseul vechi, prin spatele motorului spre dreapta, se scoate."""
    p = curve(WATER, 5, 26)
    s = rod(p, 13, 1, 28, 5)-cylinder(p[0]-X*2, p[0]+X*26, 8.4, n=32)
    d = unit(p[3]-p[0])
    rings = [turned([(-5, 14), (5, 14)], p[0]+d*9, d, 56)-turned([(-6, 13), (6, 13)], p[0]+d*9, d, 56)]
    e = unit(p[-4]-p[-1])
    rings.append(turned([(-5, 14), (5, 14)], p[-1]+e*9, e, 56)-turned([(-6, 13), (6, 13)], p[-1]+e*9, e, 56))
    for q, w in ((p[0]+d*9, d), (p[-1]+e*9, e)):
        v = unit(np.cross(w, L))
        rings.append(cylinder(q+v*15.6-L*6, q+v*15.6+L*6, 3.2, n=20)+nut(q+v*15.6+L*6, q+v*15.6+L*10, 7))
    return {RUBBER: [s], CLAMP: rings}


def patch(atlas):
    """Furtunul care mergea din prefiltru direct în pompa de alimentare se taie: pleacă acum din termostat."""
    p, d = NIPPLES['pompa']
    old = [(-1519, 554, 222), (-1512, 540, 228), (-1502, 500, 240), (-1494, 455, 252), (-1488, 438, 258), (-1477, 436, 260)]
    new = [(-1519, 554, 222), (-1512, 541, 229), (-1510, 520, 224), (-1528, 500, 200), tuple(TIP['pompa']+d*3), tuple(p+d*12)]
    routes.respan(atlas, 468, routes.material_of(atlas, 468, 'Cauciuc'), old, new, 4.4, 14, 16)


def parts():
    return {ID['corp']: housing(), ID['capac']: cap(), ID['surub']: fixing(), ID['furtunuri']: hoses(), ID['schimbator']: exchanger(), 670: heater_hose()}
