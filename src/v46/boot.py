"""Portbagajul: brațul cu gât de lebădă (42840), arcul lui (42824), tamponul 14, încuietoarea (53933) și ochiul 38,
rama interioară a capacului (54186 și 25230) și garnitura 11.

Planșele 75/015 și 75/030. Scara fotografiei vine din țeava de 22 mm a brațului (estimată). Partea stângă; dreapta este oglindirea.
"""
import numpy as np
from shop import *
import inner

CHROME = 124
SCALE, TURN = .5, -1.
PIVOT = np.array([1503., 922.])                            # sub polița din spate; talpa brațului cade pe întăritura capacului (54186_11)
MID = 553.
DEEP = 29.                                                 # de la tabla capacului la jgheab: canalul ramei interioare și plăcuța 323


def car(points):
    """Pixeli din 42840_00 (1100 × 825), rotiți cu 180° și așezați pe capacul închis."""
    q = (np.atleast_2d(np.asarray(points, float))-[765, 558])*SCALE*[-1, 1]
    c, s = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))
    return q@np.array([[c, s], [-s, c]])+PIVOT


def lid_surface(atlas):
    """Fața de dedesubt a tablei capacului (nodul 324) ca funcție de X și Z."""
    from scipy.interpolate import griddata
    v, n, f, *_ = atlas.data_of(atlas.parts(324)[0])
    q = np.vstack([v[f].mean(1), v[np.unique(f)], (v[f]+np.roll(v[f], 1, 1)).reshape(-1, 3)/2])
    q = np.vstack([q, q*[1, 1, -1]])

    def skin(x, z):
        p = np.c_[x, z]
        y = griddata(q[:, [0, 2]], q[:, 1], p, 'linear')
        return np.where(np.isnan(y), griddata(q[:, [0, 2]], q[:, 1], p, 'nearest'), y)
    return skin


def lid(x):
    return np.interp(x, [1600, 1640, 1680, 1720, 1760, 1800, 1840, 1880, 1920, 1960, 2000, 2040, 2080], [968.7, 962.7, 956.7, 951.1, 946.3, 942.5, 938.6, 934.8, 931, 927, 921.3, 914.7, 906.1])


TUBE = [(765, 558), (800, 490), (835, 420), (848, 372), (843, 330), (816, 294), (775, 275), (735, 273), (690, 283), (622, 315), (560, 360), (510, 420), (472, 488), (450, 528)]


