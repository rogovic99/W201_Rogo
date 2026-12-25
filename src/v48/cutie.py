"""Cutia 717.412, refăcută pe axa motorului: carcasa turnată împreună cu clopotul, piesa intermediară, capacul din spate, pârghiile, tijele și schimbătorul.

Surse: fotografiile 43032 (classicmercedesparts.co.uk), din care două vederi din stânga au fost măsurate cu găurile flanșei drept etalon; lungimea de
510 mm de la clopot la capătul arborelui, măsurată de un proprietar pe PeachParts; EPC 26/530, 26/560, 26/590, 26/517, 26/030 și 24/015. Capătul din
spate al tijelor vine din fotografiile de dedesubt ale unui 190 E 2.5-16 Evolution I. Repere locale: x de la planul flanșei spre spate, y și z față de ax."""
from ambreiaj import *
from bloc import GEARBOX, SEAT, SLAVE, UP, gather, refine, warp

points = hull


def hull(items):
    return Manifold.batch_hull(items) if isinstance(items[0], Manifold) else points(items)


TIP = 510.                                                  # capătul arborelui de ieșire
WALL_ = (134., 146.)                                        # peretele dintre clopot și treptele de viteză
SEAMS = (331., 411.)                                        # carcasă–piesă intermediară și piesă intermediară–capac
SPLIT = 150.                                                # clopotul și carcasa sunt o singură piesă turnată; aici se despart cele două poziții din atlas
FACE = 488.                                                 # fața flanșei de ieșire
BODY = [(-80, 62), (80, 62), (88, 54), (88, -58), (76, -94), (50, -113), (-50, -113), (-76, -94), (-88, -58), (-88, 54)]
HAT = [(-66, 40), (66, 40), (66, 84), (-66, 84)]
BOLTS = [(60, 87), (-58, 87), (-89, 44), (-91, 1), (-88, -70), (-40, -116), (45, -116), (91, -43), (91, 28)]
LEVERS = (((201, 38, 97), (173, -103, 120)), ((290, 39, 97), (290, -65, 126)), ((376, -11, 103), (390, 61, 113)))
DRIVE = (np.array([449., 70., -14.]), unit((.55, .7, -.45)))  # antrenarea kilometrajului, pe fața din spate
MOUNT = 532.                                                # gaura suportului din spate
EARS, EAR = (-50, 56), -140.                                # urechile piesei intermediare

FLOOR = -356.                                               # centrul burdufului din consolă
PIVOT = A(FLOOR, 424, 0)                                    # axul de comandă al schimbătorului


def at_(x, y, z):
    return A(PLANE+x, AXIS+y, z)


def put(cs, x0, x1):
    return across(cs, PLANE+x0, PLANE+x1, SHAFT)


def along(a, b, r, r1=None, n=32):
    return cylinder(at_(*a), at_(*b), r, r if r1 is None else r1, n)


def block(lo, hi, r=2.):
    return rbox(at_(*lo), at_(*hi), r, 0)


def loop(x, w, top, edge, n=48):
    """Secțiunea conului de sus: boltă de lățime 2w peste linia `edge`."""
    t = np.linspace(0, np.pi, n)
    e = 2/2.5
    z, y = w*np.sign(np.cos(t))*np.abs(np.cos(t))**e, edge+(top-edge)*np.sin(t)**e
    return np.vstack([at_(x, b, a) for a, b in zip(z, y)]+[at_(x, edge-12, -w*.97), at_(x, edge-12, w*.97)])


def solid(rings):
    s = loft(rings)
    return s if s.volume() > 0 else loft(rings[::-1])


CONE = [(104, 140, 164, 0), (125, 129, 158, 18), (159, 112, 148, 40), (209, 97, 129, 50), (249, 86, 111, 52), (300, 74, 93, 50), (318, 70, 86, 48)]


def cone(x):
    q = np.array(CONE, float)
    return [float(np.interp(x, q[:, 0], q[:, k])) for k in (1, 2, 3)]


def lobes(r=9.):
    return joined([CrossSection.batch_hull([disc(q, r, 28), disc((q[0]*.8, q[1]*.8), r+3, 28)]) for q in BOLTS])


CASE = joined([shape(BODY, 7), shape(HAT, 6)])


