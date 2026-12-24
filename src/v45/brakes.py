"""Servofrâna, pompa centrală, rezervorul și conductele rigide.

Surse: 51651 (pompa 190 D 1991, OM602.911), 41579 și 45715 (servofrâne ATE), EPC 42/060 și fotografiile montajului.
Poziția vine din cele două fotografii ale proprietarului, măsurată față de piulița amortizorului stâng. Peretele despărțitor
al modelului este mai în spate, așa că un dom de tablă, estimat și ascuns sub panouri, leagă servofrâna de el.
"""
from bay import *

Y, Z = 668., 430.                       # axa servofrânei
S = -112.                               # cât stau piesele mai în față decât cotele de mai jos
TANK = 708.                             # fundul rezervorului
FIT = np.array([-1224., 683, 350])      # racordul de vacuum din fața servofrânei


def at(x, r, a):
    """Punct pe servofrână la unghiul a, în grade, de la +Z spre +Y."""
    a = np.radians(a)
    return np.array([x, Y+r*np.sin(a), Z+r*np.cos(a)])


def booster():
    profile = [(-979, 60), (-985, 62), (-990, 90), (-995, 104), (-1001, 113), (-1012, 121), (-1024, 122), (-1025, 124.5), (-1038, 124.5), (-1040, 121),
               (-1058, 119.5), (-1062, 121.5), (-1066, 121), (-1070, 119), (-1085, 117), (-1096, 111), (-1104, 98), (-1108, 84), (-1110, 60), (-1112, 46), (-1112.5, 1)]
    shell = turned([(-x, r) for x, r in profile], (0, Y, Z), (-1, 0, 0), 96)
    # Sertizările de pe marginea carcasei.
    dents = [cylinder(at(-1031.5, 121.8, a), at(-1031.5, 130, a), 3.2, 4.6, 10) for a in np.arange(5, 365, 15)]
    shell -= union(dents)
    studs = [cylinder(at(-1112, 40, a), at(-1130, 40, a), 4, n=14) for a in (35, 215)]
    q = FIT-[S, 0, 0]
    black = [cylinder(q+[14, 0, 0], q-[3, 0, 0], 16, 14, 32)]
    fitting = nut(q-[2, 0, 0], q-[15, 0, 0], 19)+cylinder(q-[14, 0, 0], q-[34, 0, 0], 6.5, 5.5, 24)
    # Racordul lateral care primește conducta de la ramificația 969.
    q = np.array([-1174.-S, 677, 312])
    black += [cylinder(q+[0, 0, 8], q-[0, 0, 5], 9, 7.5, 24)]
    a = np.radians(118)
    u, w = np.array([0, np.cos(a), -np.sin(a)]), np.array([1., 0, 0])
    normal = np.cross(u, w)
    label = []
    for lo, hi, m, e in ((-19, 19, LABEL, .7), (-15, 15, WHITE, 1.)):
        if m == LABEL:
            arc = [at(-1078, 118.6, t) for t in np.linspace(104, 132, 9)]
            patch = loft([np.array([[-1072, *q[1:]], [-1084, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.992)], [-1084, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.94)], [-1072, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.94)]]) for q in arc])
            label.append(patch)
    return {ENAMEL: [shell], ZINC: studs+[fitting], BLACK: black, LABEL: label}


def gasket():
    lozenge = CrossSection.batch_hull([CrossSection.circle(38, 48), CrossSection.circle(13, 28).translate([48, 26]), CrossSection.circle(13, 28).translate([-48, -26])])
    holes = CrossSection.circle(29, 48)+CrossSection.circle(4.6, 18).translate([48, 26])+CrossSection.circle(4.6, 18).translate([-48, -26])
    return {RUBBER: [along_x(lozenge-holes, -981, -978.4).translate([0, Y, Z])]}


