"""Partea de sus a motorului după fotografiile proprietarului și galeria demontată 25388: 820, 821, 651, 975, 657, 800.

Galeria are cinci tuburi late, separate, care coboară fiecare în manșonul lui de la filtrul de aer. Pe galeria de evacuare stă
supapa EGR. Filtrul de motorină are cap turnat cu trei racorduri orizontale, spre spate. Furtunul radiatorului trece prin fața filtrelor.
Cotele sunt estimate; pozițiile vin din triangulația celor două fotografii, iar flanșele stau pe chiulasa din secțiunea 07.1.10-010/24.
"""
from bay import *

from engine import BORES as HEAD, TURN, body, engine
from head import FLANGE, NORMAL, PORT

from airbox import BOOT, BOOT_Z                        # axele manșoanelor de la filtru
CREST = [805, 777, 782, 795, 752]                      # axul tubului la z 141, în reperul caroseriei; triangulat, tubul 5 estimat
ENDS = [770, 762, 772, 782, 752]                       # umărul dinspre filtru
YELLOW_HOSE, BROWN = 155, 212
from brakes import RING


def ovals(path, wide, high, n=28):
    """Tub cu secțiune ovală: `wide` în lungul mașinii, `high` perpendicular pe traseu."""
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    t, out = np.linspace(0, 2*np.pi, n+1)[:-1], []
    for q, e, a, b in zip(path, d, wide, high):
        u = np.array([1., 0, 0])-e*e[0]
        u /= np.linalg.norm(u)
        w = np.cross(e, u)
        out.append(q+np.cos(t)[:, None]*u*a+np.sin(t)[:, None]*w*b)
    return loft(out)


OUT = TURN@NORMAL                                                       # normala flanșei, în reperul caroseriei


def port(k):
    return body([HEAD[k]+PORT, *FLANGE])


def runner(k):
    """Tubul k: iese perpendicular pe flanșa chiulasei, trece peste filtrul de ulei și coboară în manșon."""
    a, e = port(k), BOOT[k]
    c = CREST[k]
    mid = [-1642, -1544, -1444, -1384, -1296][k]                          # x la mijloc: tubul 2 merge spre față abia lângă filtru
    p = smooth_path([a+OUT*8, a+OUT*40, a+OUT*72+[(mid-a[0])*.35, 0, 0], (mid, c, 122), (mid*.7+e*.3, c, 158), (mid*.2+e*.8, ENDS[k]+4, 200), (e, ENDS[k]-22, 232), (e, 712, BOOT_Z), (e, 700, BOOT_Z)], 5, 30)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s /= s[-1]
    wide = np.interp(s, [0, .12, .35, .7, .9, 1], [21, 22, 24, 24, 23, 22.5])
    high = np.interp(s, [0, .12, .35, .7, .9, 1], [20, 20.5, 22, 22, 22.5, 22.5])
    return ovals(p, wide, high)


# Bosajele de care se prind suportul conductelor (tuburile 1 și 3) și placa accelerației (tubul 5); capul de sus, triangulat.
BOSS = [(-1650, 799, 45), (-1456, 791, 43), (-1346, 775, 45)]


