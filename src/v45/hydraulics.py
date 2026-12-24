"""Unitatea ABS 1192–1197, așezată transversal: blocul spre motor, motorul și capacul spre aripă.

Surse: Bosch 0 265 200 043 (33273, șase unghiuri), 190 D 1992 și 190 D 2.5 Turbo 1987 pentru montaj. Locul vine din cele două fotografii
ale proprietarului, triangulate după zece repere comune: domul stă la circa x -1718, y 732, z 514. Cote estimate.
"""
from bay import *

X0, X1, C = -1808., -1698., -1753.      # fața dinspre far, fața dinspre parbriz, mijlocul
SHIFT = np.array([-4., 108., 62.])        # piesa este construită jos, lângă lonjeron, apoi mutată la locul din fotografii
LOCAL = {                                # gurile racordurilor
    'tur 1': np.array([X1, 590., 421]), 'tur 2': np.array([X1, 590., 398]), 'roată stânga': np.array([X1, 500., 412]),
    'roată dreapta': np.array([X0, 588., 412]), 'punte spate': np.array([X0, 500., 404]),
}

PORT = {k: q+SHIFT for k, q in LOCAL.items()}


def lifted(groups):
    return {m: [s.translate(SHIFT.tolist()) for s in items] for m, items in groups.items()}


def block():
    base = rbox((X0+8, 476, 392), (X1-8, 521, 447), 14, 2)+rbox((X0+16, 484, 440), (X1-16, 516, 460), 8, 2)
    head = Manifold.batch_hull([rbox((X0+8, 566, 390), (X1-8, 600, 429), 12, 1), rbox((X0+20, 606, 396), (X1-20, 612, 429), 10, 1)])
    sleeves = [cylinder((C+s*24, 512, 410), (C+s*24, 572, 410), 19, n=48) for s in (1, -1)]
    core = box((C-32, 512, 418), (C+32, 572, 432))
    bosses = [cylinder(q-[np.sign(q[0]-C)*24, 0, 0], q, 11, 10, 32) for q in LOCAL.values()]
    side = [cylinder((C+s*30, 487, 452), (C+s*52, 487, 452), 13, n=36) for s in (1, -1)]
    dome = cylinder((C, 611, 413), (C, 615, 413), 17, 16, 40)+cylinder((C, 615, 413), (C, 619, 413), 16, 9, 40)
    body = union([base, head, *sleeves, core, *bosses, *side])
    body -= union([cylinder((C+s*24, 498, 390), (C+s*24, 498, 394), 14.5, n=40) for s in (1, -1)])
    body -= union([cylinder((C+s*47, 487, 452), (C+s*54, 487, 452), 5, n=6) for s in (1, -1)])
    plugs = [cylinder((C+s*24, 498, 390.8), (C+s*24, 498, 396), 13, n=40) for s in (1, -1)]
    spout = cylinder((C, 486, 393), (C, 478, 372), 9, 7.5, 28)-cylinder((C, 482, 382), (C, 477, 369), 4.5, n=20)
    plate_ = box((C-22, 572, 388.6), (C+26, 596, 391))
    marks = [box((C+a, y, 388.2), (C+b, y+h, 389)) for a, b, y, h in ((-8, 18, 589, 4), (-15, 21, 582, 3.2), (-13, 19, 577, 2.4))]
    studs = [cylinder((C+s*46, 487, 458), (C+s*46, 487, 496), 4, n=14) for s in (1, -1)]
    can = cylinder((C, 530, 458), (C, 530, 564), 32, n=64)+cylinder((C, 530, 564), (C, 530, 567), 32, 30, 64)
    can += cylinder((C, 530, 566), (C, 530, 570), 12, 11, 36)
    bolts = [nut((C+s*17, 510, 564), (C+s*17, 510, 569), 7) for s in (1, -1)]
    return {CAST: [body, dome, can], MACHINED: plugs, ZINC: studs+bolts, SATIN: [spout, plate_], WHITE: marks}


