"""Ungerea motorului: pompa de ulei cu sorbul, pinionul, lanțul și întinzătorul ei, supapa de suprapresiune, senzorul de nivel și duzele pistoanelor.

Surse: 18-210 (P18-0119, P18-2084, P18-2101, P18-2031), 18-215, 18-226, elevația 05.10-330/1, secțiunea 01.10-040/1 și fotografia pompei
febi 08733 (602 180 28 01). Locul axului, al urechilor și al sorbului vine din desene; scara fotografiei, din distanța dintre ax și urechea
lungă. Lanțul are 52 de zale, câte ies din desen cu pinioane de 19 și 36 de dinți.
"""
import numpy as np
from bay import across, area, pipe, turned
from carter import SENSOR, body, engine, level
from desen import CRANK_, JOINT, OIL, mm, side, tilted
from distributie import OILX, belt, chain, phase, solve, teeth
from drive import PITCH, RADII, at
from engine import BORES
from kit import A, cylinder, curve, hull, nut, union
from manifold3d import CrossSection, Manifold

ALU, STEEL, MACH, RUB, SIEVE, NYLON, BLACK, PASS = 199, 3, 182, 14, 144, 211, 4, 183
TEETH = 36
R1, R2 = RADII[0], PITCH/2/np.sin(np.pi/TEETH)
LINKS = 52
NOSE = OILX+2.6                                             # umărul axului, în spatele pinionului
GEAR2 = OIL+[24, -24]                                       # a doua roată dințată, din secțiunea 01.10-040/1
EYES = [(-1746., -52., 9.), (-1766., 92., 9.), (-1712., 92., 9.)]   # urechile: braţul lung în dreapta mașinii, două în stânga
SUMP = A(-1606, level(172.5, 4), 4)                                   # mijlocul sitei, în reperul motorului
UPB = np.array([0, np.cos(np.radians(15)), np.sin(np.radians(15))*1.])   # verticala mașinii văzută din reperul motorului
UPB = engine(np.array([[0, 1384., 0]]))[0]-engine(np.array([[0, 384., 0]]))[0]
UPB = UPB/np.linalg.norm(UPB)


def lever_loop(g):
    """Lanțul pompei: arborele, pinionul și patina, care îl apasă din afară, pe ramura din stânga mașinii."""
    c = mm(570, 872)
    n = np.array([1., .35])/np.hypot(1, .35)
    return [(CRANK_, R1, 1), (OIL, R2, 1), (c+n*(38+g), 38, -1)]


GAP = solve(LINKS*PITCH, lambda g: belt(lever_loop(g))[1], -9, 2.5)
PATH, LENGTH = belt(lever_loop(GAP))
PADC = lever_loop(GAP)[2][0]


def gear():
    p = np.array([OILX, *OIL[::-1]])
    s = teeth(TEETH, R2, OIL, OILX-2.25, OILX+2.25, phase(PATH, LINKS, OIL, R2, TEETH))
    s -= turned([(-3, 0), (-3, 46), (-1.4, 45), (-1.4, 0)], p, (1, 0, 0), 72)              # fața adâncită
    s += turned([(-1.4, 0), (-1.4, 14), (2.4, 14), (2.4, 0)], p, (1, 0, 0), 48)
    for a in np.arange(6)*np.pi/3+np.pi/2:
        q = OIL+29.5*np.array([np.cos(a), np.sin(a)])
        s -= cylinder(at(OILX-9, q), at(OILX+9, q), 10.6, n=36)
    s -= cylinder(at(OILX-9, OIL), at(OILX+9, OIL), 5.2, n=28)
    bolt = cylinder(at(OILX-2.6, OIL), at(OILX-1.4, OIL), 10, n=32)+nut(at(OILX-4.8, OIL), at(OILX-2.6, OIL), 13)
    return {76: [s], STEEL: [bolt]}