def manifold():
    """820 în reperul caroseriei: flanșe pe fața teșită a chiulasei, tuburi, grinzi, punți nervurate și capsula de vacuum."""
    cast, bolts = [runner(k) for k in range(5)], []
    u = np.cross([1, 0, 0], OUT)
    for k in range(5):
        a = port(k)
        rim = lambda g, h: [a+OUT*h+np.array([1, 0, 0])*x*g+u*y*g for x, y in ((-33, -12), (-33, 12), (-24, 20), (24, 20), (33, 12), (33, -12), (24, -20), (-24, -20))]
        cast.append(hull(rim(1, 8.3)+rim(1, 17)+rim(.95, 19)))
        for x, y in ((-26, 12), (26, -12)):
            q = a+OUT*19+np.array([x, 0, 0])+u*y
            bolts.append(cylinder(q-OUT*12, q+OUT*9, 4, n=14)+nut(q, q+OUT*7, 13))
    for k in range(4):                                                  # punțile dintre umerii dinspre filtru
        a, b = BOOT[k]+16, BOOT[k+1]-16
        y = min(ENDS[k], ENDS[k+1])+3
        cast.append(hull([(x, h, z) for x in (a, b) for h, z in ((y-12, 196), (y-1, 196), (y-24, 226), (y-13, 226))]))
        for x in np.linspace(a+8, b-8, 4):
            cast.append(hull([(x+w, h, z) for w in (-1.6, 1.6) for h, z in ((y-8, 198), (y+2, 198), (y-20, 224), (y-10, 224))]))
    for k in range(4):                                                  # grinda rotundă dinspre chiulasă
        a, b = port(k)+OUT*66, port(k+1)+OUT*66
        cast.append(cylinder(a, b, 9.5, n=32))
    cast.append(Manifold.batch_hull([box((-1412, 744, 168), (-1322, 758, 172)), box((-1410, 736, 206), (-1330, 748, 212))]))
    cast.append(cylinder((-1369, 738, 182), (-1369, 788, 182), 10, 8, 28)-cylinder((-1369, 776, 182), (-1369, 790, 182), 4.2, n=20))      # bolțul dintre tuburile 4 și 5
    for x, y, z in BOSS:
        cast.append(cylinder((x, y-34, z+3), (x, y, z), 14, 11, 32))
    q = np.array([-1579., 776, 194])                                    # șurubul punții 1–2, cu eclisa cablajului
    cast.append(cylinder(q-[0, 26, 0], q, 10, 9, 28))
    bolts.append(nut(q+[0, 1.5, 0], q+[0, 8, 0], 13)+cylinder(q, q+[0, 2, 0], 9, n=28))
    foot = hull([(x, 776.2, z) for x, z in ((-1590, 186), (-1590, 206), (-1566, 206), (-1566, 186))]+[(x, 777.8, z) for x, z in ((-1590, 186), (-1590, 206), (-1566, 206), (-1566, 186))])
    foot += hull([(x, y, z) for x in (-1586, -1564) for y, z in ((776.5, 205), (778, 205), (768, 222), (766.5, 222))])
    # Capsula de vacuum: corp dublu cu margine sertizată, cu axa în lungul mașinii și gura spre față; apoi tija și placa pârghiei.
    o = (-1621, 800, 270)
    pot = turned([(0, 13), (.5, 19), (4, 21), (22, 21), (25, 25), (28.5, 27.5), (34, 27.5), (37, 24), (50, 21.5), (58, 16), (60, 6)], o, (1, 0, 0), 52)
    pot -= cylinder((-1625, 800, 270), (-1611, 800, 270), 10, n=28)
    rod = cylinder((-1564, 799, 269), (-1520, 778, 266), 2.6, n=14)
    ball = Manifold.sphere(6.5, 28).translate([-1518, 777, 265])
    plate = hull([(x, y, z) for x, y in ((-1528, 797), (-1470, 784), (-1465, 779)) for z in (253, 279)]+[(-1527, 795.5, 253), (-1527, 795.5, 279), (-1467, 778, 253), (-1467, 778, 279)])
    plate += hull([(x, y, z) for x, y in ((-1526, 795), (-1500, 789), (-1506, 758), (-1518, 758)) for z in (277, 279)])
    hold = hull([(x, y, z) for x in (-1604, -1586) for y in (744, 782) for z in (262, 278)])
    hose = pipe([(-1612, 800, 270), (-1634, 800, 269), (-1656, 794, 260), (-1662, 787, 242), (-1646, 785, 224), (-1600, 785, 219), (-1560, 785, 221), (-1500, 787, 227)], 6, 16, 16, 4)
    return {ALU: [union(cast)], ZINC: bolts, GALV: [pot, rod, plate, foot, hold], BLACK: [ball], RUBBER: [hose]}


PORT_X = [x-21 for x in (-1682., -1585., -1488., -1391., -1294.)]     # supapa de evacuare stă înaintea axei cilindrului
FACE_Z = -80.5                                           # fața chiulasei la evacuare
LOG = (600., -186.)                                       # (y, z): axa colectorului


