"""Capacul motorului 798 și bușonul de ulei 799, refăcute după cele două fotografii ale proprietarului.

Capacul este o fâșie îngustă, lipită de marginea din dreapta a chiulasei; spre injectoare rămâne chiulasa la vedere.
Partea din spate este plată, cu trei nervuri și o stea. Un prag o desparte de partea din față, în care stă îngropat
bușonul. În față, brațul în L acoperă lanțul. În catalogul din depozit nu există planșa grupei 01, așa că formele vin
numai din fotografii. Cotele sunt estimate: lungimea și locul arborelui cu came sunt cele ale modelului.
"""
from bay import *
from manifold3d import Mesh, triangulate
from front import ARM, FACE, GASKET, rings

COVER, CAP = 113, 114
FLOOR, RIM = 711., 738.3                     # fundul chiulasei și marginea ei ridicată
LEFT, RIGHT = -104., 38.                     # fotografiile dau o fâșie și mai îngustă, dar capacele lagărelor trebuie să încapă
OIL = np.array([-1724., 0., -41.])
VENT = np.array([-1661., 801., -41.])
STAR = np.array([-1303., 788.6, -36.])
STEP = -1563.


def arc(c, r, start, end, m=9):
    t = np.radians(np.linspace(start, end, m))
    return np.c_[c[0]+r*np.cos(t), c[1]+r*np.sin(t)]


def outline(x0, xb, x1, z0, zr, z1, r, inner, rear):
    """Conturul în L văzut de sus: brațul între x0 și xb, fâșia până la x1; colțul interior are raza `inner`."""
    return np.vstack([arc((x0+r, z0+r), r, 270, 180), arc((x0+r, z1-r), r, 180, 90), arc((xb-r, z1-r), r, 90, 0),
                      arc((xb+inner, zr+inner), inner, 180, 270), arc((x1-rear, zr-rear), rear, 90, 0), arc((x1-r, z0+r), r, 0, -90)])


def stack(levels):
    """Leagă contururi cu același număr de puncte, unul peste altul, și închide capetele."""
    n = len(levels[0][1])
    v = np.vstack([np.c_[q[:, 0], np.full(n, y), q[:, 1]] for y, q in levels])
    f = [t for k in range(len(levels)-1) for i in range(n) for j in [(i+1) % n]
         for t in ((k*n+i, k*n+j, (k+1)*n+i), (k*n+j, (k+1)*n+j, (k+1)*n+i))]
    f = np.array(f)
    for k, up in ((0, False), (len(levels)-1, True)):
        t = n-1-np.asarray(triangulate([levels[k][1][::-1].astype(float)]), int)     # cere sens trigonometric
        w = levels[k][1][t]
        side = np.cross(w[:, 1]-w[:, 0], w[:, 2]-w[:, 0])                # x × z este −y
        t = np.where(((side < 0) == up)[:, None], t, t[:, ::-1])
        f = np.vstack([f, t+k*n])
    m = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    assert m.status().name == 'NoError' and m.volume() > 0, m.status()
    return m


