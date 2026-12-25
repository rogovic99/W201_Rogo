"""Puntea spate cu cinci brațe: fuzeta, brațul arcului, barele, arcul și amortizorul. EPC 35/075 și 32/105.

Piesele se construiesc pe stânga. Bucșele au axele din fotografiile evo_8, 12, 13 și 15 (dedesubtul unui 190 E Evolution I).
"""
from kit import *

# Janta de 6J×15 are ET 49: fața de prindere stă cu 49 mm spre exterior față de mijlocul roții (Z 709). În V8 era cu 62 mm spre interior.
FACE = 709+49-647

I, O, S, D = P['pivot'], P['knuckle'], P['spring'], P['shock']


def knuckle():
    """232: inel pentru rulment spre roată, cu două urechi sus, brațul biletei în față, urechea barei de împingere și cea a brațului arcului jos.

    Ca în planșa 35/075-23, corpul rulmentului iese spre roată, iar urechile brațelor vin spre interior."""
    c, z = P['wheel'], 544+FACE                                    # z: miezul inelului
    ring = lambda z0, z1, r: cylinder([c[0], c[1], z0], [c[0], c[1], z1], r, n=64)
    s = ring(536+FACE, 580+FACE, 56)+ring(538+FACE, 556+FACE, 63)
    q = lambda x, y, z, r, l=10, n=24: cylinder([x, y, z-l], [x, y, z+l], r, n=n)
    chain = lambda *k: union([Manifold.batch_hull(list(p)) for p in zip(k, k[1:])])
    for p, r in ((P['camber_out'], 17), (P['pull_out'], 16)):
        dx = p[0]-c[0]
        s += chain(q(p[0], p[1]-6, 556, r, 8), q(c[0]+dx*.8, 392, 604, 18, 12), q(c[0]+dx*.4, 346, z+4, 26, 12))
        s += cylinder(p-[17, 0, 0], p+[17, 0, 0], 15, n=32)+Manifold.batch_hull([cylinder(p-[15, 0, 0], p+[15, 0, 0], 13, n=24), q(p[0], p[1]-14, 556, 15, 7)])
    t = P['toe_out']
    s += chain(q(1166, 298, z+4, 26, 12), q(1112, 280, 622, 17, 11), cylinder(t+[0, 12, 0], t+[0, 30, 0], 14, n=28))
    b = P['thrust_out']
    s += chain(q(1194, 262, z+4, 28, 12), q(1187, 208, 634, 18, 10), cylinder(b+[0, 0, 21], b+[0, 0, 37], 16, n=28))
    s += chain(q(1226, 262, z+4, 28, 12), q(1254, 226, 622, 20, 13), cylinder(O-[18, 0, 0], O+[18, 0, 0], 25, n=32))
    s += cylinder(O-[24, 0, 0], O+[24, 0, 0], 29, n=40)
    for y in (256, 330):                                        # urechile etrierului, în spatele axei
        s += Manifold.batch_hull([q(1246, 300+(y-293)*.4, 573+FACE, 18, 7), q(1293, y, 573+FACE, 13, 7)])
    s = cast(s, 2.6, 2.6)
    s -= ring(500, 660+4, 47)+ring(500, 800, 38)+cylinder(O-[40, 0, 0], O+[40, 0, 0], 24.2, n=40)
    for p in (P['camber_out'], P['pull_out']):
        s -= cylinder(p-[40, 0, 0], p+[40, 0, 0], 6.4, n=20)
    for y in (256, 330):
        s -= q(1293, y, 562+FACE, 5.5, 20)
    return s-cylinder(t+[0, 0, 0], t+[0, 60, 0], 6, n=20)-cylinder(b, b+[0, 0, 60], 7, n=20)


ARM = [(1308, 206), (1302, 248), (1250, 356), (1236, 470), (1241, 604), (1326, 604), (1346, 500), (1386, 392), (1372, 306), (1354, 248), (1354, 206)]


