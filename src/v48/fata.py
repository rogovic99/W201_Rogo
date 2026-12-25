"""Roata din față la ET 49 și tot ce se leagă de ea: fuzeta, scutul, brațul inferior, amortizorul, traversa, barele de direcție.

Surse: fotografia de dedesubt a unui 190 E 2.5-16 Evolution I (bucșele, conturul brațului și al traversei, citite pe ambele părți și mediate; ±20 mm);
fuzeta cu ABS 201 330 21 20, mbspecialist.com (adusă la scară după cele trei găuri ale scutului); scutul 54061, butucul 54156, etrierele 54180 și
bara 54211, classicmercedesparts.co.uk; EPC 32/015, 32/060, 33/030, 42/030, 46/120. Janta este 6J×15 ET 49, discul 262×11×44 mm (Brembo).

Lonjeroanele și caseta de direcție rămân cum erau: în fotografie stau cu circa 75 mm mai spre interior."""
import importlib.util
from pathlib import Path
import numpy as np
from kit import *
from forms import mesh
from tailor import clip
from suspension import OLD_DISH, DISH, rim


def v46(name):
    """Modulul din V46: V26 are altul cu același nume."""
    spec = importlib.util.spec_from_file_location(name+'46', Path(__file__).resolve().parent.parent/'v46'/f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


steering = v46('steering')
HUB = A(-1456, 305, 0)
S = 104.5                                                   # fața discului trece de la 665,5 la 770 mm: ecartament 1437 mm, ET 49
TURN = np.radians(-18)                                      # etrierul stă drept în spatele fuzetei
BALL, OLDBALL = A(-1463, 188, 668), A(-1456, 188, 574)
TOP = A(-1366, 798, 525.4)                                  # capătul tijei, în suportul din turn
FOOT = A(-1450, 304, 627)                                   # axul amortizorului, la înălțimea butucului
OLDAXIS = A(.2634, .9606, -.0885)
KP = unit(TOP-BALL)
AX = unit(FOOT-TOP)
FRONT, REAR = A(-1538, 190, 282), A(-1214, 190, 302)        # bucșele brațului
PAIR = {i: j for i, j in zip((*range(42, 51), *range(592, 600), *range(685, 696), 725, 726, *range(1052, 1061), *range(1373, 1378), *range(1396, 1399), 1403, 174, 175, 176, 177),
                             (*range(32, 41), *range(583, 591), *range(673, 684), 720, 721, *range(1062, 1071), *range(1359, 1364), *range(1387, 1390), 1394, 178, 179, 180, 181))}


def turnto(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), a@b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3)+K+K@K/(1+c)


def hub(p, z):
    return HUB+[p[0], p[1], z]


def lug(p, z0, z1, r, n=36):
    return cylinder(hub(p, z0), hub(p, z1), r, n=n)


def smooth(points, n=7):
    """Contur închis prin puncte, fără colțuri (Catmull–Rom centripetă simplificată)."""
    p = np.asarray(points, float)
    a, b, c, d = (np.roll(p, k, 0) for k in (1, 0, -1, -2))
    t = np.linspace(0, 1, n, endpoint=False)[:, None, None]
    q = .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3)
    q = q.transpose(1, 0, 2).reshape(-1, 2)
    s = CrossSection([q])
    return s if s.area() > 0 else CrossSection([q[::-1]])


def plan(contour, y0, y1, r=0., steps=5):
    """Prismă orizontală desenată în (x, z), cu muchiile rotunjite în trepte."""
    c = contour
    out = [c.extrude(y1-y0-2*r).translate([0, 0, y0+r])]
    for k in range(steps if r else 0):
        q0, q1 = np.pi/2*k/steps, np.pi/2*(k+1)/steps
        for up_ in (1, -1):
            a = y1-r+r*np.sin(q0) if up_ > 0 else y0+r-r*np.sin(q1)
            out.append(c.offset(-r*(1-np.cos((q0+q1)/2)), JoinType.Round, 2, 24).extrude(r*(np.sin(q1)-np.sin(q0))+.02).translate([0, 0, a-.01]))
    return union(out).transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]])


def flat_(points, r=0):
    return shape([(x, -z) for x, z in points], r)


def circ(p, r, n=40):
    return disc((p[0], -p[1]), r, n)


# ---------------------------------------------------------------- fuzeta
CAL = [(70, 49), (75, -41)]                                 # șuruburile etrierului
GUARD = [(30.5, 31), (35, -26), (-41.5, -7)]                # șuruburile scutului
PERP = unit(np.cross(AX, [0, 0, 1]))
PERP = PERP*np.sign(PERP[0])
LOWER = [((FOOT+PERP*k)[:2]-HUB[:2]) for k in (44, -44)]
CLAMP = TOP+AX*np.linalg.norm(FOOT-TOP)*.82
EAR = CLAMP+[-2, 0, 43]


