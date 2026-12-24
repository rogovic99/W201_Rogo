"""Servofrâna, pompa centrală, rezervorul și conductele rigide.

Surse: 51651 (pompa 190 D 1991, OM602.911), 41579 și 45715 (servofrâne ATE), EPC 42/060 și fotografiile montajului.
Poziția vine din cele două fotografii ale proprietarului, măsurată față de piulița amortizorului stâng. Peretele despărțitor
al modelului este mai în spate, așa că un dom de tablă, estimat și ascuns sub panouri, leagă servofrâna de el.
"""
import pipes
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
               (-1058, 119.5), (-1062, 121.5), (-1066, 121), (-1070, 119), (-1090, 118), (-1100, 115.5), (-1106, 111), (-1108.4, 105), (-1110.4, 84), (-1111.6, 60), (-1112, 46), (-1112.5, 1)]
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
    return {ENAMEL: [shell], ZINC: studs+[fitting], BLACK: black}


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
    ahead = lambda items: [m.translate([-14, 0, 0]) for m in items]      # corpul stă puțin în fața gâturilor
    neck = [cylinder((x+S, Y+25, Z), (x+S, TANK+4, Z), 11, n=28) for x in (-1147, -1190)]
    cap = np.array([-1291., 762, 425])
    knurl = CrossSection([[(np.cos(t)*(23+.9*(k % 2)), np.sin(t)*(23+.9*(k % 2))) for k, t in enumerate(np.linspace(0, 2*np.pi, 73)[:-1])]])
    lid = knurl.extrude(17).transform(frame(cap, (0, 0, 1), (1, 0, 0)))+cylinder(cap+[0, 17, 0], cap+[0, 20, 0], 23, 19.5, 48)
    lid -= cylinder(cap+[0, 19, 0], cap+[0, 21, 0], 15, n=40)-cylinder(cap+[0, 18, 0], cap+[0, 22, 0], 13.6, n=40)
    plugs = [turned([(772, 9.5), (776, 9.5), (777, 8), (785, 8), (788, 5), (788, .5)], (-1249, 0, z), (0, 1, 0), 28) for z in (386, 424)]
    plug = rbox((-1266, 768, 446), (-1252, 779, 470), 2, axis=2)
    cable = pipe([(-1259, 773.5, 466), (-1259, 774, 475), (-1253, 783, 479), (-1243, 793, 479), (-1236, 795, 479)], 2.6, 8, 10, 3)
    levels = [box((-1318, y, 448), (-1302, y+1.6, 452.5)) for y in (742, 724)]
    # Furtunul împletit al ambreiajului (29/030, poziția 26), cu manșonul 29 în perete. Drumul de sub cutia de siguranțe este presupus.
    route = smooth_path([(-1277, 757, 452), (-1272, 755, 466), (-1262, 749, 482), (-1249, 735, 502), (-1240, 700, 528), (-1232, 640, 548), (-1200, 618, 552), (-1040, 622, 552), (-1000, 632, 552), (-966, 634, 552)], 3, 26)
    hose = sweep(route, circle(4.6, 16))
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(route, axis=0), axis=1))]
    braid = woven(route[:int(np.searchsorted(far, 125))], 4.6)           # împletitura se modelează numai pe partea vizibilă
    spout = cylinder((-1279, 757, 444), (-1276.4, 756.7, 455), 5.4, 5, 24)
    boot = turned([(0, 11), (3, 11), (3, 8.5), (7, 8.5), (12, 5.6), (12, .5)], (-974, 633.4, 552), (-1, 0, 0), 28)
    return {155: ahead([low+high+seam+union(levels)])+neck+[spout], BLACK: ahead([lid, plug]), RUBBER: ahead([*plugs, cable])+[boot], WHITE: [hose, *braid]}


def switch():
    """Contactul cu conector din capătul pompei; firul coboară pe pasajul roții. Capătul firului este presupus."""
    q = np.array([-1346., Y+4, 424])
    e = np.array([-.3, .954, 0])
    boss = Manifold.batch_hull([cylinder(q+[4, 0, 0], q-[5, 0, 0], 12, n=28), cylinder(q+[-6, 0, 0]+e*8, q+[-6, 0, 0]+e*12, 9, n=28)])
    a = q+[-6, 0, 0]+e*12
    metal = nut(a, a+e*9, 17)+cylinder(a+e*9, a+e*15, 6.5, n=24)
    plug = turned([(14, 6.5), (16, 7.5), (30, 7.5), (32, 6), (40, 5)], a, e, 28)
    c = a+e*38
    wire = pipe([c, c+e*9, c+[-2, 15, 14], c+[3, 10, 44], c+[12, -14, 60], [-1348, 690, 485], [-1346, 632, 480], [-1348, 542, 474]], 2.6, 9, 10, 4)
    return {CAST: [boss], ZINC: [metal], BLACK: [plug], RUBBER: [wire]}


