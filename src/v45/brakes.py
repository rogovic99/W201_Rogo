"""Servofrâna, pompa centrală, rezervorul și conductele rigide.

Surse: 51651 (pompa 190 D 1991, OM602.911), 41579 și 45715 (servofrâne ATE), EPC 42/060 și fotografiile montajului.
Cotele sunt estimate din fotografii; poziția servofrânei rămâne cea veche, legată de pedală.
"""
from bay import *

Y, Z = 660., 440.                       # axa servofrânei
TANK = 687.                             # fundul rezervorului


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
    valve = np.array([-1106., 739, 403])
    black = [cylinder(valve+[6, 0, 0], valve-[5, 0, 0], 13, 11.5, 28)]
    # Racordul lateral care primește capătul liber al furtunului negru din 1082.
    end, d = np.array([-1057., 771, 337]), np.array([0, 111., -103])/np.hypot(111, 103)
    black += [cylinder(end-d*36, end+d*2, 7.5, n=20)+cylinder(end-d*36, end-d*29, 11, 10, 24)]
    a = np.radians(118)
    u, w = np.array([0, np.cos(a), -np.sin(a)]), np.array([1., 0, 0])
    normal = np.cross(u, w)
    label = []
    for lo, hi, m, e in ((-19, 19, LABEL, .7), (-15, 15, WHITE, 1.)):
        if m == LABEL:
            arc = [at(-1078, 118.6, t) for t in np.linspace(104, 132, 9)]
            patch = loft([np.array([[-1072, *q[1:]], [-1084, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.992)], [-1084, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.94)], [-1072, *(np.array([Y, Z])+(q[1:]-[Y, Z])*.94)]]) for q in arc])
            label.append(patch)
    return {ENAMEL: [shell], ZINC: studs, BLACK: black, LABEL: label}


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


PORTS = [np.array([-1220., Y, Z])+np.array([0, .62, .785])*25, np.array([-1168., Y+2, Z+25])]
AIM = [np.array([0, .62, .785]), np.array([0, 0, 1.])]


def tank():
    """Rezervor de plastic translucid: trapez cu umăr înclinat, capac striat și două contacte cu capișon."""
    x0, x1, z0, z1 = -1246, -1122, 401, 468
    outline = [(x0+9, TANK), (x1-6, TANK), (x1, TANK+12), (x1-1, 752), (x1-12, 759), (-1168, 760), (-1180, 766), (x0+4, 766), (x0, 758), (x0, TANK+12)]
    body = soft(outline, z0, z1, 6)
    seam = prism([(x0-2, 722), (x1+2, 722), (x1+2, 726), (x0-2, 726)], z0-2, z1+2)
    neck = [cylinder((x, TANK-4, Z), (x, TANK+3, Z), 11, n=28) for x in (-1147, -1190)]
    cap = np.array([-1216., 765, 437])
    knurl = CrossSection([[(np.cos(t)*(20.5+.8*(k % 2)), np.sin(t)*(20.5+.8*(k % 2))) for k, t in enumerate(np.linspace(0, 2*np.pi, 73)[:-1])]])
    lid = knurl.extrude(13).transform(frame(cap, (0, 0, 1), (1, 0, 0)))+cylinder(cap+[0, 13, 0], cap+[0, 16, 0], 20.5, 17, 48)
    plugs = [cylinder((x, 757, z), (x, 772, z), 8.5, n=26)+cylinder((x, 772, z), (x, 778, z), 8.5, 4, 26) for x, z in ((-1152, 418), (-1152, 450))]
    levels = [box((-1230, y, z1-.4), (-1212, y+1.6, z1+.6)) for y in (748, 706)]
    return {155: [body+seam+union(neck)+union(levels)], BLACK: [lid], RUBBER: plugs}


def lines(atlas, block):
    """472: două conducte de la pompă la bloc. 473 și 475: capete noi spre bloc, restul traseului rămâne."""
    steel, nuts = [], []

    def run(points, start=None, end=None):
        steel.append(pipe(points, 2.5, 14, 10, 6))
        for q, d in (start, end):
            if q is not None:
                nuts.append(union_nut(q, d))
    a, b = PORTS
    run([a, a+AIM[0]*16, (-1262, 684, 486), (-1292, 640, 476), (-1318, 611, 440), (-1350, 611, 425), (-1590, 611, 425), (-1640, 616, 462), (-1662, 640, 478), (-1666, block['tur 1'][1]-14, 479), block['tur 1']+[16, 0, 0], block['tur 1']], (a, AIM[0]), (block['tur 1'], [1, 0, 0]))
    run([b, b+AIM[1]*14, (-1190, 652, 482), (-1262, 646, 482), (-1300, 610, 450), (-1330, 602, 418), (-1590, 602, 418), (-1650, 606, 454), (-1674, 640, 456), (-1678, block['tur 2'][1]-14, 456), block['tur 2']+[16, 0, 0], block['tur 2']], (b, AIM[1]), (block['tur 2'], [1, 0, 0]))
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


def update(atlas, block):
    put(atlas, 1078, booster())
    put(atlas, 1079, gasket())
    put(atlas, 1080, master())
    put(atlas, 1081, tank())
    lines(atlas, block)
    return {
        1078: 'Servofrână cu două carcase ambutisate, margine sertizată, email negru, etichetă și două racorduri de vacuum',
        1079: 'Garnitură în romb, cu deschidere centrală și două găuri de prezon',
        1080: 'Pompă din aluminiu turnat: flanșă cu două urechi, două guri de rezervor, port înclinat la capăt, port lateral și dop hexagonal',
        1081: 'Rezervor translucid cu umăr înclinat, capac striat și două contacte de nivel cu capișon',
        472: 'Două conducte de la pompă la blocul ABS, pe sub filtrul de aer; cele trei conducte fără capăt au fost scoase',
        473: 'Capete noi la blocul ABS, cu racorduri; restul traseelor spre roțile din față este neschimbat',
        475: 'Capăt nou la blocul ABS, cu racord; restul traseului spre puntea spate este neschimbat',
    }
