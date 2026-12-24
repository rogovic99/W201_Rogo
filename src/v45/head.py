"""Chiulasa 797 și tot ce stă în ea, după secțiunea 07.1.10-010/24 și planul de strângere 01.10-415/5 din manualul de reparații.

Chiulasa are 143 mm înălțime. Axul cu came stă chiar în planul capacului, injectoarele se înclină 19° spre stânga, iar flanșa
galeriei de admisie este pe fața teșită de lângă ele. Limba din față acoperă lanțul pompei de injecție și poartă ieșirea spre radiator.
Cotele fără măsură scrisă sunt citite din desenele la scară.
"""
from bay import *
from engine import *

PORT = 38.                                            # admisia intră între injectoare, cu 38 mm în spatele axului cilindrului
FLANGE = np.array([688., 68.])                        # (y, z), mijlocul feței teșite
NORMAL = np.array([0, .6, .8])
EXHAUST = (661., -76.)
FRONT, REAR = -1807., -1224.
TONGUE = 187.                                         # capătul limbii din față
HEAD_BOLTS = [(x+a, s*48.) for a in (-48.5,) for x in BORES+[BORES[-1]+97] for s in (-1, 1)]+[(x, s*71.) for x in BORES for s in (-1, 1)]


def slab(points, y0, y1, r=5):
    """Contur (x, z) cu colțuri rotunjite, extrudat pe Y."""
    c = area(points).offset(-r).offset(2*r).offset(-r)
    return c.extrude(y1-y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def plan(d=0.):
    """Conturul capacului: fâșie de 125 mm și brațul în L de deasupra lanțului."""
    return [(FRONT+d, -85+d), (-1757, -85+d), (-1745, -93+d), (REAR-d, -93+d), (REAR-d, 32-d), (-1748-d, 32-d), (-1748-d, 118-d), (FRONT+d, 118-d)]


def casting():
    low, high = DECK+.2, TOP
    section = [(-76, low), (-76, 692), (-98, 692), (-98, 700), (-93, 704), (-93, high), (32, high), (32, 756), (23, 728), (30, 726), (34, 716), (58, 701), (79, 673), (79, 656), (75, 650), (76, low)]
    solid = across(area(section), -1765, REAR)
    solid += slab(plan(), 690, high, 6)
    solid += slab([(FRONT, -78), (-1755, -78), (-1755, 100), (FRONT, 100)], low, 700, 6)
    solid += across(area([(60, low), (169, low), (148, 657), (119, 706), (60, 706)]), FRONT, -1757)      # peretele care acoperă lanțul spre pompa de injecție
    solid += slab([(-1800, 90), (-1722, 60), (-1722, TONGUE), (-1800, TONGUE)], 645, 662, 7)      # limba cu cele două șuruburi b
    solid += slab([(FRONT, 60), (-1735, 60), (-1735, 118), (FRONT, 118)], 655, 705, 6)
    for x in np.arange(-1700, -1230, 97)-32:                          # nervurile feței din dreapta
        solid += box((x-3, 640, -92), (x+3, 700, -70))
    for x in BORES:
        a = np.array([x, *SEAT])
        solid += cylinder(a+AXIS*62, a+AXIS*112, 21, 19.5, 40) ^ box((x-30, 640, 10), (x+30, 735, 90))       # scaunul injectorului
        solid += hull([(x+a_, y, z) for a_ in (-15, 15) for y, z in ((640, 60), (668, 60), (640, 84), (664, 84))])   # bosajul bujiei
        solid += cylinder((x, 621.2, 71), (x, 683, 71), 11, n=32)+cylinder((x, 621.2, -71), (x, 692, -71), 11, n=32)
        o = np.array([x+PORT, *FLANGE])
        solid += hull([o+[a_, 0, 0]+np.array([0, .8, -.6])*b+NORMAL*h for a_, b in ((-34, -13), (-34, 13), (-24, 21), (24, 21), (34, 13), (34, -13), (24, -21), (-24, -21)) for h in (-24, 8)]) ^ box((x-20, 640, 20), (x+90, 725, 110))
        solid += rbox((x-28, EXHAUST[0]-25, EXHAUST[1]-3), (x+28, EXHAUST[0]+25, EXHAUST[1]+8), 10, axis=2)
    for x in (-1633.5, -1536.5, -1342.5):                             # bosajele șuruburilor capacului
        solid += cylinder((x, 722, 37), (x, high, 37), 8, n=28)
    cuts = []
    # Cuva: ax cu came, tacheți și arcuri; puțul lanțului trece prin toată înălțimea.
    cuts.append(slab([(-1752, -85), (REAR-7, -85), (REAR-7, 24), (-1752, 24)], 737, high+1, 6))
    cuts.append(across(area([(-74, low-1), (163, low-1), (142, 656), (113.5, 706), (111, 720), (-74, 720)]), -1801, -1762))
    cuts.append(slab([(-1801, -78), (-1762, -78), (-1762, 111), (-1801, 111)], 706, high+1, 6))
    for x in BORES:
        cuts.append(rbox((x-41, 684, -64), (x+41, 707, 14), 12))
        for s in (-1, 1):
            p = np.array([x+20*s, 0, CAM[1]])
            cuts.append(cylinder(p+[0, 700, 0], p+[0, 740, 0], 19.3, n=36))
            cuts.append(cylinder(p+[0, 640, 0], p+[0, 690, 0], 4.3, n=16))
            cuts.append(cylinder(p+[0, low-1, 0], p+[0, low+4, 0], 19.4, n=36))
            cuts.append(cylinder(p+[0, low+3, 0], p+[0, 650, 0], 16.5, n=28))
        o = np.array([x+PORT, *FLANGE])
        cuts.append(hull([*(o+NORMAL*20+[17*np.cos(t), 13*np.sin(t)*.8, -13*np.sin(t)*.6] for t in np.linspace(0, 2*np.pi, 20)), *(np.array([x+20, 650, CAM[1]+8])+[12*np.cos(t), 0, 9*np.sin(t)] for t in np.linspace(0, 2*np.pi, 20))]))
        cuts.append(hull([*(np.array([x, EXHAUST[0], EXHAUST[1]-8])+[17*np.cos(t), 16*np.sin(t), 0] for t in np.linspace(0, 2*np.pi, 24)), *(np.array([x-18, 648, CAM[1]-6])+[12*np.cos(t), 10*np.sin(t), 0] for t in np.linspace(0, 2*np.pi, 24))]))
        a = np.array([x, *SEAT])
        cuts.append(cylinder(a-AXIS*12, a+AXIS*62.5, 12.2, n=36)+cylinder(a+AXIS*60, a+AXIS*125, 15.6, n=36))
        cuts.append(cylinder((x, 659, 26), (x, 661, 95), 5.4, n=20))
    for x, z in HEAD_BOLTS:
        cuts.append(cylinder((x, low-1, z), (x, high+1, z), 5.6, n=16))
        top = 683 if abs(z) > 60 and z > 0 else 692
        cuts.append(cylinder((x, top, z), (x, 740 if z < 0 else 735, z), 10.6, n=24))
    for x in np.r_[BORES, BORES[-1]+97]-48.5:
        cuts.append(cylinder((x-12, *CAM), (x+12, *CAM), 14.9, n=40))
    solid -= union(cuts)
    for x in np.r_[BORES, BORES[-1]+97]-48.5:                         # scaunele lagărelor, sub planul capacului
        x = np.clip(x, -1742, REAR-16)
        solid += box((x-9, 732, CAM[1]-40), (x+9, high, CAM[1]+30))-cylinder((x-12, *CAM), (x+12, *CAM), 15.1, n=40)-union([cylinder((x, 735, CAM[1]+s*27), (x, high+1, CAM[1]+s*27), 3.9, n=14) for s in (-1, 1)])
    return solid


def bearing_caps():
    caps, bolts = [], []
    for x in np.r_[BORES, BORES[-1]+97]-48.5:
        x = np.clip(x, -1742, REAR-16)
        c = np.array([x, *CAM])
        cap = cylinder(c-[9, 0, 0], c+[9, 0, 0], 17.6, n=48)+rbox(c-[9, 0, 34], c+[9, 9, 33], 4)
        cap = cap ^ box(c+[-20, .15, -50], c+[20, 40, 50])
        caps.append(cap-cylinder(c-[12, 0, 0], c+[12, 0, 0], 15.05, n=48))
        for s in (-1, 1):
            q = c+[0, 9, 27*s]
            bolts.append(cylinder(q-[0, 30, 0], q+[0, 2, 0], 3.7, n=14)+cylinder(q, q+[0, 1.4, 0], 8, n=20)+nut(q+[0, 1, 0], q+[0, 7, 0], 13))
    return {CAST: caps, STEEL: bolts}


def head_bolts():
    out = []
    for x, z in HEAD_BOLTS:
        top = 683 if abs(z) > 60 and z > 0 else 692
        out.append(cylinder((x, 601, z), (x, top, z), 5, n=14)+cylinder((x, top, z), (x, top+10, z), 8.4, n=22)-cylinder((x, top+4, z), (x, top+12, z), 5, n=6))
    for x in (-1792, -1728):
        out.append(cylinder((x, 640, 172), (x, 670, 172), 4, n=14)+nut((x, 670, 172), (x, 678, 172), 13))
    return out


def tappets():
    out = []
    for x in BORES:
        for s in (-1, 1):
            p = np.array([x+20*s, 0, CAM[1]])
            out.append(cylinder(p+[0, 723, 0], p+[0, 748.2, 0], 19, n=40)-cylinder(p+[0, 720, 0], p+[0, 743, 0], 17, n=36))
    return out


def replace(atlas, i, f):
    """Aceleași primitive, cu vârfurile trecute prin f."""
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = [atlas.place(p, f(atlas.data_of(p)[0])) for p in atlas.parts(i)]


VALVES, SPRINGS = range(1276, 1295, 2), range(1277, 1296, 2)
NOZZLES = [(815, 1301, 1302, 1303, 1304), (1305, 1306, 1307, 1308, 1309), (1311, 1312, 1313, 1314, 1315), (1317, 1318, 1319, 1320, 1321), (1323, 1324, 1325, 1326, 1327)]


def update(atlas):
    put(atlas, 797, {CAST: [casting()], ZINC: lifting_eye()})
    put(atlas, 1273, bearing_caps())
    put(atlas, 1274, {STEEL: head_bolts()})
    rise = lambda v: np.c_[v[:, 0], np.interp(v[:, 1], [0, 621.4, 632, 659, 725, 1000], [0, 621.4, 632, 684, 748.3, 1023.3]), v[:, 2]+CAM[1]+5]
    for i in (*VALVES, *SPRINGS):
        replace(atlas, i, rise)
    for i, t in zip(SPRINGS, tappets()):
        mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
        old = [p for p in mesh['primitives']]
        put(atlas, i, {MACHINED: [t]}, old)
    replace(atlas, 1272, lambda v: v+[0, CAM[0]-CAM_OLD[0], CAM[1]-CAM_OLD[1]])
    replace(atlas, 1275, injector)
    for group in NOZZLES:
        for i in group:
            replace(atlas, i, injector)
    # Bujiile: aproape orizontale, cu vârful în precameră, sub flanșa admisiei.
    replace(atlas, 819, lambda v: v+[0, 661-645.5, -38])
    return {
        797: 'Chiulasă de 143 mm înălțime, cu axul cu came în planul capacului, fața teșită pentru admisie, scaunele injectoarelor la 19° și limba din față, după secțiunea și planul din manual',
        1272: 'Axul vechi, urcat în planul de sus al chiulasei',
        1273: 'Capace înguste de lagăr, cu câte două șuruburi',
        1274: 'Cele 22 de șuruburi M10 din planul de strângere, plus două M8 pe limba din față',
        1275: 'Precamerele vechi, scurtate și înclinate la 19°',
        819: 'Bujiile vechi, coborâte lângă fața nouă a chiulasei',
        **{i: 'Supapa veche, cu tija prelungită până sub axul cu came' for i in VALVES},
        **{i: 'Arcul vechi, urcat, cu tachet cilindric hidraulic' for i in SPRINGS},
        **{i: 'Injectorul vechi, scurtat și înclinat la 19°, ca în secțiunea din manual' for g in NOZZLES for i in g},
    }


def lifting_eye():
    """Urechea de ridicare din spatele chiulasei, lângă capac."""
    c = CrossSection.batch_hull([CrossSection.circle(15, 40).translate([60, 800]), area([(44, 712), (76, 712), (76, 718), (44, 718)])])
    c -= CrossSection.batch_hull([CrossSection.circle(6.5, 28).translate([60, 800]), CrossSection.circle(6.5, 28).translate([60, 765])])
    return [across(c, -1228, -1224)+rbox((-1250, 700, 42), (-1224, 714, 68), 1), nut((-1240, 714, 55), (-1240, 721, 55), 13)]
