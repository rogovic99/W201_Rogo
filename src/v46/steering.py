"""Caseta de direcție și legăturile ei, pentru volan pe stânga. Milimetri, axe glTF.

Forma casetei A 124 461 10 01 vine din fotografiile 54200 și 54548 (mașini cu volan pe dreapta, deci oglindite aici, ca în planșa 46/030).
Scara vine din capetele șuruburilor M8 (Ø13) și M10 (cheie 17). Poziția vine din vederea de jos a unui 190 E Evolution I cu volan pe stânga
și din desenul de fabrică al lui 190 D: levierele merg spre fața mașinii, iar bara centrală trece imediat în spatele traversei.

Reperul casetei: u de-a lungul axului melcat, spre volan (0 la capătul canelurilor); m spre lonjeronul stâng; s de-a lungul axului de ieșire, în jos.
"""
import numpy as np
import column
from shop import *

TILT = np.radians(29.5)
A, M, S = np.array([np.cos(TILT), np.sin(TILT), 0]), np.array([0, 0, 1.]), np.array([np.sin(TILT), -np.cos(TILT), 0])
END = column.point(805)
END[2] = 358.
CASTING, BARE, MACHINE, BOLT = 180, 0, 182, 2
HUB = np.array([-85., -44.])                                # axul de ieșire, în u și m
EYES = [HUB+r*np.array([-np.cos(q), np.sin(q)]) for r, q in ((190, np.radians(2)), (197, np.radians(15)))]      # bara centrală, bieleta
PLANE = 132.                                                # planul ochilor pe s
PADS = [(-97, 67, 17), (-97, -27, 17), (-185, 60, 16), (-200, 4, 13)]
FACE = 52.                                                  # fața de prindere pe lonjeron


def at(u, m, s):
    return END+A*u+M*m+S*s


def place(shape):
    return shape.transform(np.c_[A, M, S, END])


def along(shape):
    """Prismele desenate în (m, s) și ridicate pe u."""
    return shape.transform(np.array([[0, 0, 1., 0], [1, 0, 0, 0], [0, 1, 0, 0]]))


def cyl(a, b, r, r2=None, n=48):
    return cylinder(np.asarray(a, float), np.asarray(b, float), r, r2, n)


def cap(p, d, r=6.5, h=8, key=6, washer=8):
    """Șurub cu cap cilindric și locaș hexagonal, cu șaibă."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    s = turned([(0, washer), (1.6, washer), (1.6, r), (h+.8, r), (h+1.6, r-.8)], p, d, 32)
    return s-nut(p+d*(h-3.2), p+d*(h+3), key)


def spline(r, a, b, count, depth=.9):
    """Porțiune canelată de-a lungul lui a → b."""
    q = np.linspace(0, 2*np.pi, count*4, endpoint=False)
    rr = np.where(np.arange(count*4) % 4 < 2, r, r-depth)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b-a)/np.linalg.norm(b-a)
    x = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    return CrossSection([np.c_[rr*np.cos(q), rr*np.sin(q)]]).extrude(np.linalg.norm(b-a)).transform(np.c_[x, y, d, a])


def slab(c, half, thick, turn=0., r=8.):
    """Secțiune de braț forjat: perpendiculară pe direcția brațului, lată în planul (u, m), groasă pe s."""
    c = np.asarray(c, float)
    k, n = np.array([-np.cos(turn), np.sin(turn), 0]), np.array([np.sin(turn), np.cos(turn), 0])
    out = []
    for w, t in ((half, thick/2-4), (half-4, thick/2)):
        out += [c+n*a*w+np.array([0, 0, b*t])+k*e for a in (-1, 1) for b in (-1, 1) for e in (-.6, .6)]
    return np.array(out)


def beam(sections):
    return union(hull(np.vstack(q)) for q in zip(sections, sections[1:]))


def cast(solid, blend=3., step=2.4, tolerance=.12):
    """Racordări de turnătorie: volumul se netezește la scara `blend`, iar suprafața se reface prin mijlocul trecerii.

    Fețele plane rămân pe loc; muchiile se rotunjesc, iar colțurile interioare se umplu."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import gaussian_filter
    q = np.array(solid.bounding_box())
    lo = np.floor(q[:3])-12
    n = np.ceil(q[3:]-lo).astype(int)+12
    grid = np.zeros(n, np.float32)
    for k in range(n[2]):
        rings = [np.asarray(r) for r in solid.slice(float(lo[2]+k)).to_polygons()]
        layer = np.zeros((n[1], n[0]), np.uint8)
        for r in rings:                                      # par-impar: contururile interioare scot materialul
            im = Image.new('L', (int(n[0]), int(n[1])))
            ImageDraw.Draw(im).polygon([tuple(e) for e in (r-lo[:2])], fill=1)
            layer ^= np.asarray(im)
        grid[:, :, k] = layer.T
    grid = gaussian_filter(grid, blend)
    flat, sy, sz = grid.ravel().tolist(), int(n[1]*n[2]), int(n[2])
    x0, y0, z0 = lo.tolist()

    def field(x, y, z):
        x, y, z = x-x0, y-y0, z-z0
        i, j, k = int(x), int(y), int(z)
        a, b, c, o = x-i, y-j, z-k, i*sy+j*sz+k
        f = lambda o: (flat[o]*(1-c)+flat[o+1]*c)*(1-b)+(flat[o+sz]*(1-c)+flat[o+sz+1]*c)*b
        return f(o)*(1-a)+f(o+sy)*a-.5
    out = Manifold.level_set(field, (lo+3).tolist()+(lo+n-4).tolist(), step)
    return max(out.decompose(), key=lambda s: s.volume()).simplify(tolerance)