def lever():
    """Patina de plastic a lanțului (601 181 01 59), cu bolțul și arcul de tors."""
    piv = mm(583, 803)
    x0, x1 = OILX-4.3, OILX+4.3
    inner = [np.array(mm(*p)) for p in ((597, 820), (597, 850), (603, 880), (614, 902), (628, 912))]
    d0 = np.array([np.arctan2(*(mm(*p)-PADC)[::-1]) for p in ((572, 835), (603, 916))]) % (2*np.pi)
    t = np.linspace(*d0, 40)
    face = PADC+(38-3.9)*np.c_[np.cos(t), np.sin(t)]
    s = side(np.vstack([[piv+[-7, 0]], face, [mm(627, 924)], np.array(inner)[::-1], [piv+[7, 0]]]), x0, x1)
    s += cylinder(at(x0, piv), at(x1+4, piv), 8, n=36)
    s -= cylinder(at(x0-9, piv), at(x1+9, piv), 4.1, n=28)
    pin = cylinder(at(x0-.6, piv), at(-1752, piv), 4, n=28)+cylinder(at(x0-1.2, piv), at(x0-.2, piv), 6, n=28)
    turns = [(x1+5+k*.32, piv[1]+9.4*np.sin(k*np.pi/5), piv[0]+9.4*np.cos(k*np.pi/5)) for k in range(31)]
    hook = [(x1+4.6, *mm(603, 868)[::-1]+[0, 5.5])]
    wire = pipe([hook[0], *turns, (x1+15, *mm(573, 785)[::-1])], .8, .8, 8, 2)
    return {NYLON: [s], STEEL: [pin, wire]}


