"""Capota: balama cu patru bare (42854), consola pivoților, tamponul și încuietoarea (42980, 42835). Partea stângă; dreapta este oglindirea.

Planșa 88/120. Lungimile dintre pivoți vin din fotografia frontală a balamalei; poziția pliată este dedusă din spațiul dintre aripă și capotă.
"""
import numpy as np
from shop import *
from materials import OLIVE

# Pivoți cu capota închisă (X, Y): capătul din spate și cel din față al brațului, plus cei doi pivoți de pe caroserie.
REAR, FRONT = np.array([-1001., 855.5]), np.array([-1179., 836.5])
BODY_LONG, BODY_SHORT = np.array([-1224., 833.5]), np.array([-1010., 859.])


def link(a, b, r, z0, z1, ribs):
    """Bară ambutisată: margine îndoită, nervură lungă și adâncituri rotunde."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b-a)/np.linalg.norm(b-a)
    o = joined([bar(a, b, r*.86), disc(a, r), disc(b, r)])
    s = up(o, z0, z0+2)+up(o-o.offset(-1.8), z0, z1)
    for p, q in ribs:
        p, q = a+d*p, a+d*q
        s += Manifold.batch_hull([up(bar(p, q, r*.36), z0, z0+2), up(bar(p, q, r*.18), z0, z0+4)])
    return s


def hinge():
    beige, silver, steel = [], [], []
    L, S = np.linalg.norm(BODY_LONG-REAR), np.linalg.norm(BODY_SHORT-FRONT)
    # Brațul de pe capotă: talie îngustă, două zone ambutisate cu câte un orificiu și patru piulițe.
    d = (FRONT-REAR)/np.linalg.norm(FRONT-REAR); n = np.array([-d[1], d[0]])
    if n[1] < 0: n = -n
    P = lambda t, w: REAR+d*t+n*w
    T = np.linalg.norm(FRONT-REAR)
    left = [(-26, 4), (-20, 11), (-4, 14), (20, 14.5), (44, 12), (66, 9)]
    contour = [P(t, w) for t, w in left]+[P(T-t, w) for t, w in left[::-1]]+[P(T-t, -w) for t, w in left]+[P(t, -w) for t, w in left[::-1]]
    c = shape(contour, 4)
    arm = up(c, 631.2, 633.4)+up(c-c.offset(-2), 627, 633.4)
    for t in (12, T-12):
        cup = lambda k: bar(P(t-14, 0), P(t+22, 0) if t < 50 else P(t-22, 0), 10-k)
        arm = arm-up(cup(1.6), 620, 640)+up(cup(0)-cup(1.8), 624.8, 633.4)+up(cup(1), 624.8, 626.8)
        arm -= pin(P(t+4 if t < 50 else t-4, 0), 620, 640, 3)
    beige.append(arm)
    for t in (-18, 52, T-52, T+18):
        q = P(t, 0)
        big = t in (52, T-52)
        beige += [pin(q, 625.6, 627.4, 9.5 if big else 8), nut([*q, 625.8], [*q, 621.4], 13 if big else 11, 0), pin(q, 620.4, 634.6, 3.4, 16)]
    # Barele argintii: cea lungă are nervură pe o jumătate și zonă plată cu adâncituri pe cealaltă.
    silver.append(link(REAR, BODY_LONG, 11.5, 635, 641, [(18, 96), (150, 157), (182, 189)])-pin(REAR+(BODY_LONG-REAR)*.45, 630, 645, 2.4))
    silver.append(link(FRONT, BODY_SHORT, 11, 644, 650, [(20, 74), (92, S-20)])-pin(FRONT+(BODY_SHORT-FRONT)*.48, 640, 655, 2.6))
    for q, z in ((REAR, 641), (FRONT, 650)):              # nituri mari pe braț
        steel += [pin(q, 631, z+1, 6, 28), dome([*q, z+.6], [0, 0, 1], 9.4, 2.2)]
    for q, z0, z1 in ((BODY_LONG, 634, 642.4), (BODY_SHORT, 643, 651.4)):    # bucșe filetate la capete
        steel.append(pin(q, z0, z1, 9, 36)-pin(q, z0-2, z1+2, 4, 20))
    # Ciocul scurt de la capătul barei scurte și zăvorul de blocare cu clemă roșie din bara lungă.
    silver.append(up(shape([BODY_SHORT+[4, -8], BODY_SHORT+[17, -7], BODY_SHORT+[20, 1], BODY_SHORT+[7, 5]], 1), 644, 646))
    e = (BODY_LONG-REAR)/L; m = np.array([-e[1], e[0]])
    Q = lambda t, w: REAR+e*t+m*w
    silver += [up(shape([Q(124, -5), Q(150, -7), Q(178, -2), Q(180, 3), Q(152, 4), Q(126, 1)], 1), 638.4, 639.8), up(shape([Q(150, -5), Q(163, -5), Q(163, 4), Q(150, 4)], 1), 639.4, 643)]
    red = up(bar(Q(116, 3), Q(130, 3), 2.6), 639, 642.6)
    return {OLIVE: beige, SHEET: silver, STEEL: steel, REDPL: [red]}


def console():
    """Cele două suporturi ambutisate de pe pasajul roții, cu pivoții lor (șurub 53, piuliță 56)."""
    paint, screws = [], []
    wing = lambda x, z: .1313*(x+1240)+797.1+(z-605)*.416
    for q, z, w in ((BODY_LONG, 643.6, 19), (BODY_SHORT, 652.4, 17)):
        x0, x1 = q[0]-w, q[0]+w
        c = shape([(x0, wing(x0, z)-1.5), (x1, wing(x1, z)-1.5), (q[0]+9, q[1]+7), (q[0]+4, q[1]+10.5), (q[0]-4, q[1]+10.5), (q[0]-9, q[1]+7)], 2.5)
        s = up(c, z, z+3)-pin(q, z-3, z+6, 4.1, 20)
        foot = hull([[x, wing(x, v)+k, v] for x in (x0, x1) for v in (z, z+17) for k in (-1.2, 1.4)])
        paint.append(s+foot)
        screws += [bolt([*q, z+3], [0, 0, 1], 13, 6, 13, 3.9, 8)]
        screws.append(dome([*q, z-9.2 if q is BODY_LONG else z-9.2], [0, 0, -1], 8, 2.6)-box([q[0]-7, q[1]-.7, z-14], [q[0]+7, q[1]+.7, z-10.6]))
        for x in (x0+7, x1-7):
            screws.append(bolt([x, wing(x, z+11)+1.4, z+11], [0, 1, -.35], 8, 3.6, 6, 2.4, 5.6))
    return {PAINT: paint, YELLOW: screws}


def buffer():
    """Tamponul 74 cu piulița 77, reglabil pe înălțime."""
    x, z = -1194., 659.
    wing, lid = .1313*(x+1240)+797.1+(z-605)*.416, 856.2
    rubber = turned([(wing+9, 5), (wing+11, 8.6), (wing+17, 9.2), (lid-4, 8.6), (lid-1.6, 7), (lid-1, 3)], [x, 0, z], [0, 1, 0], 40)
    steel = [cylinder([x, wing-9, z], [x, wing+10, z], 3, n=18), nut([x, wing+1, z], [x, wing+6, z], 10, 0)]
    return {BLACKRUB: [rubber], YELLOW: steel}


def latch():
    """Încuietoarea de pe traversă (cârlig, tijă de ghidare, manetă) și placa de pe capotă cu gura pătrată și cârligul de siguranță."""
    black, steel = [], []
    T0 = 778.7                                             # deasupra traversei
    hook_x, pin_x, hole = -2009., -1974., 28.
    level = lambda c, y0, y1: flat(c, y0, y1)
    plan = CrossSection.batch_hull([disc((hook_x-4, -hole), 11), disc((hook_x-4, hole), 11), disc((pin_x, 0), 13)])
    plate = level(plan-joined([disc((hook_x-4, v), 4.4, 24) for v in (-hole, hole)])-shape([(hook_x-9, -7), (hook_x+14, -7), (hook_x+14, 7), (hook_x-9, 7)], 1), T0, T0+2.6)
    rim = level(plan-plan.offset(-1.8), T0, T0+4)-box([hook_x-30, T0-1, -12], [hook_x-2, T0+9, 12])
    black.append(plate+rim)
    guide = turned([(T0-41, 6.4), (T0-39, 8.6), (T0-1, 8.6), (T0, 7.4), (T0+31, 7.2), (T0+31.4, 5.6), (T0+33, 5.6), (T0+33.4, 6.8), (T0+36, 6)], [pin_x, 0, 0], [0, 1, 0], 40)
    black.append(guide)
    # Lagărul: două urechi ridicate din placă și axul cârligului.
    for s in (-1, 1):
        ear = shape([(hook_x-8, T0+1), (hook_x+13, T0+1), (hook_x+9, T0+13), (hook_x, T0+16), (hook_x-6, T0+12)], 2)
        black.append(up(ear, min(s*7, s*9), max(s*7, s*9)))
    axle = np.array([hook_x+1, T0+8])
    black.append(pin(axle, -11, 11, 4.6))
    beak = shape([(hook_x-7, T0-3), (hook_x+8, T0-3), (hook_x+9, T0+13), (hook_x+4, T0+22), (hook_x+2, T0+33), (hook_x-4, T0+36.5), (hook_x-11, T0+34), (hook_x-16, T0+24), (hook_x-13, T0+23), (hook_x-7, T0+27), (hook_x-5, T0+20), (hook_x-9, T0+10)], 1.6)
    black.append(up(beak, -5.4, 5.4))
    lever = shape([(hook_x-5, T0), (hook_x+7, T0), (hook_x+13, T0-33), (hook_x+10, T0-41), (hook_x+2, T0-41), (hook_x-1, T0-33)], 3)
    black += [up(lever, -4, -1.6), pin([hook_x+6, T0-35], -7, 0, 4.6)]
    for s in (-1, 1):
        steel.append(coil([*axle, s*12.6], [*axle, s*18], 6, 1, 3.5, 24))
    bolts = [bolt([hook_x-4, T0+2.6, v], [0, 1, 0], 13, 7, 14, 4, 9) for v in (-hole, hole)]
    # Placa 8, fixată sub capotă: tavă hexagonală, gură pătrată evazată, gaură pentru ghidaj.
    Y = 803.4
    c = shape([(-2030, -14), (-2030, 30), (-2004, 34), (-1966, 24), (-1954, 9), (-1954, -9), (-1966, -24), (-2004, -30)], 3)
    square = shape([(hook_x-17, -8.5), (hook_x+9, -8.5), (hook_x+9, 8.5), (hook_x-17, 8.5)], 1.5)
    holes = joined([square, disc((pin_x, 0), 9.6, 32), disc((-1959.5, 0), 0.1), disc((-1990, 21), 4.2), disc((-1990, -20), 4.2)])
    pan = level(c-holes, Y, Y+2)+level((c-c.offset(-1.8))-shape([(-2040, -8), (-2020, -8), (-2020, 40), (-2040, 40)]), Y, Y+7)
    pan += level(square.offset(2)-square, Y-4.4, Y+1)
    black.append(pan)
    # Cârligul de siguranță, articulat la colțul din față al plăcii, cu arcul lui.
    v = 21.
    pivot = np.array([-2033., Y-4.])
    curve = [pivot, pivot+[-9, -13], pivot+[-13, -28], pivot+[-9, -40]]
    safety = joined([band_area(curve, 5.4), disc(pivot, 7), shape([pivot+[-16, -34], pivot+[-6, -33], pivot+[-2.2, -29.4], pivot+[4.2, -29.4], pivot+[5.4, -33], pivot+[1, -50], pivot+[-6, -53], pivot+[-12, -46]], 1)])
    safety -= joined([disc(pivot+[-6, -41], 1.9, 18), bar(pivot+[-9.6, -18], pivot+[-12, -30], 2.4, 1.4), disc(pivot, 3.6, 20)])
    black.append(up(safety, v-1.6, v+1.6))
    black += [up(joined([disc(pivot, 6.4), shape([pivot+[-6, 0], pivot+[6, 0], pivot+[8, 5.6], pivot+[-2, 5.6]])])-disc(pivot, 3.6, 20), v+s-1, v+s+1) for s in (-6.5, 6.5)]
    steel += [pin(pivot, v-11, v+11, 3.5), dome([*pivot, v+10.6], [0, 0, 1], 6.5, 2.4), coil([*pivot, v+2.4], [*pivot, v+5], 5.6, .7, 2.6, 24)]
    return {BLACKST: black, STEEL: steel, YELLOW: bolts}


def band_area(points, r):
    return trail(points, r, 20)