def casting():
    """Clopotul și carcasa, o singură piesă turnată (EPC 26/530, poziția 5)."""
    ground = shape(BODY, 7)
    rc = reach(ground)
    n = len(rc)
    t = np.arange(n)*2*np.pi/n
    r0 = reach(scallop(CONTOUR.offset(-4), 13))
    near = np.abs((t-np.arctan2(C[2], C[1]-AXIS)+np.pi) % (2*np.pi)-np.pi) < np.radians(26)
    r0 = np.where(near, np.minimum(r0, 176), r0)
    e = 2.3
    r1 = (np.abs(np.sin(t)/140)**e+np.abs(np.cos(t)/166)**e)**(-1/e)-1.5*np.cos(t)
    MAIN = 109.
    side = lambda x: r0+(r1-r0)*x/MAIN
    xs = (13., 29., 52., 77., 95., MAIN)
    k = lambda a: r1*(1-a)+rc*a
    outer = skin([(PLANE+.2, r0), *[(PLANE+x, side(x)) for x in xs], (PLANE+120, k(.3)), (PLANE+134, k(.66)), (PLANE+150, k(.93)), (PLANE+164, rc+.4)])
    outer += put(ground, 150, SEAMS[0])+put(CASE, 300, SEAMS[0])+put(CASE.offset(4)+lobes(), SEAMS[0]-13, SEAMS[0]-.3)
    outer += solid([loop(*q) for q in CONE])
    # baia de jos, cu nervurile ei, și talpa clopotului
    sump = shape([(-64, -80), (64, -80), (56, -122), (30, -139), (-30, -139), (-56, -122)], 8)
    outer += put(sump, 140, 306)+hull([put(sump, 305, 306), put(shape([(-56, -90), (56, -90), (48, -113), (-48, -113)], 5), 317, 318)])
    bones = [put(shape([(-60, -90), (60, -90), (54, -128), (30, -149), (-30, -149), (-54, -128)], 5), x-2.4, x+2.4) for x in (176, 210, 243, 277)]
    bones += [block((140, -149, -2.4), (300, -100, 2.4), .6), hull([block((24, -177, -34), (164, -169, 34), 2), block((60, -160, -20), (150, -150, 20), 2)])]
    # nervurile: inelul mare, arcele conului și grila de pe fețele laterale
    w = 4.5
    ring = skin([(PLANE+MAIN-4, r1-2), (PLANE+MAIN-2, r1+w), (PLANE+MAIN+2, r1+w), (PLANE+MAIN+4, r1-2)])
    for x in (159., 209., 249., 284.):
        a, b, c = cone(x)
        bones.append(solid([loop(x-2.6, a-1, b-1, c), loop(x-1.6, a+w, b+w, c), loop(x+1.6, a+w, b+w, c), loop(x+2.6, a-1, b-1, c)]))
    crest = [(q[0], q[2]) for q in CONE]
    bones += [hull([block((a[0]-.5, a[1]-9, -2.4), (a[0]+.5, a[1]+4.5, 2.4), .2), block((b[0]-.5, b[1]-9, -2.4), (b[0]+.5, b[1]+4.5, 2.4), .2)]) for a, b in zip(crest, crest[1:])]
    for q in np.radians([-168, -140, -112, -90, -64, -36, 36, 92, 112, 138, 165]):
        k_ = int(round(np.degrees(q) % 360/360*n)) % n
        d, u = A(0, np.cos(q), np.sin(q)), A(0, -np.sin(q), np.cos(q))*2
        m = lambda x, h: A(PLANE+x, AXIS, 0)+d*(side(x)[k_]+h)
        bones.append(hull([m(x, h)+u*g for x, h in ((11, -4), (11, 3), (36, w), (MAIN, w), (MAIN, -4)) for g in (-1, 1)]))
    for s in (-1, 1):
        flat_ = lambda a, b: block((a[0], a[1], min(s*82, s*91)), (b[0], b[1], max(s*82, s*91)), 1)
        bones += [flat_((x-2, -92), (x+2, 60)) for x in ((203, 243, 278, 310) if s < 0 else (248, 312))]
        bones += [flat_((165 if s > 0 else 200, y-2), (SEAMS[0]-2, y+2)) for y in ((51, -7) if s < 0 else (-55,))]
    bones += [block((155, -100, -101), (264, -49, -70), 6), block((158, -97, -102.4), (260, -76, -90), 1)]  # umărul cu numărul cutiei
    bones += [along((300, -45, -70), (300, -45, -94), 20.5, n=48), along((298, -120, -20), (298, -143, -20), 16, n=40)]  # bosajele dopurilor
    bones += [block((230, y-4, -99), (256, y+4, -80), 2) for y in (-30, -46)]
    bones += [along((x, y, 70), (x, y, 94), r) for x, y, r in ((201, 38, 17), (290, 39, 17), (248, -31, 11), (248, -66, 10), (263, 53, 10), (324, -43, 10))]
    bones += [along((160, 72, 90), (160, 72, 124), 11), along((216, -45, 87), (SEAMS[0]-2, -45, 87), 8.5), along((306, 28, 87), (SEAMS[0]-2, 28, 87), 8)]
    bones += [along((288, 35, -80), (288, 35, -92), 13), along((270, 35, -80), (270, 35, -92), 9), along((205, 33, -80), (205, 33, -92), 13), along((222, 33, -80), (222, 33, -92), 9)]
    dome = round_([(PLANE, 0), (PLANE, 52), (-1142, 51.5), (-1122, 45), (-1107, 33), (-1097, 16), (-1094, 0)], C, 72)
    room = round_([(PLANE-3, 0), (PLANE-3, 46), (-1142, 45.5), (-1124, 39.5), (-1110, 27.5), (-1101, 11), (-1099, 0)], C, 72)
    for q in ('H4', 'H5'):                                   # locul șuruburilor electromotorului, pe lângă cupolă
        dome, room = dome-rod(-1143, -1080, 13, STUD[q], n=32), room-rod(-1170, -1080, 17, STUD[q], n=32)
    s = outer+ring+dome+union(bones)+across(CONTOUR, PLANE, PLANE+14, SHAFT)
    for q in HOLES:
        s -= rod(PLANE+14, PLANE+60, 12.6, STUD[q], n=32)
    # golurile
    mouth = reach(scallop(CONTOUR.offset(-13), 15.5))
    assert mouth.min() > 148, mouth.min()
    inner = skin([(PLANE-3, mouth), (PLANE+12, mouth), (PLANE+13.5, side(13.5)-5.5), *[(PLANE+x, side(x)-5.5) for x in xs[1:-1]], (PLANE+106, r1-6), (PLANE+119, k(.28)-6.5), (PLANE+WALL_[0], k(.62)-7)])
    vault = solid([loop(x, a-5.5, b-5.5, c) for x in (100, 125, 142, 159, 209, 249, 272) for a, b, c in [cone(x)]])
    gears = block((WALL_[1]+4, 0, -62), (SEAMS[0]+5, 64, 62), 3)+put(ground.offset(-6), WALL_[1], SEAMS[0]+5)+put(sump.offset(-6), WALL_[1]+4, 300)+put(CASE.offset(-6), 306, SEAMS[0]+5)
    s = s-inner-(room-rod(-1200, -1000, .1, C))-(vault-block((WALL_[0]-60, -200, -200), (400, 68, 200), .01))-gears
    for g in (-1, 1):                                        # fereastra triunghiulară de sub coada conului
        s -= hull([at_(x, y, g*z) for x, y in ((247, 69), (247, 82), (274, 78), (274, 71)) for z in (30, 140)])
    # peretele din față: capacul cu rulment, tubul de ghidare și talpa cilindrului receptor
    plate = joined([disc((0, 0), 40, 64), *[CrossSection.batch_hull([disc((0, 0), 26, 40), disc(q, 9, 24)]) for q in PLATE]])
    s += put(plate, WALL_[0]-8, WALL_[0]+2)
    pad = CrossSection.batch_hull([disc((SLAVE[2], SLAVE[1]), 21, 40), *[disc((SLAVE[2]+UP[2]*g*31, SLAVE[1]+UP[1]*g*31), 11, 28) for g in (-1, 1)]])
    s += across(pad, PLANE+WALL_[0]-7, SEAT, SHAFT)
    s = pocket(s)
    s -= rod(-1040, -960, 21, SHAFT)
    s += round_([(-1104, 16.8), (-1104, 18.6), (-1024, 18.6), (-1024, 30), (-1014, 30), (-1014, 16.8)], n=64)
    s -= rod(-1045, SEAT+1, 14, SHAFT+SLAVE)
    for g in (-1, 1):
        s -= rod(-1045, SEAT+1, 4, SHAFT+SLAVE+UP*g*31, n=20)
    band_ = CONTOUR.offset(-4)-CONTOUR.offset(-8.6)          # fantele de ușurare de pe fața flanșei
    band_ -= joined([disc(SPOT[q], 14.5, 32) for q in SPOT]+[disc((C[2], C[1]-AXIS), 57, 48)])
    band_ -= joined([shape([(0, -2.5), (260, -2.5), (260, 2.5), (0, 2.5)]).rotate(float(a)) for a in np.arange(7, 360, 14)])
    s -= across(joined([CrossSection([p]) for p in band_.to_polygons() if abs(CrossSection([p]).area()) > 40]), PLANE-1, PLANE+6, SHAFT)
    for q in SPOT:
        s -= rod(PLANE-2, PLANE+16, 5.6 if q in HOLES else 5, STUD[q], n=24)
    s -= along((300, -45, -60), (300, -45, -100), 14.5, n=40)+along((298, -150, -20), (298, -110, -20), 10, n=32)
    return max(s.decompose(), key=lambda q: q.volume())