def yellow_hose(atlas):
    """1082 în spatele tubului 1: urcă de la racordul servofrânei peste colțul tăiat al filtrului, cu supapa în linie."""
    keep = []
    for p in atlas.parts(1082):
        n = atlas.g['materials'][p['material']]['name']
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        m = (c[:, 0] < -1705) & (not n.startswith('Poliamid'))
        if n.startswith('Poliamid'):
            HOSE[0] = p['material']
        if m.any():
            keep.append(atlas.keep(p, m))
    a = FIT-[18., 0, 0]
    path = smooth_path([a, a-[16, 0, 0], (-1287, 702, 362), (-1316, 740, 368), (-1336, 774, 384), (-1360, 788, 399), (-1392, 786, 418), (-1430, 785, 421), (-1480, 779, 419), (-1560, 780, 420), (-1640, 779, 416),
                        (-1697, 774, 402), (-1738, 770, 384), (-1772, 764, 362), (-1802, 757, 336), (-1824, 753, 300), RING, (-1838, 745, 232), (-1837, 731, 204), (-1832, 711, 173)], 4, 45)
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    k = int(np.argmin(abs(path[:, 0]+1440)))
    o, e = path[k], d[k]
    valve = turned([(-22, 7.5), (-20, 8.5), (-9, 8.5), (-7, 17), (-4, 19), (4, 19), (7, 17), (9, 8.5), (20, 8.5), (22, 7.5)], o, e, 48)
    side = np.cross(e, [0, 1, 0])
    side *= np.sign(side[2])
    valve += cylinder(o, o+side*20, 4.5, n=20)
    sleeve = cylinder(o+side*15, o+side*23, 6, 5, 20)
    rings = [turned([(-3.5, 6.2), (-3.5, 7.4), (3.5, 7.4), (3.5, 6.2)], path[j], d[j], 28) for j in (6, len(path)-4)]
    # Furtunul scurt al supapei continuă cu un tub roșu subțire, peste umărul turnului, până la mănunchiul de lângă aripă.
    q = o+side*21
    grey = [q-side*4, q+side*3, q+side*14+[-6, -3, 0], (-1476, 776, 480), (-1487, 762, 487)]
    red = [(-1484, 766, 485.4), (-1487, 762, 487), (-1496, 749, 494), (-1499, 744, 512), (-1493, 743, 546), (-1487, 742, 582), (-1490, 740, 606), (-1500, 738, 622)]
    tee = np.array([-1143., 618, 303])
    branch = pipe([tee, tee+[1, 14, 0], (-1155, 646, 297.5), (-1171, 666, 298.5), (-1174, 676, 308), (-1174, 677, 318)], 4, 14, 14, 3)
    near = np.linalg.norm(path-RING, axis=1)                            # furtunul este înnegrit de cauciucul suportului
    k0, k1 = np.flatnonzero(near < 11)[[0, -1]]
    put(atlas, 1082, {HOSE[0]: [sweep(path[:k0+1], circle(6, 18)), sweep(path[k1:], circle(6, 18))], BROWN: [sweep(path[k0:k1+1], circle(6, 18))], RUBBER: [valve, sleeve, pipe(grey, 3.6, 14, 14, 4)], RED: [pipe(red, 1.7, 16, 10, 4)], GALV: rings, BLACK: [branch]}, keep)


HOSE, BROWN = [None], 212
RING = np.array([-1836., 752, 262])        # inelul de cauciuc din capătul suportului de pe filtrul de motorină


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
    pipes.lines(atlas, block, PORTS, AIM)
    return {
        1078: 'Servofrână cu două carcase ambutisate, margine sertizată, email negru, etichetă, racord cu piuliță în față și racord lateral',
        1079: 'Garnitură în romb, cu deschidere centrală și două găuri de prezon, pe domul din perete',
        1080: 'Pompă din aluminiu turnat: flanșă cu două urechi, două guri de rezervor, port înclinat la capăt, port lateral și contact cu conector',
        1081: 'Rezervor translucid trapezoidal, îngust în față, cu capac striat, două capișoane, conector și furtunul împletit al ambreiajului',
        1082: 'Furtunul galben pleacă de la racordul servofrânei peste colțul filtrului, cu supapă în linie; capătul din față este cel vechi',
        969: 'Ramificația trece pe sub servofrână, la 28 mm mai spre motor',
        472: 'Conductele 41 și 44, de la pompă la racordurile de jos ale blocului ABS; una intră în mănunchi, cealaltă trece pe sub filtrul de aer',
        473: 'Conductele 47 și 50 pleacă din racordurile „l” și „r”, cu bucle, în mănunchiul prins de două blocuri de cauciuc; capetele spre roți sunt cele vechi',
        475: 'Conducta 53 pleacă din racordul „h”, ocolește blocul și intră în mănunchi; traseul de sub podea este neschimbat',
    }