def arm():
    black, steel = [], []
    path = car(TUBE)
    black.append(rod([[*p, MID] for p in path], 11, 26, 26, 4))
    sleeve = cylinder([*PIVOT, MID-17], [*PIVOT, MID+17], 13.5, n=40)-cylinder([*PIVOT, MID-20], [*PIVOT, MID+20], 6, n=24)
    black.append(sleeve)
    # Jgheabul de pe capac: talpă cu fante lipită de capac, două margini care se îngustează spre coadă și clema.
    lo = np.array([1656., 1682., 1710., 1831.])
    top = lid(lo)-DEEP
    top[0] -= 17; top[1] -= 4
    drop = np.array([27, 24, 17, 12.])
    outline = [*zip(lo, top), *zip(lo[::-1], (top-drop)[::-1])]
    side = shape(outline, 0)
    body = up(side, MID-20, MID+20)-up(shape([*zip(lo-[3, 0, 0, -9], top-2.4), *zip((lo-[3, 0, 0, -9])[::-1], (top-60)[::-1])]), MID-17.8, MID+17.8)
    slots = [flat(bar((x-a, MID), (x+a, MID), 5), 880, 960) for x, a in ((1733, 6), (1759, 5), (1815, 6))]
    slots.append(flat(shape([(1782, MID-6), (1798, MID-6), (1798, MID+6), (1782, MID+6)], 1), 880, 960))
    body -= union(slots)
    black.append(body)
    y = lid(1789)-DEEP
    steel.append(hull([[1784, y-3, v] for v in (MID-5, MID+5)]+[[1784, y-1, v] for v in (MID-5, MID+5)]+[[1794, y-8, v] for v in (MID-5, MID+5)]+[[1794, y-6, v] for v in (MID-5, MID+5)]))
    black.append(box([1779, y-14, MID+19], [1797, y-1, MID+23]))
    # Placa arcului: urcă de pe țeavă, are fereastră ovală și se îndoaie spre axa mașinii, cu două găuri.
    a, b, c = car([(846, 412), (905, 452), (985, 500)])
    along = (c-a)/np.linalg.norm(c-a); up_ = np.array([-along[1], along[0]])
    m = np.array([[along[0], 0, up_[0], a[0]], [along[1], 0, up_[1], a[1]], [0, 1, 0, MID]])
    plan = shape([(6, -15), (22, -13), (62, -15), (62, 15), (22, 13), (6, 15)], 2)-CrossSection.batch_hull([disc((25, 0), 6.5), disc((33, 0), 6.5)])
    plate = plan.extrude(3).transform(m)
    lip = lambda s: hull([(t, s*13+k, h) for t in (6, 58) for k in (-1.2, 1.2) for h in (0, 7 if t < 30 else 3)]).transform(m)
    tab = shape([(38, 1), (62, 1), (62, -31), (54, -38), (44, -31)], 3)-disc((54, -30), 3.2, 20)
    tab = tab.extrude(3).transform(np.array([[along[0], up_[0], 0, a[0]], [along[1], up_[1], 0, a[1]], [0, 0, 1, MID-16.5]]))
    black.append(union([plate, lip(1), lip(-1), tab]))
    hook = a+along*54+up_*-30
    # Bolț 20, piuliță 23, urechile de pe caroserie și șuruburile 26.
    steel += [bolt([*PIVOT, MID+23], [0, 0, 1], 17, 9, 48, 5.8, 11), nut([*PIVOT, MID-22.6], [*PIVOT, MID-30], 16, 0)]
    ears = []
    for s in (-1, 1):
        ear = joined([bar(PIVOT, PIVOT+[-60, 7], 14, 8), shape(PIVOT+np.array([(-72.5, 2), (-54, 2), (-54, 14), (-72.5, 14)]), 1)])-disc(PIVOT, 6.2, 24)
        ears.append(up(ear, MID+min(s*19, s*22), MID+max(s*19, s*22)))
    ears.append(box([PIVOT[0]-72.5, PIVOT[1]+2, MID-22], [PIVOT[0]-69.5, PIVOT[1]+14, MID+22]))
    steel += [bolt([x, lid(x)-DEEP-2.4, MID], [0, -1, 0], 10, 6, 6, 3, 8) for x in (1733, 1815)]
    return {BLACKST: black, YELLOW: steel, PAINT: [union(ears)]}, np.array([*hook, MID-15.])


def spring(hook):
    """Arc cu spire strânse și cârlige lungi, tras între placa brațului și o ureche de sub polița din spate."""
    x, y, z = hook
    wire, r, turns = 1.75, 19.2, 26
    z1, z0 = z-24, z-24-turns*3.62
    dx, dy = -13, -4                                        # capătul dinspre mijloc trece prin fața difuzorului din poliță
    body = coil([x, y, z1], [x+dx, y+dy, z0], r, wire, turns, 20)
    e = 4*wire
    ends = []
    for za, s, tip, x, y in ((z1, 1, z, x, y), (z0, -1, z0-24, x+dx, y+dy)):
        ends.append(rod([[x+r, y, za], [x+r*.9, y-6, za+s*2], [x+3, y-10, za+s*20], [x, y-5, tip+s*5], [x, y+4, tip+s*5], [x, y+7, tip-s*4]], wire, 4, 14, 2))
    a = z0-24
    ear = shape([(-9, 937.4-y), (9, 937.4-y), (7, -2), (3, -6), (-3, -6), (-7, -2)], 2)-disc((0, 1), 3.4, 20)
    bracket = up(ear, a-5.6, a-3).translate([x, y, 0])+box([x-9, 934.6, a-22], [x+9, 937.2, a-3])
    return {BLACKST: [body, *ends], PAINT: [bracket]}