PLATE = ((-32, 48), (36, 45), (-40, -72), (38, -70))


def pocket(s):
    """Buzunarul din dreapta: deschis spre exterior, cu cilindrul receptor pe umărul din față."""
    y = SLAVE[1]
    deep, long = (SEAT-PLANE, y-41, -62), (238., y-21, -62)
    liner = block((SEAT-PLANE-3, y-46, -92), (184, y+44, -56), 3)+block((180, y-26, -92), (243, y+25, -56), 3)
    return s+(liner ^ block((130, -200, -400), (300, 58, 400), .01))-block((SEAT-PLANE, y-41, -260), (179, y+39, -63), 3)-block((170, y-21, -260), (238, y+20, -63), 3)


def middle():
    a, b = SEAMS
    s = put(CASE, a, b)+put(CASE.offset(4)+lobes(), a+.3, a+10)+put(CASE.offset(4)+lobes(), b-10, b-.3)
    # puntea de sus, cu ferestre pe ambele părți
    s += put(shape([(-62, 80), (62, 80), (62, 95), (20, 98), (-20, 98), (-62, 95)], 2), a+2, b-1)
    for x0, x1 in ((a+13, a+38), (a+43, b-13)):
        s -= block((x0, 83.5, 34), (x1, 91, 90), 1)+block((x0, 83.5, -90), (x1, 91, -34), 1)
    bones = [along((a+2, y, z), (b-2, y, z), 8.2) for z, y in BOLTS if y > -100 and y < 80]
    for g in (-1, 1):
        bones += [block((a+4, y-2, min(g*82, g*92)), (b-4, y+2, max(g*82, g*92)), 1) for y in (30, -32, -79)]
    # urechile suportului de evacuare, cu gaura de-a lungul mașinii (EPC 49/285)
    for z in EARS:
        bones.append(hull([block((384, -112, z-20), (400, -104, z+20), 2), along((386, EAR, z), (398, EAR, z), 15)]))
    s += union(bones)
    s -= put(CASE.offset(-6), a-2, a+16)+put(CASE.offset(-6), a+30, b+2)
    s -= along((a+14, 0, 0), (a+32, 0, 0), 33, n=48)+along((a+14, -72, 0), (a+32, -72, 0), 33, n=48)
    s -= union([along((380, EAR, z), (404, EAR, z), 9, n=28) for z in EARS])
    return max(s.decompose(), key=lambda q: q.volume())


