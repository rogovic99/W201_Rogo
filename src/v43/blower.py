"""Ventilatorul 366–368: melcul 38862 și 42657, motorul Behr 53953.

În V8 stătea în habitaclu, în carcasa de încălzire. Pe W201 fără climatizare melcul este în fața peretelui
despărțitor, iar placa lui închide gura carcasei. Rotorul are 150 mm în catalog; restul se scalează după el.
"""
import numpy as np
from ducting import *

C = np.array([-1080., 703.])                    # axa rotorului, X și Y
Z0, Z1, ZM = -69., 43., -13.                    # fețele melcului și planul median
PLATE = -984.


def spiral(d=0.):
    """Conturul melcului: raza crește spre ieșirea de sus, apoi urmează canalul spre placă."""
    a = np.radians(np.linspace(-268, 90, 90))   # sens invers acelor de ceas, de la ieșire
    r = np.interp(a, [a[0], a[-1]], [94, 82])
    p = np.c_[C[0]+r*np.cos(a), C[1]+r*np.sin(a)]
    s = CrossSection([p]) if CrossSection([p]).area() > 1 else CrossSection([p[::-1]])
    return s.offset(d) if d else s


def drum(d):
    """Tamburul cu muchii rotunjite, micșorat cu d."""
    r, parts = 15-d, []
    for t in np.linspace(0, np.pi/2, 6):
        inset, depth = r*(1-np.sin(t)), r*(1-np.cos(t))
        s = spiral(-d-inset)
        parts.append(s.extrude(Z1-Z0-2*d-2*depth).translate([0, 0, Z0+d+depth]))
    return union(parts)


def neck(d):
    """Canalul care se lărgește de la tambur la fereastra plăcii."""
    rows = [(-1078, 754, 40, Z1-Z0, ZM), (-1050, 750, 48, Z1-Z0+4, ZM), (-1022, 742, 60, 142, -7), (-1000, 734, 74, 178, -2), (PLATE+1, 729, 86, 208, 0)]
    path = spline(rows, 5)
    rings = []
    for k, (x, y, h, w, z) in enumerate(path):
        ring = section(w-2*d, h-2*d, 14-d, 6)
        x = x+(4 if d and k == len(path)-1 else 0)
        rings.append(np.c_[np.full(len(ring), x), y+ring[:, 1], z+ring[:, 0]])
    return loft(rings)


def scroll():
    outer, inner = drum(0)+neck(0), drum(2.4)+neck(2.4)
    plate_ = along_x(octagon(186, 636, 788, 43, 15), PLATE, PLATE+3)
    body = outer+plate_
    # Nervura mediană a îmbinării.
    rib = spiral(2.2).extrude(3).translate([0, 0, ZM-1.5])
    body += rib-hull([(x, y, z) for x in (-1060, -960) for y in (728, 830) for z in (-60, 60)])
    # Picioarele cu nervuri în romb de la colțurile plăcii.
    for s in (1, -1):
        for y0, y1, reach in ((765, 786, 1), (650, 632, 1)):
            tip = np.array([y1, s*203])
            web = hull([(x, y, s*z) for x in (PLATE, PLATE+2.5) for y, z in ((y0, 168), (y1, 150), (tip[0], 209), (tip[0]+(9 if y0 > 700 else -9)*-1, 209))])
            body += web
    # Banda metalică este separată; aici rămân urechile de prindere și racordul clapetei.
    for y, z in ((812, Z1+4), (812, Z0-4)):
        body += hull([(x, q, w) for x in (-1072, -1056) for q in (782, 798) for w in ((z, z+6) if z > 0 else (z-6, z))]+[(-1064, 776, z-(8 if z > 0 else -8))])
    tube = cylinder((-1014, 742, -70), (-1014, 742, -103), 8, n=28)
    body += tube
    body += union([hull([(-1014+a*q, 742+b*q, w) for q, w in ((7, -98), (7, -72), (19, -72)) for a, b in ((c-.08, e), (c+.08, e))]) for c, e in ((0, 1), (1, 0), (0, -1), (-1, 0))]) - neck(1)
    body -= inner
    body -= cylinder((*C, Z1-20), (*C, Z1+20), 58, n=72)       # admisia din stânga
    body -= cylinder((*C, Z0-20), (*C, Z0+20), 78.5, n=80)     # locul prin care intră motorul
    body += cylinder((*C, Z1-15), (*C, Z1+1.5), 61, n=72)-cylinder((*C, Z1-20), (*C, Z1+4), 58, n=72)
    # Clapeta din canal și axul ei.
    flap = hull([(x, y, z) for x, y in ((-1042, 741), (-1041, 744), (-1002, 756), (-1003, 759)) for z in (-66, 54)])
    lever = Manifold.batch_hull([cylinder((-1014, 742, -105), (-1014, 742, -109), 7, n=24), cylinder((-1034, 722, -105), (-1034, 722, -109), 5.5, n=20)])
    lever += cylinder((-1034, 722, -109), (-1034, 722, -118), 3, n=16)+cylinder((-1014, 742, -60), (-1014, 742, -110), 4.5, n=20)
    return body, flap, lever


