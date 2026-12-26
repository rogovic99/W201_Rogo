"""Distribuția: lanțul de 126 de zale peste șina curbată, întinzătorul hidraulic, șinele fixe și capacul cu scobitura pompei de apă.

Pozițiile vin din elevația 05.10-330/1 (vezi desen.py). Întinzătorul are cotele din 05.10-310 (inel 27 × 32 mm, inel de siguranță B16, 95 mm
lungime în desenul la scară); șina din chiulasă urmează fotografia piesei febi 10408 (601 052 03 16). Cotele pe lungimea motorului sunt estimate.
"""
import numpy as np
import drive
from drive import AX, PITCH, RADII, STEEL, TEETH, X, at
from bay import across, area, pipe, rbox, turned
from kit import cylinder, hull, nut, union, curve
from manifold3d import CrossSection, Manifold
from desen import CAM_, CRANK_, JOINT, PUMP, mm, side, tilted

LINKS = 126
OILX = -1797.4                                              # rândul pompei de ulei, în fața lanțului dublu (așa se suprapun în desen)
ALUC, PLAST, PAD, MACH = 232, 4, 185, 182
drive.CENTERS = np.array([CRANK_, PUMP, CAM_])


def belt(wheels):
    """Traseul unui lanț peste roți: [(centru, rază, sens)], sensul −1 la șina pe care lanțul o ocolește pe dinafară. → puncte, lungime."""
    n, T = len(wheels), []
    for i in range(n):
        (a, ra, sa), (b, rb, sb) = wheels[i], wheels[(i+1) % n]
        d = np.asarray(b, float)-a
        far = np.hypot(*d)
        d /= far
        k = (sa*ra-sb*rb)/far
        m = k*d+np.sqrt(1-k*k)*np.array([d[1], -d[0]])
        T.append((a+m*sa*ra, b+m*sb*rb))
    pts, total = [], 0.
    for i in range(n):
        c, r, s = wheels[i]
        p, q = T[i-1][1]-c, T[i][0]-c
        t0 = np.arctan2(p[1], p[0])
        sweep = (s*(np.arctan2(q[1], q[0])-t0)) % (2*np.pi)
        t = t0+s*np.linspace(0, sweep, max(3, int(np.degrees(sweep)*2)))
        pts.append(c+r*np.c_[np.cos(t), np.sin(t)])
        total += r*sweep+np.hypot(*(T[i][1]-T[i][0]))
    pts = np.vstack(pts)
    return np.vstack([pts, pts[:1]]), total


# Șina: arcul prin zece puncte ale lanțului citite din desen; se mută pe orizontală până ies exact 126 de zale.
READ = mm([(462, 372), (490, 413), (515, 457), (535, 503), (549, 553), (556, 607), (554, 660), (545, 710), (528, 757), (510, 795)])
_s = np.linalg.lstsq(np.c_[2*READ, np.ones(len(READ))], (READ**2).sum(1), rcond=None)[0]
RAILR = float(np.sqrt(_s[2]+_s[:2]@_s[:2]))


def rail_at(shift):
    return _s[:2]+[shift, 0]


def solve(length, f, lo, hi):
    a = f(lo)-length
    assert a*(f(hi)-length) < 0, (f(lo), f(hi), length)
    for _ in range(50):
        c = (lo+hi)/2
        b = f(c)-length
        lo, hi, a = (c, hi, b) if a*b > 0 else (lo, c, a)
    return (lo+hi)/2


START, END = [float(np.arctan2(*(mm(*p)-_s[:2])[::-1])) for p in ((497, 424), (508, 792))]        # capătul de jos al șinei; de aici lanțul merge drept la pinionul arborelui


# Capetele patinei sunt rotunjite: lanțul intră și iese de pe șină tangent, fără frângere. Razele sunt estimate.
TIPS = ((60., START-.05), (45., END+.1))