def tail():
    """Capacul din spate, cu brațul suportului (EPC 26/560, poziția 38)."""
    b = SEAMS[1]
    ring = lambda k: np.asarray(max(k.to_polygons(), key=len))
    s = put(CASE.offset(4)+lobes(), b+.3, b+11)
    n = 180
    r = reach(CASE)
    t = np.arange(len(r))*2*np.pi/len(r)
    end = (np.abs(np.sin(t)/66)**2.6+np.abs(np.cos(t)/70)**2.6)**(-1/2.6)
    mix = lambda a, d=0.: np.maximum(r*(1-a)+end*a-d, 12)
    shell = [(b, 0.), (b+16, .06), (b+30, .42), (b+40, .78), (b+47, 1.)]
    s += skin([(PLANE+x, mix(a)) for x, a in shell])
    s += rod(PLANE+b+40, PLANE+b+52, 42, SHAFT, r1=36, n=64)
    for z, y in BOLTS:
        s += along((b+2, y, z), (b+16, y, z), 8.6)
    arm = lambda z0, z1: hull([at_(x, y, z) for x, y in ((b+6, -58), (b+50, -44), (b+84, -70), (b+150, -106), (b+150, -118), (b+34, -118), (b+6, -112)) for z in (z0, z1)])
    taper = across(shape([(-300, -300), (300, -300), (300, 300), (-300, 300)]), PLANE+b, PLANE+b+151, SHAFT)
    plan = shape([(b, -64), (b+60, -57), (b+150, -52), (b+150, 52), (b+60, 57), (b, 64)], 3).extrude(400).transform([[1, 0, 0, PLANE], [0, 0, 1, AXIS-200], [0, 1, 0, 0]])
    s += (arm(-70, 70) ^ plan ^ taper)-hull([at_(x, y, z) for x, y in ((b+56, 0), (b+56, -92), (b+92, -109), (b+160, -109), (b+160, 0)) for z in (-43, 43)])
    s += along((MOUNT, -118, 0), (MOUNT, -105, 0), 15)+along((b+14, 50, 78), (b+14, 75, 81), 9)
    s -= skin([(PLANE+x-7, mix(a, 6.5)) for x, a in shell])
    s -= along((MOUNT, -130, 0), (MOUNT, -90, 0), 6.2, n=24)
    p, d = DRIVE
    a, c = PLANE_(p), unit(d)
    s += cylinder(a-c*22, a+c*8, 16, n=40)
    s -= cylinder(a-c*40, a+c*9, 12.2, n=36)
    s -= rod(PLANE+b, PLANE+b+80, 33, SHAFT, n=48)
    s = max(s.decompose(), key=lambda q: q.volume())
    heads = [bolt(at_(b+16, y, z), [1, 0, 0], 13, 7, 12, 4, 9) for z, y in BOLTS]
    seal = round_([(PLANE+b+44, 25.5), (PLANE+b+44, 33.2), (PLANE+b+52.4, 33.2), (PLANE+b+52.4, 25.5)], SHAFT, 48)
    vent = [cylinder(at_(b+14, 74, 81), at_(b+14, 89, 81), 12, 11.4, n=36)]
    return {0: [s], STEEL: heads, RUBBER: [seal], CREAM: vent}


CREAM = 250                                                 # capacul aerisitorului: plastic alb-gălbui


def PLANE_(p):
    return at_(*p)


def flange():
    """Flanșa cu trei brațe, pe canelurile arborelui de ieșire (EPC 26/560, poziția 72)."""
    arms = joined([CrossSection.batch_hull([disc((0, 0), 13, 48), disc((45*np.cos(q), 45*np.sin(q)), 13.5, 32)]) for q in np.radians((0, 120, 240))]+[disc((0, 0), 26, 64)]).offset(-5).offset(5)
    s = put(arms, FACE-14, FACE)+rod(PLANE+FACE-28, PLANE+FACE-10, 25.4, SHAFT, n=48)
    for q in np.radians((0, 120, 240)):
        s -= rod(PLANE+FACE-20, PLANE+FACE+2, 6.2, at_(0, 45*np.sin(q), 45*np.cos(q)), n=24)
    s -= rod(PLANE+FACE-40, PLANE+FACE+4, 17, SHAFT, n=48)
    lock = rod(PLANE+FACE-4, PLANE+FACE+5, 20, SHAFT, n=12)-rod(PLANE+FACE-40, PLANE+FACE+8, 14.2, SHAFT, n=40)
    return {522: {3: [s, lock]}}