def swept(p, r, n=40):
    """Tub cu rază variabilă, cu reperul transportat paralel."""
    d = np.gradient(np.asarray(p, float), axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d[0], [.3, .9, .2])
    t = np.linspace(0, 2*np.pi, n+1)[:-1]
    out = []
    for q, e, k in zip(p, d, r):
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        w = np.cross(e, u)
        out.append(q+k*(np.cos(t)[:, None]*u+np.sin(t)[:, None]*w))
    return loft(out)


def exhaust():
    """Galeria turnată: cinci coturi care se varsă spre spate într-un colector comun, din fotografia 74, cu reperul motorului."""
    runs, plates, nuts = [], [], []
    y, z = LOG
    for k, x in enumerate(PORT_X):
        path = [(x, 652, FACE_Z-6), (x, 650.5, -100), (x+3, 641, -126), (x+17, 624, -154), (x+44, 607, -176), (x+84, y, z), (x+100, y, z)]
        p = smooth_path(path, 5, 40)
        r = np.interp(np.arange(len(p)), [0, len(p)*.5, len(p)-1], [23.5, 24.5, 29])
        runs.append(swept(p, r, 40))
        plates.append(hull([(x+a, 652+b, w) for a, b in ((-41, -10), (-41, 10), (-24, 30), (24, 30), (41, 10), (41, -10), (24, -30), (-24, -30)) for w in (FACE_Z-1, FACE_Z-12)]))
        for a, b in ((-33, 0), (33, 0)):
            q = np.array([x+a, 652+b, FACE_Z-12])
            nuts.append(cylinder(q, q-[0, 0, 13], 4, n=16)+nut(q, q-[0, 0, 8], 13))
    tail = smooth_path([(PORT_X[0]+80, y, z), (-1400, y, z), (-1318, y-3, z+1), (-1268, y-18, z+7), (-1244, y-42, z+13), (-1240, 545, -169), (-1240, 531, -169)], 5, 60)
    s = np.linspace(0, 1, len(tail))
    log = swept(tail, np.interp(s, [0, .3, .8, 1], [27, 30, 31, 29]), 44)
    flange = hull([(-1240+a*np.cos(t), h, -169+c+a*np.sin(t)) for h in (531, 541) for c, a in ((0, 34), (-30, 13), (30, 13)) for t in np.linspace(0, 2*np.pi, 25)[:-1]])
    seat = turned([(-34, 24), (-6, 21), (0, 21), (0, 17), (-30, 17)], (-1437, 640, -190), (0, 1, 0), 36)
    return {BROWN: [union(runs+plates+[log, flange, seat])], STEEL: nuts}


def shield():
    """822: tablă de aluminiu în picioare între chiulasă și galerie; se vede ca o fâșie deschisă pe toată lungimea capacului."""
    rows = [[(761, -95.5), (761, -97), (742, -99), (690, -103), (690, -101.5), (742, -97.5)]]
    out = [loft([np.array([(x, y, z) for y, z in rows[0]]) for x in (-1782, -1236)])]
    for x in (-1700, -1480, -1270):
        out.append(hull([(x+a, y, z) for a in (-9, 9) for y, z in ((693, -101.5), (693, -103.5), (701, -101), (701, -97))]))
    return {ALU: [union(out)-box((-1408, 680, -110), (-1328, 756, -90))]}      # loc pentru brațul supapei EGR