TURNS = np.radians(45)                                      # senzorul ABS, coborât pe lângă talpa amortizorului
RS = np.array([[np.cos(TURNS), -np.sin(TURNS), 0], [np.sin(TURNS), np.cos(TURNS), 0], [0, 0, 1]])
SENSOR, SENSORBOLT = (RS@A(-40, -9, 0))[:2], (RS@A(-40, 9, 0))[:2]


def knuckle():
    outline = shape([(34, -58), (62, -52), (84, -50), (84, -32), (60, -18), (58, 24), (62, 38), (84, 42), (80, 60), (58, 62), (46, 56), (28, 46), (6, 44), (-16, 46), (-28, 50), (-36, 42), (-60, 44), (-68, 24), (-60, 12), (-50, -2), (-48, -18), (-30, -30), (-22, -62), (-14, -84), (8, -86)], 9)
    plate = outline.extrude(20).translate([HUB[0], HUB[1], 669])
    core = [plate, turned([(664, 30), (668, 42), (690, 42), (700, 31), (703.8, 27), (703.8, 0), (664, 0)], HUB, [0, 0, 1], 48)]
    core += [lug(p, 662, 690, 15) for p in CAL]+[lug(p, 668, 703.8, 7.2, 28) for p in GUARD]
    core += [lug(p, 664.4, 696, 14.5) for p in LOWER]
    e = EAR-HUB
    for k in (1, -1):                                        # urechile de sus, de o parte și de alta a amortizorului
        ear = cylinder(EAR+[k*13, 0, 0], EAR+[k*28, 0, 0], 14, n=36)
        core += [Manifold.batch_hull([ear, lug((e[0]+k*22, 58), 667, 688, 9)]), Manifold.batch_hull([lug((e[0]+k*22, 58), 667, 688, 9), lug((e[0]*.4+k*17, 30), 669, 689, 15)])]
    # clema articulației: guler despicat în jurul bolțului conic
    ring = cylinder(BALL+KP*30, BALL+KP*62, 17, n=36)
    ax = BOLT65
    core += [Manifold.batch_hull([ring, lug((-6, -60), 670, 689, 14)]), Manifold.batch_hull([cylinder(ax-[24, 0, 0], ax+[24, 0, 0], 11, n=28), cylinder(BALL+KP*34, BALL+KP*54, 15, n=28)])]
    core += [Manifold.batch_hull([lug((-50, 30), 668, 690, 13), lug((-62, 24), 670, 688, 11)]), Manifold.batch_hull([lug(SENSOR, 669, 692, 14), lug(SENSORBOLT, 669, 692, 8)]), Manifold.batch_hull([lug((72, -58), 664, 684, 9), lug((84, -66), 666, 680, 7)])]      # suportul senzorului, opritorul
    core.append(Manifold.batch_hull([lug(p, 650, 672, 10) for p in ARMBOLTS]))       # talpa levierului
    body = cast(union(core), 2., 2.4)
    body += turned([(690, 34), (698, 32), (704, 26), (704, 20), (716, 20), (716, 15.9), (735, 15.9), (737, 13.4), (739, 12.5), (749, 12.5), (751, 8.7), (775, 8.7), (776, 8), (791, 8), (792, 7), (792, 0), (690, 0)], HUB, [0, 0, 1], 48)
    cuts = [lug(p, 640, 720, 6.1, 20) for p in CAL]+[lug(p, 640, 720, 2.6, 16) for p in GUARD]+[lug(p, 640, 720, 6.05, 20) for p in LOWER]
    cuts += [cylinder(EAR-[40, 0, 0], EAR+[40, 0, 0], 6.2, n=24), cylinder(BALL+KP*20, BALL+KP*70, 8.6, 7.6, 28), cylinder(ax-[60, 0, 0], ax+[60, 0, 0], 5.1, n=20)]
    slot_ = rbox([-40, -26, -1.5], [40, 26, 1.5], .01, 0).transform(np.c_[[1, 0, 0], KP, unit(np.cross([1, 0, 0], KP)), BALL+KP*46]) ^ cylinder(BALL+KP*26-[0, 0, 26], BALL+KP*66-[0, 0, 26], 26, n=24)
    cuts += [slot_, rbox([EAR[0]-12.9, EAR[1]-22, EAR[2]-18], [EAR[0]+12.9, EAR[1]+20, EAR[2]+15.4], 1, 0)]
    cuts += [cylinder(hub(SENSOR, 640), hub(SENSOR, 730), 9.4, n=28), cylinder(hub(SENSORBOLT, 655), hub(SENSORBOLT, 700), 2.9, n=16)]
    body = body-union(cuts)-strut()[44][2][0]
    return max(body.decompose(), key=lambda s: s.volume())