# ---------------------------------------------------------------- caseta
def box():
    h = HUB
    octo = joined([disc((0, 0), 53, 8).rotate(22.5)]).offset(-9, JoinType.Round, 2, 24).offset(9, JoinType.Round, 2, 24)
    body = [along(up(octo, -70, -50.4)), cyl((-70, 0, 0), (-112, 0, 0), 51, 49), cyl((-108, 0, 0), (-118, 0, 0), 49, 44), cyl((-112, 0, 0), (-205, 0, 0), 43, 42)]
    # Capătul închis: placă arcuită cu două picioare spre lonjeron.
    arch = joined([disc((0, 0), 45), shape([(0, -45), (FACE, -47), (FACE, 47), (0, 45)], 4)])-shape([(34, -21), (FACE+9, -30), (FACE+9, 30), (34, 21)], 5)
    body.append(along(up(arch, -207, -172)))
    body.append(along(up(shape([(-46, -9), (4, -9), (4, 9), (-46, 9)], 5), -200, -118)))                # nervura din spate
    for u, s, r in PADS:
        inner = (u, 22, s*.62)
        body.append(Manifold.batch_hull([cyl((u, FACE-15, s), (u, FACE, s), r, r-.8), cyl((inner[0], 8, inner[2]), (inner[0], 14, inner[2]), r-3)]))
    # Turnul axului de ieșire, cu umărul de sus și lobii capacului.
    body += [Manifold.batch_hull([cyl((*h, -44), (*h, 58), 33), cyl((-85, -14, -42), (-85, -14, 52), 36)]),
             cyl((*h, -60), (*h, -42), 24, 28), cyl((*h, -67), (*h, -58), 19, 23),
             hull(np.array([(-85+a*24, -44+b, s) for a in (-1, 1) for b, s in ((-37, -6), (-37, 34), (-20, -14), (-20, 42))]))]
    lobes = [h+np.array([a, b]) for a, b in ((-30, -26), (30, -26), (-32, 28), (32, 28))]
    flange = CrossSection.batch_hull([disc(q, 10) for q in lobes]+[disc(h, 33)])
    body.append(up(flange, 44, 61.8))
    # Șaua supapei și umerii racordurilor.
    body.append(Manifold.batch_hull([cyl((-125, 14, -28), (-125, 52, -28), 22), cyl((-125, 0, -20), (-125, 8, -20), 26)]))
    for base in PORTS:
        body.append(Manifold.batch_hull([cyl(base-PORT_AXIS*3, base, 12.5), cyl(base-PORT_AXIS*32, base-PORT_AXIS*26, 17)]))
    body.append(Manifold.batch_hull([cyl((-94, 13, 30), (-94, 13, 55.5), 14), cyl((-94, 5, 20), (-94, 5, 34), 18)]))
    for k in range(8):                                       # găurile filetate ies în relief sub capac
        q = np.radians(22.5+45*k)
        body.append(Manifold.batch_hull([cyl((-51, 45*np.cos(q), 45*np.sin(q)), (-66, 45*np.cos(q), 45*np.sin(q)), 9), cyl((-84, 38*np.cos(q), 38*np.sin(q)), (-88, 38*np.cos(q), 38*np.sin(q)), 7)]))
    s = cast(union(body), 2.4)
    cuts = [cyl((u, FACE-26, s_), (u, FACE+1, s_), 5.1, n=24) for u, s_, _ in PADS]
    cuts += [cyl((-125, 50.5, -28), (-125, 60, -28), 18.2)]
    return s-union(cuts)