def rail_arcs(shift):
    """[(centru, rază, unghi de intrare, unghi de ieșire)] pentru capătul de sus, șină și capătul de jos, plus unghiurile tangentelor la came și la arbore."""
    c = rail_at(shift)
    out, touch = [], []
    for (r, t), wheel, q, s in zip(TIPS, (CAM_, CRANK_), (RADII[2], RADII[0]), (-1, 1)):
        o = c+(RAILR-r)*np.array([np.cos(t), np.sin(t)])
        d = o-wheel                                         # tangentă interioară: roata și șina curbează lanțul în sensuri opuse
        w = np.arctan2(d[1], d[0])+s*np.arccos((q+r)/np.hypot(*d))
        out.append((o, r, t, t+(w+np.pi-t+np.pi) % (2*np.pi)-np.pi))
        touch.append(w)
    (o0, r0, t0, w0), (o1, r1, t1, w1) = out
    return [(o0, r0, w0, t0), (c, RAILR, t0, t1), (o1, r1, t1, w1)], touch


def rail_line(arcs, d=0., n=60):
    """Fața șinei, la `d` mm de linia lanțului."""
    return np.vstack([c+(r-d)*np.c_[np.cos(t), np.sin(t)] for c, r, a, b in arcs for t in [np.linspace(a, b, n)]])


def loop(shift):
    """Conturul lanțului: arbore, pompă, came, șina cu capetele ei, apoi tangenta la arbore. → puncte, lungime."""
    arcs, (leave, a) = rail_arcs(shift)
    ring = lambda q, r, a0, a1: q+r*np.c_[np.cos(np.linspace(a0, a1, 160)), np.sin(np.linspace(a0, a1, 160))]
    first = belt([(CRANK_, RADII[0], 1), (PUMP, RADII[1], 1), (CAM_, RADII[2], 1)])[0]
    on = lambda q, r: first[np.abs(np.hypot(*(first-q).T)-r) < 1e-6]
    ang = lambda q, p: np.arctan2(*(p-q)[::-1])
    c0 = ang(CRANK_, on(CRANK_, RADII[0])[-2 if np.allclose(first[-1], first[0]) else -1])
    P, Q = on(PUMP, RADII[1]), on(CAM_, RADII[2])
    q0 = ang(CAM_, Q[0])
    pts = np.vstack([ring(CRANK_, RADII[0], a, a+(c0-a) % (2*np.pi)), P, ring(CAM_, RADII[2], q0, q0+(leave-q0) % (2*np.pi)), rail_line(arcs, n=120)])
    pts = np.vstack([pts, pts[:1]])
    return pts, np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()


SHIFT = solve(LINKS*PITCH, lambda s: loop(s)[1], -8, 3)
RAILC = rail_at(SHIFT)
PATH, LENGTH = loop(SHIFT)
RAIL = rail_arcs(SHIFT)[0]