R_BALL = turnto([0, 1, 0], KP)
BOLT65 = BALL+R_BALL@A(0, 42, -11)


def clampbolt():
    """Șurubul M10 al clemei (65) și piulița lui (68)."""
    p, x = BOLT65, A(1, 0, 0)
    return cylinder(p-x*34, p+x*30, 4.95, n=20)+nut(p+x*24.2, p+x*31, 16)+nut(p-x*33, p-x*24.2, 16)


def arm3():
    """Levierul de direcție 14, prins cu 17 și 20."""
    b, e = hub((56, 23), 0), steering.OUTER+[0, 28, 0]
    pts = [A(b[0]+4, b[1]-3, 642), A(b[0]-1, b[1]+10, 642), A(b[0]+28, b[1]-6, 636), A(b[0]+62, b[1]-24, 618), e+[-28, 1, 5]]
    size = [(9, 7), (9, 7), (12, 8), (11, 8.5), (11, 9.5)]
    s = []
    for (p, a), (q, c) in zip(zip(pts, size), zip(pts[1:], size[1:])):
        s.append(Manifold.batch_hull([Manifold.sphere(1, 20).scale([a[1], a[0], a[1]]).translate(p), Manifold.sphere(1, 20).scale([c[1], c[0], c[1]]).translate(q)]))
    eye = cylinder(e-[0, 11.8, 0], e+[0, 11.8, 0], 16, n=40)
    s += [eye, Manifold.batch_hull([cylinder(e-[0, 9, 0], e+[0, 9, 0], 12, n=28), Manifold.sphere(9, 20).translate(pts[-1])])]
    pads = [cylinder(hub(p, 637), hub(p, 649.8), 10, n=32) for p in ARMBOLTS]
    bridge = Manifold.batch_hull(pads)
    out = cast(union([*s, bridge]), 1.4, 2.2)
    return out-cylinder(e-[0, 20, 0], e+[0, 20, 0], 7.9, n=28)-union([cylinder(hub(p, 600), hub(p, 660), 6.1, n=20) for p in ARMBOLTS])


ARMBOLTS = [(61, 10), (52, 37)]


def bolt_z(p, z, tip, flat=17):
    """Șurub M12 cu cap la z, spre exteriorul mașinii."""
    a = hub(p, z)
    return nut(a-[0, 0, 7.5], a, flat)+cylinder(a-[0, 0, .4], a+[0, 0, 2], 11.5, n=28)+cylinder(a, hub(p, tip), 5.9, n=20)


def guard():
    """Scutul discului: conturul, ferestrele și treptele din fotografia 54061."""
    f = lambda q: [(HUB[0]-(x-490)*.213, HUB[1]+(570-y)*.213) for x, y in q]
    edge = [(100, 130), (125, 95), (180, 80), (260, 72), (380, 50), (490, 44), (600, 60), (700, 95), (790, 155), (860, 240), (925, 330), (1010, 375), (1080, 450), (1120, 560), (1130, 660), (1115, 780), (1070, 890), (1000, 985), (920, 1070), (840, 1125), (770, 1146), (700, 1122), (640, 1065), (590, 1005), (540, 990), (480, 994), (420, 1035), (350, 1053), (270, 1040), (180, 985), (76, 922), (58, 880), (78, 838), (150, 828), (212, 806), (245, 760), (242, 640), (250, 520), (290, 400), (312, 310), (290, 250), (225, 220), (140, 195), (108, 165)]
    contour = smooth(f(edge), 5).offset(-1, JoinType.Round, 2, 24).offset(1, JoinType.Round, 2, 24)
    holes = [disc(HUB[:2], 21.4, 48)]+[disc((HUB+[*p, 0])[:2], 3.2, 20) for p in GUARD]+[disc((HUB+[*SENSOR, 0])[:2], 10, 32)]
    for q, r in (([(450, 281), (496, 278), (540, 283), (577, 296), (609, 315)], 4.6), ([(750, 630), (746, 662), (735, 694), (716, 728), (690, 758), (656, 784), (616, 806)], 5.2)):
        w = f(q)
        holes += [CrossSection.batch_hull([disc(a, r, 20), disc(b, r, 20)]) for a, b in zip(w, w[1:])]
    contour -= CrossSection.batch_boolean(holes, OpType.Add)
    inner = Field(contour+disc(HUB[:2], 60, 48), 1.5, 30)

    def relief(x, y):
        r = np.hypot(x-HUB[0], y-HUB[1])
        h = .8*ease(25, 29, r)-.8*ease(39, 43, r)+11*ease(48, 60, r)
        for (px, py), R, d in (((900, 640), 34, -7), ((840, 900), 22, -6), ((520, 880), 20, -5)):
            c = f([(px, py)])[0]
            h = h+d*np.exp(-((x-c[0])**2+(y-c[1])**2)/(2*R**2*.35))*ease(48, 62, r)
        return h+4*(1-ease(0, 11, inner(x, y)))*ease(60, 80, r)
    return sheet(contour, relief, 1.2, 3., .015).translate([0, 0, 704.7])