def egr():
    """Supapa EGR, de la galerie spre spate: colier, burduf cu șase pliuri, tub, colier, corp ruginit cu braț la chiulasă și capsulă."""
    p = smooth_path([(-1437, 634, -190), (-1441, 664, -190), (-1464, 704, -186), (-1470, 736, -180), (-1446, 748, -174.5), (-1395, 749.5, -164.5)], 1.2, 24)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    m = t < 124
    r = np.where((t > 22) & (t < 112), 15+2.6*np.sin(2*np.pi*(t-22)/11.2), 14)
    bellows = swept(p[m], r[m], 28)
    tube = swept(p[t > 118], np.full((t > 118).sum(), 12.6), 28)
    a = np.array([-1396., 749.5, -164.7])
    d = np.array([168., 4, 33])
    d /= np.linalg.norm(d)
    ring_ = lambda q, e: turned([(-5, 15), (-5, 18), (-1.5, 20), (1.5, 20), (5, 18), (5, 15)], q, e, 36)
    body = turned([(0, 15), (4, 21), (30, 22), (32, 24), (56, 24), (58, 20), (62, 18)], a, d, 36)
    q = a+d*30
    arm = hull([(x, y, z) for x in (q[0]-20, q[0]+22) for y, z in ((734, -158), (758, -158), (728, -96), (748, -96))])
    foot = hull([(x, y, z) for x in (q[0]-34, q[0]+36) for y in (722, 752) for z in (-94, -104)])
    screw = np.array([q[0]-4, 754, -132])
    boss = cylinder(screw-[0, 14, 0], screw, 13, n=28)
    neck = a+d*61
    can = turned([(0, 14), (3, 24), (20, 26.5), (22, 32), (24, 33.5), (28, 33.5), (32, 29), (35, 26), (37, 18), (52, 17.5), (55, 14), (55.5, 4)], neck, d, 56)
    side = np.cross(d, [0, 0, 1.])
    for ang in np.radians([15, 135, 255]):                               # ferestrele carcasei capsulei
        e = np.cos(ang)*side+np.sin(ang)*np.cross(d, side)
        w = np.cross(d, e)
        can -= hull([neck+d*h+e*g+w*k for h in (6, 16) for g in (19, 34) for k in (-11, 11)])
    can += cylinder(neck, neck+d*22, 9, n=24)
    tip = neck+d*47
    end = engine([(-1262, 752, -312), (-1284, 736, -328), (-1290, 704, -337)])
    nipple = cylinder(tip+[0, 14, 0], tip+[0, 30, 0], 3, n=12)
    hose = pipe([tip+[0, 24, 0], tip+[1, 38, -3], tip+[8, 44, -22], tip+[10, 30, -70], *end], 4.2, 14, 12, 5)
    lugs = [ring_(a-d*3, d), ring_(np.array([-1437.3, 645, -190]), [0, 1, 0])]
    for c, u, e in ((a-d*3, np.array([0, .25, 1]), d), (np.array([-1437.3, 645, -190]), np.array([.7, 0, .7]), np.array([0, 1., 0]))):       # urechile colierelor, cu șurub
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        w = np.cross(u, e)
        lugs.append(hull([c+u*g+e*k+w*h for g in (17, 34) for k in (-5, 5) for h in (-4, 4)]))
        lugs.append(cylinder(c+u*28-w*13, c+u*28+w*13, 3.4, n=16)+nut(c+u*28+w*6, c+u*28+w*13, 10))
    return {BROWN: [body+arm+foot+boss], MACHINED: [tube, bellows, can, nipple]+lugs, ZINC: [cylinder(screw, screw+[0, 1.6, 0], 10, n=28)+nut(screw+[0, 1, 0], screw+[0, 9, 0], 13)], RUBBER: [hose]}


RISE = 18.                                                # capul filtrului stă mai sus decât în V44; măsurat în fotografii