def pump():
    z, y = OIL
    c = A(0, y, z)
    ring = lambda p, r: CrossSection.circle(r, 72).translate([float(p[0]), float(p[1])])
    core = CrossSection.batch_hull([ring(OIL, 25), ring(GEAR2, 25)])
    s = across(core, -1757, -1712)+across(core.offset(3.5), -1721, -1713)+across(core.offset(3.5), -1711.6, -1704)
    s += turned([(-1792.6, 10), (-1792.6, 13.6), (-1784, 14.6), (-1776, 17), (-1757, 21), (-1757, 5), (-1792.6, 5)], c, (1, 0, 0), 56)      # nasul axului
    s += cylinder(at(-1766, GEAR2), at(-1757, GEAR2), 11, 14, 40)
    hexes = []
    for k in range(6):                                      # șuruburile capacului
        a = np.pi/3*k+.35
        q = (OIL+GEAR2)/2+np.array([np.cos(a)*36, np.sin(a)*36])
        q = q if np.hypot(*(q-OIL)) < 29 or np.hypot(*(q-GEAR2)) < 29 else (q+(OIL+GEAR2)/2*0+(q-(OIL+GEAR2)/2)*-.12)
        s += Manifold.batch_hull([cylinder(at(-1721, q), at(-1713, q), 6, n=24), cylinder(at(-1721, (q+(OIL+GEAR2)/2)/2), at(-1713, (q+(OIL+GEAR2)/2)/2), 6, n=24)])
        s += Manifold.batch_hull([cylinder(at(-1711.6, q), at(-1704, q), 6, n=24), cylinder(at(-1711.6, (q+(OIL+GEAR2)/2)/2), at(-1704, (q+(OIL+GEAR2)/2)/2), 6, n=24)])
        hexes.append(nut(at(-1704, q), at(-1699.6, q), 10))
    # brațele de prindere: urechi verticale sub linia băii, legate de carcasă prin grinzi cu nervuri
    eye = lambda e, r=9.: cylinder((e[0], JOINT-15, e[1]), (e[0], JOINT-.6, e[1]), r, n=36)
    for e, roots in ((EYES[0], [(-1754, y+6, z-20), (-1754, y-16, z-16), (-1730, y+4, z-22)]), (EYES[1], [(-1754, y+14, z+16), (-1754, y-14, z+38), (-1738, y+4, z+30)]), (EYES[2], [(-1714, y+14, z+16), (-1714, y-14, z+38), (-1736, y+4, z+30)])):
        top = [(e[0]+dx, yy, e[1]+dz) for dx, dz in ((-7, 0), (7, 0), (0, -7), (0, 7)) for yy in (JOINT-14, JOINT-7)]
        for r0, r1 in ((0, 1), (0, 2)):
            pts = [tuple(np.array(roots[q])+[0, 0, w]) for q in (r0, r1) for w in (-2.4, 2.4)]
            s += hull([p for p in top if abs(p[1]-(JOINT-14)) < 9]+pts) if r0 == 0 and r1 == 2 else hull([(e[0]-3, JOINT-13, e[1]), (e[0]+3, JOINT-13, e[1]), (e[0]-3, JOINT-5, e[1]), (e[0]+3, JOINT-5, e[1])]+pts)
        s += eye(e)
    s += hull([(x, yy, 92+w) for x in (-1766, -1712) for yy in (JOINT-14, JOINT-5) for w in (-3, 3)])                  # puntea dintre urechile din stânga
    # tubul de aspirație și clopotul sorbului, orizontal în mașină
    start = np.array([-1706., GEAR2[1]-3, GEAR2[0]-28])
    neck = SUMP+UPB*24
    path = curve([tuple(start+[-14, 6, 6]), tuple(start+[6, 0, 0]), tuple((start+neck)/2+[0, 4, 0]), tuple(neck+[-22, 6, 0]), tuple(neck)], 5, 30)
    s += pipe(path, 12.5, 12.5, 32, 6)
    bell = turned([(4, 27), (4, 30.5), (8, 30.5), (10, 28.5), (17, 24), (26, 14), (32, 9), (34, 0), (31, 0), (24, 10), (15, 20), (8, 26)], SUMP, UPB, 72)
    s += bell
    s -= pipe(path[2:], 9.8, 9.8, 28, 6) ^ (Manifold.cube([400, 400, 400], True).translate([-1500., 200., 0.]))
    s += bell-pipe(path[2:], 9.8, 9.8, 28, 6)
    # bosajul supapei, vertical, pe marginea dinspre tub
    v0, v1 = valve_axis()
    s += cylinder(v0-UP*2, v1, 14.6, 15.2, 40)
    s -= cylinder(v0+UP*8, v1-UP*6, 9.1, n=36)
    lug = SUMP+UPB*21+A(27, 0, 0)
    s += hull([tuple(lug+A(x, 0, w)+UPB*h) for x in (-14, 1) for w in (-8, 8) for h in (-7, 8)])-cylinder(lug-[20, 0, 0], lug+[6, 0, 0], 3.2, n=20)
    for e in EYES:
        s -= cylinder((e[0], JOINT-40, e[1]), (e[0], JOINT+5, e[1]), 4.4, n=28)
    s -= cylinder(at(-1800, OIL), at(-1756, OIL), 7.6, n=36)
    shaft = cylinder(at(NOSE, OIL), at(-1710, OIL), 7.5, n=36)+cylinder(at(OILX-1.4, OIL), at(NOSE, OIL), 5.1, n=28)
    screws, washers = [], []
    for x, zz, _ in EYES:
        screws.append(cylinder((x, JOINT-25, zz), (x, JOINT-16.4, zz), 6.5, n=28)-cylinder((x, JOINT-27, zz), (x, JOINT-20, zz), 3.4, n=6)+cylinder((x, JOINT-17, zz), (x, JOINT+14, zz), 3.95, n=20))
        washers.append(cylinder((x, JOINT-16.4, zz), (x, JOINT-15, zz), 7.4, n=28)-cylinder((x, JOINT-18, zz), (x, JOINT-13, zz), 4.2, n=20))
    x, zz, _ = EYES[0]
    sleeve = cylinder((x, JOINT-6, zz), (x, JOINT+7, zz), 5.6, n=28)-cylinder((x, JOINT-8, zz), (x, JOINT+9, zz), 4.2, n=24)
    sieve = turned([(3.2, 0), (3.2, 26.8), (4.2, 26.8), (4.2, 0)], SUMP, UPB, 56)
    return {ALU: [s], MACH: [shaft, sleeve], STEEL: [*screws, *hexes], 18: washers, SIEVE: [sieve]}