# ---------------------------------------------------------------- brațul inferior
def arm():
    line = [(-1556, 306), (-1557, 360), (-1551, 418), (-1524, 506), (-1494, 566), (-1484, 604), (-1440, 604), (-1433, 566), (-1428, 520), (-1392, 456), (-1340, 418), (-1294, 398), (-1240, 388), (-1202, 378), (-1188, 356), (-1186, 324),
            (-1240, 324), (-1248, 345), (-1290, 354), (-1354, 351), (-1420, 350), (-1481, 354), (-1510, 334), (-1520, 306)]
    out = smooth([(x, -z) for x, z in line]).offset(5, JoinType.Round, 2, 32).offset(-10, JoinType.Round, 2, 32).offset(5, JoinType.Round, 2, 32)
    seat = (-1505, 440)                                      # talerul arcului
    window = CrossSection.batch_hull([circ((-1494, 452), 26), circ((-1482, 470), 24)])
    hollow = plan(circ(seat, 60, 60), 199, 230)
    dome = plan(circ(seat, 63, 64), 180, 212, 5)
    body = cast(plan(out, 165, 205, 11, 6)+dome, 2.4, 3)-hollow-plan(window, 150, 230)-plan(circ((-1462, 552), 4, 20), 150, 230)
    body += plan(out.offset(2.6, JoinType.Round, 2, 24)-out.offset(-6, JoinType.Round, 2, 24), 190, 193.2)-hollow      # cusătura celor două table
    for c, w in ((FRONT, 31), (REAR, 31)):
        body = body-cylinder(c-[w+16, 0, 0], c+[w+16, 0, 0], 27, n=48)+(cylinder(c-[w, 0, 0], c+[w, 0, 0], 30, n=48)-cylinder(c-[w+1, 0, 0], c+[w+1, 0, 0], 26.9, n=48))
    # gulerul și locașul forjat al articulației
    neck = [cylinder([-1464, 186, 598], [-1464, 186, 612], 29, n=48), cylinder([-1464, 186, 606], [-1463, 187, 634], 27, 22, 40)]
    house = cylinder(BALL-KP*17, BALL+KP*9, 27, n=48)
    body = body+union(neck)+Manifold.batch_hull([house, cylinder([-1463, 187, 632], [-1463, 187, 640], 19, n=32)])-cylinder(BALL-KP*40, BALL+KP*40, 22.1, n=48)
    # placa cu prezoanele bridei barei stabilizatoare
    t, n = STAB
    p = lambda a, b, y: A(*(STABP+t*a+n*b), y)[[0, 2, 1]]
    body += hull_([p(a, b, y) for a in (-17, 17) for b in (-23, -19.6) for y in (163, 219)])+hull_([p(a, b, y) for a in (-15, 15) for b in (-40, -22) for y in (178, 200)])
    return body


def hull_(points):
    return Manifold.hull_points(np.asarray(points, 'f4'))


STABP = np.array([-1527., 551.])                            # axul barei stabilizatoare la bridă, în (x, z)
STAB = (np.array([30., 74.])/np.hypot(30, 74), np.array([-74., 30.])/np.hypot(30, 74))


def armbits():
    out = {686: {3: [], RUBBER: [], STEEL: []}, 687: {3: []}}
    for c, half in ((FRONT, 41), (REAR, 39)):
        ring = cylinder(c-[36, 0, 0], c+[36, 0, 0], 26.8, n=48)-cylinder(c-[37, 0, 0], c+[37, 0, 0], 25, n=48)
        rub = turned([(-half+.4, 13), (-half+.4, 24), (-half+2, 28), (-37, 28), (-34, 24.8), (34, 24.8), (37, 28), (half-2, 28), (half-.4, 24), (half-.4, 13)], c, [1, 0, 0], 48)-cylinder(c-[60, 0, 0], c+[60, 0, 0], 12.8, n=36)
        out[686][3].append(ring)
        out[686][RUBBER].append(rub)
        out[686][STEEL].append(cylinder(c-[half, 0, 0], c+[half, 0, 0], 12.6, n=36)-cylinder(c-[60, 0, 0], c+[60, 0, 0], 6.3, n=24))
        w = half+3.2
        e = np.array([1. if c is FRONT else -1., 0, 0])        # capetele stau unul spre altul; amortizorul de direcție trece prin fața celui din spate
        s = cylinder(c-e*(w+18), c+e*(w+4), 5.9, n=20)+nut(c+e*(w+3), c+e*(w+11), 17)+nut(c-e*(w+14), c-e*(w+3), 19)
        for k in (1, -1):                                    # discurile excentrice
            s += cylinder(c+[k*(w+.1), 2.5, 0], c+[k*(w+3.1), 2.5, 0], 19, n=48)
        out[687][3].append(s)
    return out