PORT_AXIS = np.array([-.82, 0, -.57])
PORT_AXIS = PORT_AXIS/np.linalg.norm(PORT_AXIS)
PORTS = [np.array([-132., -16, -52]), np.array([-136., 22, -47])]     # retur, presiune


def arm():
    """Levierul forjat, cu clemă canelată spre volan și doi ochi conici spre față."""
    q = np.radians(8.5)
    c = lambda d, s: (*(HUB+d*np.array([-np.cos(q), np.sin(q)])), s)
    blade = beam([slab(c(8, 97), 23, 24, q), slab(c(40, 98), 20, 22, q), slab(c(72, 104), 17, 21, q), slab(c(104, 117), 16, 20, q), slab(c(140, 123), 16.5, 19, q), slab(c(172, PLANE), 21, 18, q)])
    a, b = EYES
    eyes = [up(disc(p, 19.5), PLANE-11, PLANE+11) for p in EYES]
    web = up(CrossSection.batch_hull([disc(a, 14), disc(b, 14), disc(HUB+160*np.array([-np.cos(q), np.sin(q)]), 15)]), PLANE-9, PLANE+9)
    beak = [Manifold.batch_hull([up(disc(p, 10), PLANE-8, PLANE+8), up(disc(p+d, 3), PLANE-6, PLANE+6)]) for p, d in ((a, np.array([-18., -11])), (b, np.array([-19., 9])))]
    hub = [cyl((*HUB, 83.5), (*HUB, 110.5), 25), rbox((-66, -44-18, 86), (-44, -44+18, 108), 5, 1)]
    s = cast(union([blade, *eyes, web, *beak, *hub]), 1.6, 2.2)
    s -= union([cyl((*HUB, 80), (*HUB, 114), 15.6), rbox((-72, -46, 80), (-40, -42, 114), .5, 1),
                cyl((-55, -70, 97), (-55, -10, 97), 5.2, n=24)]+[cyl((*p, PLANE-12), (*p, PLANE+12), 7.9) for p in EYES])
    return s


