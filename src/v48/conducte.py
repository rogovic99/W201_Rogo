"""Conducte de combustibil și frână pe podea, frâna de mână și rezervorul. EPC 47/045, 42/090, 42/130 și 47/015.

Pe evo_2, 3 și 4 conductele merg grupat la 430–500 mm de mijloc, prinse în blocuri cu șurub, apoi urcă peste punte. Cablurile frânei de mână
ies din tunel și descriu câte un arc prin fața semiaxelor (evo_6 și 7). În V8 mergeau pe sub podea, la 255 mm, prin brațe.
"""
from kit import *
from suspension import swing
from tailor import clip


BUNDLE = [(-1106, 262), (-1010, 292), (-880, 322), (-640, 369), (-376, 436), (-100, 456), (190, 463), (480, 456), (783, 444), (850, 424), (893, 396)]
HOLD = [(-880, 158), (-376, 180), (200, 180), (783, 180)]   # X și înălțimea clemelor
TEE = A(1434, 552, 20)
LINE = 237


def height(x):
    return float(np.interp(x, [-1106, -1060, -1000, -880, -700, -590, -500, 850, 893], [150, 141, 145, 157, 158, 162, 176, 180, 186]))


def lane(off, after, end, start=()):
    pts = list(start)
    for x, z in BUNDLE:
        if start and x < start[-1][0]+40:
            continue
        pts.append((x, height(x), z+off))
    return curve([*pts, *after, *end], 6, 34)


CLIMB = [(910, 215), (916, 330), (930, 462), (974, 542)]


def fuel():
    out = {}
    for i, off, start, z in ((457, -10, [(-1165, 330, 300), (-1150, 277, 309), (-1130, 190, 318), (-1112, 152, 322), (-1060, 142, 303)], 255.), (458, 6, [(-1175, 330, 335), (-1158, 277, 346), (-1138, 190, 355), (-1118, 152, 356), (-1060, 142, 336)], 290.)):
        after = [(x, y, zz+off) for (x, y), zz in zip(CLIMB, (384, 372, 350, 330))]
        path = lane(off, after, [(1120, 602, z+off/2), (1330, 588, z)], start)
        out[i] = {LINE: [pipe(path, 4, n=14, step=6)]}
    return out


def hoses():
    out = {459: [], 460: [], 461: [], 462: []}
    for i, k, z in ((459, 461, 255.), (460, 462, 290.)):
        path = curve([(1306, 588, z), (1350, 582, z-34), (1404, 540, z-56), (1448, 440, z-52), (1496, 412, z-14), (1530, 418, z), (1536, 460, z), (1532, 514, z)], 5, 26)
        out[i].append(pipe(path, 7, n=20)-cylinder([1531, 500, z], [1531, 520, z], 4.5, n=16))
        for p, d in ((A(1316, 587.4, z), A(1, 0, 0)), (A(1531, 500, z), A(0, 1, 0))):
            ring = cylinder(p-d*4.5, p+d*4.5, 8.4, n=32)-cylinder(p-d*9, p+d*9, 7.1, n=28)
            side = A(0, 0, 1)
            head = cylinder(p+side*8+[0, 0, 0], p+side*15, 3.6, n=6)
            out[k] += [ring, head]
    return {459: {RUBBER: out[459]}, 460: {RUBBER: out[460]}, 461: {18: out[461]}, 462: {18: out[462]}}


def z_at(x):
    return float(np.interp(x, [q[0] for q in BUNDLE], [q[1] for q in BUNDLE]))


def holders():
    pads, plates, nuts = [], [], []
    for x, y in HOLD:
        z = z_at(x)+3
        slope = np.interp(x, [-880, -376, 200, 783], [.2, .16, 0, -.03])
        spin = lambda s: s.translate([-x, 0, -z]).rotate([0, -np.degrees(np.arctan(slope)), 0]).translate([x, 0, z])
        block = rbox([x-9, y-7, z-32], [x+9, y+6, z+26], 2, 1)
        for off in (-13, 6-3, 18-3):
            block -= cylinder([x-20, y, z+off], [x+20, y, z+off], 4.1, n=20)
        pads.append(spin(block))
        plates.append(spin(rbox([x-12, y-9.4, z-36], [x+12, y-7.2, z+30], 1, 1)+rbox([x-12, y-9.4, z+27.8], [x+12, y+5, z+30], 1, 1)))
        nuts.append(spin(cylinder([x, y-13, z-5], [x, y-9.4, z-5], 7.5, n=28)+cylinder([x, y-17, z-5], [x, y-13, z-5], 5, n=6)))
    bands = []
    for x in (-640, 480):                                    # legături simple între cleme
        z, y = z_at(x)+3, height(x)
        b = rbox([x-6, y-6, z-20], [x+6, y+6, z+22], 2, 0)
        for off in (-13, 3, 15):
            b -= cylinder([x-20, y, z+off], [x+20, y, z+off], 4.1, n=20)
        bands.append(b)
    return {463: {RUBBER: pads+bands}, 464: {278: plates}, 465: {STEEL: nuts}}