def bent(a, b, r0, r1, t=4.5):
    """Pârghie din bandă, cu treaptă pe z între cele două capete."""
    a, b = np.array(a, float), np.array(b, float)
    q = lambda k: a[:2]+(b[:2]-a[:2])*k
    d = lambda p, z, r: cylinder(at_(p[0], p[1], z), at_(p[0], p[1], z+t), r, n=36)
    z0, z1 = a[2], b[2]
    w = lambda k: 11.5+(k-.5)*2
    return union([hull([d(q(0), z0, r0), d(q(.25), z0, w(.25))]), hull([d(q(.25), z0, w(.25)), d(q(.42), z1, w(.42))]), hull([d(q(.42), z1, w(.42)), d(q(1), z1, r1)])])


def eye(s, p, r):
    p = at_(*p)
    s += cylinder(p-[0, 0, 4.5], p+[0, 0, 9], r, n=48)
    s -= cylinder(p-[0, 0, 9], p+[0, 0, 14], r-3.2, n=48)
    pad_ = cylinder(p-[0, 0, 6], p+[0, 0, 10.5], r-3.2, n=48)-cylinder(p-[0, 0, 9], p+[0, 0, 14], 5.4, n=24)
    return s, pad_


def levers():
    """Cele trei pârghii, pe stânga cutiei (EPC 26/590, pozițiile 44, 78 și 121–123)."""
    steel, rubber = [], []
    for (a, b), r in zip(LEVERS, (20.5, 20.5, 19)):
        s = bent(a, b, 15, r)
        s, soft = eye(s, b, r)
        top = at_(*a)
        steel += [s, cylinder(top-[0, 0, 12], top+[0, 0, 6], 10, n=36), cylinder(top+[0, 0, 5], top+[0, 0, 14], 7.5, n=32)-cylinder(top+[0, 0, 9], top+[0, 0, 15], 3.6, n=6)]
        rubber.append(soft)
    # colivia de blocare, cu cele două șuruburi
    c = shape([(-10, 27), (10, 27), (19, 8), (19, -8), (10, -27), (-10, -27), (-19, -8), (-19, 8)], 5)
    cage = c.extrude(9)-disc((0, 0), 9, 32).extrude(20)
    for g in (-1, 1):
        for h in (-1, 1):
            cage += rbox([min(g*7, g*17), h*7-3.4, 6], [max(g*7, g*17), h*7+3.4, 14], 1, 0)
    cage = cage.translate(at_(247, 14, 91).tolist())
    steel += [bolt(at_(247, 14+g*22, 100), [0, 0, 1], 10, 5, 8, 3, 0) for g in (-1, 1)]
    steel += [bolt(at_(248, -31, 94), [0, 0, 1], 17, 8, 10, 5, 0), bolt(at_(345, 45, 88), [0, 0, 1], 13, 7, 8, 4, 9)]
    # știfturile furcilor, pe dreapta
    for x, y, g in ((288, 35, -1), (205, 33, 1)):
        k = CrossSection.batch_hull([disc((x, y), 12.5, 32), disc((x+g*18, y), 8, 28)]).extrude(4).translate([PLANE, AXIS, -96])
        steel += [k, cylinder(at_(x, y, -95.5), at_(x, y, -98), 8, n=28), bolt(at_(x+g*18, y, -96), [0, 0, -1], 10, 5, 8, 3, 0)]
    return {527: {3: steel, 0: [cage], RUBBER: rubber}}