def gear():
    """Caseta, împărțită pe pozițiile din planșa 46/030."""
    out = {}
    out[385] = {CASTING: [place(box()), place(arm())], MACHINE: [place(spline(15.8, (*HUB, 58), (*HUB, 113), 36, 1.2))]}
    clamp = [bolt((-55, -44-18, 97), (0, -1, 0), 17, 7.5, 44, 4.9, 10)]
    clamp += [nut((-55, -44+18.2, 97), (-55, -44+27, 97), 17, 0)]
    ring = up(disc(HUB, 19.5, 40)-disc(HUB, 15.2, 40)-shape([(-85, -48), (-60, -48), (-60, -40), (-85, -40)]), 110.8, 112.6)
    out[386] = {BOLT: [place(s) for s in clamp], MACHINE: [place(ring)]}
    # Capacul mare: placă opt colțuri, inel central, două nervuri, opt șuruburi M8.
    octo = disc((0, 0), 56, 8).rotate(22.5).offset(-10, JoinType.Round, 2, 24).offset(10, JoinType.Round, 2, 24)
    pads = CrossSection.batch_boolean([octo, *(disc((45*np.cos(q), 45*np.sin(q)), 10) for q in np.radians(22.5+45*np.arange(8)))], OpType.Add)
    plate = along(up(pads-disc((0, 0), 12), -50.2, -36.4))
    hub = cyl((-37, 0, 0), (-26, 0, 0), 25.5, 24)-cyl((-38, 0, 0), (-25, 0, 0), 12.4)
    ribs = [hull(np.array([(-37, a, s*k) for a in (-9, 9) for s in (22, 51)]+[(-30.5, a, s*k) for a in (-6, 6) for s in (22, 44)])) for k in (1, -1)]
    worm = [spline(8.9, (-17, 0, 0), (0, 0, 0), 40, .6), cyl((-20.5, 0, 0), (-16.5, 0, 0), 7), spline(8.9, (-26, 0, 0), (-20, 0, 0), 40, .6), cyl((-46, 0, 0), (-25.5, 0, 0), 9.3)]
    lip = cyl((-34, 0, 0), (-29.5, 0, 0), 12.3)-cyl((-35, 0, 0), (-28, 0, 0), 9.4)
    out[387] = {BARE: [place(union([plate, hub, *ribs]))], BOLT: [place(cap((-36.3, 45*np.cos(q), 45*np.sin(q)), (1, 0, 0))) for q in np.radians(22.5+45*np.arange(8))],
                MACHINE: [place(union(worm))], RUBBER: [place(lip)]}
    lobes = [HUB+np.array([a, b]) for a, b in ((-30, -26), (30, -26), (-32, 28), (32, 28))]
    cover = up(CrossSection.batch_hull([disc(q, 9.6) for q in lobes]+[disc(HUB, 32)]), 62, 73)+cyl((*HUB, 72), (*HUB, 80.5), 25, 23.5)
    cover -= cyl((*HUB, 60), (*HUB, 82), 16.4)
    seal = cyl((*HUB, 74), (*HUB, 79), 21.5)-cyl((*HUB, 73), (*HUB, 81), 16)
    out[388] = {BARE: [place(cover)], BOLT: [place(cap((*q, 73.1), (0, 0, 1))) for q in lobes], RUBBER: [place(seal.translate([0, 0, 2.2]))]}
    screw = cyl((*HUB, -86), (*HUB, -66), 5, n=24)-nut(np.array([*HUB, -87.]), np.array([*HUB, -82.]), 5)
    out[389] = {233: [place(nut(np.array([*HUB, -75.5]), np.array([*HUB, -67.2]), 19)), place(cyl((*HUB, -67.6), (*HUB, -66.6), 12)), place(screw)]}
    out[390] = {BOLT: [place(bolt((-94, 13, 55.7), (0, 0, 1), 17, 7, 6, 5, 11))]}
    plug = cyl((-125, 50.8, -28), (-125, 54.5, -28), 17.6)-union(cyl((-125+11*np.cos(q), 52.8, -28+11*np.sin(q)), (-125+11*np.cos(q), 56, -28+11*np.sin(q)), 2.6, n=16) for q in np.radians(np.arange(0, 360, 60)))
    snap = cyl((-125, 54.8, -28), (-125, 56, -28), 18)-cyl((-125, 54, -28), (-125, 57, -28), 15.2)-rbox((-129, 53, -14), (-121, 58, -8), .4, 1)
    out[391] = {MACHINE: [place(plug+cyl((-125, 54, -28), (-125, 55.6, -28), 6)), place(snap)]}
    # Racordurile: presiunea are hexagonul lung, returul gura mai mare.
    def fitting(base, hexa, long, r):
        d = PORT_AXIS
        s = nut(base+d*1.4, base+d*(1.4+long), hexa)+cyl(base+d*(1.4+long), base+d*(15+long), r, r-.4, 32)
        s += union(cyl(base+d*(3.5+long+k*1.6), base+d*(4.2+long+k*1.6), r+.35, n=32) for k in range(6))
        return s-cyl(base+d*(6+long), base+d*(17+long), r-3.4, n=24)
    out[393] = {ZINC: [place(fitting(PORTS[0], 24, 8, 8.7)), place(cyl(PORTS[0]+PORT_AXIS*.1, PORTS[0]+PORT_AXIS*1.4, 12.4)-cyl(PORTS[0]-PORT_AXIS, PORTS[0]+PORT_AXIS*3, 6))]}
    out[392] = {BOLT: [place(fitting(PORTS[1], 19, 22, 7.4))], ZINC: [place(cyl(PORTS[1]+PORT_AXIS*.1, PORTS[1]+PORT_AXIS*1.4, 11)-cyl(PORTS[1]-PORT_AXIS, PORTS[1]+PORT_AXIS*3, 5))]}
    return out