def master():
    """Corpul turnat: flanșă cu două urechi, două guri de rezervor, port înclinat la capăt, port lateral și dop hexagonal."""
    p = lambda x, y=0., z=0.: np.array([x, Y+y, Z+z])
    body = cylinder(p(-1112), p(-1232), 18, n=48)+cylinder(p(-1231.9), p(-1236), 18, 15, 48)
    ears = CrossSection.batch_hull([CrossSection.circle(27, 40)]+[CrossSection.circle(10.5, 24).translate([s*40*np.cos(np.radians(35)), s*40*np.sin(np.radians(35))]) for s in (1, -1)])
    flange = along_x(ears, -1125, -1113).translate([0, Y, Z])
    cast = [body, flange, hull([p(-1125, y, z) for y in (-14, 22) for z in (-16, 16)]+[p(-1140, y, z) for y in (-10, 16) for z in (-14, 14)])]
    grommets = []
    for x in (-1147, -1190):
        cast.append(Manifold.batch_hull([cylinder(p(x, 20), p(x, 23), 14, n=36), cylinder(p(x, 4), p(x, 6), 17, n=36)]))
        grommets.append(cylinder(p(x, 22.5), p(x, 27.2), 14.5, n=36))
    tilt = np.array([0, .62, .785])
    front, side = p(-1220)+tilt*9, p(-1168, 2, 10)
    cast += [Manifold.batch_hull([cylinder(front, front+tilt*16, 9.5, n=32), box(p(-1234, -8, 0), p(-1208, 4, 14))]), cylinder(side, side+[0, 0, 15], 9.5, n=32)]
    plug = p(-1140, 4, -14)
    cast.append(cylinder(plug, plug+[0, 0, -7], 9, n=28))
    cast.append(cylinder(p(-1168, -14), p(-1168, -23), 5, n=20))
    solid = union(cast)
    bolts = [nut(plug-[0, 0, 7], plug-[0, 0, 13], 13)]
    for s in (1, -1):
        q = p(-1125, s*40*np.sin(np.radians(35)), s*40*np.cos(np.radians(35)))
        bolts += [nut(q, q-[7, 0, 0], 13)+cylinder(q+[.5, 0, 0], q-[1.2, 0, 0], 9.5, n=24)]
    return {CAST: [solid], RUBBER: grommets, ZINC: bolts}


PORTS = [np.array([-1220.+S, Y, Z])+np.array([0, .62, .785])*25, np.array([-1168.+S, Y+2, Z+25])]
AIM = [np.array([0, .62, .785]), np.array([0, 0, 1.])]


def tank():
    """Rezervor translucid: lat lângă servofrână, îngust în față, cu treaptă, capac striat, două capișoane și conector."""
    def slab(grow, y0, y1, x0=-1330., x1=-1232.):
        t = lambda x: (x+1330)/98
        z = lambda x: (400-43*t(x), 450+12*t(x))
        q = CrossSection([[(x0, z(x0)[0]), (x1, z(x1)[0]), (x1, z(x1)[1]), (x0, z(x0)[1])]])
        q = q if q.area() > 1 else CrossSection([[(x0, z(x0)[1]), (x1, z(x1)[1]), (x1, z(x1)[0]), (x0, z(x0)[0])]])
        return q.offset(grow-5).offset(5).extrude(y1-y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))
    low = Manifold.batch_hull([slab(-9, TANK, TANK+1), slab(-3, TANK+12, TANK+13), slab(-.5, 750, 752)])
    high = Manifold.batch_hull([slab(-.5, 752, 753), slab(-2, 759, 761), slab(-4, 773, 774, x0=-1272.)])
    seam = slab(2, 750, 753.5)
    neck = [cylinder((x+S, Y+25, Z), (x+S, TANK+4, Z), 11, n=28) for x in (-1147, -1190)]
    cap = np.array([-1291., 762, 425])
    knurl = CrossSection([[(np.cos(t)*(23+.9*(k % 2)), np.sin(t)*(23+.9*(k % 2))) for k, t in enumerate(np.linspace(0, 2*np.pi, 73)[:-1])]])
    lid = knurl.extrude(17).transform(frame(cap, (0, 0, 1), (1, 0, 0)))+cylinder(cap+[0, 17, 0], cap+[0, 20, 0], 23, 19.5, 48)
    lid -= cylinder(cap+[0, 19, 0], cap+[0, 21, 0], 15, n=40)-cylinder(cap+[0, 18, 0], cap+[0, 22, 0], 13.6, n=40)
    plugs = [turned([(772, 9.5), (776, 9.5), (777, 8), (785, 8), (788, 5), (788, .5)], (-1249, 0, z), (0, 1, 0), 28) for z in (386, 424)]
    plug = rbox((-1266, 768, 446), (-1252, 779, 470), 2, axis=2)
    cable = pipe([(-1259, 773.5, 466), (-1259, 774, 475), (-1253, 783, 479), (-1243, 793, 479), (-1236, 795, 479)], 2.6, 8, 10, 3)
    levels = [box((-1318, y, 448), (-1302, y+1.6, 452.5)) for y in (742, 724)]
    return {155: [low+high+seam+union(neck)+union(levels)], BLACK: [lid, plug], RUBBER: [*plugs, cable]}