CALIPER_PORT = A(*swing(1338, 296), 653)          # racordul se rotește odată cu etrierul


def brakes():
    after = [(x, y, zz+18) for (x, y), zz in zip(CLIMB, (384, 372, 350, 330))]
    start = [(-968, 157.5, 380.4), (-900, 158, 370), (-780, 158, 361), (-640, 160, 387)]
    pts = start+[(x, height(x), z_at(x)+18) for x, _ in BUNDLE if x > -400]+after+[(1050, 560, 336), (1130, 566, 262), (1210, 568, 170), (1360, 572, 60), (TEE[0]-24, TEE[1], TEE[2])]
    main = pipe(curve(pts, 6, 34), 2.6, n=12)
    tee = rbox(TEE-[15, 9, 9], TEE+[13, 9, 9], 2, 0)+cylinder(TEE-[0, 0, 22], TEE+[0, 0, 22], 7, n=6)+cylinder(TEE-[24, 0, 0], TEE, 6.4, n=6)
    tee += cylinder(TEE+[4, 6, 0], TEE+[4, 24, 0], 5, n=20)
    ends = []
    pipes = []
    for k in (-1, 1):
        q = A(1452, 540, 462*k)
        pipes.append(pipe(curve([TEE+[0, 0, 22*k], (1436, 556, 70*k), (1474, 522, 150*k), (1482, 508, 250*k), (1473, 440, 340*k), (1468, 428, 436*k), (1464, 486, 464*k), q], 6, 22), 2.6, n=12))
        ends.append((q, k))
    hose, metal = [], []
    for q, k in ends:
        port = CALIPER_PORT*[1, 1, k]
        path = curve([q-[0, 6, 0], q-[0, 60, 0], (1462, 380, 474*k), (1452, 312, 500*k), (1420, 276, 560*k), (1380, 280, 630*k), port+[16, -4, -10*k], port], 5, 40)
        hose.append(pipe(path, 5.4, n=18))
        metal += [turned([(0, 7), (16, 7), (18, 5)], q-[0, 10, 0], [0, 1, 0], 6), rbox(q-[13, 1, 13], q+[13, 2, 13], .8, 1), cylinder(port, port-A(12, -3, -8*k), 6.6, n=6)]
    return {476: {200: [tee]}, 477: {LINE: pipes}, 478: {RUBBER: hose, GALVANIZED: metal}}, main