def mounts():
    """Șuruburile M10 ale casetei, prin lonjeron, și tabla de protecție spre electromotor."""
    screws = [place(bolt((u, FACE+4.5, s), (0, 1, 0), 15, 8, 30, 4.9, 11)) for u, s, _ in PADS[:3]]
    outline = shape([(-1332, 410), (-1318, 508), (-1246, 536), (-1196, 520), (-1190, 440), (-1236, 420), (-1262, 396)], 10)-disc((-1306, 496), 4)-disc((-1204, 508), 4)
    outline -= CrossSection.batch_hull([disc((-1240, 494), 19), disc((-1240, 560), 19)])      # locaș pentru cablul plus al bateriei
    def bulge(x, y):
        return -11*np.exp(-(((x+1262)/38)**2+((y-470)/40)**2))
    sheet = bend(up(outline, 0, 1.2).refine_to_length(9), bulge).translate([0, 0, 253])
    return {168: {BOLT: screws}, 169: {236: [sheet], 183: [bolt((x, y, 252.6), (0, 0, -1), 10, 5, 12, 3, 8) for x, y in ((-1306, 496), (-1204, 508))]}}


# ---------------------------------------------------------------- articulațiile și barele
def joint(ball, stud, rod, hold=11., body=17., reach=26., neck=11.):
    """Articulație sferică: corp forjat cu capac, burduf cu două inele, bolț conic și piuliță cu guler.

    ball: centrul sferei; stud: spre piesa prinsă; hold: jumătate din grosimea ei; planul ei este la 28 mm de sferă."""
    ball, stud, rod = (np.asarray(q, float) for q in (ball, stud, rod))
    stud, rod = stud/np.linalg.norm(stud), rod/np.linalg.norm(rod)
    shell = turned([(-13, 9), (-12.4, 13), (-10, body-1.2), (-6, body), (7, body), (10, body-2.2)], ball, stud, 48)
    shell += cylinder(ball+rod*6, ball+rod*reach, 12.2, neck, 32)
    lid = turned([(-14.2, 8), (-13.4, 11.4), (-12, 12)], ball, stud, 40)
    near = 28-hold
    boot = turned([(9, 14.6), (11, 14.6), (11.4, 13.6), (13, 14), (near-2.4, 10.6), (near-2.2, 11.2), (near-.3, 11.2)], ball, stud, 48)
    pin_ = cylinder(ball+stud*(near-1), ball+stud*(near+2*hold), 7.3, 6.3, 24)+cylinder(ball+stud*(near+2*hold-1), ball+stud*(near+2*hold+15), 5, n=24)
    base = ball+stud*(near+2*hold+.1)
    lock = nut(base+stud*1.6, base+stud*8, 17)+cylinder(base, base+stud*1.8, 10.5, n=32)+cylinder(base+stud*7.8, base+stud*11, 7.8, 6.6, 28)
    return shell, lid, boot, pin_, lock-cylinder(base-stud, base+stud*14, 5.1, n=24)


DRAG = at(*EYES[0], PLANE+28)                                # sfera barei centrale, sub levier
INNER = at(*EYES[1], PLANE-28)                               # sfera bieletei, deasupra levierului
OUTER = np.array([-1304., 267., 557.])                       # sub levierul fuzetei
LINK_RADIUS = 10.5


def mirrored(groups):
    return flipped(groups)