def linkage():
    """Schimbătorul de pe podea și tijele, după EPC 26/030; capătul din spate al tijelor este citit din fotografia de dedesubt."""
    x, y, _ = PIVOT
    box = rbox([x-58, 441, -42], [x+58, 446.5, 42], 2, 0)+rbox([x-28, 441, -22], [x+28, 456, 22], 4, 0)+rbox([x-20, 412, -24], [x+20, 446, 24], 6, 0)
    box += cylinder(PIVOT-[0, 0, 33], PIVOT+[0, 0, 33], 12.5, n=36)
    box -= hull([A(x+a, 418, b) for a in (-11, 11) for b in (-15, 15)]+[A(x+a, 470, b) for a in (-24, 24) for b in (-18, 18)])
    box -= cylinder(PIVOT-[0, 0, 50], PIVOT+[0, 0, 50], 7.6, n=28)
    frame_ = [rbox([x-58, 458.2, -44], [x+58, 460.6, 44], 1, 0)-rbox([x-34, 440, -26], [x+34, 480, 26], 4, 0)]
    studs = [cylinder([x+a, 437, b], [x+a, 466, b], 3, n=16)+nut(A(x+a, 460.6, b), A(x+a, 465, b), 10) for a in (-50, 50) for b in (-34, 34)]
    shaft = cylinder(PIVOT-[0, 0, 46], PIVOT+[0, 0, 65], 7.2, n=28)
    arms, pins, rods = [], [], []
    ends = [(x-14, 371, 57.5), (x-4, 374, 47), (x+8, 378, 36.5)]
    for (ex, ey, ez), h in zip(ends, (0, 1, 2)):
        a, b = A(x, y, ez), A(ex, ey, ez)
        arms.append(hull([cylinder(a-[0, 0, 2], a+[0, 0, 2], 12, n=32), cylinder((a+b)/2-[0, 0, 2], (a+b)/2+[0, 0, 2], 8, n=28)])
                    + hull([cylinder((a+b)/2-[0, 0, 2], (a+b)/2+[0, 0, 2], 8, n=28), cylinder(b-[0, 0, 2], b+[0, 0, 2], 8.5, n=28)]))
        pins.append(cylinder(b-[0, 0, 3], b+[0, 0, 9], 4, n=20))
    q = [at_(*b) for _, b in LEVERS]
    lines = [
        [q[0]+[0, 0, -7], q[0]+[0, 0, 17], q[0]+[16, 1, 19], (-900, 292, 137), (-800, 318, 122), (-640, 348, 95), (-500, 363, 73)],
        [q[1]+[0, 0, -7], q[1]+[0, 0, 15], q[1]+[16, 1, 17], (-800, 334, 134), (-640, 366, 92), (-480, 374, 62)],
        [q[2]+[0, 0, -7], q[2]+[0, 0, 15], q[2]+[16, -3, 16], (-690, 430, 104), (-600, 408, 80), (-480, 390, 50)]]
    for line, end in zip(lines, ends):
        e, last = A(*end)+[0, 0, 5.5], A(*line[-1])
        d = unit(e-last)
        neck = e-d*34
        rods.append(pipe([*line, neck], 4.1, n=16, step=5, radius=9)+cylinder(neck-d*14, neck+d*3, 4.1, n=16))
        rods.append(nut(neck-d*12, neck-d*6, 13)+cylinder(neck-d*6, neck+d*14, 7, n=28))
        k = (cylinder(e-[0, 0, 3], e+[0, 0, 3], 11, n=36)-cylinder(e-[0, 0, 5], e+[0, 0, 5], 6.4, n=28))
        rods.append(k+hull([cylinder(neck+d*13, neck+d*14, 5.5, n=20), cylinder(e-d*10-[0, 0, 2.6], e-d*10+[0, 0, 2.6], 5, n=20)])-cylinder(e-[0, 0, 5], e+[0, 0, 5], 6.4, n=28))
        pins.append(cylinder(e-[0, 0, 3.4], e+[0, 0, 3.4], 6.3, n=28)-cylinder(e-[0, 0, 5], e+[0, 0, 5], 4.1, n=20))
    stick = pipe([A(x, 436, 0), A(x, 480, 0), A(x-3, 540, 0), A(x-5, 584, 0)], 6, n=24)
    fork_ = rbox([x-9, 414, -11], [x+9, 446, 11], 3, 0)
    boot = cylinder([x-3, 541, 0], [x-5, 584, 0], 8, n=28)
    return {1041: {0: [box], BLK: frame_, 3: [*studs, shaft, *arms]}, 1042: {3: rods, 4: pins}, 1043: {3: [stick+fork_], 4: [boot-cylinder([x-3, 535, 0], [x-5, 590, 0], 5.9, n=24)]}}


def hanger():
    """Suportul țevii din față (EPC 49/285, 190 D 2.5, pozițiile 59, 68, 74–92): brida vine de sus, banda trece pe sub țeavă."""
    x0, x1 = 372., 376.
    face = shape([(74, EAR+15), (74, EAR-15), (-78, EAR-15), (-122, -232), (-160, -272), (-198, -272), (-176, -246), (-146, -218), (-104, EAR+15)], 4)
    s = put(face, x0, x1)+block((x0, -272, -238), (x0+27, -268.6, -172), .8)
    for z in EARS:
        s -= along((x0-5, EAR, z-3), (x1+5, EAR, z-3), 5.2, n=24)+along((x0-5, EAR, z+3), (x1+5, EAR, z+3), 5.2, n=24)
    c, r_ = A(PLANE+x0+14, 139.6, -205.5), 26.3
    t = np.linspace(0, np.pi, 25)
    u = [c+[0, -44, r_], c+[0, -20, r_], *[c+[0, r_*np.sin(q), r_*np.cos(q)] for q in t], c+[0, -20, -r_], c+[0, -44, -r_]]
    for g in (-1, 1):
        s -= cylinder(c+[0, -60, g*r_], c+[0, 0, g*r_], 3.6, n=20)
    low = AXIS-272
    nuts = [nut(A(c[0], low-8, c[2]+g*r_), A(c[0], low-2, c[2]+g*r_), 13)+cylinder([c[0], low-2, c[2]+g*r_], [c[0], low, c[2]+g*r_], 8, n=28) for g in (-1, 1)]
    bolts_, soft = [], []
    for z in EARS:
        bolts_ += [bolt(at_(x0-1, EAR, z), [-1, 0, 0], 13, 7, 40, 4, 10), nut(at_(406, EAR, z), at_(413, EAR, z), 13)+along((403.5, EAR, z), (406, EAR, z), 11)]
        soft += [round_([(PLANE+a, 4.2), (PLANE+a, 15), (PLANE+b, 15), (PLANE+b, 4.2)], at_(0, EAR, z), 36) for a, b in ((x1, 385.8), (398.2, 403.4))]
        soft.append(round_([(PLANE+385, 4.2), (PLANE+385, 8.8), (PLANE+399, 8.8), (PLANE+399, 4.2)], at_(0, EAR, z), 32))
    return {1233: {17: [s], 21: bolts_, RUBBER: soft}, 1234: {18: [pipe(u, 2.9, n=16)], 3: nuts}}