def handbrake():
    """Tija din față, pârghia de egalizare A 42834 cu arc și cele două cabluri. Pârghia stă în tunel, pe stânga."""
    front = pipe(curve([(66, 171, 101), (76, 172, 88), (96, 184, 74), (140, 216, 58), (300, 232, 58), (556, 236, 44)], 6, 60), 2.4, n=12)
    c = A(620, 236, 42)
    side = lambda cs, z0, z1: cs.extrude(z1-z0).translate([0, 0, z0])
    lever = joined([shape([(556, 226), (566, 222), (640, 232), (700, 222), (712, 232), (704, 240), (640, 250), (560, 244)], 4)])-disc((632, 240), 5, 20)
    link = shape([(604, 262), (616, 268), (676, 230), (668, 218)], 3)-shape([(628, 250), (632, 254), (652, 242), (648, 238)], 1.5)
    hook = joined([disc((668, 256), 11, 32), shape([(640, 232), (652, 226), (676, 250), (664, 260)], 3)])-disc((670, 257), 6, 24)-shape([(670, 250), (690, 250), (690, 264), (670, 264)])
    plates = [side(lever, 38, 41), side(lever, 47, 50), side(link, 50.2, 53), side(hook, 33, 36), rbox([548, 218, 34], [596, 221, 54], 1, 1), cylinder([632, 240, 30], [632, 240, 56], 5, n=24)]
    screw_ = [cylinder([596, 274, 44], [676, 224, 44], 4, n=18), nut(A(590, 278, 44), A(597, 273.6, 44), 13)]
    spring_ = coil(A(470, 250, 30), A(546, 250, 30), 6.5, 1.2, 20, 12, 8)
    ends = [pipe([(440, 256, 30), (456, 250, 30), (470, 250, 30)], 1.2, n=8), pipe([(546, 250, 30), (560, 250, 32), (572, 240, 36)], 1.2, n=8)]
    out = {665: {BLK: plates, STEEL: [*screw_, spring_, *ends]}}
    out[663] = {237: [front], STEEL: [cylinder([544, 236, 44.5], [562, 236, 43.5], 4.6, n=16)]}
    ways = {666: [(704, 231, 44), (760, 230, 40), (820, 228, 58), (900, 232, 90), (1013, 236, 120), (1090, 236, 158), (1140, 226, 236), (1158, 214, 366), (1156, 238, 500), (1161, 253, 575), (1166, 256, 612), (1166, 256, 640)],
            667: [(704, 231, 34), (760, 230, 28), (820, 230, 4), (906, 240, -70), (1000, 244, -112), (1072, 240, -150), (1136, 228, -244), (1158, 214, -366), (1156, 238, -500), (1161, 253, -575), (1166, 256, -612), (1166, 256, -640)]}
    for i, w in ways.items():
        k = 1 if i == 666 else -1
        core = pipe(curve(w[:3], 5, 20), 2, n=10)
        sheath = pipe(curve(w[2:], 6, 60), 5.4, n=18)
        p, q = A(*w[2]), A(*w[3])
        d = unit(q-p)
        metal = [cylinder(p-d*16, p+d*26, 6.6, n=20), cylinder(p-d*4, p+d*3, 9, n=6)]
        e = A(1166, 256, 647.3*k)                              # gaura de 13,6 din suport; urechea se prinde lângă ea cu un M8 (planșa 42/130, 41 și 44)
        z = A(0, 0, k)
        eye = A(1146, 277, 647.3*k)
        metal += [cylinder(e-z*30, e-z*2, 7.6, n=24), Manifold.batch_hull([cylinder(e-z*2.8, e, 10.5, n=28), cylinder(eye-z*2.8, eye, 9, n=28)]), bolt(eye-z*2.8, -z, 13, 5.5, 24, 3.3, 8),
                  cylinder(e-z*3, e+z*34, 6.2, n=24), cylinder(e+z*33, e+z*36, 6.2, 4, 24), cylinder(e+z*34, e+z*56, 2, n=12)]
        fork = rbox([1160, 251, 699], [1172, 261, 715], 1.5, 1)-rbox([1163.5, 240, 705], [1168.5, 270, 720], .01, 0)-cylinder([1150, 256, 711], [1190, 256, 711], 2.4, n=16)
        metal.append(fork if k == 1 else fork.mirror([0, 0, 1]))
        grom = []
        for n in (3, 5):
            m = A(*w[n])
            g = unit(A(*w[n+1])-A(*w[n-1]))
            grom.append(turned([(-6, 7), (-5, 12), (5, 12), (6, 7)], m, g, 28))
        grom.append(turned([(-6, 6.4), (-6, 9), (-1.8, 12), (-1.8, 8.8), (1.8, 8.8), (1.8, 12), (4, 11), (5, 6.4)], [1166, 256, 694.8*k], z, 32)-cylinder([1209, 305, 640*k], [1209, 305, 693.4*k], 59.5, n=72))   # manșonul 47, în scut
        out[i] = {CABLE: [sheath], STEEL: [core, *metal], RUBBER: grom}
    return out