def fuel_filter(atlas):
    """651: cap turnat, pătrat spre motor și rotund spre aripă, cu trei racorduri spre spate, inscripție, șurub central și suportul furtunului galben."""
    S = np.array([15., 0, -36])                             # totul se desenează pe axa veche și se mută în locul triangulat
    keep = [dict(p, material=GALV if p['material'] == 95 else p['material']) for p in atlas.parts(651) if p['material'] in (95, 180)]
    old = [p for p in atlas.parts(651) if p['material'] == MACHINED]
    keep += [atlas.keep(p, k) for p in old for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 1] < 722] if k.any()]
    for k, p in enumerate(keep):                              # recipientul zincat e mai lat și mai sus, ca în fotografie
        v = atlas.data_of(p)[0]
        keep[k] = atlas.place(p, np.c_[(v[:, 0]+1785)*1.083-1783+S[0], v[:, 1]+RISE, (v[:, 2]-236)*1.083+239+S[2]])
    flat = lambda s, a, b: s.extrude(b-a).transform(np.array([[1, 0, 0, 0], [0, 0, 1, a], [0, 1, 0, 0]], float))
    plan = lambda q, a, b: flat(CrossSection([q]) if CrossSection([q]).area() > 1 else CrossSection([q[::-1]]), a, b)
    cx, cz, top = -1783., 239., 772.
    rect = lambda x0, x1, z0, z1: CrossSection.square([x1-x0, z1-z0]).translate([x0, z0])
    outline = CrossSection.batch_hull([CrossSection.circle(37, 72).translate([cx, cz]), rect(-1811, -1753, 188, 236).offset(-7).offset(7)])
    soft = lambda q, rows: hull(np.vstack([np.c_[r[:, 0], np.full(len(r), y), r[:, 1]] for y, g in rows for r in [q.offset(g).to_polygons()[0]]]))
    head = flat(outline, 742, 763)+soft(outline, ((762.5, 0), (768, -1.2), (771, -4), (top, -7)))
    ring = CrossSection.circle(29.5, 64)-CrossSection.circle(26.5, 64)      # treapta rotundă din jurul șurubului
    head += flat((ring ^ rect(-29.5, 29.5, -40, 26)).translate([cx, cz]), top-1, top+1.6)
    head += cylinder((cx, top-1, cz), (cx, top+6, cz), 14.5, 13.4, 44)
    ends, clamps, hoses = [], [], []
    for z, r in ((206, 9), (234, 9.5), (260, 9.5)):                        # cele trei racorduri, ca nervuri rotunde pe cap
        head += cylinder((-1776, 766, z), (-1748, 768.5, z), r, n=32)+Manifold.sphere(r, 32).translate([-1776, 766, z])
    head += hull([(x, y, z) for x, y, z in ((-1786, 771, 203), (-1786, 771, 209), (-1757, 771, 198), (-1757, 771, 215), (-1764, 778.5, 203), (-1757, 778.5, 209))])
    for x, z, y in ((-1766, 206, 776), (-1763, 234, 775)):                   # dopurile mici de turnare
        head += cylinder((x, y-4, z), (x, y+2.4, z), 5, 4.6, 24)
    text = lambda t, x, z, h, w: letters(t, np.array([[1, 0, 0, x], [0, 0, 1, top], [0, -1, 0, z]], float), h, .7, w)
    head += text('MERCEDES-BENZ', -1802, 196.6, 3.6, .17)+text('601 092', -1806, 202.2, 3.6, .17)
    head += (cylinder((-1806, top-.3, 194.8), (-1806, top+.7, 194.8), 2.1, n=24)-cylinder((-1806, top, 194.8), (-1806, top+1, 194.8), 1.6, n=24))
    bolt = nut((cx, top+5.5, cz), (cx, top+14.5, cz), 19.5, 1)+cylinder((cx, top+5.5, cz), (cx, top+7, cz), 12.4, n=36)
    # Racordul 1: inel cu șurub și furtunul textil crem către returul injectorului 1.
    ends.append(cylinder((-1748, 768.5, 206), (-1746.5, 768.5, 206), 8.6, n=28)+cylinder((-1746.5, 768.5, 206), (-1739.5, 768.5, 206), 7.6, n=28)+nut((-1739.5, 768.5, 206), (-1735, 768.5, 206), 14))
    route = smooth_path([(-1711, 722, -39), (-1712, 750, -46), (-1708, 772, -40), (-1705, 780, -18), (-1705, 777, 5), (-1709, 768, 28), (-1717, 763, 52), (-1724, 768, 82), (-1724, 780, 112), (-1722, 782, 138), (-1726, 772, 156), (-1728, 769, 164)], 3, 16)       # triangulat
    cream = [sweep(route, circle(4.2, 14)), *woven(route, 4.1, 7, 24, .3)]
    # Racordurile 2 și 3: ștuțuri cu coliere. Conducta spre pompa de alimentare este cea veche; furtunul al treilea coboară pe un drum presupus.
    for z in (234, 260):
        ends.append(cylinder((-1748, 768.5, z), (-1741, 768.5, z), 4.4, n=24))
    line = lambda z, last: [(-1746.5, 768.5, z), (-1743, 767.5, z+.2), (-1741.5, 757, z+1), (-1741.5, 742, z+2)]+last
    hoses.append(pipe(line(234, [(-1741.5, 726, 237.5)]), 5.6, 7, 18, 4))
    hoses.append(pipe(line(260, [(-1746, 702, 261), (-1749, 664, 261)]), 5.6, 7, 18, 4))
    feed = pipe([(-1741.5, 740, 236), (-1741.4, 720, 238), (-1741, 646, 238), (-1743, 635.4, 238), (-1758, 634.6, 238)], 2.4, 5, 12, 5)
    clamps.append(turned([(-3, 5.4), (-3, 6.6), (3, 6.6), (3, 5.4)], (-1741.5, 731, 237), (0, 1, -.12), 28))
    # Suportul: ureche îndoită în spate, placă lată cu două șuruburi, apoi braț îngust care coboară la inelul de cauciuc.
    plate_ = plan([(-1744, 252), (-1744, 271), (-1757, 274), (-1764, 280), (-1777, 278), (-1788, 279), (-1793, 278), (-1791, 270), (-1786, 262), (-1777, 259), (-1768, 260), (-1760, 252)], 777.5, 779.7)
    rows = [((-1788, 778.6, 271), 7.6), ((-1797, 784, 275), 6), ((-1807, 787.4, 279), 5.2), ((-1816, 786, 283), 5), ((-1832, 778, 292), 5), ((-1845, 766, 297), 5), ((-1851, 752, 298), 4.6)]
    pts, wide = np.array([q for q, _ in rows], float), [w for _, w in rows]
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    across = np.cross(t, [0, 1., 0])
    across /= np.linalg.norm(across, axis=1)[:, None]
    n = np.cross(across, t)
    edge = [np.array([q+a*w-m*1.1, q+a*w+m*1.1, q-a*w+m*1.1, q-a*w-m*1.1]) for q, a, m, w in zip(pts, across, n, wide)]
    arm = union([hull(np.vstack(edge[k:k+2])) for k in range(len(edge)-1)])
    tab = box((-1746.2, 777.5, 254), (-1744, 786, 270))+box((-1746, 784, 254), (-1735, 786, 270))-box((-1743, 780, 260), (-1738, 790, 264))
    post = cylinder((-1780, top-1, 268), (-1780, 777.5, 268), 7, n=28)+cylinder((-1752, 766, 266), (-1752, 777.5, 266), 6.4, n=28)
    screws = [nut((-1780, 779.7, 268), (-1780, 786, 268), 10)+cylinder((-1780, 779.6, 268), (-1780, 780.9, 268), 7.4, n=28)]
    ring_ = turned([(-6, 6.4), (-6, 14), (-5, 15), (-1.8, 15), (-1.4, 12), (1.4, 12), (1.8, 15), (5, 15), (6, 14), (6, 6.4)], RING, (-.13, -.12, -1), 40)
    far = lambda g: [m.translate(S.tolist()) for m in g]
    return keep, {CAST: far([head, post]), STEEL: far(ends+[feed]), MACHINED: far([bolt]), YELLOW_HOSE: cream, GALV: far([plate_+tab, arm, *clamps]), ZINC: far(screws), RUBBER: [ring_, *far(hoses)]}


def update(atlas):
    keep, group = fuel_filter(atlas)
    put(atlas, 651, group, keep)
    put(atlas, 820, manifold())
    group = exhaust()
    for m, g in egr().items():
        group.setdefault(m, []).extend(g)
    put(atlas, 821, group, [])
    put(atlas, 822, shield(), [])
    return {
        820: 'Cinci tuburi late, de la fața teșită a chiulasei până la manșoanele filtrului, cu grindă, punți nervurate și capsulă de vacuum',
        821: 'Galerie turnată cu cinci coturi și colector comun, supapa EGR cu burduf, coliere, braț la chiulasă și capsulă de vacuum',
        822: 'Tablă de aluminiu în picioare între chiulasă și galerie, ca în fotografii',
        651: 'Cap turnat cu inscripție și trei racorduri spre spate, șurub central, furtun crem împletit și suport cu inel de cauciuc pentru furtunul galben',
    }