def idler():
    """Levierul pendular din dreapta, desenat pe stânga: ochi ca la levierul casetei, manșon de cauciuc dedesubt."""
    q = np.radians(8.5)
    c = lambda d, s: (*(HUB+d*np.array([-np.cos(q), np.sin(q)])), s)
    blade = beam([slab(c(4, 109), 18, 20, q), slab(c(45, 110), 15, 18, q), slab(c(100, 118), 14, 17, q), slab(c(140, 123), 15, 17, q), slab(c(172, PLANE), 20, 17, q)])
    web = up(CrossSection.batch_hull([disc(EYES[0], 14), disc(EYES[1], 14), disc(HUB+160*np.array([-np.cos(q), np.sin(q)]), 15)]), PLANE-8.5, PLANE+8.5)
    s = union([blade, web, *(up(disc(p, 18.5), PLANE-11, PLANE+11) for p in EYES), cyl((*HUB, 98), (*HUB, 121), 20)])
    lever = s-union([cyl((*HUB, 96), (*HUB, 123), 7.2)]+[cyl((*p, PLANE-12), (*p, PLANE+12), 7.9) for p in EYES])
    # Manșonul: țeavă în suport ambutisat, prins pe lonjeron.
    tube = cyl((*HUB, 132), (*HUB, 178), 23)-cyl((*HUB, 131), (*HUB, 179), 20.6)
    wall = []
    for z0, z1 in ((136, 139), (171, 174)):
        wall.append(up(shape([(-85-27, -44), (-85-40, 42), (-85+40, 42), (-85+27, -44)], 3)+disc(HUB, 27), z0, z1))
    back = rbox((-128, 39.6, 122), (-42, 42.4, 188), 4, 1)
    holder = union([tube, *wall, back])-cyl((*HUB, 130), (*HUB, 180), 20.6)
    screws = [bolt((u, 42.6, s_), (0, -1, 0), 13, 6, 12, 4, 9) for u, s_ in ((-117, 129), (-53, 129), (-117, 181), (-53, 181))]
    screws = [s_.translate([0, -3.2, 0]) for s_ in screws]
    main = bolt((*HUB, 97.5), (0, 0, -1), 21, 9, 100, 6.9, 14)
    low = nut(np.array([*HUB, 187.]), np.array([*HUB, 198.]), 21)+cyl((*HUB, 184.2), (*HUB, 187.2), 21, 20)
    bush = [cyl((*HUB, a), (*HUB, b), 20.4)-cyl((*HUB, a-1), (*HUB, b+1), 9.4) for a, b in ((130.5, 153), (157, 179.5))]
    collar = [cyl((*HUB, 127), (*HUB, 131.5), 25, 23.5)-cyl((*HUB, 126), (*HUB, 133), 9.4), cyl((*HUB, 179), (*HUB, 183.5), 23.5, 25)-cyl((*HUB, 178), (*HUB, 185), 9.4)]
    sleeve = cyl((*HUB, 122), (*HUB, 184), 9.3)-cyl((*HUB, 121), (*HUB, 185), 7.1)
    lid = cyl((*HUB, 121.4), (*HUB, 126.6), 24)-cyl((*HUB, 120), (*HUB, 128), 9.5)
    return ({CASTING: [place(lever)]}, {BLACKST: [place(holder)], BOLT: [place(main), place(low), *map(place, screws)], ZINC: [place(lid)]},
            {RUBBER: [place(s_) for s_ in (*bush, *collar)], MACHINE: [place(sleeve)]})


DAMPER = dict(x=DRAG[0]+54, y=207., left=236., right=-306.)