# ---------------------------------------------------------------- amortizorul
def strut():
    d = lambda s: TOP+AX*s
    tube = turned([(156, 0), (156, 20), (158, 28), (176, 28), (178, 25.5), (526, 25.5), (534, 20), (536, 12), (536, 0)], TOP, AX, 48)-cylinder(d(150), d(170), 12, n=28)
    shoe = [turned([(452, 25.4), (454, 28.6), (527, 28.6), (530, 25.4)], TOP, AX, 48)]
    for p in LOWER:
        shoe.append(Manifold.batch_hull([lug(p, 645, 664, 14.5), cylinder(FOOT+PERP*np.sign(p[0]-(FOOT-HUB)[0])*14+[0, 9, 8], FOOT+PERP*np.sign(p[0]-(FOOT-HUB)[0])*14-[0, 9, -8], 12, n=24)]))
    s = CLAMP
    shoe += [turned([(396, 25.4), (398, 28.4), (440, 28.4), (442, 25.4)], TOP, AX, 48),
             Manifold.batch_hull([cylinder(EAR-[12, 0, 0], EAR+[12, 0, 0], 13.5, n=36), cylinder(s-[12, 0, -16], s+[12, 0, 16], 12, n=28), rbox(s+[-12, -16, 14], s+[12, 16, 18], 1, 0)])]
    cuts = [lug(p, 600, 700, 6.3, 20) for p in LOWER]+[cylinder(EAR-[30, 0, 0], EAR+[30, 0, 0], 6.3, n=20)]
    low = [bolt_z(p, 644.6, 694) for p in LOWER]
    high = [cylinder(EAR-[44, 0, 0], EAR+[30, 0, 0], 5.9, n=20)+nut(EAR+[28.2+2, 0, 0], EAR+[28.2+9.5, 0, 0], 18)+cylinder(EAR+[28.2, 0, 0], EAR+[30.4, 0, 0], 12, n=28)
            + nut(EAR-[39.5, 0, 0], EAR-[30.2, 0, 0], 18)+cylinder(EAR-[30.4, 0, 0], EAR-[28.2, 0, 0], 12, n=28)]
    return {44: {2: [union([tube, *shoe])-union(cuts)]}, 45: {182: low+high}}