def cover():
    """Capac gol: gât îngust peste bloc, corp cu teșitură mare spre față, inscripție și decupaj de cablaj."""
    def section(x0, x1, y0, y1, a, b, c, z, e=0.):
        return np.array([(x, y, z) for x, y in ((x0+e, y0-e), (x1-e, y0-e), (x1-e, y1-b), (x1-b*.6-e*.4, y1-e), (x0+a, y1-e), (x0+e, y1-c))])
    main = lambda z, e=0.: section(C-52, C+50, 524, 619, 42, 9, 36, z, e)
    neck = lambda z, e=0.: section(C-39, C+39, 524, 625, 11, 11, 13, z, e)

    def shape(e):
        k = 6 if e else 0
        return union([hull(np.vstack([neck(431-k, e), neck(470, e)])), hull(np.vstack([neck(469.9, e), main(497, e)])), hull(np.vstack([main(496.9, e), main(566-e, e)]))])
    outer = shape(0)
    solid = outer-shape(2.4)
    solid -= cylinder((C, 600, 413), (C, 640, 413), 21, n=48)
    solid -= cylinder((C, 530, 560), (C, 530, 570), 33.2, n=64)          # capătul motorului rămâne la vedere
    slot_ = np.array([C-34, 580., 0])
    arch = lambda r, z0, z1: hull([(slot_[0]+r*np.cos(t), slot_[1]+r*np.sin(t), z) for t in np.linspace(0, np.pi, 17) for z in (z0, z1)]+[(slot_[0]+s*r, 556, z) for s in (1, -1) for z in (z0, z1)])
    rim = arch(13.5, 565, 568.5)-arch(10, 560, 572)
    grommet = arch(9.8, 562.5, 567)-cylinder((slot_[0], slot_[1], 555), (slot_[0], slot_[1], 575), 6, n=24)
    solid = solid-arch(10, 560, 572)+rim
    lid_ = hull([(C+a, y, z) for a, y in ((-48, 566), (44, 566), (44, 560), (-48, 548)) for z in (565, 567)])
    # Inscripția stă pe teșitura dinspre far.
    lo, hi = np.array([C-52, 583, 0.]), np.array([C-10, 619, 0.])
    up = (hi-lo)/np.linalg.norm(hi-lo)
    text = letters('ABS', frame(lo+up*18+[0, 0, 507], (0, 0, 1), up), 21, .9)
    screw_ = screw((C+18, 618.4, 536), (0, 1, 0), 4.5, 2.4, 14, 2)
    return {SATIN: [solid+text, grommet, lid_], ZINC: [screw_]}


def relays():
    tray = rbox((C-32, 564, 476), (C+34, 575, 556), 4)
    a, b = rbox((C-4, 575, 478), (C+27, 607, 508), 3), rbox((C-2, 575, 516), (C+26, 604, 546), 3)
    pins = [cylinder((C-24+8*k, 575, z), (C-24+8*k, 581, z), 1.6, n=10) for k in range(3) for z in (478, 490, 502, 514)]
    return {BLACK: [tray], 165: [a, b], 117: pins}


def bracket():
    """Suport din tablă cu trei tampoane de cauciuc, prins de lonjeron."""
    sheet = poly([(-1826, -528, 10), (-1690, -528, 10), (-1690, -470, 8), (-1700, -462, 6), (-1806, -462, 6), (-1826, -474, 8)], 8)
    m = [[1, 0, 0, 0], [0, 0, 1, 464], [0, -1, 0, 0]]
    holes = CrossSection.circle(9, 28).translate([C-26, -520])+CrossSection.circle(9, 28).translate([C+26, -520])
    steel = [(sheet-holes).extrude(3).transform(m)]
    rubber, bolts = [], []
    for s in (1, -1):
        x = C+s*62
        arm = hull([(x, y, z) for y, z in ((464, 472), (464, 504), (500, 480), (500, 496))]+[(x+s*3, y, z) for y, z in ((464, 472), (464, 504), (500, 480), (500, 496))])
        steel.append(arm-cylinder((x-8, 487, 488), (x+8, 487, 488), 5, n=20))
        rubber.append(cylinder((C+s*46, 487, 488), (C+s*60, 487, 488), 10, n=32))
        bolts.append(cylinder((C+s*54, 487, 488), (C+s*70, 487, 488), 4, n=14)+nut((C+s*65, 487, 488), (C+s*70, 487, 488), 13))
    for x, z in ((C-54, 484), (C+50, 484), (C, 514)):                     # consolele de sub tampoane: două până la lonjeron, una pe peretele pasajului
        steel.append(box((x-15, 427, z-12), (x+15, 430, z+12)))
        steel[-1] += box((x-15, 429-SHIFT[1], z-1.2), (x+15, 430, z+1.2))+box((x-15, 429-SHIFT[1], z-14), (x+15, 431-SHIFT[1], z+14)) if z < 500 else box((x-15, 404, z+10), (x+15, 430, z+12.5))
        rubber.append(cylinder((x, 430, z), (x, 464, z), 11, n=32))
        bolts.append(nut((x, 467, z), (x, 472, z), 10)+cylinder((x, 424, z), (x, 475, z), 3, n=12)+cylinder((x, 427, z), (x, 430, z), 11, n=28))
    return {BLACK_STEEL: steel, RUBBER: rubber, ZINC: bolts}