def arm():
    """235: brațul arcului, presat, cu pereți în jos, cuibul arcului, fereastră și trei găuri. Furca de la roată ține și amortizorul."""
    c = shape(ARM, 14)
    y0, y1 = 184, 229
    body = c.extrude(y1-y0)-c.offset(-3.4, JoinType.Round, 2, 24).extrude(y1-y0-3.4).translate([0, 0, -.01])
    cup = lambda r: disc((S[0], S[2]), r, 64)
    body -= cup(63).extrude(100)
    body += (cup(65)-cup(61.5)).extrude(17).translate([0, 0, y1-y0-17])+(cup(65)-cup(41)).extrude(3.2).translate([0, 0, y1-y0-17])
    body -= shape([(1322, 262), (1350, 270), (1356, 330), (1300, 316)], 7).extrude(100)
    for p in ((1352, 344), (1254, 486), (1330, 498)):
        body -= disc(p, 6.5).extrude(100)
    body -= shape([(1264, 496), (1318, 496), (1318, 700), (1264, 700)], 8).extrude(100).translate([0, 0, y1-y0-3.8])      # furca deschisă sus, pentru amortizor
    body = body.translate([0, 0, y0])
    s = level(body)
    s -= rbox([1238.5, 150, 562], [1287, 240, 640], 3, 0)
    for z, y in ((O[2], O[1]), (D[2], D[1])):                    # urechile întărite ale furcii
        for x in (1242, 1324):
            s += cylinder([x-2.6, y, z], [x+2.6, y, z], 19, n=32)
        s -= cylinder([1200, y, z], [1400, y, z], 6.6, n=20)
    s += cylinder(I-[23, 0, 0], I+[23, 0, 0], 27, n=40)-cylinder(I-[30, 0, 0], I+[30, 0, 0], 24.4, n=40)
    s -= cylinder(I-[23.2, 0, 0], I+[23.2, 0, 0], 24.4, n=40)
    ring, rubber, sleeve = bush(I, [1, 0, 0], 24.2, 45)
    return {BLK: [s, ring], RUBBER: [rubber], MACHINED: [sleeve]}


def cover():
    """237: capacul de plastic A1243520088, văzut întreg în evo_6 și în 54006: corp bombat, guler pe margini, limbă cu gaură la articulație."""
    from ducting import spline
    out = [(1311, 184), (1304, 232), (1296, 262), (1229, 369), (1214, 440), (1214, 520), (1229, 616), (1338, 616), (1370, 505), (1398, 420), (1402, 385), (1384, 306), (1352, 244), (1351, 184)]
    left, right = curve([(x, z, 0) for x, z in out[:7]], 4, 200)[:, :2], curve([(x, z, 0) for x, z in out[7:]], 4, 200)[:, :2]
    c = area(np.vstack([left, right]))
    long = area(np.vstack([left, [(1229, 700), (1338, 700)], right]))
    dome = raised(long.offset(-7, JoinType.Round, 2, 24), -44, 36)
    s = level(sheet(c, lambda u, v: 203+dome(u, v)*(1-.35*ease(300, 200, v)), 2.4, 4.5))
    for x, z, r in ((1300, 446, 6.5), (1289, 519, 9.5), (1290, 553, 7), (1331, 206, 9)):
        s -= cylinder([x, 100, z], [x, 230, z], r, n=28)
    screws = [bolt([x, y, z], [0, -1, 0], 10, 6, 14, 3, 8) for x, y, z in ((1303, 201, 262), (1372, 201, 292))]
    for x, z, a in ((1222, 420, 1), (1392, 430, -1), (1362, 520, -1)):
        screws.append(rbox([x-4, 200, z-9], [x+4, 213, z+9], 1.5))
    return {BLACKPL: [s], STEEL: screws}