# ---------------------------------------------------------------- traversa și suporturile din spate
def crossmember():
    half = lambda q, r=6: flat_([(x, z) for x, z in q], r)
    bow = lambda q, r: half(q, r).offset(20, JoinType.Round, 2, 48).offset(-40, JoinType.Round, 2, 48).offset(20, JoinType.Round, 2, 48)
    deep = bow([(-1487, -40), (-1486, 60), (-1505, 110), (-1530, 150), (-1572, 200), (-1598, 236), (-1598, 246), (-1490, 246), (-1482, 212), (-1456, 172), (-1412, 132), (-1406, 60), (-1406, -40)], 12)
    wide = bow([(-1487, -40), (-1486, 60), (-1505, 110), (-1530, 150), (-1572, 200), (-1600, 240), (-1602, 340), (-1440, 340), (-1434, 302), (-1424, 236), (-1411, 170), (-1406, 60), (-1406, -40)], 14)
    s = plan(deep, 163, 236, 5)+plan(wide, 196, 236, 2)
    s += plan(half([(-1602, 236), (-1602, 330), (-1579, 330), (-1579, 236)], 3), 168, 236)+plan(half([(-1497, 236), (-1497, 330), (-1470, 330), (-1462, 250), (-1462, 236)], 3), 168, 236)      # umerii din jurul bucșei
    s -= rbox([-1582.4, 120, 247], [-1493.6, 230.5, 420], 2, 0)
    top = [(0, 213), (96, 213), (150, 226.6), (205, 233.6), (380, 233.6)]
    lid = hull_([(x, y, z) for x in (-1700, -1300) for z, y in ((-1, 213), (96, 213), (96, 100), (-1, 100))])
    for a, b in zip(top[1:], top[2:]):
        lid += hull_([(x, y, z) for x in (-1700, -1300) for z, y in (a, b, (a[0]-.01, 100), (b[0], 100))])
    s = s ^ lid
    # urechile către lonjeron
    s += hull_([(x, y, z) for x in (-1446, -1410) for z, y in ((330, 230.4), (330, 233.6), (352, 241.2), (352, 244.6))])+rbox([-1446, 241.2, 351], [-1410, 244.7, 430], 1.5, 1)
    s += hull_([(x, y, z) for x in (-1601, -1583) for z, y in ((330, 224), (330, 228), (352, 216), (352, 219.6))])+rbox([-1612, 216, 351], [-1583, 219.7, 430], 1.5, 1)
    cuts = [cylinder([-1448, 150, 98], [-1448, 175, 98], 10.5, n=36), rbox([-1500, 150, 206], [-1488, 176, 218], 1, 1), Manifold.batch_hull([cylinder([-1472, 180, 243+k], [-1472, 200, 243+k], 11, n=32) for k in (0, 5)]),
            cylinder(FRONT-[80, 0, 0], FRONT+[80, 0, 0], 6.4, n=24), rbox([-1449, 150, -3], [-1443, 172, 3], .5, 1)]
    s -= union(cuts)
    ring = cylinder([-1448, 161, 98], [-1448, 164.4, 98], 14, n=40)-cylinder([-1448, 150, 98], [-1448, 175, 98], 10.5, n=36)
    s += ring
    s = (s ^ rbox([-1800, 0, 0], [-1200, 400, 600], .01, 0))
    # suportul din spate: U deschis în jos în jurul bucșei
    x0, x1 = REAR[0]-42.2, REAR[0]+42.2
    cheek = shape([(0, 160), (20, 152), (70, 152), (88, 170), (92, 234), (0, 234)], 9)                 # (z-246, y)
    wall = lambda x: cheek.extrude(3).transform([[0, 0, 1, x], [0, 1, 0, 0], [1, 0, 0, 246]])
    r = wall(x0-3)+wall(x1)+rbox([x0-3, 160, 243], [x1+3, 234, 246.2], 1, 0)+rbox([x0-12, 231, 243], [x1+3, 234, 346], 1, 1)
    r += hull_([(x, y, z) for x in (x1-22, x1+3) for z, y in ((330, 231), (330, 234), (378, 216.4), (378, 219.6))])+rbox([x1-22, 216.4, 377], [x1+30, 219.7, 432], 1.5, 1)
    r -= cylinder(REAR-[80, 0, 0], REAR+[80, 0, 0], 6.4, n=24)
    screws = [bolt((x, y-.1, z), (0, -1, 0), 17, 7, 8, 4.9, 10.5) for x, y, z in ((-1428, 241.2, 372), (-1428, 241.2, 414), (-1597, 216, 408), (-1158, 216.4, 390), (-1158, 216.4, 420))]
    return {1164: {235: [s, flip(s)]}, 1166: {2: [r, flip(r)]}, 1165: {2: screws+[flip(q) for q in screws]}}


# ---------------------------------------------------------------- bara stabilizatoare
SWAY = np.array([-1702., 214., 338.])                       # lagărul de sub lonjeron, din fotografia de dedesubt


def stabilizer():
    """Bara 54211: 22 mm grosime, mijloc drept, coturi spre lagăre, apoi brațele. La diesel mijlocul stă mai în față, cât cere baia de ulei."""
    line = [(-1776, 212, 0), (-1776, 212, 60), (-1776, 212, 168), SWAY, (-1692, 213, 361), (-1655, 203, 385), (-1622, 194, 404), (-1603, 190, 432), (-1577, 190, 474)]
    line += [(q[0], 190, q[1]) for q in (STABP-STAB[0]*22, STABP, STABP+STAB[0]*44)]
    half = curve(line, 7, 26)
    path = np.vstack([half[::-1]*[1, 1, -1], half[1:]])
    t, n = STAB
    c = A(STABP[0], 190, STABP[1])
    T, F = A(t[0], 0, t[1]), A(n[0], 0, n[1])
    rub = turned([(-20, 11.4), (-20, 18), (-17, 19.4), (-13.4, 19.4), (-12.8, 17.4), (12.8, 17.4), (13.4, 19.4), (17, 19.4), (20, 18), (20, 11.4)], c, T, 40)-cylinder(c-T*30, c+T*30, 11.1, n=32)
    ring = cylinder(c-T*12.4, c+T*12.4, 19.8, n=40)-cylinder(c-T*14, c+T*14, 17.6, n=40)
    strap = ring-hull_([c+T*a+F*b+A(0, y, 0) for a in (-15, 15) for b in (-30, 0) for y in (-30, 30)])
    for k in (1, -1):
        strap += hull_([c+T*a+F*b+A(0, k*y, 0) for a in (-12.4, 12.4) for b, y in ((-3, 17.4), (-3, 29), (0, 29), (0, 17.4))])
    studs = []
    for k in (1, -1):
        p = c+A(0, k*23.5, 0)
        studs.append(cylinder(p-F*20, p+F*10, 3.9, n=20)+nut(p+F*.1, p+F*6.6, 13)+cylinder(p-F*19.5, p-F*3, 6, n=20))
    out = {157: both({14: [rub], 3: [strap, *studs]})}
    out[156] = both(hanger())
    return out, pipe(path, 11, n=28)