UP = np.array([0, 1., 0])


def valve_axis():
    p = A(-1697, GEAR2[1]-34, GEAR2[0]-12)
    return p, p+UP*44


def valve():
    """Supapa de suprapresiune: bușon 249, știft 250, arc 251 și piston 252."""
    a, b = valve_axis()
    plug = nut(a-UP*13, a-UP*4, 27)+cylinder(a-UP*4, a-UP*2, 16, n=40)+cylinder(a-UP*2, a+UP*9, 9, n=36)
    pin = cylinder(a+UP*9, a+UP*22, 2.6, n=20)
    spring = pipe([tuple(a+UP*(10+k*.27)+[5.4*np.cos(k*np.pi/6), 0, 5.4*np.sin(k*np.pi/6)]) for k in range(73)], .85, .85, 8, 2)
    piston = cylinder(a+UP*24, a+UP*36, 8.6, n=36)-cylinder(a+UP*23, a+UP*33, 6.6, n=28)
    return {STEEL: [plug], MACH: [pin, spring, piston]}


def support():
    """Suportul 265 al sorbului: furcă turnată, prinsă de sorb (266) și de capacul palierului (267)."""
    lug = SUMP+UPB*21+A(29, 0, 0)
    tops = [A(-1540, 330.4, -20), A(-1540, 330.4, 24)]
    s = hull([tuple(lug+A(x, 0, w)+UPB*h) for x in (0, 7) for w in (-9, 9) for h in (-9, 6)])
    for t in tops:
        g = np.sign(t[2]-2)
        knee = lug+(t-[0, 9, 0]-lug)*((292-lug[1])/(t[1]-9-lug[1]))                      # brațul se îndoaie înainte de contragreutate
        mid = [(x, knee[1]+h, knee[2]+w) for x in (t[0]-6.5, t[0]+1) for h in (-5, 5) for w in (-6, 6)]
        s += hull([tuple(lug+A(x, 0, g*w)+UPB*h) for x in (0, 7) for w in (0, 9) for h in (-2, 7)]+mid)+hull(mid+[tuple(t+A(x, h, w)) for x in (-6.5, 1) for h in (-14, -5) for w in (-6, 6)])
        s += hull([tuple(t+A(x, h, w)) for x in (-6.5, 7) for h in (-8, 0) for w in (-7, 7)])
    s -= cylinder(lug-[2, 0, 0], lug+[9, 0, 0], 3.4, n=20)
    bolts = [nut(lug+[8.6, 0, 0], lug+[13, 0, 0], 10)+cylinder(lug-[14, 0, 0], lug+[8.6, 0, 0], 3.1, n=18)+cylinder(lug+[7.1, 0, 0], lug+[8.5, 0, 0], 5.8, n=24)]
    for t in tops:
        bolts.append(nut(t-[0, 14, 0], t-[0, 9.5, 0], 10)+cylinder(t-[0, 9.5, 0], t+[0, 9, 0], 3, n=18)+cylinder(t-[0, 9.5, 0], t-[0, 8.1, 0], 5.8, n=24))
    return {ALU: [s], STEEL: bolts}