def cover():
    flat = lambda x: np.full(len(x), 789.)
    slope = lambda x: np.interp(x, [-1770, STEP], [805.5, 797])
    # Fâșia din spate: pereți puțin înclinați și umeri moi.
    def strip(d):
        x0, x1, z0, z1, r, k = -1700, -1210-d*.8, LEFT+d, RIGHT-d*.95, 12-.3*d, 20-.3*d
        return np.vstack([arc((x0+2, z0+2), 2, 270, 180), arc((x0+2, z1-2), 2, 180, 90), arc((x1-k, z1-k), k, 90, 0), arc((x1-r, z0+r), r, 0, -90)])
    rear = stack([(y, strip(d)) for y, d in ((RIM+1.6, 0), (768, 3), (778, 5), (783, 8), (786.4, 12), (788.3, 17), (789, 23))])
    # Partea din față, ridicată: o singură înfășurătoare în L, cu colțul interior rotunjit.
    raised = stack([(y, outline(FACE+f, -1748-d*.45, STEP+4-d*.42, LEFT-2+d*.95, RIGHT-d*.95, ARM-d, 12-.25*d, 9+.4*d, 11-.25*d))
                    for y, f, d in ((GASKET+1, 0, 0), (742, 0, .5), (768, 2, 3), (784, 4, 5), (792, 6, 8), (797.5, 8, 12), (801.5, 11, 16), (804.2, 15.5, 21), (805.5, 22, 28))])
    drop = lambda v: np.interp(v[1], [742, 797], [0, 1])*(805.5-slope(np.array([v[0]]))[0]+.045*max(v[2]-20, 0))
    raised = raised.refine_to_length(14).warp(lambda v: (v[0], v[1]-drop(v), v[2]))
    skirt = box((-1750, FLOOR+.4, RIGHT-4), (-1230, RIM+4, RIGHT))+box((-1755, FLOOR+.4, RIGHT-4), (-1748.5, RIM+4, 89.4))
    foot = box((-1746, FLOOR+.4, RIGHT-4), (-1230, FLOOR+3, RIGHT+2.2))
    solid = rear+raised+skirt+foot
    # Interiorul gol: arborele cu came și lagărele lui, apoi pinionul, lanțul și patina.
    solid -= rings([(700, -1753, -1216, LEFT+4.5, RIGHT-4, 6), (768, -1753, -1216, LEFT+7, RIGHT-6, 8), (778, -1753, -1220, LEFT+11, RIGHT-11, 10), (783, -1753, -1228, LEFT+18, RIGHT-18, 10)])
    solid -= rings([(GASKET-4, -1809, -1755, -64, 47, 6), (770, -1808, -1755, -64, 49, 6), (795, -1803, -1755, -60, 34, 6), (800.5, -1801, -1757, -52, 26, 6)])
    solid -= rings([(GASKET-4, -1809, -1755, 0, ARM-5, 6), (744, -1807, -1755, 0, ARM-6, 6), (780, -1801, -1757, 0, 70, 6)])-cylinder((FACE+8, 735.5, 88), (FACE+8, 810, 88), 16.5, n=40)
    solid -= cylinder((-1760, 738, 0), (-1745, 738, 0), 26, n=40)+cylinder((-1811.5, 738, 0), (-1800, 738, 0), 20, n=40)
    solid -= box((-1770, 700, -112), (-1205, RIM, 112))-box((-1754.6, 690, -89.6), (-1219.6, 750, 89.6))     # marginea chiulasei
    # Locașul bușonului, deschis spre galeria de evacuare, și gaura cotului de aerisire.
    solid -= turned([(794, 38.5), (797, 39.5), (800, 41), (803, 43.5), (806, 48), (812, 56)], OIL, (0, 1, 0), 96)
    solid -= hull([(OIL[0]+w*np.cos(t), y, z+w*np.sin(t)) for y, w in ((796, 20), (812, 28)) for t in np.linspace(0, 2*np.pi, 32) for z in (OIL[2], -125)])
    solid -= cylinder(VENT-[0, 12, 0], VENT+[0, 8, 0], 20.5, n=48)
    solid += cylinder(OIL+[0, 787, 0], OIL+[0, 796.5, 0], 30, n=48)+cylinder(OIL+[0, 788, 0], OIL+[0, 794.2, 0], 42, n=72)
    ribs = []
    for z, x0 in ((-74, VENT[0]-6), (-39, VENT[0]+27), (-6, VENT[0]+50)):   # se opresc la cot, ca în fotografie
        for a, b, y in ((x0, STEP-9, slope), (STEP+4, -1342, flat), (-1264, -1240, flat)):
            ya, yb = y(np.array([a, b], float))
            ribs.append(hull([(x, h+d, z+w) for x, h in ((a, ya), (b, yb)) for d, g in ((-1, 2.4), (.8, 2.), (1.6, 1.)) for w in (-g, g)]))
    star = [cylinder(STAR, STAR+[0, 2, 0], 31, 30, 72)-cylinder(STAR-[0, 1, 0], STAR+[0, 4, 0], 28, n=72)]
    for a in np.radians([0, 120, 240]):                                  # brațul din față-spate privește spre bord
        d, w = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        star.append(hull([STAR+d*29, STAR+d*29+[0, .8, 0], STAR+w*4.4, STAR-w*4.4, STAR-d*3.6, STAR+[0, 2.6, 0]]))
    solid += union(ribs)+union(star)
    bolts, black = [], []
    for z in (-84, 88):                                  # locașurile șuruburilor din fața înclinată
        solid -= cylinder((FACE+9, 739, z), (FACE-3, 805, z), 12.5, 14.5, 40)
        bolts.append(nut((FACE+10, 739, z), (FACE+10, 746, z), 13)+cylinder((FACE+10, 737.5, z), (FACE+10, 740, z), 9.5, n=28))
    for x in (-1735, -1622, -1420, -1262):               # prinderile de pe marginea din dreapta mașinii, cu tampon de cauciuc
        solid += hull([(x+a, y, z) for a, z in ((-11, LEFT+4), (11, LEFT+4), (-6, LEFT-4), (6, LEFT-4)) for y in (RIM+1.6, RIM+7)])
        black.append(turned([(0, 7.6), (5, 7.6), (7, 6)], (x, RIM+7, LEFT+1), (0, 1, 0), 28))
        bolts.append(nut((x, RIM+14, LEFT+1), (x, RIM+20, LEFT+1), 10))
        solid -= cylinder((x, RIM+7, LEFT+1), (x, 780, LEFT+1), 8.2, n=32)
    for x in (-1734, -1537, -1343):                      # și pe partea injectoarelor, între ele
        solid += hull([(x+a, y, z) for a, z in ((-12, RIGHT-3), (12, RIGHT-3), (-7, RIGHT+13), (7, RIGHT+13)) for y in (RIM-3, RIM+3)])
        bolts.append(turned([(0, 9), (2, 9), (2, .5), (0, .5)], (x, RIM+3, RIGHT+5), (0, 1, 0), 28)+nut((x, RIM+4, RIGHT+5), (x, RIM+10.5, RIGHT+5), 10))
    seal = rings([(GASKET-2, FACE-1, -1769, -108, 104, 10), (GASKET+1.4, FACE-1, -1769, -108, 104, 10)])
    seal += rings([(GASKET-2, FACE-1, -1769, 0, ARM+1.5, 12), (GASKET+1.4, FACE-1, -1769, 0, ARM+1.5, 12)])
    seal -= box((-1806, 700, -90), (-1600, 740, 118))
    seal += (rbox((-1767, RIM, LEFT-1), (-1209, RIM+1.6, -1), 6)-box((-1752, 730, LEFT+4), (-1215, 750, 10)))
    seal += box((-1214, RIM, -4), (-1209, RIM+1.6, RIGHT+1))+box((-1767, RIM, -4), (-1755.5, RIM+1.6, 100))
    return {COVER: [solid], STEEL: bolts, RUBBER: [seal]+black}


