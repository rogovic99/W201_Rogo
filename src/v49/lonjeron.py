"""Lonjeroanele din față la locul lor și tot ce se prinde de ele: traversa, suporturile brațelor, bara stabilizatoare.

Surse: fotografia de dedesubt a unui 190 E 2.5-16 Evolution I (thembmarket.com). Poziția aparatului iese din șapte repere (abatere sub 5 px).
Fața de jos a lonjeronului are circa 40 mm lățime și stă la 325–372 mm de axă, simetric pe ambele părți. Suportul barei stabilizatoare are
circa 140 mm înălțime, deci în față lonjeronul este cu circa 100 mm mai sus decât în V8. Planșele 62/030 (lonjeron, traversă) și 32/060 (suport).
Forma dintre repere, cotele pe verticală și coborârea spre podea sunt estimate (±20 mm).
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from base import module
from kit import *
from bay import flat, area
from towers import swollen
import clear

old = module('rails', 'v45')
fata = module('fata', 'v48')
old.edge = lambda x, side: 386.                              # jgheabul podelei rămâne drept; peretele îl refac aici
T, FLOOR, PAINT = 1.8, old.FLOOR, old.PAINT
NOSE, START, REAR = -1987., old.FRONT, old.REAR
low = PchipInterpolator([-2000, -1620, -1440, -1335, -1232, -1190, -1104], [330, 330, 312, 292, 243, 233, 217])       # fața de jos
inner = PchipInterpolator([-2000, -1935, -1900, -1450, -1375, -1150, -1104, -790], [338, 338, 332, 332, 340, 340, 345, 357])                                       # peretele dinspre motor
wide = PchipInterpolator([-2000, -1220, -1104, -790], [40, 40, 55, 85])


def section(x, side):
    """Profilul deschis (z, y): talpa sudată, fața de jos, peretele spre motor, umărul și podeaua din V45."""
    rest = old.section(x, side)
    b, z0, w = float(low(x)), float(inner(x)), float(wide(x))
    y = old.top(x)
    lift = ease(-1690, -1740, x)                             # în față cutia rămâne înaltă, deși podeaua coboară
    y = y+lift*(432-y)
    e = 386-48*(ease(-1478, -1420, x) if side > 0 else 0)     # la casetă peretele urcă drept până la podea
    k = 1-ease(-1690, -1760, x)
    head = [(z0+w+14, b+T), (z0+w+1, b+T), (z0+w-4, b), (z0+4, b), (z0, b+5), (z0, max(y-46, y-2-(e-z0)*.85)), (z0+min(3, (e-z0)*.4), max(y-38, y-1.4-(e-z0)*.75)), (e-min(6, (e-z0)*.3), y-min(4, (e-z0)*.2)), (e+2, y-.5), (420, y), (424, y-7*k), (436, y-7*k), (440, y+1)]
    r = old.rounded(np.array(head, float), 5, 4)
    tail = rest[-24:]                                        # podeaua și panta de lângă amortizor
    tail = tail[tail[:, 0] > 446]
    far = np.array([[tail[-1, 0], tail[-1, 1]]])
    s = np.linspace(0, 1, 26)[:, None]                       # același număr de puncte la fiecare secțiune
    line = np.vstack([[r[-1]], tail, far]) if len(tail) else r[-1:]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    return np.vstack([r, np.c_[[np.interp(s[1:, 0]*d[-1], d, line[:, q]) for q in (0, 1)]].T])


def skin(xs, profile, t=T):
    """Tablă de grosime t trasă prin profile deschise (z, y) cu același număr de puncte."""
    p = np.array([[(x, y, z) for z, y in profile(x)] for x in xs])
    d = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)
    a, b = p.shape[:2]
    v = np.vstack([p.reshape(-1, 3), (p+d*t).reshape(-1, 3)])
    k = np.arange(a*b).reshape(a, b)
    q = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    rim = np.r_[k[0, :-1], k[:-1, -1], k[-1, :0:-1], k[:0:-1, 0]]
    s, n = np.roll(rim, -1), a*b
    f = np.vstack([f, f[:, ::-1]+n, np.c_[s, rim, rim+n], np.c_[s, rim+n, s+n]])
    for g in (f, f[:, ::-1]):
        m = Manifold(Mesh(v.astype('f4'), g.astype('u4')))
        if m.status().name == 'NoError' and m.volume() > 0:
            return m
    raise AssertionError(m.status())


def outer(x):
    """Tabla dinspre roată: talpa sudată și peretele, până sub podea."""
    b, z1 = float(low(x)), float(inner(x)+wide(x))
    y = min(old.top(x)+ease(-1690, -1740, x)*(432-old.top(x)), 475)
    return old.rounded(np.array([(z1+14, b+2*T+.2), (z1+1, b+2*T+.2), (z1-1.5, b+9), (z1-1.5, y-9), (z1-1.5, y-3.2)], float), 4, 4)


def nose(x):
    b, z0, w, y = float(low(x)), float(inner(x)), float(wide(x)), 432.
    return old.rounded(np.array([(z0+w+14, b+T), (z0+w+1, b+T), (z0+w-4, b), (z0+4, b), (z0, b+5), (z0, y-14), (z0+12, y), (z0+w+14, y), ], float), 5, 4)


PLUGS = [(-1758, 0), (-1590, 0), (-1880, 0)]                 # dopurile feței de jos, din fotografie


def rail(side):
    main = np.unique(np.r_[np.arange(START, REAR, 8.), -1590:-1556:9j, REAR])
    s = [skin(main, lambda x: section(x, side)), skin(np.r_[np.arange(NOSE, REAR, 12.), REAR], outer)]
    s.append(skin(np.linspace(NOSE, START+4, 14), nose))
    # spre podea: canal în U care se potrivește cu 957
    def tail(x):
        b, z0, w = float(low(x)), float(inner(x)), float(wide(x))
        return old.rounded(np.array([(z0+w+10, 312), (z0+w, 306), (z0+w, b+6), (z0+w-6, b), (z0+6, b), (z0, b+6), (z0, 306), (z0-1, 312)], float), 5, 4)
    s.append(skin(np.linspace(REAR-2, -1106, 11), tail))
    y0, y1 = float(low(REAR)), 474
    z0, w = float(inner(REAR)), float(wide(REAR))
    s.append(rbox((REAR-3, y0+3, z0+1), (REAR-1, y1, z0+w-1), .3, 0))                           # închiderea spre peretele despărțitor
    s.append(rbox((REAR-2, 308, z0-2), (-1106, 310, 412), .3, 1))
    s.append(rbox((NOSE-3, 240, 344), (NOSE+.1, 430, 384), 3, 0))                             # placa din capăt, pentru traversa 1172
    body = union(s)
    body -= swollen(-1., 1)+cylinder((-1505, 300, 440), (-1505, 424, 440), 73.5, n=72)
    holes, plugs = [], []
    if side > 0:                                             # degajarea capacului supapei, pe peretele de care se prinde caseta
        holes.append(cylinder([-1304, 447.7, 330], [-1304, 447.7, 352], 21.5, n=48))
    for x, _ in PLUGS:
        z, b = float(inner(x)+wide(x)/2), float(low(x))
        holes.append(cylinder([x, b-4, z], [x, b+4, z], 9, n=32))
        plugs.append(cylinder([x, b-1.6, z], [x, b+3, z], 8.8, n=32)+cylinder([x, b-2.6, z], [x, b-.1, z], 11.5, 11.8, 32))
    if side > 0:                                             # marginea podelei nu trece peste fața pe care stă caseta
        holes.append(rbox([-1420, 430, 330], [-1152, 490, 339.8], .01, 0))
    return body-union(holes), plugs


# ---------------------------------------------------------------- traversa
def crossmember():
    """Traversa din V48; urechile lungi sunt înlocuite cu umeri înalți sub lonjeron, ca în fotografiile de lângă arc."""
    half = lambda q, r=6: fata.flat_([(x, z) for x, z in q], r)
    bow = lambda q, r: half(q, r).offset(20, JoinType.Round, 2, 48).offset(-40, JoinType.Round, 2, 48).offset(20, JoinType.Round, 2, 48)
    deep = bow([(-1487, -40), (-1486, 60), (-1505, 110), (-1530, 150), (-1572, 200), (-1598, 236), (-1598, 246), (-1490, 246), (-1482, 212), (-1456, 172), (-1412, 132), (-1406, 60), (-1406, -40)], 12)
    ledge = bow([(-1487, -40), (-1486, 60), (-1505, 110), (-1530, 150), (-1572, 200), (-1600, 240), (-1602, 358), (-1508, 358), (-1494, 338), (-1440, 338), (-1434, 302), (-1424, 236), (-1411, 170), (-1406, 60), (-1406, -40)], 14)
    plan, FRONT = fata.plan, fata.FRONT
    s = plan(deep, 163, 236, 5)+plan(ledge, 196, 236, 2)
    s += plan(half([(-1602, 236), (-1602, 330), (-1579, 330), (-1579, 236)], 3), 168, 236)+plan(half([(-1497, 236), (-1497, 330), (-1470, 330), (-1462, 250), (-1462, 236)], 3), 168, 236)
    s -= rbox([-1582.4, 120, 247], [-1493.6, 230.5, 420], 2, 0)
    top = [(0, 213), (96, 213), (150, 226.6), (205, 233.6), (380, 233.6)]
    lid = fata.hull_([(x, y, z) for x in (-1700, -1300) for z, y in ((-1, 213), (96, 213), (96, 100), (-1, 100))])
    for a, b in zip(top[1:], top[2:]):
        lid += fata.hull_([(x, y, z) for x in (-1700, -1300) for z, y in (a, b, (a[0]-.01, 100), (b[0], 100))])
    s = s ^ lid
    # umărul: cutie deschisă spre roată, cu pereții arcuiți, de la capătul traversei la fața de jos a lonjeronului
    xs = np.linspace(-1606, -1436, 24)
    roof = np.c_[xs, low(xs)-.1]
    side = np.vstack([[(-1590, 232)], [(-1596, 262), (-1603, 300)], roof, [(-1441, 290), (-1445, 256), (-1446, 232)]])
    face = shape(side, 0)
    wall = lambda z0, z1, c: c.extrude(z1-z0).translate([0, 0, z0])
    block = wall(333, 367.4, face)
    hollow = wall(335.4, 400, face.offset(-2.4, JoinType.Round, 2, 16))
    s += block-hollow
    cuts = [cylinder([-1448, 150, 98], [-1448, 175, 98], 10.5, n=36), rbox([-1500, 150, 206], [-1488, 176, 218], 1, 1), Manifold.batch_hull([cylinder([-1472, 180, 243+k], [-1472, 200, 243+k], 11, n=32) for k in (0, 5)]),
            cylinder(FRONT-[80, 0, 0], FRONT+[80, 0, 0], 6.4, n=24), rbox([-1449, 150, -3], [-1443, 172, 3], .5, 1)]
    s -= union(cuts)
    s += cylinder([-1448, 161, 98], [-1448, 164.4, 98], 14, n=40)-cylinder([-1448, 150, 98], [-1448, 175, 98], 10.5, n=36)
    s = s ^ rbox([-1800, 0, 0], [-1200, 400, 600], .01, 0)
    s = max(s.decompose(), key=lambda q: q.volume())
    # suportul din spate: U în jurul bucșei, cu obrajii urcați până sub lonjeron (04_18, 04_20)
    REAR_ = fata.REAR
    x0, x1 = REAR_[0]-42.2, REAR_[0]+42.2
    def cheek(x):
        y = float(low(x))-.1
        return shape([(0, 160), (20, 152), (70, 152), (88, 170), (100, 214), (112, y), (60, y), (0, 234)], 7).extrude(3).transform([[0, 0, 1, x], [0, 1, 0, 0], [1, 0, 0, 246]])
    r = cheek(x0-3)+cheek(x1)+rbox([x0-3, 160, 243], [x1+3, 234, 246.2], 1, 0)+rbox([x0-12, 231, 243], [x1+3, 234, 318], 1, 1)
    g = np.linspace(x0+6, x1+3, 9)
    r += union(fata.hull_([(x, float(low(x))-d, z) for x in e for z in (318, 374) for d in (.1, 2.9)]) for e in zip(g, g[1:]))
    r += fata.hull_([(x, y, z) for x in (x0+6, x1+3) for z, y in ((314, 231), (314, 234), (322, float(low(x))-2.9), (322, float(low(x))-.1))])
    r -= cylinder(REAR_-[80, 0, 0], REAR_+[80, 0, 0], 6.4, n=24)
    b = lambda x, z, t: bolt((x, float(low(x))-t, z), (0, -1, 0), 17, 7, 8, 4.9, 10.5)
    flange = union(fata.hull_([(x, float(low(x))-d, z) for x in e for z in (320, 334) for d in (.1, 2.5)]) for e in zip(np.linspace(-1590, -1450, 8), np.linspace(-1590, -1450, 8)[1:]))
    s += flange
    screws = [b(-1575, 352, 2.4), b(-1470, 352, 2.4), b(-1236, 352, 3), b(-1190, 352, 3)]
    return {1164: {235: [s, flip(s)]}, 1166: {2: [r, flip(r)]}, 1165: {2: screws+[flip(q) for q in screws]}}


# ---------------------------------------------------------------- bara stabilizatoare și suportul ei
MID = -1761.                                                 # 15 mm mai în spate decât în V48; baia de ulei a motorului diesel cere restul


def stabilizer():
    SWAY, STABP, STAB = fata.SWAY, fata.STABP, fata.STAB
    line = [(MID, 212, 0), (MID, 212, 60), (MID, 212, 172), SWAY, (-1692, 213, 361), (-1655, 203, 385), (-1622, 194, 404), (-1603, 190, 432), (-1577, 190, 474)]
    line += [(q[0], 190, q[1]) for q in (STABP-STAB[0]*22, STABP, STABP+STAB[0]*44)]
    half = curve(line, 7, 26)
    return pipe(np.vstack([half[::-1]*[1, 1, -1], half[1:]]), 11, n=28)


def hanger():
    """Suportul (EPC 32/060, 20–38): șa peste lagăr, bandă verticală de circa 115 mm și talpă cu șurub sub lonjeron."""
    SWAY = fata.SWAY
    T_ = SWAY-A(MID, 212, 172)
    T_[1] = 0
    T_ /= np.linalg.norm(T_)
    F, Y = A(-T_[2], 0, T_[0]), A(0, 1, 0)
    at_ = lambda a, b, y: SWAY+T_*a+F*b+Y*y
    rub = turned([(-22, 11.4), (-22, 21), (-21, 24), (-16.5, 24), (-15.5, 19), (15.5, 19), (16.5, 24), (21, 24), (22, 21), (22, 11.4)], SWAY, T_, 44)-cylinder(at_(-40, 0, 0), at_(40, 0, 0), 11.1, n=36)
    ring = cylinder(at_(-14, 0, 0), at_(14, 0, 0), 21.6, n=48)-cylinder(at_(-16, 0, 0), at_(16, 0, 0), 19.1, n=48)
    half = lambda k: ring-fata.hull_([at_(a, -k*b, y) for a in (-17, 17) for b in (1.2, 40) for y in (-40, 40)])
    slab = lambda y0, y1, b0, b1, w=14: fata.hull_([at_(a, b, y) for a in (-w, w) for b in (b0, b1) for y in (y0, y1)])
    top = float(low(SWAY[0]))-SWAY[1]                        # fața de jos a lonjeronului, față de lagăr
    front = half(1)+slab(18.6, top-.2, 1.2, 3.7)+slab(-38, -18.6, 1.2, 3.7)+slab(top-2.8, top-.2, 1.2, 34)
    front += slab(40, top-14, 3.6, 6.2, 5)                   # nervura benzii
    back = half(-1)+slab(18.6, 37, -3.7, -1.2)+slab(-37, -18.6, -3.7, -1.2)
    plate = slab(top-5.4, top-2.9, 7.5, 33, 17)
    p = lambda y: at_(0, 20, y)
    screw = cylinder(p(top-15), p(top+14), 3.9, n=20)+nut(p(top-13.6), p(top-8.6), 13)+cylinder(p(top-8.7), p(top-5.3), 9, n=32)
    bolts = [screw]
    for k in (1, -1):
        bolts.append(cylinder(at_(0, -9, k*29), at_(0, 9, k*29), 3.4, n=20)+nut(at_(0, 3.6, k*29), at_(0, 8.6, k*29), 11)+nut(at_(0, -8, k*29), at_(0, -3.6, k*29), 11))
    return {14: [rub], 2: [front, back, plate], 3: bolts}


def floor_rails():
    """957: continuarea sub podea. În fotografia 04_2 este dreaptă spre motor, se lățește de la 55 la 85 mm și se termină la circa 400 mm de bucșă."""
    from footwell import solid
    top = PchipInterpolator([-1128, -1050, -985, -950, -915, -885, -860, -760, -620], [400, 314.5, 242, 199, 168.6, 170.4, 172, 178, 183.6])
    deep = PchipInterpolator([-1128, -1104, -1030, -975, -920, -860, -815, -795], [221, 217, 186, 158, 139, 133, 140, 168])
    xs = np.r_[np.arange(-1105, -800, 9.), -796]
    rings = []
    for k in (0., 2.):
        g = []
        for x in xs:
            t, b, z0 = float(top(x))-1.8, float(deep(x))+k, float(inner(x))
            z1 = z0+float(wide(x))
            b = min(b, t-4)
            g.append([(x, y, z) for y, z in ((t, z0-3+k), (min(b+12, t-1), z0+k), (b+3, z0+4+k), (b, z0+12), (b, z1-12), (b+3, z1-4-k), (min(b+12, t-1), z1-k), (t, z1+3-k))])
        rings.append(np.array(g))
    s = solid(rings[0], rings[1])
    lip = [solid(np.array([[(x, float(top(x))-1.7, z(x)+d) for d in q] for x in xs]), np.array([[(x, float(top(x))-3.5, z(x)+d) for d in q] for x in xs]))
           for z, q in ((lambda x: float(inner(x)), (-16., 0.)), (lambda x: float(inner(x)+wide(x)), (0., 16.)))]
    return union([s, *lip])


RIGHT = {}


def parts():
    out = crossmember()
    body, plugs = rail(1)
    c = np.array([-1592., FLOOR+.2, -404.])                  # tabla cu șurub din fotografia proprietarului, pe marginea jgheabului
    tab = flat(area([(c[0]-24, c[2]+13), (c[0]+22, c[2]+13), (c[0]-4, c[2]-21)]), c[1], c[1]+2)
    out[68] = {PAINT: [body], 14: plugs}
    body, plugs = rail(-1)
    out[73] = {PAINT: [flip(body), tab], 14: [flip(p) for p in plugs], ZINC: [nut(c+[-2, 2, 0], c+[-2, 7, 0], 10)]}
    out[155] = {2: [stabilizer()]}
    out[156] = both(hanger())
    f = floor_rails()
    out[957] = {None: [f, flip(f)]}
    return out