BLACK_STEEL = 2


def strap():
    a, b = np.array([C+17, 510, 568.5])+SHIFT, np.array([-1722., 585, 640])
    cable = pipe([a+[4, -4, 1], (-1722, 606, 634), (-1716, 598, 637), b+[0, 4, -1]], 3, 10, 12, 4)
    lug = cylinder(b, b+[0, 0, 2], 7, n=24)+cylinder(a, a+[0, 0, 2], 6.5, n=24)
    return {BLACK_STEEL: [cable], STEEL: [lug], ZINC: [nut(b-[0, 0, 4], b, 10)]}


def loom(points, r=7.4, radius=24, start=0):
    """Tub riflat cu inele din loc în loc, ca ramificațiile vechi."""
    path = smooth_path(points, 5, radius)
    parts = [sweep(path, circle(r, 14))]
    for k in range(3+start, len(path)-3, 6):
        d = path[k+1]-path[k]
        parts.append(cylinder(path[k], path[k]+d/np.linalg.norm(d)*5, r+.9, n=16))
    return parts


def harness(atlas):
    """Cablajul coboară pe lângă aripă și intră în capac pe la capătul dinspre aripă."""
    old = cut_start(atlas, 1196, lambda c, m: (c[:, 0] > -1600) & (c[:, 0] < -1290) & (m == 7))
    s = np.array([C-34, 580., 566])+SHIFT
    front = [(-1596, 759, 471), (-1626, 751, 478), (-1650, 744, 496), (-1684, 736, 556), (-1692, 722, 600), (-1698, 712, 630), (-1722, 708, 641), (-1766, 704, 642), s+[0, 10, 11], s, s-[0, 0, 8]]
    rear = [(-1294, 784, 483), (-1272, 770, 491), (-1240, 764, 508), (-1208, 777, 509)]
    ties = [cylinder((-1626-.9, 751+.3, 477.6), (-1626+2, 751-.6, 478.9), 8.9, n=20)]
    put(atlas, 1196, {7: loom(front, start=2)+loom(rear), BLACK: ties}, old)


def update(atlas):
    put(atlas, 1192, lifted(block()))
    put(atlas, 1193, lifted(cover()))
    put(atlas, 1194, lifted(relays()))
    put(atlas, 1195, lifted(bracket()))
    put(atlas, 1197, strap())
    harness(atlas)
    return {
        1192: 'Bloc transversal: bază cu două dopuri, două manșoane verticale, cap cu dom, cinci porturi, plăcuță și motor cilindric',
        1193: 'Capac negru gol cu gât îngust, teșitură spre față cu inscripția ABS și decupaj arcuit pentru cablaj',
        1194: 'Două relee pe soclul cu contacte, sub capac',
        1195: 'Suport din tablă cu trei tampoane și două brațe la prezoanele blocului',
        1196: 'Capăt nou la decupajul capacului ABS și capăt nou la cutia de siguranțe; mijlocul traseului este neschimbat',
        1197: 'Bandă scurtă de masă de la motorul pompei la aripă',
    }