def strut(a, b, w, h, r, bow=0., axis_a=(1, 0, 0), axis_b=(1, 0, 0), length=34, waist=.12, side=(0, 1, 0), lift=8, n=30):
    """Bară presată în U cu câte o bucșă elastică la capete; `bow` o arcuiește în direcția `side`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b-a)
    t = np.linspace(0, 1, n)[:, None]
    path = (a+d*r*.72)*(1-t)+(b-d*r*.72)*t+np.asarray(side, float)*bow*np.sin(np.pi*t)+A(0, lift, 0)*np.sin(np.pi*t)
    s = channel(path, w, h, 3, narrow=lambda k: 1-waist*np.sin(np.pi*k)**2)
    out = {BLK: [], RUBBER: [], MACHINED: []}
    for c, axis in ((a, axis_a), (b, axis_b)):
        e = unit(axis)*length/2
        s += cylinder(c-e, c+e, r+3, n=40)
    for c, axis in ((a, axis_a), (b, axis_b)):
        e = unit(axis)*length
        s -= cylinder(c-e, c+e, r-.1, n=40)
        ring, rubber, sleeve = bush(c, axis, r, length)
        out[BLK].append(ring); out[RUBBER].append(rubber); out[MACHINED].append(sleeve)
    out[BLK].append(s)
    return out


def camber():
    return strut(P['camber_in'], P['camber_out'], 44, 26, 19, 9, length=36, waist=-.05, side=(0, .8, .2))


def pull():
    a, b = P['pull_in'], P['pull_out']
    return strut(a, b, 26, 22, 17, 10, axis_a=(1, 0, .25), axis_b=(1, 0, 0), length=32, side=(-.6, .6, 0))


def thrust():
    """244: bara lungă de împingere, cu două nervuri adânci și capete mari. Bucșa din față are axa oblică, ca în evo_13."""
    a, b = P['thrust_in'], P['thrust_out']
    out = strut(a, b, 31, 30, 24, 3, axis_a=(.25, 0, 1), axis_b=(0, 0, 1), length=38, waist=.12, lift=3)
    return out


def thrust_cover():
    """246: manșonul 131 din planșa 35/075-24: jgheab de plastic îmbrăcat pe bară, evazat la capete, cu fante pe lung."""
    a, b = P['thrust_in'], P['thrust_out']
    d = unit(b-a)
    L = np.linalg.norm(b-a)
    t = np.linspace(40/L, 1-44/L, 24)[:, None]
    path = a*(1-t)+b*t+A(0, 4, 0)*np.sin(np.pi*t)
    s = channel(path-A(0, 9, 0), 37, 20, 2, up=(0, -1, 0), narrow=lambda k: 1+.42*np.exp(-(k/.09)**2)+.3*np.exp(-((1-k)/.09)**2))
    side = unit(np.cross([0, 1, 0], d))
    for k0, k1 in ((.26, .4), (.43, .57), (.6, .74)):
        p, q = a+(b-a)*k0, a+(b-a)*k1
        s -= sweep(np.array([p, (p+q)/2, q])-A(0, 7, 0)+A(0, 4, 0), rounded(80, 3, 1, 3), up=(0, 1, 0))
    return {BLACKPL: [s]}


def rounded_block(a, b, h):
    return CrossSection([rounded(a, b, min(a, b)*.2, 4)]).extrude(h).translate([0, 0, -h/2])


def toe():
    """242: bieleta de convergență, tijă subțire cu bucșă la cadru și cap sferic la fuzetă."""
    a, b = P['toe_in'], P['toe_out']
    d = unit(b-a)
    rod = cylinder(a+d*15, b-d*13, 8.2, 7.4, 24)+cylinder(b-d*46, b-d*14, 9.6, n=6)
    ring, rubber, sleeve = bush(a, [1, 0, .2], 18, 36)
    e = unit([1, 0, .2])*17
    head = cylinder(a-e, a+e, 20.5, n=36)-cylinder(a-e*2, a+e*2, 17.9, n=36)
    ball = turned([(-13, 9), (-11, 14), (5, 15), (8, 12)], b, [0, 1, 0], 32)
    boot = turned([(7, 13), (9, 13.6), (14, 10), (17, 7.5)], b, [0, 1, 0], 28)
    stud = cylinder(b+[0, 6, 0], b+[0, 46, 0], 5.4, n=20)
    return {BLK: [rod-cylinder(a-e*2, a+e*2, 17.9, n=36), head, ring, ball], RUBBER: [rubber, boot], MACHINED: [sleeve, stud]}


def spring():
    a = A(S[0], 223, S[2])
    return coil(a, A(S[0], 500, S[2]), 47, 6.6, 6.6, 30, 12)


TOP = A(1310, 641, 524)


def damper():
    """60: corp negru jos, manșon de protecție sus, bandă și ochi cu bucșă. După Sachs 54201 și evo_27."""
    d = unit(TOP-D)
    L = np.linalg.norm(TOP-D)
    q = lambda h: D+d*h
    ring, rubber, sleeve = bush(D, [1, 0, 0], 17, 32)
    eye = cylinder(D-[15, 0, 0], D+[11, 0, 0], 19.5, n=36)-cylinder(D-[30, 0, 0], D+[30, 0, 0], 16.9, n=36)+cylinder(q(18), q(36), 11, 14, 28)
    tube = turned([(32, 17), (36, 23), (L*.62, 23.4), (L*.62+1, 21)], D, d, 40)
    sleeve2 = turned([(L*.46, 26), (L*.46+1, 28), (L-62, 28.6), (L-54, 27.6), (L-50, 25)], D, d, 44)-turned([(L*.45, 25.2), (L-60, 25.2)], D, d, 40)
    band = turned([(L-74, 29.2), (L-64, 29.2)], D, d, 44)
    return {BLK: [eye, tube, ring], BLACKPL: [sleeve2], RUBBER: [rubber], MACHINED: [sleeve], 233: [band]}


def bolts():
    """Șuruburile de prindere, câte un grup pentru fiecare bară."""
    x = [1, 0, 0]
    return {236: {STEEL: [through(I, x, 34, 6, 19), through(A(1283, O[1], O[2]), x, 44, 7, 21, 8)]},
            239: {STEEL: [through(P['camber_in'], x, 24), through(P['camber_out'], x, 24)]},
            241: {STEEL: [through(P['pull_in'], [1, 0, .25], 22), through(P['pull_out'], [-1, 0, 0], 20)]},
            243: {STEEL: [through(P['toe_in'], [1, 0, .2], 24), nut(P['toe_out']+[0, 31, 0], P['toe_out']+[0, 41, 0], 17)]},
            245: {STEEL: [through(P['thrust_in'], [.25, 0, 1], 26, 7, 19), through(P['thrust_out']+[0, 0, 9], [0, 0, 1], 31, 7, 19)]},
            61: {STEEL: [through(A(1283, D[1], D[2]), [-1, 0, 0], 44, 6, 17, 7)]}}


def parts():
    x = O
    joint = {STEEL: [cylinder(x-[22, 0, 0], x+[22, 0, 0], 24, n=40)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 20, n=36)],
             RUBBER: [turned([(-23, 11), (-20, 19.5), (20, 19.5), (23, 11)], x, [1, 0, 0], 36)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 10, n=28)],
             MACHINED: [cylinder(x-[25, 0, 0], x+[25, 0, 0], 10, n=28)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 7, n=20)]}
    top = A(S[0], 498, S[2])
    pad = turned([(0, 44), (0, 58), (6, 62), (34, 66), (36, 62), (36, 44)], top, [0, 1, 0], 56)-cylinder(top-[0, 5, 0], top+[0, 60, 0], 40, n=48)
    return {232: {CASTIRON: [knuckle()]}, 234: joint, 235: arm(), 237: cover(), 238: camber(), 240: pull(), 242: toe(), 244: thrust(), 246: thrust_cover(),
            58: {SPRINGPAINT: [spring()]}, 59: {RUBBER: [pad]}, 60: damper(), **bolts()}


def turn(v, normal=False):
    """Etrierul din spate stă în spatele axei (evo_8 și 27), nu în fața ei: rotire în jurul butucului."""
    q = np.radians(-167)
    c, s = np.cos(q), np.sin(q)
    o = A(0, 0, 0) if normal else P['wheel']
    w = np.asarray(v, float)-o
    return np.c_[c*w[:, 0]-s*w[:, 1], s*w[:, 0]+c*w[:, 1], w[:, 2]]+o


OLD_AXIS = 565.                                            # amortizorul vechi stătea vertical, prea aproape de etrier


def lean(v, k):
    """Piesele interioare ale amortizorului, aduse pe axa nouă."""
    v = np.array(v, float)
    h = (v[:, 1]-D[1])/(TOP[1]-D[1])
    v[:, 0] += D[0]+(TOP[0]-D[0])*h-1310
    v[:, 2] += k*(D[2]+(TOP[2]-D[2])*h-OLD_AXIS)
    return v


DAMPER = {i: -1 for i in (56, 1390, 1391, 1392, 1393)} | {i: 1 for i in (62, 1399, 1400, 1401, 1402)}
CORE = (1395, 1404)                                        # miezul articulației, mutat odată cu articulația
CALIPER = (603, 604, 605, 609, 610, 611, 1371, 1372, 1385, 1386)      # cu pistoanele și bolțurile plăcuțelor
OUT = (217, 233, 601, 602, 603, 604, 605, *range(607, 612), *range(1364, 1373), *range(1378, 1387), 731, 736, 946, 953, 947, 954)


def patch(atlas):
    def redo(i, place, spin=lambda n: n):
        for k, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            atlas.parts(i)[k] = atlas.primitive(p['material'], place(v), spin(n), f, color, uv)
    for i, k in DAMPER.items():
        redo(i, lambda v: lean(v, k))
    for i in CORE:
        redo(i, lambda v: v+[O[0]-1209, O[1]-190, np.sign(v[0, 2])*(O[2]-565)])
    for i in CALIPER:
        redo(i, turn, lambda n: turn(n, True))
    for i in OUT:                                              # discul, butucul, rulmentul, etrierul și scutul, la fața de prindere a jantei
        redo(i, lambda v: v+[0, 0, np.sign(v[0, 2])*FACE])
    for i in (945, 952):                                       # arborele planetar se lungește între burdufuri
        redo(i, lambda v: v+np.c_[np.zeros((len(v), 2)), np.sign(v[:, 2])*FACE*np.clip((np.abs(v[:, 2])-292)/(429-292), 0, 1)])
    for i in (730, 735):
        rim(atlas, i)


# Discul jantei, (rază, Z): se bombează spre exterior peste etrier și se sudează în obadă.
OLD_DISH = [(35, 646), (85, 646), (100, 651), (125, 661), (150, 669), (162, 672)]
DISH = [(35, 758), (85, 758), (100, 766), (125, 772), (150, 767), (162, 749)]


def rim(atlas, i):
    """Discul jantei, întors spre exterior. Obada, cu canalul ei, rămâne."""
    out = []
    for p in atlas.parts(i):
        v, n, f, color, uv = atlas.data_of(p)
        r, z = np.hypot(v[:, 0]-P['wheel'][0], v[:, 1]-P['wheel'][1]), np.abs(v[:, 2])
        dish = (r[f] < 151.5).any(1) & (z[f] < 676).all(1)
        assert dish.any()
        side = np.sign(v[0, 2])
        for part, turned_ in ((f[~dish], False), (f[dish], True)):
            if not len(part):
                continue
            k, g = np.unique(part, return_inverse=True)
            w, m = v[k].astype(float), n[k].astype(float)
            g = g.reshape(-1, 3)
            if turned_:
                q = np.hypot(w[:, 0]-P['wheel'][0], w[:, 1]-P['wheel'][1])
                depth = np.abs(w[:, 2])-np.interp(q, *zip(*OLD_DISH))
                w[:, 2] = side*(np.interp(q, *zip(*DISH))-depth)
                w[:, :2] = P['wheel'][:2]+(w[:, :2]-P['wheel'][:2])*np.where(q > 156, 165.5/np.maximum(q, 1), 1)[:, None]
                m[:, 2] *= -1
                g = g[:, ::-1]
            out.append(atlas.primitive(p['material'], w, m, g, None if color is None else color[k], None if uv is None else uv[k]))
    atlas.parts(i)[:] = out


RIGHT = {**{i: i-16 for i in range(232, 247)}, **{i: i-6 for i in range(58, 63)}}
