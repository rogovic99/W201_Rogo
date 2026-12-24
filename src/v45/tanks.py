"""Vasul de expansiune 1204–1207 și rezervorul spălătorului 1006–1010, după fotografiile proprietarului și piesele W201 42986, 53871, 53873.

Cotele sunt estimate din proporțiile fotografiilor și din locul liber dintre pasajul roții, far și motor.
"""
from bay import *
from manifold3d import JoinType
from towers import swollen

AGED = dict(name='Plastic vas expansiune îmbătrânit', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.31, .225, .125, 1], metallicFactor=0, roughnessFactor=.45))
WAX = dict(name='Plastic spălător îngălbenit', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.62, .59, .36, 1], metallicFactor=0, roughnessFactor=.45))
NECK = np.array([-1595., 0, -357])                         # gâtul stă în colțul din spate, spre motor (50/165, poziția 47)
FLANGE = 709.
VENT, OUTLET, SENSOR = np.array([-1698., 747, -381]), np.array([-1700., 606, -386]), np.array([-1700., 658, -402])


# Locurile din triangulația celor două fotografii ale proprietarului, cât permit turnul și capota. Formele sunt construite în locul vechi, apoi mutate.
MOVE, WASH = np.array([140., 4, -75]), np.array([144., -4, -88])
LOW = np.array([4., -4, -75])                              # partea de jos rămâne în fața pasajului roții


def lean(v):
    """Partea de sus a rezervorului trece peste pasajul roții, iar cea de jos rămâne în fața lui; grosimea scade la 140 mm."""
    v = np.asarray(v, float)
    return np.c_[v[:, 0]+LOW[0]+(WASH[0]-LOW[0])*ease((v[:, 1]-540)/150), v[:, 1]+WASH[1], -655+(v[:, 2]+576)*.897]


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
    plan = (rect(-1704, -1602, -580, -376, 16)+CrossSection.circle(32, 64).translate([NECK[0], NECK[2]])).offset(14, JoinType.Round, 2, 48).offset(-14, JoinType.Round, 2, 48)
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
    neck = turned([(0, 32), (44, 31), (54, 28.5), (58, 25), (72, 25), (74, 23)], (NECK[0], 690, NECK[2]), (0, 1, 0), 56)
    saddle = Manifold.batch_hull([
                         cylinder((NECK[0], 692, NECK[2]), (NECK[0], 742, NECK[2]), 30, 27, 48), rbox((-1668, 700, -425), (-1608, 749, -388), 12)])
    dimple = cylinder((-1650, 722, -440), (-1650, 755, -440), 5, 17, 44)+cylinder((-1650, 749, -440), (-1650, 755, -440), 13.5, 23, 44)
    stamp = [rbox((-1690, 753, -556), (-1672, 754.8, -520), 1), rbox((-1690, 753, -498), (-1676, 754.8, -478), 1)]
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
    spill = cylinder((NECK[0]-20, 752, NECK[2]), (NECK[0]-42, 753, NECK[2]+1), 4, n=14)
    ear = Manifold.batch_hull([box((-1668, 703, -584), (-1636, 709, -578)), box((-1664, 676, -596), (-1640, 680, -592))])
    tab = rbox((-1666, 674, -622), (-1638, 678, -590), 8)-Manifold.batch_hull([cylinder((-1657, 670, -608), (-1657, 682, -608), 4, n=16), cylinder((-1647, 670, -608), (-1647, 682, -608), 4, n=16)])
    tank = union([upper-dimple, neck, saddle, rim, *stamp, lower, spout, seat, nipple, spill, ear, tab])-swollen(5).translate((-MOVE).tolist())      # fundul urmează pasajul roții
    return {None: [max(tank.decompose(), key=lambda m: m.volume())]}