def sensor(z=0):
    """Senzorul de nivel (124 542 00 17): capac oval cu mufă, inel 37,2 × 3,2 și două șuruburi, în bosajul băii."""
    c = SENSOR+[0, 0, z+3]
    o = A(0, 0, 1)
    lid = Manifold.batch_hull([cylinder(c, c+o*5, 24.5, n=56), *[cylinder(c+[g*32, 0, 0], c+[g*32, 0, 0]+o*5, 8, n=28) for g in (-1, 1)]])
    lid += turned([(5, 0), (5, 21), (15, 18.5), (18, 16), (18, 0)], c, o, 48)
    socket = hull([tuple(c+A(x, h, 0)+o*q) for x in (-11, 11) for h, q in ((-8, 8), (-8, 17), (-34, 8), (-34, 17))])
    socket -= hull([tuple(c+A(x, h, 0)+o*q) for x in (-9.3, 9.3) for h, q in ((-22, 9.7), (-22, 15.3), (-36, 9.7), (-36, 15.3))])
    lid += socket
    inside = cylinder(c-o*26, c, 17.6, n=48)-cylinder(c-o*24, c-o*3, 15.8, n=40)
    inside -= hull([tuple(c+A(x, h, 0)-o*q) for x in (-30, 30) for h in (-6, 6) for q in (8, 20)])
    float_ = cylinder(c-o*21, c-o*8, 11, n=36)
    ring = turned([(-3.3, 17.8), (-3.3, 20.5), (-.2, 20.5), (-.2, 17.8)], c, o, 56)
    bolts = [nut(c+[g*32, 0, 0]+o*6.6, c+[g*32, 0, 0]+o*11, 10)+cylinder(c+[g*32, 0, 0]+o*5, c+[g*32, 0, 0]+o*6.6, 7, n=28)+cylinder(c+[g*32, 0, 0]-o*9, c+[g*32, 0, 0]+o*5, 3, n=18) for g in (-1, 1)]
    return {BLACK: [lid, inside], 213: [float_], RUB: [ring], PASS: bolts}


def jets():
    """Duzele care stropesc pistoanele (601 180 08 43), prinse pe marginea de jos a fiecărui cilindru."""
    steel, screws = [], []
    for x in BORES:
        foot = A(x+20, 465, 60)                          # marginea de jos a cilindrului, în afara drumului contragreutăților și al bielei
        block = hull([tuple(foot+A(a, h, w)) for a in (-7, 13) for h in (-7, 0) for w in (-7, 7)])
        line = curve([tuple(foot+A(0, -4, -5)), tuple(foot+A(-5, -6, -12)), tuple(foot+A(-10, -8.8, -16)), tuple(foot+A(-12, -7.6, -18.3))], 2, 8)
        steel.append(block+pipe(line, 1.9, 1.9, 14, 5)-pipe(line[-4:], 1., 1., 10, 3))
        screws.append(cylinder(foot+[8, -12, 0], foot+[8, -7, 0], 4.6, n=20)-cylinder(foot+[8, -13, 0], foot+[8, -9, 0], 2.2, n=6)+cylinder(foot+[8, -7, 0], foot+[8, 10, 0], 2.4, n=16))
    return {PASS: steel, STEEL: screws}


def parts():
    import noduri
    T = lambda g: {m: [tilted(s) for s in q] for m, q in g.items()}
    made = dict(pompa=pump(), supapa=valve(), suport_sorb=support(), pinion_pompa=gear(), lant_pompa=chain(PATH, LINKS, OILX, rows=(0,), half=4.75), patina_pompa=lever(), duze=jets())
    return {noduri.ID[k]: T(g) for k, g in made.items()}


def patch(atlas):
    """Senzorul se așază după ce baia și-a primit forma."""
    from forms import merge, mesh
    import noduri
    g = sensor(0)
    atlas.parts(noduri.ID['senzor'])[:] = [atlas.primitive(m, *merge(*[mesh(tilted(s), 34) for s in q])) for m, q in g.items()]


print(f'lanțul pompei: {LENGTH/PITCH:.3f} zale, patina la {GAP:.1f} mm')