def straps():
    """Benzile zincate de sus și de jos, cu colțurile coborâte spre picioare, și placa galbenă a cablului."""
    zinc = []
    for y0, y1, low in ((788, 788, 776), (633, 633, 640)):
        line = [(low, -207), (y0, -150), (y1, 150), (low, 207)]
        parts = []
        for (ya, za), (yb, zb) in zip(line, line[1:]):
            parts.append(Manifold.batch_hull([cylinder((PLATE-1.6, y, z), (PLATE, y, z), 7.5, n=20) for y, z in ((ya, za), (yb, zb))]))
        zinc.append(union(parts))
    tab = box((-1001, 668, -146), (PLATE, 670, -122))+box((PLATE-1.5, 660, -146), (PLATE, 690, -122))+box((-1001, 668, -146), (-999.5, 688, -122))
    tab -= box((-1003, 676, -138), (-997, 684, -130))
    return zinc, tab


def impeller():
    """Rotor dublu cu 37 de palete și butuc cu 12 spițe curbate."""
    parts = []
    lo, mid, hi = -52., -16., 23.
    for a, b, turn in ((lo, mid-1, 0), (mid+1, hi, .5)):
        for k in range(37):
            q = 2*np.pi*(k+turn)/37
            rings = []
            for t in np.linspace(0, 1, 5):
                r, ang = 60+14*t, q+.21*t-.30*t*t+.09
                n = np.array([-np.sin(ang), np.cos(ang)])*.65
                p = C+r*np.array([np.cos(ang), np.sin(ang)])
                rings.append([(*(p-n), a), (*(p+n), a), (*(p+n), b), (*(p-n), b)])
            parts.append(loft(rings))
    for z, w, r0 in ((lo-.8, 2.4, 71.6), (mid-1.2, 2.4, 59.5), (hi-1.6, 2.4, 71.6)):
        parts.append(cylinder((*C, z), (*C, z+w), 75, n=96)-cylinder((*C, z-1), (*C, z+w+1), r0, n=96))
    for k in range(12):
        q, line = 2*np.pi*k/12, []
        for t in np.linspace(0, 1, 6):
            r, ang = 9+52*t, q+.55*t
            line.append((C[0]+r*np.cos(ang), C[1]+r*np.sin(ang), hi-6-18*t**2))
        parts.append(sweep(line, [(-1.1, -3), (1.1, -3), (1.1, 3), (-1.1, 3)], up=(0, 0, 1)))
    parts.append(cylinder((*C, hi-12), (*C, hi-1), 11, n=36))
    return parts, [cylinder((*C, hi-2), (*C, hi+3), 4, n=20)]