def linkage():
    out = {}
    mid = DRAG*[1, 1, 0]
    left, right = DRAG, DRAG*[1, 1, -1]
    rod = cylinder(left-[0, 0, 24], right+[0, 0, 24], LINK_RADIUS, n=40)
    rod += cylinder(left-[0, 0, 22], left-[0, 0, 50], 13, LINK_RADIUS, 32)+cylinder(right+[0, 0, 22], right+[0, 0, 50], 13, LINK_RADIUS, 32)
    # Urechea sudată a amortizorului, lângă capătul stâng.
    z, x = DAMPER['left'], DAMPER['x']
    ear = CrossSection.batch_hull([disc((mid[0]+2, z-22), 5), disc((mid[0]+2, z+22), 5), disc((x, z), 14)])
    ear = ear.extrude(6).transform(np.array([[1, 0, 0, 0], [0, 0, 1, mid[1]+2.4], [0, 1, 0, 0]], float))
    out[170] = {CASTING: [rod+(ear-cylinder([x, mid[1]-20, z], [x, mid[1]+20, z], 5.3, n=24))]}
    groups = {CASTING: [], ZINC: [], RUBBER: [], MACHINE: [], BOLT: []}
    for ball, d in ((left, [0, 0, -1]), (right, [0, 0, 1])):
        stud = -S*[1, 1, 1]
        for m, s in zip((CASTING, ZINC, RUBBER, MACHINE, ZINC), joint(ball, stud, d)):
            groups[m].append(s)
    out[171] = {m: v for m, v in groups.items() if v}

    # Bieleta stângă; dreapta este oglinda ei.
    d = (OUTER-INNER)/np.linalg.norm(OUTER-INNER)
    length = np.linalg.norm(OUTER-INNER)
    a, b = INNER+d*36, OUTER-d*36
    tube = cylinder(a, b, 10.6, n=36)-cylinder(a-d, a+d*20, 7, n=24)-cylinder(b-d*20, b+d, 7, n=24)
    out[174] = {CASTING: [tube]}
    grip = cylinder(a+d*1.5, a+d*12.5, 14.6, n=36)-cylinder(a, a+d*14, 10.7, n=36)
    y = np.cross(d, [0, 1, 0])
    y /= np.linalg.norm(y)
    z_ = np.cross(y, d)
    frame = np.c_[d, y, z_, a+d*7]
    lug = rbox((-5.5, -7, -25), (5.5, 7, -11), 2, 1)-rbox((-9, -1.3, -28), (9, 1.3, -8), .2, 1)-cylinder([0, -10, -19], [0, 10, -19], 3.1, n=20)
    grip = grip-(rbox((-9, -1.3, -28), (9, 1.3, -8), .2, 1).transform(frame))+lug.transform(frame)
    pinch = [bolt((0, 7.1, -19), (0, 1, 0), 10, 5, 22, 2.9), nut(np.array([0, -7.2, -19.]), np.array([0, -12.5, -19.]), 10)]
    jam = nut(b+d*1.2, b+d*8.5, 22)
    out[175] = {ZINC: [grip, *[p.transform(frame) for p in pinch]], BOLT: [jam]}
    out[176] = dict(collect(joint(INNER, S, d), a-d*12, a+d*4))
    out[177] = dict(collect(joint(OUTER, [0, 1, 0], -d, 12), b+d*12, b-d*4))

    # Amortizorul: rezervor scurt spre suportul din dreapta, tub de praf, cilindru spre ureche.
    y = DAMPER['y']
    p = lambda v: np.array([x, y, v], float)
    tube = turned([(0, 8), (2, 17), (6, 20.5), (62, 20.5), (68, 15), (74, 14.2), (196, 14.2)], p(DAMPER['right']+16), (0, 0, 1), 48)
    body = turned([(0, 15.4), (3, 17), (258, 17), (262, 14), (264, 8)], p(DAMPER['right']+206), (0, 0, 1), 48)
    ends = []
    for v, k in ((DAMPER['right'], 1), (DAMPER['left'], -1)):
        eye = cylinder(p(v)-[0, 12, 0], p(v)+[0, 12, 0], 14.5, n=40)
        ends.append((eye-cylinder(p(v)-[0, 13, 0], p(v)+[0, 13, 0], 11, n=32), v, k))
    shaft = [cylinder(p(DAMPER['right']+13.5), p(DAMPER['right']+18), 8, n=24), cylinder(p(DAMPER['left']-13.5), p(DAMPER['right']+468), 8, n=24)]
    out[182] = {236: [tube, body], BOLT: [e for e, _, _ in ends]+shaft,
                RUBBER: [cylinder(p(v)-[0, 12.6, 0], p(v)+[0, 12.6, 0], 10.8, n=32)-cylinder(p(v)-[0, 14, 0], p(v)+[0, 14, 0], 6.6, n=24) for _, v, _ in ends]}
    out[1406] = {MACHINE: [cylinder(p(DAMPER['right']+196.3), p(DAMPER['right']+205.8), 5.5, n=32)]}
    fix = []
    for v, top in ((DAMPER['left'], mid[1]+8.4), (DAMPER['right'], y+18.2)):
        fix += [bolt(p(v)-[0, 13, 0], (0, -1, 0), 17, 7, top-y+22, 4.9, 11), nut(np.array([x, top+.2, v]), np.array([x, top+8, v]), 17)]
    v = DAMPER['right']
    sheet = shape([(x-17, v+16), (x+17, v+17), (x+62, v-34), (x+70, v-78), (x+30, v-80), (x+18, v-36), (x-17, v-17)], 7)-disc((x, v), 5.4)
    sheet = sheet.extrude(3.4).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y+14.4], [0, 1, 0, 0]], float))
    out[183] = {235: [sheet], ZINC: fix}
    return out


def collect(parts, thread_a, thread_b):
    shell, lid, boot, pin_, lock = parts
    return {CASTING: [shell], ZINC: [lid, lock], RUBBER: [boot], MACHINE: [pin_, cylinder(thread_a, thread_b, 6.8, n=24)]}