def parts():
    s = casting()
    front, rear_ = (s.trim_by_plane([g, 0, 0], g*(PLANE+SPLIT)) for g in (-1, 1))
    pins = [rod(PLANE-9, PLANE+13, 5, STUD[k], n=24) for k in DOWELS]
    heads = [bolt(at_(WALL_[0]-8, q[1], q[0]), [-1, 0, 0], 13, 6, 0, 0, 8) for q in PLATE]
    fill = along((300, -45, -90), (300, -45, -99), 18.5, n=40)+along((300, -45, -75), (300, -45, -92), 14, n=32)-along((300, -45, -90), (300, -45, -101), 8.2, n=6)
    drain = along((298, -141, -20), (298, -147, -20), 14.5, n=40)+along((298, -122, -20), (298, -142, -20), 9.6, n=28)-along((298, -138, -20), (298, -149, -20), 8, n=6)
    p, d = PLANE_(DRIVE[0]), DRIVE[1]
    drive = cylinder(p-d*30, p+d*10, 12, n=36)-cylinder(p+d*2, p+d*12, 7.5, n=28)
    return {515: {0: [front], STEEL: [*pins, *heads]}, 517: {0: [rear_]}, 518: {3: [fill, drain]}, 519: {0: [middle()]}, 520: tail(), 521: {4: [drive]},
            81: {3: [nut(p+d*9, p+d*22, 19)+cylinder(p+d*4, p+d*10, 7.3, n=28), bolt(p+unit(np.cross(d, [0, 1, 0]))*-15+d*8, d, 10, 5, 4, 2.6, 0)]}, **flange(), **levers(), **linkage(), **hanger()}


# trenul de roți: cotele vechi pe x → cotele cerute de lungimea reală
TRAIN = np.array([(-1030, -1030), (-996, -1004), (-942, -975), (-903, -946), (-874, -923), (-859, -914), (-828, -891), (-789, -859), (-758, -836), (-745, -829), (-718, -812),
                  (-629, -790), (-609, -768), (-600, -766), (-575, -741), (-541, -700), (-509, PLANE+TIP)], float)


def straighten(atlas):
    """Arborii, roțile și furcile interioare: din înclinarea veche pe axa motorului, apoi la lungimea nouă."""
    a = np.radians(2.8)
    R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    o = A(CRANK_FACE, AXIS+DROP, 0)
    for i in (526, *range(528, 541)):
        for j, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            v = (v-o)@R+[CRANK_FACE, AXIS, 0]
            n = n@R
            # distanța dintre arbori: 66 mm, din alezajele piesei intermediare (EPC 26/560)
            k = 1-.28*ease(-1030, -1004, v[:, 0])*(1-.5*ease(-541, -520, v[:, 0])) if i not in (526,) else 1.
            v[:, 1:] = [AXIS, 0]+(v[:, 1:]-[AXIS, 0])*np.reshape(k, (-1, 1))
            x = np.interp(v[:, 0], *TRAIN.T)
            v[:, 0] = np.where(v[:, 0] < -1030, v[:, 0], x)
            atlas.parts(i)[j] = atlas.primitive(p['material'], v, n, f, color, uv)


def shaft(atlas):
    """Capătul din față al arborelui cardanic ajunge la flanșa nouă; discul elastic rămâne același."""
    dx, dy = PLANE+FACE+511, AXIS-363.6
    fall = lambda x: dy*(1-np.clip((x+480)/760, 0, 1))
    for i in (17, 18, 19, 20, 21):
        def move(v):
            x = v[:, 0].copy()
            v[:, 1] += fall(x) if i > 19 else dy
            if i < 21:
                v[:, 0] = np.where(x < -420, x+dx, np.interp(x, [-420, -175], [-420+dx, -175])) if i == 20 else x+dx
                v[:, 0] = np.where((i == 20) & (x > -175), x, v[:, 0])
            return v
        warp(atlas, i, move)


def patch(atlas):
    from forms import mesh
    prim = lambda m, s: atlas.primitive(m, *mesh(s, 34))
    straighten(atlas)
    shaft(atlas)
    # suportul din spate: traversa rămâne, tamponul este cel din EPC 24/015, poziția 26
    x = PLANE+MOUNT
    keep = []
    for p in atlas.parts(1118):
        v, n, f, color, uv = atlas.data_of(p)
        k = v[f].mean(1)
        good = ~((np.abs(k[:, 2]) < 60) & (k[:, 1] > 204)) if p['material'] == 3 else np.ones(len(f), bool)
        if p['material'] != RUBBER:
            keep.append(atlas.primitive(p['material'], v+[x+625, 0, 0], n, f[good], color, uv))
    top = AXIS-118.4
    seat = rbox([x-32, 209, -46], [x+32, 212, 46], 1, 0)+union([rbox([x-30, 211, g*36-7], [x+30, 236, g*36+7], 2, 0) for g in (-1, 1)])
    block_ = hull([rbox([x-28, 212, -29], [x+28, 218, 29], 2, 0), rbox([x-26, 246, -24], [x+26, 252, 24], 2, 0)])
    lid = rbox([x-28, 251, -26], [x+28, top, 26], 2, 0)+cylinder([x, 250, 0], [x, AXIS-82, 0], 6, n=24)+nut(A(x, AXIS-104.8, 0), A(x, AXIS-94, 0), 19)
    atlas.parts(1118)[:] = [*keep, prim(RUBBER, block_), prim(BLK, seat), prim(3, lid)]
    cable(atlas, prim)
    opening(atlas)