def hanger():
    """Suportul de pe lonjeron (EPC 32/060, 20–38): bandă cu șa peste lagăr, contrabridă, placă cu urechi și trei șuruburi."""
    T = SWAY-A(-1776, 212, 168)
    T[1] = 0
    T /= np.linalg.norm(T)
    F, Y = A(-T[2], 0, T[0]), A(0, 1, 0)                     # F este spre fața mașinii
    at = lambda a, b, y: SWAY+T*a+F*b+Y*y
    rub = turned([(-22, 11.4), (-22, 21), (-21, 24), (-16.5, 24), (-15.5, 19), (15.5, 19), (16.5, 24), (21, 24), (22, 21), (22, 11.4)], SWAY, T, 44)-cylinder(at(-40, 0, 0), at(40, 0, 0), 11.1, n=36)
    ring = cylinder(at(-14, 0, 0), at(14, 0, 0), 21.6, n=48)-cylinder(at(-16, 0, 0), at(16, 0, 0), 19.1, n=48)
    half = lambda k: ring-hull_([at(a, -k*b, y) for a in (-17, 17) for b in (1.2, 40) for y in (-40, 40)])
    slab = lambda y0, y1, b0, b1, w=14: hull_([at(a, b, y) for a in (-w, w) for b in (b0, b1) for y in (y0, y1)])
    front = half(1)+slab(18.6, 38, 1.2, 3.7)+slab(-38, -18.6, 1.2, 3.7)
    back = half(-1)+slab(18.6, 37, -3.7, -1.2)+slab(-37, -18.6, -3.7, -1.2)
    foot, top = A(SWAY[0]-26, 0, 421), 228.6                # talpa stă sub fața de jos a lonjeronului (y 230)
    leg = Manifold.batch_hull([slab(35, 38, 1.2, 3.7), hull_([foot+A(a, y, b) for a in (-15, 15) for b in (-21, -18.5) for y in (top-7, top-4.6)])])
    flange = hull_([foot+A(a, y, b) for a in (-15, 15) for b in (-21, 13) for y in (top-7, top-4.6)])
    plate = hull_([foot+A(a, y, b) for a in (-19, 19) for b in (-17, 17) for y in (top-4.6, top-2.2)])
    for k in (1, -1):
        plate += hull_([foot+A(a, y, k*b) for a in (-19, -6) for b in (14.5, 17) for y in (top-4.6, top+1.2)])
    screw = cylinder(foot+A(0, top-13, 0), foot+A(0, top+16, 0), 3.9, n=20)
    head = nut(foot+A(0, top-13.6, 0), foot+A(0, top-8.6, 0), 13)+cylinder(foot+A(0, top-8.7, 0), foot+A(0, top-6.9, 0), 9, n=32)
    bolts = [screw+head]
    for k in (1, -1):
        bolts.append(cylinder(at(0, -9, k*29), at(0, 9, k*29), 3.4, n=20)+nut(at(0, 3.6, k*29), at(0, 8.6, k*29), 11)+nut(at(0, -8, k*29), at(0, -3.6, k*29), 11))
    return {14: [rub], 2: [front+leg+flange, back, plate], 3: bolts}


steering.OUTER = A(-1285, 240, 600)                         # sub ochiul levierului de direcție


def links():
    out = steering.linkage()
    return {i: out[i] for i in (174, 175, 176, 177)}


links_ = links()
RIGHT = {i: j for i, j in PAIR.items()}


def parts():
    st = strut()
    out = {689: {28: [knuckle()]}, 599: {2: [guard()]}, 685: {2: [arm()]}, 691: {180: [arm3()]}, 692: {3: [bolt_z(p, 636.6, 670, 15) for p in ARMBOLTS]}, 690: {3: [clampbolt()]}, **armbits(), **st, **links_, **crossmember(), **stabilizer()[0]}
    return out