def lines():
    """Capetele furtunurilor care vin de la conductele de pe lonjeron la racordurile casetei."""
    d = A*PORT_AXIS[0]+M*PORT_AXIS[1]+S*PORT_AXIS[2]
    out = {}
    for i, base, start, back, mids in ((398, PORTS[0], [-1430, 437.5, 361.], 22, [(-1392, 462, 354), (-1410, 444, 361)]), (397, PORTS[1], [-1440, 440, 320.], 36, [(-1378, 508, 368), (-1400, 511, 332), (-1428, 470, 318)])):
        p = at(*base)+d*back
        tail = np.array([-34, 10, 0.] if i == 397 else [-16, -2, 0.])
        elbow = [p-d*1, p+d*14, p+d*24+tail*.24, p+d*28+tail]
        steel = sweep(smooth_path(np.array(elbow), 3, 12), circle(4.8 if i == 397 else 6, 18))
        q = p+d*28+tail
        hose = sweep(smooth_path(np.array([q+[12, -4, 0], q+[-8, 3, 0], *mids, start]), 4, 18), circle(8.4 if i == 397 else 9.4, 20))
        cuff = cylinder(q+[10, -3.4, 0], q+[-12, 4.2, 0], 10.4 if i == 397 else 11, n=28)
        out[i] = {MACHINE: [steel, cuff], ZINC: [union_nut(p-d*2, d, 15, 19 if i == 397 else 22)], RUBBER: [hose]}
    return out


# ---------------------------------------------------------------- traversa față
def crossmember():
    """Traversa sudată dintre lonjeroane: grindă dreaptă sus, cochilie jos care se arcuiește spre bucșele din față ale brațelor inferioare.

    Conturul văzut de jos vine din fotografia unui 190 E Evolution I; înălțimea secțiunii este estimată după baia de ulei și pernele motorului din model."""
    from scipy.interpolate import PchipInterpolator
    table = np.array([(0, -1512, -1405, 160, 206), (130, -1514, -1405, 160, 206), (165, -1522, -1407, 160, 207), (205, -1553, -1425, 161, 209), (246, -1600, -1457, 163, 212),
                      (290, -1652, -1497, 166, 216), (330, -1694, -1540, 170, 219), (358, -1702, -1550, 172, 221)], float)
    z = np.r_[0:130:3j, 140:358:16j]
    rows = PchipInterpolator(table[:, 0], table[:, 1:])(z)

    def section(at_, x0, x1, y0, y1, flat=False):
        if flat:
            q = [(x0-9, y0), (x1+5, y0), (x1+5, y0+2.2), (x0-9, y0+2.2)]
            return np.array([(x, y, at_) for x, y in q])
        c = np.asarray(CrossSection([[(x0, y0), (x1, y0), (x1-7, y1), (x0+9, y1)]]).offset(-7, JoinType.Round, 2, 32).offset(7, JoinType.Round, 2, 32).to_polygons()[0])
        return np.c_[c, np.full(len(c), at_)]
    def run(**k):
        q = [section(a, *r, **k) for a, r in zip(z, rows)]
        half = union(hull(np.vstack(e)) for e in zip(q, q[1:]))
        return half+half.mirror([0, 0, 1])
    lower = run()+run(flat=True)
    # Grinda dreaptă de sus, coborâtă sub baie și ridicată spre lonjeroane.
    top = [(0, 213), (96, 213), (150, 226.6), (300, 226.6), (345, 232), (362, 236)]
    upper = union(hull(np.array([(x, y, s*a) for a, h in e for x, y in ((-1511, h-26), (-1511, h-3), (-1508, h), (-1424, h), (-1421, h-3), (-1421, h-26))]))
                  for e in zip(top, top[1:]) for s in (1, -1))
    body = lower+upper
    holes = [cylinder([-1452, 150, s*137], [-1452, 175, s*137], 13, n=40) for s in (1, -1)]+[cylinder([-1458, 150, 0], [-1458, 170, 0], 4, n=20)]
    holes += [Manifold.batch_hull([cylinder([-1470+e, 150, s*(213+e*.8)], [-1470+e, 180, s*(213+e*.8)], 8, n=28) for e in (-7, 7)]) for s in (1, -1)]
    holes += [Manifold.batch_hull([cylinder([-1628+e, 150, s*318], [-1628+e, 184, s*318], 5, n=24) for e in (-6, 6)]) for s in (1, -1)]
    body -= union(holes)
    lips = [cylinder([-1452, 158.6, s*137], [-1452, 162, s*137], 16, n=40)-cylinder([-1452, 150, s*137], [-1452, 175, s*137], 13, n=40) for s in (1, -1)]
    screws = [bolt((x, 208, s*364.8), (0, 0, -s), 17, 7, 5, 4.9, 10.5) for s in (1, -1) for x in (-1212, -1168)]
    return {1164: {235: [body, *lips]}, 1165: {BOLT: screws}}