def cable(atlas, prim):
    """Axul kilometrajului: de la garnitura din tunel, pe lângă capacul cutiei, la antrenarea din spate."""
    p, d = PLANE_(DRIVE[0]), DRIVE[1]
    line = [(-874, 525.5, 91), (-858, 519, 83), (-836, 500, 88), (-800, 478, 100), (-745, 473, 100), (-720, 473, 99), (-688, 472, 74), (-655, 472, 42), (-634, 474, 0), p+d*44, p+d*20]
    v, n, f, color, uv = atlas.data_of(atlas.parts(80)[0])
    f = f[v[f][:, :, 0].max(1) < -760]                      # fără șurubul de pe capacul vechi
    atlas.parts(80)[:] = [atlas.primitive(2, v, n, f, color, uv), prim(2, pipe(line, 3.7, n=16, step=6, radius=26))]


def opening(atlas):
    """Decupajul schimbătorului vine sub burduf: tabla și izolația se întind pe lungime, iar înălțimea urmează profilul tunelului."""
    knots = np.array([(-960, -960), (-760, -720), (-590, -422), (-440, -272), (-120, -120)], float)
    for i in (1191, 773):
        near = lambda lo, hi: (lo[:, 0] < -120) & (hi[:, 0] > -940) & (hi[:, 1] > 400) & (np.abs(lo[:, 2]+hi[:, 2]) < 170)
        for j, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            top = (np.abs(v[:, 2]) < 75) & (v[:, 1] > 425) & (v[:, 0] > -960) & (v[:, 0] < -120)
            if top.sum() < 50:
                continue
            atlas.parts(i)[j] = p = refine(p, atlas, near, longest=24.)
            v, n, f, color, uv = atlas.data_of(p)
            x = np.arange(-960, -110, 10.)
            c = (np.abs(v[:, 2]) < 58) & (v[:, 1] > 425)
            q = v[c]
            roof = np.array([np.percentile(q[np.abs(q[:, 0]-a) < 22][:, 1], 92) if (np.abs(q[:, 0]-a) < 22).sum() > 3 else np.nan for a in x])
            roof = np.interp(x, x[~np.isnan(roof)], roof[~np.isnan(roof)])
            w = (1-ease(48, 74, np.abs(v[:, 2])))*(v[:, 1] > 400)
            new = np.interp(v[:, 0], knots[:, 0], knots[:, 1], left=np.nan, right=np.nan)
            new = np.where(np.isnan(new), v[:, 0], new)
            new = v[:, 0]+(new-v[:, 0])*w
            v[:, 1] += np.interp(new, x, roof)-np.interp(v[:, 0], x, roof)
            v[:, 0] = new
            atlas.parts(i)[j] = atlas.primitive(p['material'], v, n, f, color, uv)
    # mocheta are deschidere sub burduf
    for j, p in enumerate(list(atlas.parts(771))):
        v, n, f, color, uv = atlas.data_of(p)
        if uv is None and (np.abs(v-[FLOOR, 465, 0]) < [200, 12, 200]).all(1).any():
            p = refine(p, atlas, lambda lo, hi: (lo[:, 0] < FLOOR+60) & (hi[:, 0] > FLOOR-60) & (np.abs(lo[:, 2]+hi[:, 2]) < 110) & (hi[:, 1] > 445), longest=9.)
            v, n, f, color, uv = atlas.data_of(p)
            c = v[f].mean(1)
            hole = (np.abs(c[:, 0]-FLOOR) < 62) & (np.abs(c[:, 2]) < 48) & (c[:, 1] > 445)
            atlas.parts(771)[j] = atlas.primitive(p['material'], v, n, f[~hole], color, uv)
    # tunelul este mai larg lângă pârghiile de pe cutie; se mută odată cu tot ce stă lipit de el
    for i in WALLS:
        if i not in (771, 774, 776, 487, 489):
            near = lambda lo, hi: (lo[:, 0] < -550) & (hi[:, 1] > 250) & (lo[:, 1] < 505) & (np.maximum(np.abs(lo[:, 2]), np.abs(hi[:, 2])) > 60)
            atlas.parts(i)[:] = [refine(p, atlas, near, longest=28.) for p in atlas.parts(i)]
        warp(atlas, i, lambda v: widen(v, i not in (771, 774, 776)))
    # patru căptușeli aveau din V8 textura mochetei fără coordonate, deci o singură culoare
    for i in PILE:
        for j, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            if p['material'] == 69 and uv is None:
                atlas.parts(i)[j] = atlas.primitive(69, v, n, f, color, np.c_[v[:, 0]+2500, v[:, 1]+np.abs(v[:, 2])]*3.2e-5)


PILE = (483, 484, 486, 488)
WALLS = (1191, 773, 771, 453, 454, 481, 486, 487, 488, 489, 774, 776, 928, 1182, 1183)


def widen(v, front):
    """Mocheta din față urmează și peretele despărțitor, deci se lărgește și înaintea tunelului."""
    z = np.abs(v[:, 2])
    k = (ease(-973, -957, v[:, 0]) if front else 1)*(1-ease(-705, -560, v[:, 0]))*ease(255, 335, v[:, 1])*(1-ease(486, 506, v[:, 1]))*ease(60, 97, z)*(1-ease(150, 290, z))
    v[:, 2] += np.sign(v[:, 2])*36*k
    return v