WALL = [780, 800, 830, 860, 880, 891, 896, 905, 914, 926], [2086, 2092, 2102, 2117, 2124.8, 2127, 2121, 2113, 2106, 2097]           # peretele din spate al ramei: y → x, la 3 mm în spatele ornamentului 556


def wall_x(y):
    return np.interp(y, *WALL)


def buffer():
    """Tamponul 14 (54186_12): dop conic de cauciuc cu trepte și locaș pătrat, prins pe peretele din spate al capacului."""
    y, z = 850., 450.
    n = np.array([-20., wall_x(y+10)-wall_x(y-10)]); n /= np.linalg.norm(n); n = np.array([n[0], -n[1]])
    o, d = np.array([wall_x(y), y, z]), np.array([*n, 0])
    body = turned([(0, 13.5), (2.4, 13.8), (3, 12.6), (7, 12.2), (7.4, 11.4), (11, 11), (11.4, 10.2), (15, 9.8), (15.4, 9), (19, 8.6), (20, 7.8)], o, d, 48)
    u = np.array([-d[1], d[0], 0])
    body -= hull([o+d*q+u*a*3.6+np.array([0, 0, b*3.6]) for q in (11, 22) for a in (-1, 1) for b in (-1, 1)])
    stem = turned([(-14, 3), (-10, 5.4), (-6, 6), (-5.8, 4.2), (.5, 4.2)], o, d, 28)
    return {BLACKRUB: [body+stem]}


# ---------------------------------------------------------------- rama interioară a capacului
# Pixeli din 54186_11 (decupat și mărit de două ori): privit de jos, cu spatele mașinii sus; stânga imaginii = stânga mașinii.

def under(p):
    """Pixeli → (X, Z)."""
    q = np.atleast_2d(np.asarray(p, float))
    y = q[:, 1]-(q[:, 0]-930)*.0171
    return np.c_[2100-(y-155)*.81, (930-q[:, 0])*.769]


FRAME = [(1666, 0), (1658, 200), (1642, 400), (1624, 500), (1608, 552), (1600, 584), (1760, 586), (2000, 584), (2074, 578), (2094, 540), (2100, 300), (2104, 0)]
WINDOWS = [([(288, 196), (330, 138), (700, 134), (714, 160), (714, 235), (690, 276), (352, 510), (304, 510), (288, 480)], 9), ([(396, 580), (850, 266), (890, 272), (890, 570), (862, 592), (406, 600)], 7),
           ([(1098, 176), (1545, 166), (1582, 200), (1582, 500), (1552, 534), (1505, 524), (1100, 236)], 9), ([(978, 290), (1008, 266), (1452, 598), (1444, 622), (1000, 598), (978, 574)], 7)]
SLOTS = [((936, 208), (936, 248), 13), ((934, 324), (934, 362), 13), ((932, 434), (932, 468), 12), ((930, 540), (930, 578), 12),
         ((768, 272), (806, 248), 9), ((676, 334), (714, 310), 9), ((584, 396), (622, 372), 9), ((493, 456), (532, 432), 9), ((406, 516), (444, 490), 9),
         ((1070, 254), (1106, 282), 9), ((1158, 318), (1194, 346), 9), ((1246, 382), (1282, 410), 9), ((1332, 446), (1368, 474), 9), ((1418, 508), (1456, 538), 9),
         ((636, 655), (698, 654), 8), ((768, 653), (828, 653), 8), ((897, 654), (960, 655), 8), ((1291, 676), (1351, 678), 8), ((1423, 689), (1482, 691), 8),
         ((211, 125), (211, 126), 10), ((211, 255), (211, 256), 17), ((211, 328), (211, 374), 13), ((211, 432), (211, 450), 12), ((268, 606), (268, 656), 10), ((320, 590), (322, 640), 12),
         ((1649, 153), (1649, 154), 10), ((1649, 283), (1649, 284), 17), ((1649, 356), (1649, 398), 13), ((1649, 462), (1649, 478), 12), ((1586, 634), (1586, 680), 10), ((1534, 616), (1530, 664), 12),
         ((737, 168), (737, 169), 10), ((1037, 193), (1037, 194), 12)]


