"""Vasul de expansiune 1204–1207 și rezervorul spălătorului 1006–1010, după fotografiile proprietarului și piesele W201 42986, 53871, 53873.

Cotele sunt estimate din proporțiile fotografiilor și din locul liber dintre pasajul roții, far și motor.
"""
from bay import *
from manifold3d import JoinType

AGED = dict(name='Plastic vas expansiune îmbătrânit', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.35, .205, .115, 1], metallicFactor=0, roughnessFactor=.45))
WAX = dict(name='Plastic spălător îngălbenit', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.62, .59, .36, 1], metallicFactor=0, roughnessFactor=.45))
NECK = np.array([-1640., 0, -353])
FLANGE = 709.
VENT, OUTLET, SENSOR = np.array([-1703., 728, -392]), np.array([-1700., 606, -386]), np.array([-1700., 652, -402])


# Locurile din triangulația celor două fotografii ale proprietarului, cât permit turnul și capota. Formele sunt construite în locul vechi, apoi mutate.
MOVE, WASH = np.array([53., 0, -4]), np.array([52., 26, 0])


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def layers(rows):
    """Înfășurătoarea convexă a unor contururi (x, z) la cote y."""
    return hull(np.vstack([np.c_[q[:, 0], np.full(len(q), float(y)), q[:, 1]] for y, s in rows for q in [s.to_polygons()[0]]]))


def rect(x0, x1, z0, z1, r):
    return CrossSection.square([x1-x0-2*r, z1-z0-2*r]).translate([x0+r, z0+r]).offset(r, JoinType.Round, 2, 40)


def flange():
    """Marginea sudată: urmează conturul vasului și coboară pe gât, ca în 42986, imaginea 03."""
    plan = (rect(-1704, -1602, -580, -376, 16)+CrossSection.circle(37, 64).translate([NECK[0], NECK[2]])).offset(14, JoinType.Round, 2, 48).offset(-14, JoinType.Round, 2, 48)
    q = plan.to_polygons()[0]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]
    t = np.linspace(0, s[-1], 141)[:-1]
    q = np.c_[np.interp(t, s, np.r_[q[:, 0], q[0, 0]]), np.interp(t, s, np.r_[q[:, 1], q[0, 1]])]
    d = np.roll(q, -1, 0)-np.roll(q, 1, 0)
    n = np.c_[d[:, 1], -d[:, 0]]/np.linalg.norm(d, axis=1)[:, None]
    if ((q-q.mean(0))*n).sum() < 0:
        n = -n
    y = FLANGE-18*ease((q[:, 1]+386)/24)
    rings = [np.array([[*(p-m*4), h-2.6], [*(p+m*4.2), h-2.6], [*(p+m*5), h-1.8], [*(p+m*5), h+1.8], [*(p+m*4.2), h+2.6], [*(p-m*4), h+2.6]])[:, [0, 2, 1]] for p, m, h in zip(q, n, y)]
    return loft(rings, closed=True), plan


def expansion():
    rim, plan = flange()
    top = rect(-1704, -1602, -580, -376, 18)
    upper = layers([(FLANGE-3, top), (728, top.offset(-1.5)), (741, top.offset(-5)), (749, top.offset(-11)), (753, top.offset(-19)), (754, top.offset(-27))])
    neck = turned([(0, 37), (44, 36), (54, 33.5), (58, 30), (76, 30), (78, 28)], (NECK[0], 690, NECK[2]), (0, 1, 0), 56)
    saddle = Manifold.batch_hull([
                         cylinder((NECK[0], 692, NECK[2]), (NECK[0], 742, NECK[2]), 34, 30, 48), rbox((-1676, 700, -425), (-1610, 747, -388), 12)])
    dimple = cylinder((-1655, 729, -486), (-1655, 755, -486), 4, 13, 36)
    stamp = [rbox((-1690, 753, -556), (-1672, 754.8, -520), 1), rbox((-1690, 753, -452), (-1672, 754.8, -428), 1)]
    # Partea de jos: aproape plată spre aripă, adâncă spre motor; secțiuni de-a lungul axei Z.
    z = np.array([-577, -574, -566, -540, -515, -490, -465, -445, -430, -412, -396, -384, -379, -377.])
    bottom = np.interp(z, [-577, -540, -500, -462, -430, -377], [692, 683, 655, 621, 600, 594])
    inset = np.interp(z, [-577, -574, -566, -540, -396, -384, -379, -377], [9, 4, 1, 0, 0, 1, 4, 9])
    rings = []
    for h, y, e in zip(z, bottom, inset):
        w, k = 98-2*e, FLANGE-y+0
        c = rounded(w, k, min(12, k*.45), 6)
        rings.append(np.c_[-1653+c[:, 0], (FLANGE+y)/2+c[:, 1], np.full(len(c), h)])
    lower = loft(rings)
    spout = turned([(0, 15.5), (6, 14.5), (8, 11.5), (24, 11.5), (25, 13), (30, 13), (32, 11.5)], OUTLET+[4, 0, 0], (-1, 0, 0), 32)
    seat = turned([(0, 19), (9, 19), (10, 17)], SENSOR+[5, 0, 0], (-1, 0, 0), 32)
    nipple = cylinder(VENT+[4, 0, 0], VENT-[18, 0, 0], 5, n=16)+cylinder(VENT+[6, 0, 0], VENT-[2, 0, 0], 8, 7, 20)
    spill = cylinder((NECK[0]-28, 755, NECK[2]-8), (NECK[0]-50, 755, NECK[2]-12), 4, n=14)
    ear = Manifold.batch_hull([box((-1668, 703, -584), (-1636, 709, -578)), box((-1664, 676, -596), (-1640, 680, -592))])
    tab = rbox((-1666, 674, -622), (-1638, 678, -590), 8)-Manifold.batch_hull([cylinder((-1657, 670, -608), (-1657, 682, -608), 4, n=16), cylinder((-1647, 670, -608), (-1647, 682, -608), 4, n=16)])
    return {None: [union([upper-dimple, neck, saddle, rim, *stamp, lower, spout, seat, nipple, spill, ear, tab])]}