# ---------------------------------------------------------------- rezervorul
def tank():
    """988: două cochilii de oțel îmbinate pe o bordură verticală; șapte nervuri pe fața din față, continuate pe muchii (planșa 47/015)."""
    lobe = lambda st: loft([np.c_[np.full(48, x), (y0+y1)/2+o[:, 1], (z0+z1)/2+o[:, 0]] for x, y0, y1, z0, z1, r in st for o in [rounded(z1-z0, y1-y0, r, 12)]])
    front = lobe([(1281, 684, 824, -440, 440, 40), (1285, 668, 840, -458, 458, 46), (1295, 655, 853, -470, 470, 50), (1312, 649, 859, -479, 479, 50), (1332, 648, 860, -482, 482, 48), (1408, 628, 868, -500, 500, 40), (1416, 628, 868, -500, 500, 40)])
    back = lobe([(1416, 626, 868, -500, 500, 40), (1424, 624, 866, -496, 496, 40), (1440, 615, 863, -488, 488, 44), (1474, 613, 860, -481, 481, 46), (1486, 580, 860, -480, 480, 47), (1499, 545, 860, -480, 480, 48), (1512, 537, 859, -479, 479, 50), (1530, 538, 857, -476, 476, 52), (1548, 546, 849, -468, 468, 50), (1558, 560, 835, -452, 452, 44), (1562, 576, 820, -436, 436, 38)])
    s = front+back
    ribs = []
    for k in range(7):
        z = -372+124*k
        w = [(1298, 853.5), (1287, 842), (1279.5, 822), (1277, 780), (1276.5, 755), (1277, 725), (1279.5, 690), (1287, 670), (1300, 656), (1330, 646.5)]
        path = curve([(x+3, y, z) for x, y in w], 6, 20)
        t = np.linspace(-1, 1, len(path))
        d = np.gradient(path, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        rings = []
        for q, e, u in zip(path, d, t):
            o = rounded(2, 2, .75, 6)
            wide = (30-5*u*u)*(1-.12*max(0, u))
            rings.append(q+np.outer(o[:, 0]*wide, [0, 0, 1])+np.outer(o[:, 1]*7*(1-u**6*.7), np.cross(e, [0, 0, 1])))
        ribs.append(loft(rings))
    s += union(ribs)
    seam = shape([(-520, 630), (-508, 618), (-420, 613), (420, 613), (508, 618), (520, 630), (520, 660), (512, 690), (512, 850), (500, 876), (-500, 876), (-512, 850), (-512, 690), (-520, 660)], 10)
    for z in (-420, -140, 140, 420):
        seam += shape([(z-24, 860), (z+24, 860), (z+18, 879), (z-18, 879)], 5)-disc((z, 870), 4)
    for z in (-1, 1):
        seam += shape([(z*500, 662), (z*538, 662), (z*538, 616), (z*500, 616)], 8) if z > 0 else shape([(z*538, 662), (z*500, 662), (z*500, 616), (z*538, 616)], 8)
        seam += shape([(500, 800), (538, 800), (538, 750), (500, 750)], 8) if z > 0 else shape([(-538, 800), (-500, 800), (-500, 750), (-538, 750)], 8)
    s += seam.extrude(3).transform([[0, 0, 1, 1414.5], [0, 1, 0, 0], [1, 0, 0, 0]])
    x, z = 1531, 272
    s += rbox([1512, 526, 232], [1550, 540, 312], 6, 1)
    for q in (255, 290):
        s += cylinder([x, 506, q], [x, 530, q], 4.4, n=20)
    s += cylinder([1335, 852, 200], [1335, 863, 200], 47, n=56)
    return s


def tank_parts():
    out = {988: {BLK: [tank()]}}
    # 991, 992: șaibele mari galbene 54014 de pe colțurile bordurii
    washers, plates = [], []
    for z, y in ((526, 640), (526, 775), (-526, 640), (-526, 775)):
        washers += [cylinder([1418, y, z], [1420.5, y, z], 21, n=40), nut(A(1420.5, y, z), A(1433, y, z), 15, 5), cylinder([1396, y, z], [1435, y, z], 4.6, n=18)]
        plates.append(rbox([1406, y-24, z-18], [1410, y+24, z+18], 1.5, 0))
    out[992] = {YELLOW: washers}
    out[991] = {GALVANIZED: plates}
    # 995: traductorul tubular 53987
    c = A(1335, 0, 200)
    tube_ = cylinder(c+[0, 664, 0], c+[0, 838, 0], 17, n=40)-cylinder(c+[0, 700, 0], c+[0, 846, 0], 15.6, n=36)
    foot = cylinder(c+[0, 660, 0], c+[0, 668, 0], 18, n=40)-union([cylinder(c+[9*np.cos(q), 650, 9*np.sin(q)], c+[9*np.cos(q), 664, 9*np.sin(q)], 3.2, n=14) for q in np.arange(6)*np.pi/3])
    cage = cylinder(c+[0, 836, 0], c+[0, 846, 0], 20, n=40)+union([rbox(c+[-2, 844, -20], c+[2, 868, 20], 1, 0), rbox(c+[-20, 844, -2], c+[20, 868, 2], 1, 2)])
    top = turned([(864, 20), (864, 42), (869, 42), (870, 36), (874, 36), (876, 20)], c, [0, 1, 0], 56)+cylinder(c+[0, 864, 0], c+[0, 880, 0], 12, n=32)
    pins = [cylinder(c+[7*np.cos(q), 876, 7*np.sin(q)], c+[7*np.cos(q), 890, 7*np.sin(q)], 1.8, n=12) for q in (0, 2.1, 4.2)]
    nipple = [pipe(curve([c+[0, 872, 22], c+[0, 884, 26], c+[0, 886, 48]], 3, 8), 3.6, n=14)]
    out[995] = {250: [top], ORANGE: [cage], 233: [tube_], BLACKPL: [foot], 200: pins, RUBBER: nipple}
    # 996–998: capacul de golire și sita 35 din planșă
    x, z = 1531., 272.
    lid = CrossSection.batch_hull([disc((x, 250), 28, 40), disc((x, 296), 28, 40)])
    lid_ = level(sheet(lid, lambda u, v: 531-raised(lid.offset(-6, JoinType.Round, 2, 24), 4, 5)(u, v), 1.6, 3.))
    for q in (255, 290):
        lid_ -= cylinder([x, 500, q], [x, 560, q], 7, n=24)
    out[996] = {RUBBER: [lid_]}
    st = cylinder([x, 536, 255], [x, 626, 255], 11, n=32)-cylinder([x, 530, 255], [x, 622, 255], 9.6, n=28)
    for y in (546, 586):
        for q in np.arange(4)*np.pi/2:
            st -= rbox([x-4.5, y, 240], [x+4.5, y+32, 270], 1, 2) if q in (0, np.pi) else rbox([x-16, y, 250.5], [x+16, y+32, 259.5], 1, 0)
    out[997] = {250: [st], 144: [cylinder([x, 542, 255], [x, 620, 255], 9.4, n=28)], STEEL: [nut(A(x, 521, 255), A(x, 527, 255), 24, 4.5)]}
    # 1001, 1002: supapa de aerisire 54000
    v = A(1456, 0, 512)
    valve = turned([(612, 11), (613, 13), (622, 8), (627, 14), (640, 15), (642, 17), (650, 17), (653, 13), (657, 6), (668, 5), (670, 6), (673, 4.4)], v, [0, 1, 0], 40)
    out[1001] = {BLACKPL: [valve-cylinder(v+[0, 600, 0], v+[0, 622, 0], 5, n=20)]}
    out[1002] = {RUBBER: [turned([(592, 9), (594, 13), (601, 13), (603, 17), (609, 17), (611, 13)], v, [0, 1, 0], 36)-cylinder(v+[0, 580, 0], v+[0, 620, 0], 7, n=24)]}
    hose = curve([v+[0, 664, 0], v+[0, 700, 2], (1466, 760, 516), (1456, 806, 506), (1448, 812, 488)], 5, 22)
    out[999] = {RUBBER: [pipe(hose, 7.4, n=20)], BLK: [pipe([(1450, 812, 494), (1444, 810, 470)], 4.6, n=16)]}
    rings_ = [cylinder(v+[0, 667, 0], v+[0, 674, 0], 9, n=32)-cylinder(v+[0, 660, 0], v+[0, 680, 0], 7.5, n=28)]
    out[1000] = {18: [*rings_, cylinder(v+[8, 670.5, 0], v+[16, 670.5, 0], 3, n=6)]}
    return out





def parts():
    br, _ = brakes()
    return {**fuel(), **hoses(), **holders(), **br, **handbrake(), **tank_parts()}


def before(atlas):
    # gâtul de umplere rămâne; conducta de frână din față rămâne până sub podea
    atlas.parts(988)[:] = [atlas.keep(p, atlas.data_of(p)[0][atlas.data_of(p)[2]][:, :, 2].max(1) < -478) for p in atlas.parts(988)]
    clip(atlas, 663, (64, 100, 80), (900, 172, 130))
    clip(atlas, 475, (-968, -np.inf, -np.inf), (np.inf, 300, np.inf))
    clip(atlas, 475, (0, -np.inf, -np.inf), (np.inf, np.inf, np.inf))


KEEP = {988: {142: BLK}, 663: {}}


def patch(atlas):
    from forms import mesh
    atlas.parts(475).append(atlas.primitive(LINE, *mesh(brakes()[1])))