def frame(skin):
    """Rama interioară: canale de jur împrejur, nervura din mijloc și două diagonale cu fante; peretele din spate cu tampoane și gura încuietorii."""
    k = .78
    side = [(x, z) for x, z in FRAME]
    outline = shape([*side, *[(x, -z) for x, z in side[::-1] if z]], 6)
    region = outline-joined([shape(under(p), r) for p, r in WINDOWS])-joined([bar(*under([a, b]), r*k) for a, b, r in SLOTS])
    region = max(region.decompose(), key=lambda c: c.area())
    front = np.array([(x+44, z) for x, z in FRAME[:4]])
    front = np.vstack([front[::-1], front[1:]*[1, -1]])
    relief = [(shape([(1640, s*534), (1640, s*572), (2066, s*572), (2066, s*534)], 6), DEEP-6.6, 7.) for s in (-1, 1)]
    relief += [(trail(front, 17), 15., 8.), (bar((1700, 0), (2090, 0), 22), 17., 8.), (trail([(2084, 520), (2088, 300), (2090, 0), (2088, -300), (2084, -520)], 14), 17., 8.)]
    relief += [(bar(*under(p), 23), 17., 8.) for p in ([(400, 530), (850, 225)], [(1025, 220), (1470, 545)])]
    limit = outline.offset(-24, JoinType.Round, 2, 24)
    for p, r in WINDOWS:                                    # marginea ferestrelor: prag adânc, apoi tabla urcă până la tabla exterioară
        w = shape(under(p), r)
        relief.append(((w.offset(30, JoinType.Round, 2, 24)-w.offset(9, JoinType.Round, 2, 24)) ^ limit, 11., 8.))
    rails = joined([c for c, _, _ in relief[:2]])

    def finish(h, x):                                       # canalele laterale au fundul plat, ca jgheabul brațului să se așeze pe ele
        m = inner.ease((inner.signed(rails, x)+3.5)/7)
        return (1-m)*(1.4+h-skin(x[:, 0], x[:, 1]))+m*(DEEP-4.4-lid(x[:, 0]))
    s = inner.pressed(region, relief, finish, thick=1.)
    s = s.transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], float))
    # Peretele din spate, în planul Z, Y.
    z = np.array([0, 300, 500, 560.])
    top = skin(np.full(4, 2088.), z)-4
    edge = [*zip(z, top), (572, 868), (556, 838), (440, 812), (150, 806), (60, 800)]
    wall = shape([*edge, *[(-a, b) for a, b in edge[::-1] if a]], 3)
    wall -= shape([(300, 838), (384, 838), (384, 862), (300, 862)], 1.5)+shape([(-91, 846), (-106, 846), (-106, 861), (-91, 861)], 1)+shape([(-50, 780), (50, 780), (50, 872), (30, 888), (-30, 888), (-50, 872)], 4)
    wall -= joined([disc((v*450, 850), 4.4, 20) for v in (-1, 1)])
    w = inner.pressed(max(wall.decompose(), key=lambda c: c.area()), [(shape([(-540, 880), (540, 880), (540, 891), (-540, 891)], 1), 0., .1)], lambda h, x: wall_x(x[:, 1])-8*np.maximum(inner.ease((np.abs(x[:, 0])-430)/60)*inner.ease((x[:, 1]-893)/6), inner.ease((np.abs(x[:, 0])-490)/50)*inner.ease((x[:, 1]-866)/10)), thick=1.)
    w = w.transform(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]], float))
    clips = [box([wall_x(872)-2.4, 862, v-8], [wall_x(872)-1, 878, v+8]) for v in (58, -58)]
    return [s, w, *clips]