def pressure_cap():
    """1205: capac ambutisat cu inele, guler și două urechi."""
    o = (NECK[0], 763, NECK[2])
    cap = turned([(0, 33), (0, 35.5), (12, 36), (15, 34.5), (16.5, 31), (15.8, 29), (15.8, 21), (17.2, 19.5), (17.2, 13), (15.6, 11.5), (15.6, 5), (17.4, 4), (17.4, 1)], o, (0, 1, 0), 64)
    ears = []
    for a in np.radians([200, 20]):
        d = np.array([np.cos(a), 0, np.sin(a)])
        c = np.array(o)+[0, 10, 0]
        ears.append(Manifold.batch_hull([cylinder(c+d*43, c+d*43+[0, 4, 0], 6, n=20), cylinder(c+d*28, c+d*28+[0, 4, 0], 17, n=28)]))
    return {MACHINED: [union([cap, *ears])]}


def level_sensor():
    """1206: inel de cauciuc, corp alb și fișă neagră cu cablu."""
    o = SENSOR
    ring = turned([(5, 16), (5, 18.5), (12, 18.5), (12, 16)], o, (-1, 0, 0), 32)-cylinder(o, o-[20, 0, 0], 12, n=24)
    body = turned([(4, 14), (11, 14), (12, 12), (14, 12)], o, (-1, 0, 0), 28)+rbox(o+[-20, -8, -6], o+[-13, 8, 6], 1.5)
    plug = rbox(o+[-24, -10, -8], o+[-17, 10, 8], 2)
    wire = pipe([o+[-22, -8, 4], o+[-22, -22, 16], (-1716, 600, -350), (-1700, 560, -338)], 2.6, 12, 10, 4)
    return {RUBBER: [ring], 146: [body], BLACK: [plug], CABLE: [wire]}


VENT_PATH = smooth_path([VENT+MOVE-[6, 0, 0], VENT+MOVE-[26, 0, 0], (-1720, 728, -372), (-1756, 730, -346), (-1788, 730, -312), (-1812, 742, -270), (-1858, 772, -205), (-1893, 798, -125), (-1898, 812, -50), (-1896, 812, 40),
                         (-1887, 803, 92), (-1866, 789, 122), (-1843, 762, 137), (-1826, 738, 133), (-1815, 728, 128.6), (-1804, 726.5, 128)], 5, 30)


def hoses(atlas):
    """Furtunul de aerisire trece peste inelul ventilatorului la termostat, ca în fotografiile proprietarului."""
    vent = sweep(VENT_PATH, circle(7.4, 18))
    out = pipe([OUTLET+MOVE-[8, 0, 0], OUTLET+MOVE-[40, 0, 0], (-1712, 596, -382), (-1764, 584, -372), (-1776, 540, -345), (-1808, 478, -316), (-1818, 420, -284), (-1811.5, 345, -250)], 14, 40, 22, 6)
    spill = pipe([np.array(q)+MOVE for q in ((NECK[0]-42, 755, NECK[2]-10.5), (NECK[0]-66, 754, NECK[2]-14), (-1719, 726, -352), (-1722, 660, -340), (-1716, 580, -322), (-1712, 500, -310))], 5.2, 16, 12, 5)
    clamps = []
    for q, d, r in ((VENT+MOVE-[13, 0, 0], [-1, 0, 0], 7.4), (OUTLET+MOVE-[18, 0, 0], [-1, 0, 0], 14), ((-1809, 727, 128), [-1, .05, 0], 7.4)):
        q, d = np.asarray(q, float), np.asarray(d, float)
        clamps.append(turned([(-4, r-.6), (-4, r+1.4), (4, r+1.4), (4, r-.6)], q, d, 32))
        clamps.append(rbox(q+[-5, r+.6, -5], q+[5, r+7, 7], 1.2)+cylinder(q+[0, r+4, -9], q+[0, r+4, 9], 2.6, n=14))
    return None, {RUBBER: [vent, out, spill], GALV: clamps}