# ---------------------------------------------------------------- bușonul
def write(text, matrix, size, weight=.1):
    """Text mărunt, cu litere mici, din linii; înălțimea x este 0,66 din majusculă."""
    o = [(.25, .66), (.06, .56), (0, .33), (.06, .1), (.25, 0), (.44, .1), (.5, .33), (.44, .56), (.25, .66)]
    dots = [[(.12, .84), (.12, .92)], [(.38, .84), (.38, .92)]]
    a = [o, [(.5, .66), (.5, 0)]]
    n = [[(0, 0), (0, .66)], [(0, .48), (.16, .64), (.34, .64), (.44, .5), (.44, 0)]]
    u = [[(0, .66), (0, .18), (.12, .02), (.3, .02), (.46, .18)], [(.46, .66), (.46, 0)]]
    big = [(.36, 1), (.1, .86), (0, .5), (.1, .14), (.36, 0), (.62, .14), (.72, .5), (.62, .86), (.36, 1)]
    m = [[(0, 0), (0, .66)], [(0, .5), (.13, .64), (.27, .64), (.36, .5), (.36, 0)], [(.36, .5), (.5, .64), (.63, .64), (.72, .5), (.72, 0)]]
    glyph = {'a': (a, .5), 'b': ([o, [(0, 1), (0, 0)]], .5), 'c': ([[(.46, .56), (.25, .66), (.06, .56), (0, .33), (.06, .1), (.25, 0), (.46, .1)]], .44),
             'd': ([o, [(.5, 1), (.5, 0)]], .5), 'e': ([[(.02, .36), (.48, .36), (.44, .56), (.25, .66), (.06, .56), (0, .33), (.06, .1), (.25, 0), (.46, .1)]], .48),
             'f': ([[(.3, 1), (.16, .94), (.12, .8), (.12, 0)], [(0, .64), (.28, .64)]], .28), 'g': ([o, [(.5, .66), (.5, -.16), (.36, -.28), (.1, -.24)]], .5),
             'h': ([[(0, 0), (0, 1)], n[1]], .44), 'i': ([[(.04, 0), (.04, .66)], [(.04, .86), (.04, .96)]], .08), 'l': ([[(.04, 0), (.04, 1)]], .08),
             'm': (m, .72), 'n': (n, .44), 'o': ([o], .5), 'r': ([[(0, 0), (0, .66)], [(0, .46), (.14, .64), (.3, .64)]], .3),
             's': ([[(.4, .56), (.24, .66), (.06, .58), (.06, .42), (.36, .26), (.38, .1), (.2, 0), (0, .1)]], .4),
             't': ([[(.12, .9), (.12, .12), (.2, 0), (.3, .02)], [(0, .64), (.28, .64)]], .28), 'u': (u, .46), 'v': ([[(0, .66), (.22, 0), (.44, .66)]], .44),
             'x': ([[(0, 0), (.42, .66)], [(0, .66), (.42, 0)]], .42), 'ä': (a+dots, .5), 'ü': (u+dots, .46), 'B': ([[(0, 0), (0, 1), (.42, 1), (.54, .86), (.54, .66), (.42, .53), (0, .53)], [(.42, .53), (.58, .4), (.58, .14), (.44, 0), (0, 0)]], .58),
             'G': ([[(.66, .82), (.36, 1), (.1, .86), (0, .5), (.1, .14), (.36, 0), (.68, .14), (.68, .48), (.4, .48)]], .7), 'M': ([[(0, 0), (0, 1), (.37, .3), (.74, 1), (.74, 0)]], .74),
             'T': ([[(0, 1), (.62, 1)], [(.31, 1), (.31, 0)]], .62), 'Ö': ([big, [(.24, 1.14), (.24, 1.24)], [(.48, 1.14), (.48, 1.24)]], .72)}
    out, x = [], 0
    for c in text:
        if c == ' ':
            x += .36
            continue
        lines, width = glyph[c]
        out += [band([((x+a)*size, b*size) for a, b in q], weight*size/2, -.25, .3) for q in lines]
        x += width+.2
    return union(out).transform(matrix), x*size