def pressure_cap():
    """1205: capac ambutisat cu inele, guler și două urechi."""
    o = (NECK[0], 757.5, NECK[2])
    cap = turned([(0, 26), (0, 28.4), (10, 29), (13, 27.8), (14.5, 25), (13.8, 23.4), (13.8, 21.6), (14.6, 20.6), (13.8, 19.6), (13.8, 17), (15.2, 15.6), (15.2, 10.5), (13.6, 9), (13.6, 4.2), (15.4, 3.4), (15.4, .8)], o, (0, 1, 0), 72)
    ears = []
    for a in np.radians([176, 356]):
        d = np.array([np.cos(a), 0, np.sin(a)])
        c = np.array(o)+[0, 8.6, 0]
        ears.append(Manifold.batch_hull([cylinder(c+d*34, c+d*34+[0, 3, 0], 5, n=20), cylinder(c+d*22, c+d*22+[0, 3, 0], 14, n=28)]))
    return {MACHINED: [union([cap, *ears])]}


def level_sensor():
    """1206: inel de cauciuc, corp alb și fișă neagră cu cablu."""
    o = SENSOR
    ring = turned([(5, 16), (5, 18.5), (12, 18.5), (12, 16)], o, (-1, 0, 0), 32)-cylinder(o, o-[20, 0, 0], 12, n=24)
    body = turned([(4, 14), (11, 14), (12, 12), (14, 12)], o, (-1, 0, 0), 28)+rbox(o+[-20, -8, -6], o+[-13, 8, 6], 1.5)
    plug = rbox(o+[-24, -10, -8], o+[-17, 10, 8], 2)
    wire = pipe([o+[-22, -8, 4], o+[-22, -22, 16], (-1722, 612, -352), (-1712, 560, -340)], 2.6, 12, 10, 4)
    return {RUBBER: [ring], 146: [body], BLACK: [plug], CABLE: [wire]}


VENT_PATH = smooth_path([VENT+MOVE-[6, 0, 0], VENT+MOVE-[22, 2, 4], (-1597, 742, -469), (-1631, 706, -472), (-1666, 668, -466), (-1710, 647, -450), (-1764, 652, -409), (-1825, 680, -353), (-1866, 730, -298),
                         (-1895, 763, -252), (-1913, 788, -200), (-1918, 799, -150), (-1916, 803, -110), (-1907, 795, -60), (-1895, 778, -18), (-1872, 759, 11), (-1844, 740, 36), (-1820, 733.5, 49), (-1806, 733, 55)], 5, 30)      # triangulat


def hoses(atlas):
    """Furtunul de aerisire trece peste inelul ventilatorului la termostat, ca în fotografiile proprietarului."""
    vent = sweep(VENT_PATH, circle(8.6, 22))
    out = pipe([OUTLET+MOVE-[8, 0, 0], OUTLET+MOVE-[40, 0, 0], (-1650, 584, -430), (-1724, 566, -392), (-1782, 530, -345), (-1814, 478, -318), (-1834, 440, -296), (-1842, 412, -291)], 14, 40, 22, 6)
    spill = pipe([(-1473, 760, -434), (-1498, 766, -432), (-1525, 750, -434), (-1546, 722, -440), (-1573, 694, -455), (-1592, 668, -464), (-1616, 652, -484), (-1640, 615, -484), (-1652, 560, -478)], 5.2, 12, 14, 5)
    clamps = []
    for q, d, r in ((VENT+MOVE-[14, -3.5, 0], [-1, .2, .1], 8.6), (OUTLET+MOVE-[18, 0, 0], [-1, 0, 0], 14), ((-1812, 733, 53), VENT_PATH[-1]-VENT_PATH[-3], 8.6)):
        q, d = np.asarray(q, float), np.asarray(d, float)
        clamps.append(turned([(-4, r-.6), (-4, r+1.4), (4, r+1.4), (4, r-.6)], q, d, 32))
        up = -1 if q[0] < -1800 else 1                                  # sub urechea carcasei șurubul stă dedesubt
        clamps.append(rbox(q+[-5, min(up*(r+.6), up*(r+7)), -5], q+[5, max(up*(r+.6), up*(r+7)), 7], 1.2)+cylinder(q+[0, up*(r+4), -9], q+[0, up*(r+4), 9], 2.6, n=14))
    # Coliere de plastic care leagă furtunul de aerisire de cel al pompei ASD.
    from front import ASD_LINE
    big = smooth_path(ASD_LINE, 2, 34)
    ties = []
    for z in (-352, -449):
        a = VENT_PATH[int(np.argmin(abs(VENT_PATH[:, 2]-z)+1e3*(VENT_PATH[:, 1] > 760)))]
        k = int(np.argmin(np.linalg.norm(big-a, axis=1)))
        ties.append(tie(big[k], 12.3, a, 8.6, big[k+1]-big[k], 1 if z < -300 else -1))
    return None, {RUBBER: [vent, out, spill], GALV: clamps, BLACK: ties}