def seal(skin):
    """Garnitura 11 (75/015): pe marginea jgheabului, sub conturul capacului; în spate coboară la prag."""
    half = [(1676, 0), (1668, 200), (1652, 400), (1634, 500), (1618, 548), (1624, 580), (1660, 584), (1760, 584), (1900, 584), (2000, 583), (2060, 581)]
    top = [[x, float(skin(np.array([x]), np.array([z]))[0])-11.5, z] for x, z in half]
    rear = [[2096, 868, 578], [2116, 832, 572], [2121, 806, 558], [2121, 788, 530], [2121, 783, 480], [2121, 783, 200], [2121, 783, 0]]
    one = [*top, *rear]
    loop = [*one, *[[x, y, -z] for x, y, z in one[-2::-1]]]
    bulb = pipe(loop, 6, 18, 12, 8)
    lip = pipe([[x, y-7, z] for x, y, z in [*[[x, y, -z] for x, y, z in top[:0:-1]], *top]], 3.2, 18, 8, 8)
    return {RUBBER: [bulb+lip]}


def ends():
    """Plăcile de întărire dintre jgheab și tabla capacului, pe ambele părți."""
    out = []
    for s in (-1, 1):
        x = np.linspace(1699, 1839, 8)
        o = [*zip(x, lid(x)-DEEP+.4), *zip(x[::-1], lid(x[::-1])-DEEP+3)]
        p = up(shape(o), s*MID-15, s*MID+15)
        for v in (1733, 1815):
            p -= cylinder([v, 900, s*MID], [v, 960, s*MID], 3.4, n=16)
        out += [p, *(nut([v, lid(v)-DEEP+5, s*MID], [v, lid(v)-DEEP+9, s*MID], 10, 3) for v in (1733, 1815))]
    return {PAINT: out}


TIP, TILT = np.array([2172.6, 814.]), -8.                  # butucul cheii din V44 (nodul 874) și înclinarea axei


def lock():
    """Încuietoarea: cilindru cromat, corp de plastic, două tălpi cu bucșe, gheară și arc. Se lucrează în plan (s pe axă, t în jos)."""
    c, s = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))
    axis, down = np.array([c, s]), np.array([s, -c])
    at = lambda q, r: TIP-axis*q+down*r                    # q = distanța de la fața cheii spre interior
    P = lambda q, r, z: [*at(q, r), z]
    d = [*-axis, 0]
    o = [*TIP, 0]
    lathe = lambda prof, n=56: turned(prof, o, d, n)
    chrome = [lathe([(0, 10), (.7, 11), (16, 11)])-cylinder(P(-1, 0, 0), P(1.4, 0, 0), 8.4, n=40)+cylinder(P(.9, 0, 0), P(6, 0, 0), 8.3, n=40)
              -hull([P(q, r, z) for q in (-1, 5) for r in (-4.2, 4.2) for z in (-.9, .9)])]
    black = [lathe([(15, 11.8), (17, 11.8), (19, 14.4), (22, 16), (22.4, 16), (31, 16), (31.2, 15), (32.2, 15), (32.4, 16), (53, 16), (58, 19), (60, 20)])]
    # Limba de cuplare pentru închiderea centralizată.
    black.append(hull([P(q, r, z) for q, r in ((36, -15), (50, -15), (38, -22), (50, -24)) for z in (-4, 4)])-hull([P(q, r, z) for q, r in ((40, -17), (47, -17), (41, -20.6), (47, -22)) for z in (-9, 9)]))
    # Tălpile, în planul înclinat la 43° față de axă.
    k = np.radians(43)
    f, n = -axis*np.cos(k)+down*-np.sin(k)*-1, None
    f = -axis*np.cos(k)-down*np.sin(k); g = np.array([-f[1], f[0]])
    if g@down < 0: g = -g
    base = at(56, 2)
    m = np.array([[f[0], 0, g[0], base[0]], [f[1], 0, g[1], base[1]], [0, 1, 0, 0]])
    foot = shape([(-29, -41), (-29, -26), (-12, -26), (-12, 26), (-29, 26), (-29, 41), (-9, 43), (24, 40), (25, 35), (25, -35), (24, -40), (-9, -43)], 2)
    holes = [(-3, -34), (14, 33)]
    thick = foot.extrude(3).transform(m)+(foot-foot.offset(-2)).extrude(9).translate([0, 0, -9]).transform(m)
    ribs = union([box([u-1, v0, -8], [u+1, v1, 1]) for u in (8, -14) for v0, v1 in ((-41, -16), (16, 41))]+[box([-26, v-1, -8], [23, v+1, 1]) for v in (-24, 24)]).transform(m)
    boss = union([cylinder([u, v, -9], [u, v, 3.4], 7.4, n=28) for u, v in holes]).transform(m)
    bore = union([cylinder([u, v, -12], [u, v, 8], 5.4, n=28) for u, v in holes]).transform(m)
    black.append(thick+ribs+boss-bore)
    sleeves = [(cylinder([u, v, -9.6], [u, v, 4.4], 5.3, n=28)-cylinder([u, v, -12], [u, v, 8], 4.1, n=24)).transform(m) for u, v in holes]
    # Carcasa ghearei: două fălci de plastic de o parte și de alta a fantei centrale.
    outline = [at(q, r) for q, r in ((50, 4), (60, 16), (62, 29), (72, 35), (86, 31), (93, 18), (90, 3), (78, -8), (62, -14), (52, -10))]
    mouth = [at(q, r) for q, r in ((66, 40), (69, 24), (74, 21), (79, 24), (81, 40))]
    jaw = shape(outline, 3)
    black += [up(jaw-shape(mouth, 1.5), v0, v1) for v0, v1 in ((-20, -7), (7, 20))]
    black.append(up(jaw^shape([at(q, r) for q, r in ((48, -16), (94, -10), (94, 6), (48, 6))]), -8, 8))
    claw = shape([at(q, r) for q, r in ((62, 6), (76, 2), (87, 8), (88, 20), (83, 33), (79, 32), (81, 20), (74, 16), (69, 20), (66, 33), (62, 31), (60, 18))], 1.6)
    brass = [up(claw, -3, 3), pin(at(76, 9), -21, 21, 3.4)]
    brass += [up(bar(at(84, 4), at(92, 14), 4), s*21-1.4, s*21+1.4) for s in (-1, 1)]
    spring_ = [coil(P(76, 9, s*3.6), P(76, 9, s*6.8), 6, .7, 3, 24) for s in (-1, 1)]
    fix = [bolt(np.array([u, v, 1.])@m[:, [0, 1, 3]].T+[*g*4.4, 0], [*g, 0], 10, 6, 18, 3.4, 9) for u, v in holes]
    return {CHROME: chrome, BLACKPL: black, YELLOW: [*sleeves, *brass, *fix], STEEL: spring_}