# ---------------------------------------------------------------- rezervorul spălătorului
SIDE = [(-1757, 425), (-1735, 440), (-1732, 465), (-1741, 510), (-1743, 560), (-1739, 612), (-1731, 668), (-1737, 706), (-1756, 735), (-1776, 742),
        (-1796, 726), (-1822, 697), (-1847, 670), (-1864, 645), (-1871, 614), (-1868, 582), (-1846, 540), (-1812, 497), (-1788, 455), (-1774, 432)]
LID, SLOPE = np.array([-1819.5, 698.5, -470.]), np.array([-.727, .686, 0])
PUMP = np.array([-1798., 450., -470.])


def spline(points, n):
    """Curbă Catmull-Rom închisă, cu n puncte la pas egal."""
    p = np.array(points, float)
    t = np.linspace(0, 1, 13)[:-1, None]
    out = []
    for k in range(len(p)):
        a, b, c, d = p[k-1], p[k], p[(k+1) % len(p)], p[(k+2) % len(p)]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    q = np.vstack(out)
    q = np.vstack([q, q[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n+1)[:-1]
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]


def face(y):
    """Fața dinspre far a rezervorului, la cota y."""
    q = spline(SIDE, 400)
    m = abs(q[:, 1]-y) < 3
    return q[m][:, 0].min()


def washer():
    q = spline(SIDE, 110)
    d = np.roll(q, -1, 0)-np.roll(q, 1, 0)
    n = np.c_[d[:, 1], -d[:, 0]]/np.linalg.norm(d, axis=1)[:, None]
    if ((q-q.mean(0))*n).sum() < 0:
        n = -n
    rings = []
    for z, e in ((-576, 12), (-574.5, 8), (-571, 4.5), (-566, 1.8), (-559, 0), (-520, -1.5), (-497, -2), (-475, -1.5), (-437, 0), (-430, 1.8), (-425, 4.5), (-421.5, 8), (-420, 12)):
        r = q-n*e
        rings.append(np.c_[r, np.full(len(r), float(z))])
    tank = loft(rings)
    tank += turned([(-8, 45), (1.5, 45), (3, 43)], LID, SLOPE, 56)
    o, m = sensor_seat()
    tank += turned([(-8, 21), (1, 21), (2, 19.5)], o, m, 36)
    tank -= Manifold.batch_hull([cylinder((PUMP[0], 474, PUMP[2]), (PUMP[0], 560, PUMP[2]), 22, n=36), cylinder((PUMP[0]-40, 474, PUMP[2]), (PUMP[0]-40, 560, PUMP[2]), 22, n=36)])
    tank += turned([(0, 12), (5, 12)], (-1786, 450, PUMP[2]), (1, 0, 0), 24)
    x = face(598)-.8                                                      # numărul turnat pe fața dinspre far
    text = letters('2018690620', np.array([[0, 0, -1, x], [0, 1, 0, 592], [1, 0, 0, -547.]]), 11, 1.6, .15)
    return {None: [tank, text]}


def sensor_seat():
    """Locul senzorului de nivel, sub capac, spre aripă."""
    return np.array([-1865.5, 641, -487.]), np.array([-.9, .436, 0])


def washer_cap():
    u = np.cross(SLOPE, [0, 0, 1.])
    disc = turned([(2, 41), (2, 43.5), (6.5, 43.5), (8, 41.5), (8, 37), (7, 36), (7, 8), (7.8, 6), (7.8, 1)], LID, SLOPE, 64)
    c = LID+SLOPE*7
    pits = []
    for a in np.radians([90, 210, 330]):
        s = c+(np.cos(a)*u+np.sin(a)*np.array([0, 0, 1.]))*21
        pits.append(turned([(-1, 6.5), (1, 6.5), (1, 5)], s, SLOPE, 24)-cylinder(s-SLOPE*.2, s+SLOPE*3, 3.6, n=20))
    tab = Manifold.batch_hull([cylinder(LID+SLOPE*3-u*40, LID+SLOPE*6-u*40, 12, n=24), cylinder(LID+SLOPE*3-u*50, LID+SLOPE*6-u*50, 9, n=24)])
    return {146: [union([disc, tab, *pits])]}


def washer_sensor():
    o, m = sensor_seat()
    side = np.array([0, 0, 1.])
    disc = turned([(1, 17), (1, 19), (4, 19), (5, 17.5), (5, 9), (7, 8), (12, 8), (12, 3)], o, m, 40)
    up = np.cross(side, m)
    frame = np.c_[side, up, m, o+m*8]
    plug = rbox((-15, -7, 0), (19, 7, 11), 2, axis=2).transform(frame)+rbox((-8, 7, 2), (8, 9, 8), 1, axis=2).transform(frame)
    a = o+m*14
    wire = pipe([a+side*-12, a+side*-20+up*5, (-1866, 669, -545), (-1856, 670, -588), (-1836, 656, -612), (-1815, 654, -620)], 3, 16, 10, 4)
    return {146: [disc], BLACK: [plug], CABLE: [wire]}


def pump(atlas):
    """1009: pompa veche, rotită cu fișa spre motor și mutată în nișa din fața rezervorului."""
    turn = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])                    # −Z devine +X
    old = np.array([-1830., 450, -385])
    parts = [atlas.move(p, turn, PUMP+WASH-turn@old) for p in atlas.parts(1009)]
    atlas.g['meshes'][atlas.g['nodes'][1009]['mesh']]['primitives'] = parts