def patch(atlas):
    prim = lambda m, s: atlas.primitive(m, *mesh(s, 34))
    side = lambda v: np.sign(v[:, 2].mean())

    def redo(i, place, spin=lambda n, k: n):
        for q, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            k = side(v)
            m = A(1, 1, k)
            atlas.parts(i)[q] = atlas.primitive(p['material'], place(v*m)*m, spin(n*m, k)*m, f, color, uv)
    pairs = lambda ids: [j for i in ids for j in (i, PAIR[i])]
    for i in pairs((592, 693, 694, 695, 726, 1054, 1373, 1374, 1375)):
        redo(i, lambda v: v+[0, 0, S])
    c, s = np.cos(TURN), np.sin(TURN)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for i in pairs((595,)):                                  # șuruburile vechi ale suportului de etrier; cele noi trec prin fuzetă
        atlas.parts(i)[:] = [p for p in atlas.parts(i) if p['material'] != 3]
    for i in pairs((593, 594, 595, 596, 597, 598, 1376, 1377)):
        redo(i, lambda v: (v-HUB)@Rz.T+HUB+[0, 0, S], lambda n, k: n@Rz.T)
    for i, k in ((595, 1), (586, -1)):
        q = [bolt_z(p, 661.7, 716) for p in CAL]
        atlas.parts(i).append(prim(3, union(q if k > 0 else [flip(e) for e in q])))
    for i, k in ((599, 1), (590, -1)):                       # șuruburile scutului (EPC 42/030, 80)
        q = [cylinder(hub(p, 690), hub(p, 706), 2.5, n=16)+nut(hub(p, 706), hub(p, 709.4), 10)+lug(p, 705.9, 707, 7, 24) for p in GUARD]
        atlas.parts(i).append(prim(3, union(q if k > 0 else [flip(e) for e in q])))
    for i in pairs((1052, 1053)):
        redo(i, lambda v: (v-HUB)@RS.T+HUB+[0, 0, S], lambda n, k: n@RS.T)
    for i in pairs((688, 1403)):
        redo(i, lambda v: (v-OLDBALL)@R_BALL.T+BALL, lambda n, k: n@R_BALL.T)
    Rs = turnto(-OLDAXIS, AX)
    for i in pairs((46, 47, 48, 1396, 1397, 1398)):
        redo(i, lambda v: (v-TOP)@Rs.T+TOP, lambda n, k: n@Rs.T)
    for i in (725, 720):                                     # janta: discul întors, ca la spate
        rim(atlas, i, HUB, 18.5, 13.)
    # bara stabilizatoare are un singur corp
    atlas.parts(155)[:] = [prim(2, stabilizer()[1])]
    # furtunurile de frână, până la etrierul mutat
    keep = []
    for p in atlas.parts(474):
        if p['material'] != 14:
            keep.append(p)
    h = pipe([(-1318, 522, 590), (-1317, 470, 590), (-1312, 410, 602), (-1314, 345, 622), (-1326, 303, 640), (-1350, 302, 655)], 5.2, n=16, step=5, radius=40)
    atlas.parts(474)[:] = [*keep, prim(14, h), prim(14, flip(h))]
    # cablul senzorului: pe sub talpa amortizorului, apoi pe lângă tub, prin brida lui
    for i, k in ((1056, 1), (1066, -1)):
        redo(i, lambda v: v+[31.5, 0, 38])
    way = [hub(SENSOR, 664), hub(SENSOR, 652), hub(SENSOR+[-18, -8], 640), hub(SENSOR+[-34, 10], 632), (-1508, 330, 628), (-1498, 390, 618), (-1470, 450, 592), (-1443, 499, 561), (-1430, 545, 530), (-1419, 600, 505), (-1417, 640, 500), (-1427, 662, 490)]
    wire = pipe(way, 2.6, n=10, step=6, radius=24)
    for i, k in ((1055, 1), (1065, -1)):
        atlas.parts(i)[:] = [prim(4, wire if k > 0 else flip(wire))]
    # marginile capsulelor fonice, retezate în dreptul suporturilor brațelor
    for lo, hi in (((-1612, 100, 230), (-1480, 260, 400)), ((-1275, 100, 232), (-1155, 260, 400))):
        for i in (349, 357):
            clip(atlas, i, lo, hi)
            clip(atlas, i, (lo[0], lo[1], -hi[2]), (hi[0], hi[1], -lo[2]))
    for k in (1, -1):                                        # bara trece prin pereții laterali ai capsulei
        for i in (349, 351 if k > 0 else 354):
            clip(atlas, i, *np.sort([(-1750, 194, k*294), (-1690, 320, k*320)], axis=0))
    clip(atlas, 357, (-1162, 100, -215), (-1108, 200, -186))      # trecerea țevii din față
    # țeava din față trece pe lângă suportul din spate al brațului drept, spre interior, ca în fotografie
    for q, p in enumerate(atlas.parts(1230)):
        v, n, f, color, uv = atlas.data_of(p)
        if v[:, 0].min() < -1000:
            v = v+np.c_[0*v[:, :2], 47*ease(-1275, -1190, v[:, 0])*(1-ease(-1150, -1060, v[:, 0]))*(1-ease(245, 335, v[:, 1]))]
            atlas.parts(1230)[q] = atlas.primitive(p['material'], v, n, f, color, uv)