def switch():
    """Contactul cu conector din capătul pompei; firul coboară pe pasajul roții. Capătul firului este presupus."""
    q = np.array([-1346., Y+4, 424])
    boss = Manifold.batch_hull([cylinder(q+[4, 0, 0], q-[5, 0, 0], 12, n=28), cylinder(q+[-6, 16, 0], q+[-6, 20, 0], 9, n=28)])
    a = q+[-6, 20, 0]
    metal = nut(a, a+[0, 9, 0], 17)+cylinder(a+[0, 9, 0], a+[0, 15, 0], 6.5, n=24)
    plug = turned([(14, 8), (16, 9), (32, 9), (34, 7), (42, 6)], a, (0, 1, 0), 28)
    wire = pipe([a+[0, 40, 0], a+[1, 52, 3], a+[2, 57, 14], a+[4, 40, 26], a+[8, 10, 32], a+[10, -40, 34], a+[8, -110, 38], a+[4, -160, 48]], 2.6, 10, 10, 4)
    return {CAST: [boss], ZINC: [metal], BLACK: [plug], RUBBER: [wire]}


def yellow_hose(atlas):
    """1082 în spatele tubului 1: urcă de la racordul servofrânei peste colțul tăiat al filtrului, cu supapa în linie."""
    keep = []
    for p in atlas.parts(1082):
        n = atlas.g['materials'][p['material']]['name']
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        m = c[:, 0] < (-1700 if n.startswith('Poliamid') else -1675)
        if m.any():
            keep.append(atlas.keep(p, m))
            color = p['material'] if n.startswith('Poliamid') else None
            HOSE[0] = color or HOSE[0]
    a = FIT-[18., 0, 0]
    path = smooth_path([a, a-[16, 0, 0], (-1287, 702, 362), (-1321, 742, 377), (-1346, 775, 404), (-1366, 792, 422), (-1392, 796, 430), (-1430, 795, 433), (-1480, 789, 431), (-1560, 790, 434), (-1640, 789.5, 433), (-1702, 788.5, 431.5)], 4, 45)
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    k = int(np.argmin(abs(path[:, 0]+1440)))
    o, e = path[k], d[k]
    valve = turned([(-22, 7.5), (-20, 8.5), (-9, 8.5), (-7, 17), (-4, 19), (4, 19), (7, 17), (9, 8.5), (20, 8.5), (22, 7.5)], o, e, 48)
    side = np.cross(e, [0, 1, 0])
    side *= np.sign(side[2])
    valve += cylinder(o, o+side*20, 4.5, n=20)
    sleeve = cylinder(o+side*15, o+side*23, 6, 5, 20)
    rings = [turned([(-3.5, 6.2), (-3.5, 7.4), (3.5, 7.4), (3.5, 6.2)], path[j], d[j], 28) for j in (int(np.argmin(abs(path[:, 0]+1700))), 6)]
    tee = np.array([-1143., 618, 303])
    branch = pipe([tee, tee+[1, 14, 0], (-1155, 646, 297.5), (-1171, 666, 298.5), (-1174, 676, 308), (-1174, 677, 318)], 4, 14, 14, 3)
    put(atlas, 1082, {HOSE[0]: [sweep(path, circle(6, 18))], RUBBER: [valve, sleeve], GALV: rings, BLACK: [branch]}, keep)


HOSE = [None]


def lower(atlas):
    """968 și 969 trec cu 28 mm mai spre motor pe sub servofrână."""
    for i in (968, 969):
        out = []
        for p in atlas.parts(i):
            v = atlas.data_of(p)[0]
            w = np.clip(np.minimum((v[:, 0]+1270)/40, (-1080-v[:, 0])/30), 0, 1)
            v[:, 2] -= 28*w*w*(3-2*w)*(v[:, 2] > 270)
            out.append(atlas.place(p, v))
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def dome():
    """Domul de tablă dintre perete și servofrână: estimat, ascuns sub panourile cutiilor."""
    outer = turned([(977, 104), (979.5, 104), (981, 92), (1086, 66), (1089.6, 61), (1090, 30)], (0, Y, Z), (-1, 0, 0), 72)
    inner = turned([(976, 90), (981, 89.5), (1085, 63.5), (1087.8, 59), (1087.8, 31)], (0, Y, Z), (-1, 0, 0), 72)
    return outer-inner-cylinder((-970, Y, Z), (-1100, Y, Z), 29, n=48)