def washer_hoses(atlas):
    """1010: traseele vechi pe lângă aripă; capătul de la pompă ocolește rezervorul, iar cablul începe lângă aripă."""
    keep = []
    for p in atlas.parts(1010):
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        k = ~((c[:, 1] < 700) & (c[:, 0] < -1700)) if p['material'] == BLACK else ~((c[:, 0] < -1800) & (c[:, 2] > -617))
        keep.append(atlas.keep(p, k))
    q = PUMP+WASH+[0, 48, 0]
    return keep, {RUBBER: [pipe([q, q+[-2, 22, 0], (-1786, 548, -486), (-1790, 546, -555), (-1782, 566, -586), (-1812, 620, -587), (-1815, 660, -585), (-1815.5, 706, -584)], 3.4, 16, 12, 4)]}


def brake_line(atlas):
    """473: în dreapta, conducta urca prin vasul de expansiune; acum urcă prin spatele lui."""
    keep = []
    for p in atlas.parts(473):
        v, _, f, *_ = atlas.data_of(p)
        t = v[f]
        keep.append(atlas.keep(p, ~((t[:, :, 2] < -300) & (t[:, :, 0] > -1634) & (t[:, :, 0] < -1506)).all(1)))
    return keep, {STEEL: [pipe([(-1656, 447, -417.5), (-1638, 459.5, -424), (-1622, 471, -429), (-1586, 497, -441), (-1545, 522, -452), (-1526, 560, -462), (-1524, 690, -469.5), (-1514, 700.5, -469.5), (-1503, 700.5, -469)], 2.5, 12, 10, 5)]}


def update(atlas):
    def store(i, group, keep=None, by=None):
        shift = lambda s: s if by is None else s.translate(by)
        put(atlas, i, {own if m is None else m: [shift(q) for q in s] for m, s in group.items()}, keep)
    atlas.g['materials'].append(AGED)
    own = len(atlas.g['materials'])-1
    store(1204, expansion(), by=MOVE)
    atlas.g['materials'].append(WAX)
    own += 1
    store(1006, washer(), by=WASH)
    store(1205, pressure_cap(), by=MOVE)
    store(1206, level_sensor(), by=MOVE)
    for i, (keep, group) in ((1207, hoses(atlas)), (1010, washer_hoses(atlas)), (473, brake_line(atlas))):
        store(i, group, keep)
    store(1007, washer_cap(), by=WASH)
    store(1008, washer_sensor(), by=WASH)
    pump(atlas)
    return {
        473: 'Capete noi la blocul ABS, cu racorduri; în dreapta conducta urcă prin spatele vasului de expansiune',
        1204: 'Vas din două jumătăți sudate, cu gât lateral, fund înclinat, adâncitură, ureche de prindere și racorduri',
        1205: 'Capac ambutisat cu inele și două urechi',
        1206: 'Senzor cu inel de cauciuc, corp alb și fișă neagră, pe fața dinspre rezervorul spălătorului',
        1207: 'Furtunul de aerisire trece peste ventilator la termostat; furtunul de jos și preaplinul, cu coliere',
        1006: 'Rezervor cu spatele curbat după pasajul roții, umăr înclinat spre far, nișă pentru pompă și număr turnat',
        1007: 'Capac plat, înclinat, cu trei puncte în relief și clapetă',
        1008: 'Senzor rotund cu fișă neagră sub capac, cu cablu spre aripă',
        1009: 'Pompa veche, mutată în nișa din fața rezervorului',
        1010: 'Furtunul pompei ocolește rezervorul; traseele de lângă aripă sunt cele vechi',
    }
