"""Capacul motorului 798 și bușonul de ulei 799, refăcute după cele două fotografii ale proprietarului.

Capacul este o fâșie îngustă, lipită de marginea din dreapta a chiulasei; spre injectoare rămâne chiulasa la vedere.
Conturul și înălțimea de prindere vin din manualul de reparații (01.10-415/5). Partea din spate este plată, cu trei nervuri și o stea. Un prag o desparte de partea din față, în care stă îngropat
bușonul. În față, brațul în L acoperă lanțul. În catalogul din depozit nu există planșa grupei 01.
Formele vin din fotografii, triangulate cu motorul înclinat la 15°.
"""
from bay import *
from manifold3d import Mesh, triangulate
from engine import TOP

COVER, CAP = 113, 114
FLOOR = TOP+1.3                                          # talpa capacului, deasupra garniturii
LEFT, RIGHT = -93., 32.                      # conturul din planul de strângere: fâșie de 125 mm
FACE, REAR, ARM = -1808., -1225., 118.       # fața, spatele și capătul brațului
PEAK, REST = 829., 790.                      # vârful din față, deasupra pinionului, și spatele plat; pinionul cere cu 4 mm mai mult decât arată fotografiile
OIL = np.array([-1693., 797., -31.])
VENT = np.array([-1630., 818., -33.])
STAR = np.array([-1267., 789.7, -36.])
STEP = -1510.
SIDE = (-1633.5, -1536.5, -1342.5)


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


def surface(x):
    """Înălțimea părții din față: 829 lângă lanț, 800 la prag."""
    return np.interp(x, [-1700, STEP], [PEAK, 800])


def raised(d, down=0.):
    """Partea din față, în L, strânsă cu `d` pe contur și coborâtă cu `down`."""
    rows = [(FLOOR, 0, 0), (772, 0, .5), (790, 1.5, 3), (806, 4, 5), (814, 5, 8), (820, 6.5, 12), (824.5, 9.5, 16), (827.6, 14, 21), (PEAK, 20, 28)]
    m = stack([(y-(down if k else 0), outline(FACE+f+d, -1748-e*.45-d, STEP+4-e*.42-d, LEFT+e*.95+d, RIGHT-e*.95-d, ARM-e-d, 12-.25*e, 9+.4*e, 11-.25*e)) for k, (y, f, e) in enumerate(rows)])
    low = lambda v: np.interp(v[1]+down, [772, 814], [0, 1])*(PEAK-surface(v[0])+.42*max(v[2]-38, 0))
    return m.refine_to_length(14).warp(lambda v: (v[0], v[1]-low(v), v[2]))


def strip(d, down=0.):
    """Fâșia din spate: pereți puțin înclinați și umeri moi."""
    def ring(e):
        x0, x1, z0, z1, r, k = -1600, REAR-e*.8-d, LEFT+e+d, RIGHT-e*.95-d, 12-.3*e, 20-.3*e
        return np.vstack([arc((x0+2, z0+2), 2, 270, 180), arc((x0+2, z1-2), 2, 180, 90), arc((x1-k, z1-k), k, 90, 0), arc((x1-r, z0+r), r, 0, -90)])
    return stack([(y-(down if k else 0), ring(e)) for k, (y, e) in enumerate(((FLOOR, 0), (770, 1.5), (778, 3.5), (783, 6.5), (786.8, 11), (789.2, 16), (REST, 22)))])