def motor():
    """Motorul cu suport de perii galben, cupa cu trei brațe și inelul cu trei urechi."""
    z = Z0-1
    ring_ = cylinder((*C, z-5), (*C, z), 89, n=96)-cylinder((*C, z-7), (*C, z+2), 74, n=96)
    ring_ += cylinder((*C, z-8), (*C, z-4), 91, n=96)-cylinder((*C, z-9), (*C, z), 86, n=96)
    cup = cylinder((*C, z-20), (*C, z+42), 34, n=48)-cylinder((*C, z-22), (*C, z+38), 31, n=48)
    arms, ears, bolts = [], [], []
    for q in np.radians((80, 200, 320)):
        d, n = np.array([np.cos(q), np.sin(q)]), np.array([-np.sin(q), np.cos(q)])
        arms.append(hull([(*(C+d*r+n*w), a) for r, half, za, zb in ((32, 13, z-16, z+4), (78, 8, z-5, z)) for w in (-half, half) for a in (za, zb)]) - hull([(*(C+d*r+n*w), a) for r, half, za, zb in ((30, 10.5, z-20, z+1), (74, 5.5, z-8, z-2)) for w in (-half, half) for a in (za, zb)]))
    for q in np.radians((52, 172, 292)):
        d, n = np.array([np.cos(q), np.sin(q)]), np.array([-np.sin(q), np.cos(q)])
        p = C+d*94
        ears.append(Manifold.batch_hull([cylinder((*p, z-5), (*p, z), 6, n=20), box((*(C+d*84-6), z-5), (*(C+d*84+6), z))])-cylinder((*p, z-9), (*p, z+3), 2.8, n=16))
        bolts += [nut((*p, z-9), (*p, z-5), 8), cylinder((*p, z-6), (*p, z+6), 2.2, n=12)]
    can = cylinder((*C, z-30), (*C, z+36), 29.5, n=6*8)
    can += cylinder((*C, z-34), (*C, z-30), 27, 29.5, 48)
    can -= union([cylinder((C[0]+20*np.cos(q), C[1]+20*np.sin(q), z-40), (C[0]+20*np.cos(q), C[1]+20*np.sin(q), z-32), 2.4, n=14) for q in np.radians(range(0, 360, 60))])
    shaft = cylinder((*C, z-42), (*C, z+90), 3, n=16)+cylinder((*C, z-39), (*C, z-34), 8, n=6)
    brush = box((C[0]-38, C[1]-16, z-27), (C[0]+38, C[1]+16, z-21))-cylinder((*C, z-30), (*C, z-18), 28.5, n=48)
    brush += box((C[0]-41, C[1]-12, z-34), (C[0]-30, C[1]+10, z-21))+box((C[0]+30, C[1]-10, z-34), (C[0]+41, C[1]+12, z-21))
    copper = [box((C[0]-37, C[1]-3, z-42), (C[0]-34, C[1]+3, z-34)), box((C[0]+34, C[1]-3, z-42), (C[0]+37, C[1]+3, z-34))]
    copper += [coil((C[0]-36, C[1]-20, z-31), (C[0]-36, C[1]-13, z-31), 3, .6, 5, 8, 5)]
    return {BLACK: [ring_, cup, *arms, *ears], STEEL: [can, shaft], TAN: [brush], 5: copper}, bolts


def resistor():
    """Rezistorul treptelor de turație, în fluxul de aer, cu capac și conector."""
    o = np.array([PLATE, 663., 118.])
    base = box(o+[-3, -20, -13], o+[0, 20, 13])
    cap = beads([o+[x, y, z] for x in (-5, -13) for y in (-13, 13) for z in (-7, 7)], 3)
    plug = box(o+[-24, -10, -6], o+[-15, 10, 6])
    coils = [coil(o+[4, y, z], o+[17, y, z], 3.4, .6, 5, 9, 5) for y, z in ((-12, 0), (0, 5), (12, 0))]
    ceramic = [box(o+[2.8, -17, -9], o+[4.4, 17, 9])]
    screws = [screw(o+[-3, y, z], (-1, 0, 0), 3, 1.6, 7, 1.5) for y, z in ((-16.5, 10), (16.5, -10))]
    return {BLACK: [base, cap, plug], 59: ceramic, 5: coils, STEEL: screws}


def update(atlas):
    body, flap, lever = scroll()
    zinc, tab = straps()
    wheel, axle = impeller()
    parts, bolts = motor()
    parts[BOX] = [body, flap]
    parts[BLACK] = [*parts[BLACK], lever]
    parts[TAN] = [*parts[TAN], *wheel]
    parts[STEEL] = [*parts[STEEL], *axle]
    parts[18] = zinc
    parts[GOLD] = [tab]
    put(atlas, 366, parts)
    for y, z in ((776, 200), (776, -200), (640, 200), (640, -200)):       # șuruburile plăcii în perete
        p = np.array([PLATE-1.6, y, z])
        bolts += [nut(p-[5, 0, 0], p, 10), cylinder(p, p+[16, 0, 0], 3, n=14)]
    put(atlas, 367, {STEEL: bolts})
    put(atlas, 368, resistor())
    return {
        366: 'Melc cu placă și benzi zincate în fața peretelui, rotor dublu cu 37 de palete, motor cu perii și clapetă în canal',
        367: 'Trei șuruburi ale motorului și patru ale plăcii', 368: 'Rezistor cu trei spirale în fluxul de aer, capac și conector',
    }