def oil_cap():
    """Disc adânc în locaș, cu mâner lat în formă de barcă, și textul alb de pe el."""
    disc = turned([(797, 33), (799, 35), (804, 35), (806, 33.5), (806, .5)], OIL, (0, 1, 0), 72)
    disc -= turned([(803, 30.5), (808, 31.5)], OIL, (0, 1, 0), 64)-turned([(803, .5), (803.2, 28)], OIL, (0, 1, 0), 24)
    turn = np.radians(14)                                                  # mânerul: puțin rotit față de axa motorului
    along, side = np.array([-np.cos(turn), 0, np.sin(turn)]), np.array([np.sin(turn), 0, np.cos(turn)])
    at = lambda a, b, y: OIL+along*a+side*b+[0, y, 0]
    outline = [(-33, 9), (-24, 17), (0, 20), (24, 17), (33, 9)]
    pts = []
    for y, k in ((802, 1.), (811.5, .97), (813.5, .92)):
        pts += [at(a*k, s*b*k, y) for a, b in outline for s in (-1, 1)]
    grip = hull(pts) ^ cylinder(OIL+[0, 790, 0], OIL+[0, 820, 0], 34, n=72)
    text = []
    for words, bold, b, start in (('Bei Ölstand über', 'max', 12.4, -24), ('Gefahr von Motorschäden', '', 7.4, -25), ('To avoid damage to engine', '', -10.4, -25), ('oil must not exceed', 'max', -15.2, -22)):
        frame = lambda s: np.c_[along, side, [0, 1, 0], at(s, b, 813.5)]
        part, length = write(words, frame(start), 3.1)
        text.append(part)
        if bold:
            text.append(write(bold, frame(start+length+1.4), 3.4, .2)[0])
    return {CAP: [disc+grip], WHITE: [union(text)]}


def update(atlas):
    put(atlas, 798, cover())
    put(atlas, 799, oil_cap())
    caps = []
    for p in atlas.parts(1273):                          # capacele lagărelor, strânse sub fâșia îngustă; șuruburile numai mutate
        v = atlas.data_of(p)[0].copy()
        bolt = p['material'] == STEEL
        v[:, 2] = v[:, 2]-9*np.sign(v[:, 2]) if bolt else v[:, 2]*.75
        caps.append(atlas.place(p, v))
    put(atlas, 1273, {}, caps)
    return {
        1273: 'Capacele lagărelor, mai înguste, ca să încapă sub capacul îngust; estimate',
        798: 'Capac îngust în L: spate plat cu trei nervuri și stea, prag, locaș adânc pentru bușon și braț peste lanț, ca pe mașina proprietarului',
        799: 'Bușon îngropat în capac, cu mâner lat și text alb',
    }