def lines(atlas, block):
    """472: două conducte de la pompă la bloc. 473 și 475: capete noi spre bloc, restul traseului rămâne."""
    steel, nuts = [], []

    def run(points, start=None, end=None):
        steel.append(pipe(points, 2.5, 14, 10, 6))
        for q, d in (start, end):
            if q is not None:
                nuts.append(union_nut(q, d))
    a, b = PORTS
    run([a, a+AIM[0]*16, (-1350, 690, 474), (-1356, 645, 470), (-1363, 614, 446), (-1388, 611, 425), (-1590, 611, 425), (-1640, 616, 462), (-1662, 640, 478), (-1666, block['tur 1'][1]-14, 479), block['tur 1']+[16, 0, 0], block['tur 1']], (a, AIM[0]), (block['tur 1'], [1, 0, 0]))
    run([b, b+AIM[1]*14, (-1292, 655, 474), (-1326, 628, 466), (-1346, 606, 440), (-1374, 602, 418), (-1590, 602, 418), (-1650, 606, 454), (-1674, 640, 456), (-1678, block['tur 2'][1]-14, 456), block['tur 2']+[16, 0, 0], block['tur 2']], (b, AIM[1]), (block['tur 2'], [1, 0, 0]))
    put(atlas, 472, {STEEL: steel, FITTING: nuts})

    def trimmed(i, keep):
        return cut_start(atlas, i, keep)
    left, right, rear = [], [], []
    parts473 = trimmed(473, lambda c, m: ~((c[:, 1] > 430) & (c[:, 0] < -1662)))
    steel, nuts = left, []
    steel.append(pipe([(-1656, 548.5, 435), (-1668, 556, 440), (-1674, 590, 462), block['roată stânga']+[18, 0, 0], block['roată stânga']], 2.5, 9, 10, 5))
    nuts.append(union_nut(block['roată stânga'], [1, 0, 0]))
    q = block['roată dreapta']
    steel.append(pipe([(-1746.5, 424, 416), (-1743, 437, 428), (-1756, 446, 433), (-1812, 448, 436), (-1828, 462, 440), (-1827, 540, 482), (-1827, 640, 484), (-1828, q[1]-6, q[2]+2), q-[17, 0, 0], q], 2.5, 9, 10, 5))
    nuts.append(union_nut(q, [-1, 0, 0]))
    put(atlas, 473, {STEEL: steel, FITTING: nuts}, parts473)
    parts475 = trimmed(475, lambda c, m: c[:, 0] > -1650)
    q = block['punte spate']
    put(atlas, 475, {STEEL: [pipe([(-1646, 422, 393), (-1672, 437, 402), (-1700, 446, 404), (-1810, 446, 404), (-1829, 458, 404), (-1829, q[1]-6, q[2]), q-[14, 0, 0], q], 2.5, 9, 10, 5)],
                     FITTING: [union_nut(q, [-1, 0, 0])]}, parts475)


def shifted(group):
    return {m: [q.translate([S, 0, 0]) for q in v] for m, v in group.items()}


def update(atlas, block):
    put(atlas, 1078, shifted(booster()))
    put(atlas, 1079, shifted(gasket()))
    pump, extra = shifted(master()), switch()
    put(atlas, 1080, {m: pump.get(m, [])+extra.get(m, []) for m in {**pump, **extra}})
    put(atlas, 1081, tank())
    put(atlas, 925, {15: [dome()]}, atlas.parts(925))
    yellow_hose(atlas)
    lower(atlas)
    lines(atlas, block)
    return {
        1078: 'Servofrână cu două carcase ambutisate, margine sertizată, email negru, etichetă, racord cu piuliță în față și racord lateral',
        1079: 'Garnitură în romb, cu deschidere centrală și două găuri de prezon, pe domul din perete',
        1080: 'Pompă din aluminiu turnat: flanșă cu două urechi, două guri de rezervor, port înclinat la capăt, port lateral și contact cu conector',
        1081: 'Rezervor translucid trapezoidal, îngust în față, cu capac striat, două capișoane și conector',
        1082: 'Furtunul galben pleacă de la racordul servofrânei peste colțul filtrului, cu supapă în linie; capătul din față este cel vechi',
        969: 'Ramificația trece pe sub servofrână, la 28 mm mai spre motor',
        472: 'Două conducte de la pompă la blocul ABS, pe sub filtrul de aer; cele trei conducte fără capăt au fost scoase',
        473: 'Capete noi la blocul ABS, cu racorduri; restul traseelor spre roțile din față este neschimbat',
        475: 'Capăt nou la blocul ABS, cu racord; restul traseului spre puntea spate este neschimbat',
    }