def links(path, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    t = np.arange(n)*s[-1]/n
    return np.c_[np.interp(t, s, path[:, 0]), np.interp(t, s, path[:, 1])]


def chain(path, n, x, rows=(-1, 1), half=10.):
    """Zale cu bolțuri, role și eclise alternate; `rows` dă rândurile, la ±4,6 mm de mijloc."""
    q = links(path, n)
    pins, rollers, plates = [], [], []
    for k in range(n):
        a, b = q[k], q[k-1]
        pins.append(cylinder(at(x-half, a), at(x+half, a), 1.65, n=10))
        for r in rows:
            c = r*4.55
            rollers.append(cylinder(at(x+c-3.2, a), at(x+c+3.2, a), 2.7, n=12))
            for g in (-1, 1):
                w = c+g*(3.45+.82*(k % 2))
                plates.append(Manifold.batch_hull([cylinder(at(x+w-.38, p), at(x+w+.38, p), 3.55, n=10) for p in (a, b)]))
    return {MACH: pins, STEEL: rollers, 183: plates}


def phase(path, links_, c, r, n):
    """Unghiul la care golurile roții cad pe bolțurile lanțului; întoarce poziția primului dinte."""
    q = links(path, links_)-c
    q = q[np.abs(np.hypot(*q.T)-r) < .25]
    a = np.exp(1j*n*np.arctan2(q[:, 1], q[:, 0])).mean()
    assert len(q) > 4 and abs(a) > .9, (len(q), abs(a))
    return (np.angle(a)+np.pi)/n


def turned_gear(k):
    """Pinionul V45, rotit până îi intră rolele în goluri."""
    a, c = np.degrees(phase(PATH, LINKS, drive.CENTERS[k], RADII[k], TEETH[k])), drive.CENTERS[k]
    turn = lambda s: s.translate([0, float(-c[1]), float(-c[0])]).rotate([float(-a), 0, 0]).translate([0, float(c[1]), float(c[0])])
    return {m: [turn(s) for s in q] for m, q in drive.sprocket(k).items()}


def teeth(n, r, c, x0, x1, t0=0.):
    pts = []
    for j in range(n):
        for f, h in ((-.5, -2.8), (-.28, -2.3), (-.12, 1.9), (.12, 1.9), (.28, -2.3)):
            t = t0+(j+f)*2*np.pi/n
            pts.append((c[0]+(r+h)*np.cos(t), c[1]+(r+h)*np.sin(t)))
    return side(pts, x0, x1)


def crank_gear(front=0.):
    """Pinionul arborelui: două rânduri pentru distribuție și al treilea, în față, pentru pompa de ulei."""
    g = turned_gear(0)
    hole = cylinder(at(-1810, CRANK_), at(-1770, CRANK_), 20, n=40)
    g[76].append(teeth(19, RADII[0], CRANK_, OILX-2.25, OILX+2.25, front)-hole)
    g[182] = [cylinder(at(OILX-3.6, CRANK_), at(X+1, CRANK_), 24, n=40)-hole]
    return g


# ---------------------------------------------------------------- șinele
def tension_rail():
    """Șina întinzătorului (601 050 08 16): corp turnat cu nervură, căptușeală de plastic și ochiul de jos."""
    arc = lambda d: rail_line(RAIL, d)
    tip = lambda d: [mm(438-d*.9, 377+d*.75), mm(465-d*.9, 404+d*.7)]
    front, mid = np.vstack([tip(0), arc(4.)]), np.vstack([tip(4), arc(7.2)])
    back_px = [(424, 383), (450, 412), (474, 446), (495, 490), (510, 540), (517, 590), (516, 630), (509, 670), (496, 705), (474, 738), (458, 756)]
    pivot = mm(459, 771)
    lower = arc(7.2)[-1]
    pad = side(np.vstack([front, mid[::-1]]), X-9.4, X+9.4)
    outline = np.vstack([mid, [lower+[-9, -1]], [mm(462, 786)], [mm(449, 768)], mm(back_px)[::-1]])
    web = side(outline, X-3, X+3)
    flange = side(np.vstack([mid, np.vstack([tip(9), arc(10.6)])[::-1]]), X-9.4, X+9.4)
    b = np.array(curve([(*p, 0) for p in mm(back_px)], 3, 30))[:, :2]
    d = np.gradient(b, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    rim = side(np.vstack([b, (b+np.c_[-d[:, 1], d[:, 0]]*2.8)[::-1]]), X-7, X+7)
    eye = cylinder(at(X-10, pivot), at(X+10, pivot), 9.6, n=40)
    ribs = [cylinder(at(X-7, p), at(X+7, p), 1.6, n=14) for p in ()]
    rib = [hull([at(x, q) for x in (X-7, X+7) for q in (mm(u0, v0-2), mm(u0, v0+2), mm(u1, v0-2), mm(u1, v0+2))]) for u0, u1, v0 in ((518, 538, 609), (498, 520, 500), (505, 532, 690))]
    body_ = (web+flange+rim+eye+union(rib))-cylinder(at(X-20, pivot), at(X+20, pivot), 4.6, n=28)
    pin = cylinder(at(X-11, pivot), at(-1752, pivot), 4.5, n=28)
    return {PAD: [pad], ALUC: [body_], MACH: [pin]}


def along(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b-a)/np.linalg.norm(b-a)
    return a, u, np.array([-u[1], u[0]]), np.linalg.norm(b-a)


def head_rail():
    """Șina din chiulasă (601 052 03 16): grindă cu canal pentru lanț, nervuri și doi ochi de o parte și de alta; știfturile 221 și 222."""
    a, u, n, L = along(mm(603, 313), mm(744, 543))          # linia lanțului între came și pompă
    n = n if n@(np.array([0, 600])-a) > 0 else -n           # spre interiorul buclei
    P = lambda s, d: a+u*s+n*d
    box_ = lambda s0, s1, d0, d1, x0, x1: side([P(s0, d0), P(s1, d0), P(s1, d1), P(s0, d1)], x0, x1)
    s = box_(0, L, 4.2, 8, X-12.6, X+12.6)                  # talpa pe care alunecă lanțul
    for g in (-1, 1):
        x0, x1 = sorted((X+g*10.6, X+g*12.6))
        s += box_(0, L, -7.6, 14, x0, x1)
    for q in (0, .335*L, .69*L, L-2.2):
        s += box_(q, q+2.2, 6, 14.6, X-13.4, X+13.4)
        for g in (-1, 1):
            x0, x1 = sorted((X+g*10.8, X+g*13.6))
            s += box_(q, q+2.2, -8.4, 14.6, x0, x1)
    p1, p2 = mm(611, 356), mm(736, 489)
    k1, k2 = (p1-a)@n, (p2-a)@n
    e1 = Manifold.batch_hull([cylinder(at(X-14, p1), at(X+15, p1), 7.4, n=36), box_((p1-a)@u-9, (p1-a)@u+9, 8, 9, X-10, X+10)])
    e2 = [Manifold.batch_hull([cylinder(at(x0, p2), at(x1, p2), 7.4, n=36), box_((p2-a)@u-13, (p2-a)@u+13, -7, -5, x0, x1)]) for x0, x1 in ((X-13, X-10.6), (X+10.6, X+13))]
    s += e1+union(e2)+cylinder(at(X-13, p2), at(X+13, p2), 7, n=36)
    s -= box_(-5, L+5, -7.7, 4.2, X-10.6, X+10.6)-cylinder(at(X-13, p2), at(X+13, p2), 7, n=36)
    s -= cylinder(at(X-30, p1), at(X+30, p1), 4.8, n=28)+cylinder(at(X-30, p2), at(X+30, p2), 4.8, n=28)
    pins = [cylinder(at(-1806, p1), at(-1746, p1), 4.7, n=28)-cylinder(at(-1808, p1), at(-1790, p1), 2.5, n=20),
            cylinder(at(-1806, p2), at(-1758, p2), 4.7, n=28)-cylinder(at(-1808, p2), at(-1790, p2), 2.5, n=20)]
    assert k1 > 8 and k2 < -7, (k1, k2)
    return {PLAST: [s], MACH: pins}


def block_rail():
    """Șina de la bloc (601 052 05 16), între pinionul arborelui și cel al pompei: perete cu nervuri și doi ochi pe știfturi."""
    p1, p2 = mm(571, 762), mm(631, 785)
    out = mm([(572, 751), (693, 768), (697, 745), (727, 748), (606, 845), (602, 792), (577, 775)])
    # linia lanțului de la pompă la arbore; talpa stă la 4 mm înăuntrul buclei, iar marginile îl acoperă pe lateral, ca la 218
    d = PUMP-CRANK_
    far = np.hypot(*d)
    k = (RADII[0]-RADII[1])/far
    m = k*d/far+np.sqrt(1-k*k)*np.array([d[1], -d[0]])/far
    c0 = CRANK_+m*RADII[0]
    u = np.array([-m[1], m[0]])
    P = lambda t, g: c0+u*t-m*g
    half = side([P(-20, 4), P(400, 4), P(400, 200), P(-20, 200)], X-40, X+40)
    s = side(out, X-1.4, X+1.4) ^ half
    full = side(out, X-12.4, X+12.4)
    s += full ^ side([P(-20, 4), P(400, 4), P(400, 7.6), P(-20, 7.6)], X-12.4, X+12.4)
    strip = side([P(-20, -20), P(400, -20), P(400, 15), P(-20, 15)], X-40, X+40)
    for x0, x1 in ((X-12.4, X-10.8), (X+10.8, X+12.4)):
        s += side(out, x0, x1) ^ strip
    for i, j in ((0, 1), (1, 2), (4, 5), (5, 6)):
        c, d = out[i], out[j]
        _, v, w, _ = along(c, d)
        w = w if w@(out.mean(0)-c) > 0 else -w
        s += side([c, d, d+w*2.2, c+w*2.2], X-8, X+8) ^ half
    for p in (p1, p2):
        s += cylinder(at(X-9.6, p), at(X+11, p), 7.6, n=36)
        s -= cylinder(at(X-30, p), at(X+30, p), 4.2, n=28)
    return {PLAST: [s], MACH: [cylinder(at(X-11, p), at(-1748, p), 4.1, n=28) for p in (p1, p2)]}


SEATZ = float(mm(390, 476)[0])                              # fața inelului de etanșare, din desen
TENS = float(mm(390, 476)[1])


def tensioner():
    """Întinzătorul 601 050 07 11, cu axa orizontală în reperul motorului: buşon, hexagon, corp filetat, pistonul scos până la șină."""
    o = np.array([X, TENS, SEATZ])
    d = np.array([0, 0, 1.])
    C = lambda a, b, r, r2=None, n=48: cylinder(o+d*a, o+d*b, r, r2, n) if r2 is not None else cylinder(o+d*a, o+d*b, r, n=n)
    y = TENS
    back = RAILC[0]+np.sqrt((RAILR-10.6)**2-(y-RAILC[1])**2)-7.4        # nervura din spate a șinei
    reach = back-SEATZ
    body_ = C(-16, 0, 13.4)+nut(o-d*25, o-d*16, 32)+C(0, 7, 11)+C(7, 35, 12)+C(35, 43, 9.9)
    thread = union([C(7+1.5*k, 7.75+1.5*k, 12, 12.6) for k in range(18)])
    plug = C(-28, -26, 12.5)+nut(o-d*35, o-d*28, 22)-C(-36, -30, 6, n=6)
    ring = C(0, 1.6, 16)-C(-1, 3, 12.2)
    snap = C(42, 43.4, 8.6)-C(40, 45, 7.6)
    piston = C(38, reach-.5, 5.9)+Manifold.sphere(5.9, 32).scale([1, 1, .2]).translate((o+d*(reach-.8)).tolist())
    return {STEEL: [body_+thread, plug], 0: [ring], MACH: [snap, piston]}


# ---------------------------------------------------------------- capacul distribuției
LEFT = [(395, 503), (420, 517), (448, 533), (468, 560), (486, 590), (498, 622), (497, 655), (484, 688), (452, 712), (426, 735), (398, 778), (374, 800), (362, 835), (356, 880), (360, 926), (360, 965)]
RIGHT_ = [(790, 503), (806, 540), (824, 585), (831, 630), (826, 680), (806, 722), (762, 762), (706, 798), (672, 826), (661, 866), (662, 926), (662, 965)]


def outline(d=0.):
    pts = np.array(curve([(*p, 0) for p in mm([(370, 489), *LEFT])], 4, 14))[:, :2].tolist()+np.array(curve([(*p, 0) for p in mm([(774, 466), *RIGHT_])], 4, 14))[:, :2][::-1].tolist()
    c = area([tuple(p) for p in pts])
    h = 632 if d else 619.6                                 # sus rămâne deschisă, spre puțul lanțului din chiulasă
    top = area([(-200, JOINT), (300, JOINT), (300, h), (-200, h)])
    return (c.offset(-d) if d else c) ^ top


BOLTS = [(476, 566), (490, 676), (396, 764), (354, 868), (814, 588), (821, 690), (742, 770), (665, 884)]


WPZ, WPY = drive.PULLEY['water'][:2]
ROTOR = 26.                                                # raza rotorului pompei de apă, cât încape lângă peretele capacului (estimată)


def timing_case():
    crank, pump = CRANK_, PUMP
    floor = area([(-119, JOINT), (120, JOINT), (120, JOINT+8), (-119, JOINT+8)])
    shell = across(outline(0)+floor, -1807, -1762)-across(outline(5.5)+area([(-94, JOINT-5), (96, JOINT-5), (96, JOINT+12), (-94, JOINT+12)]), -1803.6, -1750)
    solid = shell
    bolts = []
    for q in BOLTS:
        z, y = mm(*q)
        solid += Manifold.batch_hull([cylinder((-1808, y, z), (-1762, y, z), 8.4, n=28)])-across(outline(5.5), -1803.6, -1750)
        bolts.append(cylinder((-1813.5, y, z), (-1808, y, z), 6.6, n=24)-cylinder((-1815, y, z), (-1810.5, y, z), 2.9, n=6)+cylinder((-1808, y, z), (-1745, y, z), 3.1, n=16))
    for z in (-108, 109):                                   # urechile de pe talpă, unde vin șuruburile băii
        solid += hull([(x, y, z+w) for x in (-1807, -1770) for y in (JOINT, JOINT+12) for w in (-9, 9)])
    solid += cylinder(at(-1814, crank), at(-1803, crank), 39, 41, 56)+cylinder(at(-1812, pump), at(-1803, pump), 44, 46, 56)
    solid -= cylinder(at(-1820, crank), at(-1750, crank), 31.5, n=56)+cylinder(at(-1820, pump), at(-1750, pump), 26, n=48)
    seal = cylinder(at(-1812.5, crank), at(-1804, crank), 31.4, n=56)-cylinder(at(-1820, crank), at(-1750, crank), 25.5, n=56)
    for u in (560, 610):                                    # nervurile de pe față, între ax și chiulasă
        z = mm(u, 600)[0]
        solid += hull([(x, y, z+w) for x, g in ((-1806, 2.4), (-1810, 1.4)) for y in (446, 612) for w in (-g, g)])
    solid += cylinder((-1812, 468.6, 25), (-1800, 468.6, 25), 15, 17, 32)
    dy, dz = PUMP[1]-511, PUMP[0]-139.6
    solid += rbox((-1812, 566, 192), (-1764, 612, 218), 5)+rbox((-1812, 505+dy, 206), (-1770, 540+dy, 222), 4)
    solid -= across(outline(5.5), -1803.6, -1750)
    solid -= cylinder((-1830, WPY, WPZ), (-1750, WPY, WPZ), 33.6, n=64)      # umărul șurubului lasă loc pompei de apă
    return solid, bolts, seal


def water_pump():
    """802: carcasa intră acum în scobitura capacului și ajunge la bloc."""
    old = drive.case_shape
    drive.case_shape = lambda d: outline(d).offset(1.)
    try:
        out = drive.water_pump()[0]
    finally:
        drive.case_shape = old
    c = np.array([0., WPY, WPZ])
    cast = out[drive.CAST][0]
    cast += (cylinder(c+[-1808, 0, 0], c+[-1771, 0, 0], 32.6, n=64) ^ cylinder(c+[-1808, 0, 0], c+[-1771, 0, 0], 60, n=16))-cylinder(c+[-1797, 0, 0], c+[-1760, 0, 0], ROTOR+1.5, n=56)-cylinder(c+[-1822, 0, 0], c+[-1760, 0, 0], 15.4, n=36)
    cast -= cylinder(c+[-1806.6, 0, 0], c+[-1796, 0, 0], ROTOR+1.5, n=56)
    for q in BOLTS:                                         # șuruburile carcasei trec pe lângă camera rotorului
        z, y = mm(*q)
        cast -= cylinder((-1820, y, z), (-1807.6, y, z), 7.6, n=24)+cylinder((-1809, y, z), (-1740, y, z), 3.8, n=16)
    free = lambda b: ((b ^ across(outline(0).offset(6), -1850, -1700)).volume() < 1)
    out[drive.CAST] = [cast]
    out[drive.STEEL] = [b for b in out[drive.STEEL] if free(b)]    # prinderile din spatele carcasei distribuției nu există
    return out


def oil_phase():
    import ungere
    return phase(ungere.PATH, ungere.LINKS, CRANK_, ungere.R1, 19)


def parts():
    T = lambda g: {m: [tilted(s) for s in q] for m, q in g.items()}
    solid, bolts, seal = timing_case()
    water = water_pump()
    out = {
        1296: T(crank_gear(oil_phase())), 1297: T(turned_gear(1)), 1298: T(turned_gear(2)), 1299: T(chain(PATH, LINKS, X, half=9.4)), 1300: T(tension_rail()),
        801: T({ALUC: [solid], STEEL: bolts, 14: [seal]}),
        802: T({ALUC: water[drive.CAST]+water[drive.ALU], STEEL: water[drive.STEEL], 14: water[drive.RUBBER]}),
    }
    import noduri
    for key, g in (('intinzator', tensioner()), ('sina_chiulasa', head_rail()), ('sina_bloc', block_rail())):
        out[noduri.ID[key]] = T(g)
    return out


# Suportul negru, piulița și ochiul de sârmă de lângă brațul alternatorului rămân din V45.
KEEP = {801: {4: 4, 183: 183, 17: 17}}


# ---------------------------------------------------------------- pompa de injecție urcă odată cu pinionul
BODY = (810, 811, 812, 813, 814, *range(1329, 1343), 967)
LINES = (817, 1310, 1316, 1322, 1328, 818, 470, 985, 968, 816)
BOX = np.array([[-1765, 440, 88], [-1500, 606, 215]], float)


def shrink(v):
    v[:, 1:] = (v[:, 1:]-[WPY, WPZ])*ROTOR/37+[WPY, WPZ]
    return v


def patch(atlas):
    from carter import engine, body, move
    d = np.r_[0, PUMP[1]-511, PUMP[0]-139.6]

    def near(v):
        p = engine(v)
        gap = np.linalg.norm(np.maximum(np.maximum(BOX[0]-p, p-BOX[1]), 0), axis=1)
        w = np.clip(1-gap/115, 0, 1)
        return body(p+d*(w*w*(3-2*w))[:, None])
    for i in BODY:
        move(atlas, i, lambda v: body(engine(v)+d))
    for i in LINES:
        move(atlas, i, near)
    # capătul mutat al conductei de vid ocolește filtrul de motorină (651)
    def away(v):
        w = np.clip(1-np.abs(v[:, 0]+1773)/50, 0, 1)
        u = np.clip(1-np.abs(v[:, 0]+1778)/19, 0, 1)
        return v+np.array([0, -3.6, -1.2])*(w*w*(3-2*w))[:, None]+np.array([0, -1.4, -4.2])*(u*u*(3-2*u))[:, None]
    move(atlas, 968, away, (1,))
    # filtrul de ulei și pompa de alimentare fac loc corpului ridicat al pompei: fundul carcasei urcă cu 11 mm, racordul de sus este mai scurt
    move(atlas, 824, lambda v: np.c_[v[:, 0], np.where(v[:, 1] < 660, 660-(660-v[:, 1])*.58, v[:, 1]), v[:, 2]])
    top = max(atlas.data_of(p)[0][:, 1].max() for p in atlas.parts(814) if p['material'] == 182)
    move(atlas, 814, lambda v: np.c_[v[:, 0], np.where(v[:, 1] > 590, 590+(v[:, 1]-590)*(602.5-590)/max(top-590, 12.5), v[:, 1]), v[:, 2]], [k for k, p in enumerate(atlas.parts(814)) if p['material'] == 182])
    move(atlas, 1347, lambda v: body(shrink(engine(v))))
    for i in list(KEEP):                                    # KEEP păstrează toate piesele vechi; rămân doar cele trei
        atlas.parts(i)[:] = [p for k, p in enumerate(atlas.parts(i)) if p['material'] in KEEP[i] or k >= len(atlas.parts(i))-3]


print(f'lanț: {LENGTH/PITCH:.3f} zale, șina mutată cu {SHIFT:.2f} mm; pompa la z {PUMP[0]:.1f}, y {PUMP[1]:.1f}')