def cover():
    solid = strip(0)+raised(0)
    solid -= strip(2.8, 2.4).translate([0, -.5, 0])+raised(2.2, 1.7).translate([0, -.4, 0])
    # Talpa de pe garnitură, cu bordură.
    foot = stack([(FLOOR, outline(FACE, -1748, REAR, LEFT, RIGHT, ARM, 9, 7, 11)), (FLOOR+4.5, outline(FACE, -1748, REAR, LEFT, RIGHT, ARM, 9, 7, 11))])
    foot -= stack([(FLOOR-1, outline(FACE+7, -1754, REAR-7, LEFT+6, RIGHT-6, ARM-7, 7, 7, 9)), (FLOOR+6, outline(FACE+7, -1754, REAR-7, LEFT+6, RIGHT-6, ARM-7, 7, 7, 9))])
    solid += foot
    # Locașul bușonului, deschis spre galeria de evacuare, și gaura cotului de aerisire.
    well = turned([(OIL[1]-3, .5), (OIL[1]-3, 41), (OIL[1]+8, 43.5), (OIL[1]+34, 49), (OIL[1]+34, .5)], [OIL[0], 0, OIL[2]], (0, 1, 0), 96)
    solid += (well ^ (raised(0)+strip(0)))
    solid -= turned([(OIL[1], 38.5), (OIL[1]+3, 39.5), (OIL[1]+10, 41), (OIL[1]+16, 43), (OIL[1]+24, 45), (OIL[1]+31, 49), (OIL[1]+40, 58)], [OIL[0], 0, OIL[2]], (0, 1, 0), 96)
    solid -= hull([(OIL[0]+w*np.cos(t), y, z+w*np.sin(t)) for y, w in ((OIL[1]+9, 20), (OIL[1]+34, 30)) for t in np.linspace(0, 2*np.pi, 32) for z in (OIL[2], -125)])
    solid -= cylinder(VENT-[0, 12, 0], VENT+[0, 12, 0], 20.5, n=48)
    solid += cylinder([OIL[0], OIL[1]-3, OIL[2]], [OIL[0], OIL[1]+2.5, OIL[2]], 30, n=48)
    # Reliefuri: umărul de sub bușon și cele două locașuri de șurub din față.
    ribs, flat = [], lambda x: np.full(len(x), REST)
    for z, x0 in ((-68, VENT[0]+4), (-33, VENT[0]+30), (0, VENT[0]+44)):   # se opresc la cot, ca în fotografie
        for a, b, y in ((x0, STEP-9, surface), (STEP+5, -1305, flat), (-1238, -1234, flat)):
            ya, yb = y(np.array([a, b], float))
            ribs.append(hull([(x, h+d, z+w) for x, h in ((a, ya), (b, yb)) for d, g in ((-1, 2.4), (.8, 2.), (1.6, 1.)) for w in (-g, g)]))
    star = [cylinder(STAR, STAR+[0, 2, 0], 28, 27, 72)-cylinder(STAR-[0, 1, 0], STAR+[0, 4, 0], 25.2, n=72)]
    for a in np.radians([0, 120, 240]):                                  # brațul din față-spate privește spre bord
        d, w = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        star.append(hull([STAR+d*26, STAR+d*26+[0, .8, 0], STAR+w*4., STAR-w*4., STAR-d*3.4, STAR+[0, 2.6, 0]]))
    solid += union(ribs)+union(star)
    bolts, black = [], []
    for z in (-74, 40):                                  # locașurile șuruburilor din fața înclinată
        q = np.array([FACE+5.5, FLOOR+8, z])
        solid += cylinder(q-[0, 8, 0], q+[0, 1, 0], 15, n=36) ^ box((FACE, 700, -120), (-1795, 900, 140))
        solid -= hull([(q[0]+x+w*np.cos(t), y, z+w*np.sin(t)) for y, w, x in ((q[1], 11.5, 0), (q[1], 12, -40), (q[1]+30, 19, -46), (q[1]+24, 12, -12)) for t in np.linspace(0, 2*np.pi, 25)[:-1]])      # scobitură deschisă în față
        bolts.append(nut(q+[0, 1.5, 0], q+[0, 8.5, 0], 13)+cylinder(q, q+[0, 2, 0], 8, n=28))
    for x in (-1733, -1633.5, -1439.5, -1262):               # prinderile de pe marginea din dreapta mașinii, cu tampon de cauciuc
        solid += hull([(x+a, y, z) for a, z in ((-11, LEFT+4), (11, LEFT+4), (-6, LEFT-6), (6, LEFT-6)) for y in (FLOOR, FLOOR+6)])
        q = np.array([x, FLOOR+6, LEFT+1])
        solid -= cylinder(q, q+[0, 50, 0], 8.4, n=32)
        black.append(turned([(0, 7.6), (5, 7.6), (7, 6)], q, (0, 1, 0), 28))
        bolts.append(nut(q+[0, 7, 0], q+[0, 13, 0], 10))
    for x in SIDE:                                       # și pe partea injectoarelor, între ele
        solid += hull([(x+a, y, z) for a, z in ((-12, RIGHT-3), (12, RIGHT-3), (-7, RIGHT+13), (7, RIGHT+13)) for y in (FLOOR, FLOOR+5)])
        q = np.array([x, FLOOR+5, RIGHT+5])
        bolts.append(turned([(0, 9), (2, 9), (2, .5), (0, .5)], q, (0, 1, 0), 28)+nut(q+[0, 1, 0], q+[0, 7.5, 0], 10))
    g = lambda k: outline(FACE-k, -1748+k, REAR+k, LEFT-k, RIGHT+k, ARM+k, 9, 7, 11)
    seal = stack([(TOP, g(1)), (FLOOR, g(1))])-stack([(TOP-1, g(-9)), (FLOOR+1, g(-9))])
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
    o = np.array([OIL[0], OIL[1]-794, OIL[2]])
    disc = turned([(797, 33), (799, 35), (804, 35), (806, 33.5), (806, .5)], o, (0, 1, 0), 72)
    disc -= turned([(803, 30.5), (808, 31.5)], o, (0, 1, 0), 64)-turned([(803, .5), (803.2, 28)], o, (0, 1, 0), 24)
    turn = np.radians(14)                                                  # mânerul: puțin rotit față de axa motorului
    along, side = np.array([-np.cos(turn), 0, np.sin(turn)]), np.array([np.sin(turn), 0, np.cos(turn)])
    at = lambda a, b, y: o+along*a+side*b+[0, y, 0]
    outline = [(-33, 9), (-24, 17), (0, 20), (24, 17), (33, 9)]
    pts = []
    for y, k in ((802, 1.), (811.5, .97), (813.5, .92)):
        pts += [at(a*k, s*b*k, y) for a, b in outline for s in (-1, 1)]
    grip = hull(pts) ^ cylinder(o+[0, 790, 0], o+[0, 820, 0], 34, n=72)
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
    return {
        798: 'Capac îngust în L: spate plat cu trei nervuri și stea, prag, locaș adânc pentru bușon și braț peste lanț, ca pe mașina proprietarului',
        799: 'Bușon îngropat în capac, cu mâner lat și text alb',
    }
