"""Capacul motorului 798 și bușonul de ulei 799, refăcute după cele două fotografii ale proprietarului.

Capacul este o fâșie îngustă, lipită de marginea din dreapta a chiulasei; spre injectoare rămâne chiulasa la vedere.
Partea din spate este plată, cu trei nervuri și o stea. Un prag o desparte de partea din față, în care stă îngropat
bușonul. În față, brațul în L acoperă lanțul. În catalogul din depozit nu există planșa grupei 01, așa că formele vin
numai din fotografii. Cotele sunt estimate: lungimea și locul arborelui cu came sunt cele ale modelului.
"""
from bay import *
from front import ARM, FACE, GASKET, rings

COVER, CAP = 113, 114
FLOOR, RIM = 711., 738.3                     # fundul chiulasei și marginea ei ridicată
LEFT, RIGHT = -104., 52.
OIL = np.array([-1711., 0., -44.])
VENT = np.array([-1647., 801., -44.])
STAR = np.array([-1300., 788.6, -29.])
STEP = -1563.


def shell(rows, top):
    """Înfășurătoare din dreptunghiuri rotunjite; ultimul rând urmează înălțimea `top(x)`."""
    pts = []
    for y, x0, x1, z0, z1, r in rows:
        q = rounded(x1-x0, z1-z0, r, 6)+[(x0+x1)/2, (z0+z1)/2]
        pts.append(np.c_[q[:, 0], np.full(len(q), y) if y > 0 else top(q[:, 0])+y, q[:, 1]])
    return hull(np.vstack(pts))


def cover():
    flat = lambda x: np.full(len(x), 789.)
    slope = lambda x: np.interp(x, [-1720, STEP], [803.5, 797])
    crest = lambda top: lambda z: np.minimum(top, top-.06*(z-40))
    rear = shell([(RIM+1.6, -1790, -1210, LEFT, RIGHT, 8), (770, -1790, -1211, LEFT+3, RIGHT-3, 12),
                  (783, -1790, -1214, LEFT+7, 44, 14), (-1.6, -1790, -1218, LEFT+12, 37, 14), (0, -1790, -1223, LEFT+17, 31, 14)], flat)
    raised = shell([(RIM+1.6, -1790, STEP+4, LEFT, RIGHT, 8), (770, -1790, STEP+3, LEFT+2, RIGHT-1, 12),
                    (-10, -1790, STEP+1.5, LEFT+5, 47, 14), (-1.8, -1790, STEP, LEFT+10, 41, 12), (0, -1790, STEP-3.5, LEFT+15, 36, 12)], slope)
    front = rings([(GASKET+1, FACE, -1716, -107, RIGHT, 9), (738, FACE, -1716, -107, RIGHT, 10), (770, FACE+4, -1716, -102, RIGHT-1, 14),
                   (790, FACE+5, -1716, -96, 48, 14), (800, FACE+9, -1716, -90, 42, 14), (804, FACE+16, -1716, -84, 36, 12)])
    arm = rings([(GASKET+1, FACE, -1748, 0, ARM, 11), (738, FACE, -1748, 0, ARM, 12), (756, FACE+4, -1749, 0, ARM-2, 13),
                 (crest(792), FACE+9, -1752, 0, ARM-7, 14), (crest(802), FACE+19, -1758, 0, ARM-15, 14)])
    # Racordul dintre braț și fâșie, apoi peretele din dreapta, care coboară în jgheabul chiulasei.
    corner = hull([(x, y, z) for x, z in ((-1754, 40), (-1754, 84), (-1712, 40)) for y in (FLOOR+.4, 770)]+[(-1758, 795, 40), (-1758, 789, 78), (-1724, 793, 40)])
    corner -= hull([(-1712+30*np.cos(a), y, 84+32*np.sin(a)) for a in np.linspace(0, 2*np.pi, 48) for y in (700, 800)])
    skirt = box((-1754, FLOOR+.4, RIGHT-4), (-1220, RIM+4, RIGHT))+box((-1755, FLOOR+.4, 40), (-1748.5, RIM+4, 89.4))
    foot = box((-1746, FLOOR+.4, RIGHT-4), (-1221, FLOOR+3, RIGHT+2.2))
    solid = rear+raised+front+arm+corner+skirt+foot
    # Interiorul gol: arborele cu came și lagărele lui, apoi pinionul, lanțul și patina.
    solid -= shell([(700, -1753, -1216, LEFT+4.5, RIGHT-4, 6), (768, -1753, -1216, LEFT+7, RIGHT-6.5, 8), (778, -1753, -1220, LEFT+11, 40, 10), (784, -1753, -1225, LEFT+17, 30, 10)], flat)
    solid -= rings([(GASKET-4, -1809, -1755, -64, 47, 6), (770, -1808, -1755, -64, 49, 6), (795, -1803, -1755, -60, 34, 6), (800.5, -1801, -1757, -52, 26, 6)])
    solid -= rings([(GASKET-4, -1809, -1755, 0, ARM-5, 6), (744, -1807, -1755, 0, ARM-6, 6), (780, -1801, -1757, 0, 70, 6)])-cylinder((FACE+8, 735.5, 88), (FACE+8, 810, 88), 16.5, n=40)
    solid -= cylinder((-1760, 738, 0), (-1745, 738, 0), 26, n=40)+cylinder((-1811.5, 738, 0), (-1800, 738, 0), 20, n=40)
    solid -= box((-1770, 700, -112), (-1205, RIM, 112))-box((-1754.6, 690, -89.6), (-1219.6, 750, 89.6))     # marginea chiulasei
    # Locașul bușonului, deschis spre galeria de evacuare, și gaura cotului de aerisire.
    solid -= turned([(794, 39), (798, 40), (803, 42.5), (812, 46)], OIL, (0, 1, 0), 72)
    solid -= hull([(OIL[0]+w*np.cos(t), y, z+w*np.sin(t)) for y, w in ((796, 20), (812, 28)) for t in np.linspace(0, 2*np.pi, 32) for z in (OIL[2], -125)])
    solid -= cylinder(VENT-[0, 12, 0], VENT+[0, 8, 0], 22, n=48)
    solid += cylinder(OIL+[0, 787, 0], OIL+[0, 796.5, 0], 30, n=48)
    ribs = []
    for z, x0 in ((-66, -1636), (-29, -1612), (8, -1606)):
        for a, b, y in ((x0, STEP-8, slope), (STEP+4, -1340, flat)):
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
    for x in (-1722, -1602, -1420, -1262):               # prinderile de pe marginea din dreapta mașinii, cu tampon de cauciuc
        solid += hull([(x+a, y, z) for a, z in ((-11, LEFT+4), (11, LEFT+4), (-6, LEFT-4), (6, LEFT-4)) for y in (RIM+1.6, RIM+7)])
        black.append(turned([(0, 7.6), (5, 7.6), (7, 6)], (x, RIM+7, LEFT+1), (0, 1, 0), 28))
        bolts.append(nut((x, RIM+14, LEFT+1), (x, RIM+20, LEFT+1), 10))
        solid -= cylinder((x, RIM+7, LEFT+1), (x, 780, LEFT+1), 8.2, n=32)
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
    return {
        798: 'Capac îngust în L: spate plat cu trei nervuri și stea, prag, locaș adânc pentru bușon și braț peste lanț, ca pe mașina proprietarului',
        799: 'Bușon îngropat în capac, cu mâner lat și text alb',
    }