# ---------------------------------------------------------------- rezervorul spălătorului
# Conturul lateral (x, y) înainte de mutarea WASH: partea de sus este plată și lungă, ca în fotografii și în 86/015; jos urmează pasajul roții.
SIDE = [(x-52, y-26) for x, y in (
    (-1705, 451), (-1683, 466), (-1680, 491), (-1689, 536), (-1691, 586), (-1687, 638), (-1676, 690), (-1666, 726), (-1661, 750), (-1666, 765), (-1684, 769), (-1720, 769.5), (-1760, 769.5),
    (-1800, 768), (-1822, 760), (-1832, 742), (-1831, 718), (-1824, 690), (-1819, 640), (-1816, 608), (-1794, 566), (-1760, 523), (-1736, 481), (-1722, 458))]
LID, SLOPE = np.array([-1765., 744., -492.]), np.array([-.03, .999, .02])/np.linalg.norm([-.03, .999, .02])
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
    tank += turned([(-8, 40), (1.5, 40), (3, 38)], LID, SLOPE, 56)
    o, m = sensor_seat()
    tank += turned([(-8, 21), (1, 21), (2, 19.5)], o, m, 36)
    tank -= Manifold.batch_hull([cylinder((PUMP[0], 474, PUMP[2]), (PUMP[0], 560, PUMP[2]), 22, n=36), cylinder((PUMP[0]-40, 474, PUMP[2]), (PUMP[0]-40, 560, PUMP[2]), 22, n=36)])
    tank += turned([(0, 12), (5, 12)], (-1786, 450, PUMP[2]), (1, 0, 0), 24)
    x = face(642)-.8                                                      # numărul turnat pe fața dinspre far
    text = letters('2018690620', np.array([[0, 0, -1, x], [0, 1, 0, 636], [1, 0, 0, -547.]]), 11, 1.6, .15)
    tank = tank.refine_to_length(24).warp_batch(lean)-swollen(6)-swollen(6).translate([2, 6, -6])-turned([(520, 58), (712, 58), (716, 54)], (-1785, 0, -476), (0, 1, 0), 56)
    return {None: [max(tank.decompose(), key=lambda m: m.volume()), text.warp_batch(lean)^tank.translate([-2, 0, 0])]}


def sensor_seat():
    """Locul senzorului de nivel, în fața capacului, pe partea plată."""
    return np.array([-1835., 742.5, -478.]), np.array([-.08, .997, 0])/np.linalg.norm([-.08, .997, 0])


def washer_cap():
    u = np.cross(SLOPE, [0, 0, 1.])
    disc = turned([(2, 35), (2, 37.4), (6.5, 37.4), (8, 35.6), (8, 32), (7, 31), (7, 7), (7.8, 5), (7.8, 1)], LID, SLOPE, 64)
    c = LID+SLOPE*7
    pits = []
    for a in np.radians([90, 210, 330]):
        s = c+(np.cos(a)*u+np.sin(a)*np.array([0, 0, 1.]))*17.5
        pits.append(turned([(-1, 6.5), (1, 6.5), (1, 5)], s, SLOPE, 24)-cylinder(s-SLOPE*.2, s+SLOPE*3, 3.6, n=20))
    w = -(.5*u+.866*np.array([0, 0, -1.]))
    tab = Manifold.batch_hull([cylinder(LID+SLOPE*3-w*k, LID+SLOPE*6-w*k, 9, n=24) for k in (32, 44)])     # clapeta privește spre aripă
    return {None: [union([disc, tab, *pits])]}