def striker():
    """Ochiul 38: tablă groasă cu două fante, treaptă și buclă dreptunghiulară îndoită spre gheară."""
    foot = np.array([2097., 733.]); top = np.array([2099., 777.])
    a = (top-foot)/np.linalg.norm(top-foot); n = np.array([-a[1], a[0]])          # n: spre interiorul portbagajului
    def leaf(p, a, c, t=4.):
        n = np.array([-a[1], a[0]])
        return c.extrude(t).transform(np.array([[0, a[0], n[0], p[0]], [0, a[1], n[1], p[1]], [1, 0, 0, 0]]))
    L = np.linalg.norm(top-foot)
    plate = shape([(-15, 0), (15, 0), (15, L-6), (11, L), (-11, L), (-15, L-6)], 1.5)-joined([bar((0, v-3), (0, v+3), 4.2) for v in (13, 34)])
    q = foot+n*1.6
    s = leaf(q, a, plate)
    knee, tip = q+a*L, np.array([2100., 806.])
    b = (tip-knee)/np.linalg.norm(tip-knee); B = np.linalg.norm(tip-knee)
    loop = shape([(-11, -1), (11, -1), (11, B), (-11, B)], 4)-shape([(-6.4, 6), (6.4, 6), (6.4, B-5), (-6.4, B-5)], 2.4)
    s += leaf(knee, b, loop)+Manifold.batch_hull([leaf(knee-a*1, a, shape([(-11, 0), (11, 0), (11, 1), (-11, 1)])), leaf(knee, b, shape([(-11, 0), (11, 0), (11, 1), (-11, 1)]))])
    bolts = [bolt([*(q+n*4+a*v), 0], [*n, 0], 10, 6, 14, 3.4, 8) for v in (13, 34)]
    return {GALV: [s], YELLOW: bolts}