def washer_sensor():
    o, m = sensor_seat()
    side = np.array([0, 0, 1.])
    disc = turned([(1, 17), (1, 19), (4, 19), (5, 17.5), (5, 9), (7, 8), (12, 8), (12, 3)], o, m, 40)
    up = np.cross(side, m)
    frame = np.c_[side, up, m, o+m*8]
    plug = rbox((0, -7, 0), (34, 7, 11), 2, axis=2).transform(frame)+rbox((9, 7, 2), (25, 9, 8), 1, axis=2).transform(frame)
    a = o+m*13.5+WASH
    wire = pipe([np.array(q, float)-WASH for q in (a+side*30, a+side*44, (-1696, 750, -489), (-1701, 738, -481), (-1703, 718, -478), (-1712, 690, -474), (-1722, 640, -478), (-1726, 580, -480))], 2.6, 12, 12, 4)
    return {None: [disc], BLACK: [plug], CABLE: [wire]}


def pump(atlas):
    """1009: pompa veche, rotită cu fișa spre motor și mutată în nișa din fața rezervorului."""
    turn = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])                    # −Z devine +X
    old = np.array([-1830., 450, -385])
    parts = [atlas.move(p, turn, PUMP+LOW-turn@old) for p in atlas.parts(1009)]
    atlas.g['meshes'][atlas.g['nodes'][1009]['mesh']]['primitives'] = parts


def outside(atlas, p):
    """Cele două furtunuri vechi de pe lângă aripă trec prin jgheabul de lângă muchie, în afara rezervorului și a vasului."""
    from towers import rail
    v = atlas.data_of(p)[0].copy()
    x, y, z = v.T
    low = np.interp(x, [-1804, -1756, -1696, -1636, -1576, -1516, -1456, -1408], [656, 673, 691, 708, 723, 738, 752, 763])
    high = np.interp(x, [-1816, -1756, -1636, -1516, -1408], [738, 744, 760, 775, 789])
    top = abs(y-high) < abs(y-low)
    w = ease((x+1838)/34)*ease((-1408-x)/60)*(z < -608)
    to = rail(x)-.36*np.where(top, 34, 25)+5.5
    v[:, 1] += w*(to-np.where(top, high, low))
    v[:, 2] += w*np.where(top, -656+621, -665+632)
    return atlas.place(p, v)


def washer_hoses(atlas):
    """1010: traseele vechi pe lângă aripă; capătul de la pompă ocolește rezervorul, iar cablul începe lângă aripă."""
    keep = []
    for p in atlas.parts(1010):
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        k = ~((c[:, 1] < 700) & (c[:, 0] < -1700)) if p['material'] == BLACK else ~((c[:, 0] < -1800) & (c[:, 2] > -617))
        keep.append(outside(atlas, atlas.keep(p, k)))
    q = PUMP+LOW+[0, 48, 0]
    return keep, {RUBBER: [pipe([q, q+[-16, 12, -2], (-1864, 530, -565), (-1864, 580, -575), (-1840, 640, -582), (-1815.5, 706, -584)], 3.4, 16, 12, 4)]}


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
    store(1006, washer())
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
        1006: 'Rezervor cu partea de sus plată și lungă, spatele curbat după pasajul roții, nișă pentru pompă și număr turnat',
        1007: 'Capac plat cu trei puncte în relief și clapetă, din același plastic îngălbenit',
        1008: 'Senzor rotund cu fișă neagră în fața capacului, cu cablu spre motor',
        1009: 'Pompa veche, mutată în nișa din fața rezervorului',
        1010: 'Furtunul pompei ocolește rezervorul; traseele de lângă aripă sunt cele vechi',
    }
