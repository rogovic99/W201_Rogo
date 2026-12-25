"""Puntea spate cu cinci brațe: fuzeta, brațul arcului, barele, arcul și amortizorul. EPC 35/075 și 32/105.

Piesele se construiesc pe stânga. Bucșele au axele din fotografiile evo_8, 12, 13 și 15 (dedesubtul unui 190 E Evolution I).
"""
from kit import *

# Janta de 6J×15 are ET 49: fața de prindere stă cu 49 mm spre exterior față de mijlocul roții (Z 709). În V8 era cu 62 mm spre interior.
FACE = 709+49-647

I, O, S, D = P['pivot'], P['knuckle'], P['spring'], P['shock']


# Suportul roții, măsurat din fotografia pieselor demontate (Survival Engineer, 52_10): cele două suporturi din aceeași poză au fost
# potrivite împreună, cu scaunul rulmentului de 84 mm drept etalon. Abaterea la reproiecție este sub 3 mm, iar cotele au ±10 mm.
SEAT = 661.                                                    # planul marginii interioare a scaunului
BOSS = dict(thrust=A(1154, 169, 643), toe=A(1095, 263, 661), pull=A(1171, 398, 632), camber=A(1186, 435, 645))
AXIS = dict(thrust=unit(A(.6, .4, -.69)), toe=unit(A(.85, .1, -.52)), pull=unit(A(.9, .1, -.42)), camber=A(1., 0, 0))
CLAMP = [(1299.5, 330.5), (1291.5, 259.5)]                        # găurile din urechile etrierului, înainte de rotirea din SWING
SWING = 8.                                                     # urechile stau simetric față de axa roții, ca în fotografie


def swing(x, y):
    q, c = np.radians(SWING), P['wheel']
    return c[0]+(x-c[0])*np.cos(q)-(y-c[1])*np.sin(q), c[1]+(x-c[0])*np.sin(q)+(y-c[1])*np.cos(q)


EARS = [swing(*q) for q in CLAMP]


def knuckle():
    """232: cadru turnat în jurul scaunului rulmentului, cu două urechi sus, brațul bieletei în față, brațul lung al barei de împingere,

    ochiul articulației jos și două urechi pentru etrier în spate. Forma vine din piesele demontate, conturul din planșa 35/075-23."""
    c = P['wheel']
    ring = lambda z0, z1, r: cylinder([c[0], c[1], z0], [c[0], c[1], z1], r, n=64)
    hull = lambda *k: Manifold.batch_hull(list(k))
    q = lambda x, y, z, r, l=6, n=24: cylinder([x, y, z-l], [x, y, z+l], r, n=n)
    pad = lambda n, r, l0, l1, m=32: cylinder(BOSS[n]+AXIS[n]*l0, BOSS[n]+AXIS[n]*l1, r, n=m)
    s = ring(652, 691, 51)+ring(676, 691, 58)
    # rama: patru nervuri groase, cu buzunare între ele și scaun
    frame = [(1150, 292), (1160, 372), (1183, 394), (1224, 371), (1259, 342), (1266, 306), (1254, 252), (1216, 226), (1174, 222), (1140, 256)]
    web = shape(frame, 14).extrude(12).translate([0, 0, 664])
    s += web+shape([(1150, 292), (1140, 256), (1174, 222), (1216, 226), (1254, 252), (1264, 296), (1209, 305)], 10).extrude(24).translate([0, 0, 652])      # plin între brațul bieletei și articulație
    for i, (x, y) in enumerate(frame):
        x1, y1 = frame[(i+1) % len(frame)]
        s += hull(q(x, y, 662, 8.5, 12), q(x1, y1, 662, 8.5, 12))
    # brațul barei de împingere: lat la bază, cu față plată și cap rotund
    s += hull(pad('thrust', 17.5, -11, 11), q(1163, 200, 652, 15, 9), q(1150, 198, 652, 13, 9))+hull(q(1163, 200, 652, 15, 9), q(1150, 198, 652, 13, 9), q(1172, 224, 662, 11, 11), q(1152, 228, 662, 11, 11))
    # brațul bieletei
    s += hull(pad('toe', 15.5, -10, 10), q(1113, 262, 660, 13, 9))+hull(q(1113, 262, 660, 13, 9), q(1146, 256, 663, 13, 10), q(1146, 284, 663, 13, 10))
    # urechea joasă din față, cu prindere pe o singură parte, și urechea înaltă
    s += hull(pad('pull', 17, -15, 13), q(1172, 384, 652, 15, 12))+hull(q(1172, 384, 652, 15, 12), q(1163, 362, 662, 12, 11), q(1190, 384, 662, 12, 11))
    s += hull(pad('camber', 16.5, -13, 13), q(1187, 418, 650, 12, 11))+hull(q(1187, 418, 650, 12, 11), q(1178, 396, 660, 12, 11), q(1200, 384, 662, 12, 11))
    # ochiul articulației de sprijin
    s += cylinder(O-[19, 0, 0], O+[19, 0, 0], 25.5, n=48)+hull(cylinder(O-[16, 0, 0], O+[13, 0, 0], 22, n=36), q(1222, 238, 660, 13, 12), q(1254, 256, 660, 13, 12))
    for (x, y), (x0, y0) in zip(EARS, ((1256, 343), (1262, 270))):
        s += hull(q(x, y, 664, 12.5, 7), q(x0, y0, 664, 14, 7))
    for x, y, r in ((1166, 256, 13), (1146, 277, 10)):
        s += q(x, y, 660, r, 12.5)
    s = cast(s, 2.6, 2.4)
    s -= ring(658, 800, 42.05)+ring(500, 800, 38)+ring(500, 654, 44)+cylinder(O-[19.5, 0, 0], O+[19.5, 0, 0], 21.2, n=40)
    s -= rbox([1230, 150, 600], [1246.4, 236, 666], 1, 0)+rbox([1285.8, 150, 600], [1330, 252, 666], 1, 0)      # loc pentru furca brațului arcului
    for n, r in (('thrust', 7), ('toe', 6), ('pull', 6.4), ('camber', 6.4)):
        s -= pad(n, r, -60, 60, 24)
    for x, y in EARS:
        s -= q(x, y, 664, 6.4, 20)
    return s-q(1166, 256, 640, 6.8, 60)-q(1146, 277, 640, 3.4, 60)


ARM = [(1308, 206), (1302, 248), (1250, 356), (1236, 470), (1241, 662), (1326, 662), (1346, 500), (1386, 392), (1372, 306), (1354, 248), (1354, 206)]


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
    body -= shape([(1264, 496), (1318, 496), (1318, 740), (1264, 740)], 8).extrude(100).translate([0, 0, y1-y0-3.8])      # furca deschisă sus, pentru amortizor
    body = body.translate([0, 0, y0])
    s = level(body)
    s -= rbox([1244.8, 150, 612], [1321.2, 262, 720], 1.5, 0)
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
    out = [(1311, 184), (1304, 232), (1296, 262), (1229, 369), (1214, 440), (1214, 520), (1229, 650), (1338, 650), (1370, 505), (1398, 420), (1402, 385), (1384, 306), (1352, 244), (1351, 184)]
    left, right = curve([(x, z, 0) for x, z in out[:7]], 4, 200)[:, :2], curve([(x, z, 0) for x, z in out[7:]], 4, 200)[:, :2]
    c = area(np.vstack([left, right]))
    long = area(np.vstack([left, [(1229, 760), (1338, 760)], right]))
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
    return strut(a, b, 26, 22, 17, 10, axis_a=(1, 0, .25), axis_b=AXIS['pull'], length=32, side=(-.6, .6, 0))


def thrust():
    """244: bara lungă de împingere, cu două nervuri adânci și capete mari. Bucșa din față are axa oblică, ca în evo_13."""
    a, b = P['thrust_in'], P['thrust_out']
    out = strut(a, b, 31, 30, 24, 3, axis_a=(.25, 0, 1), axis_b=AXIS['thrust'], length=38, waist=.12, lift=3)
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
    n = -AXIS['toe']                                           # capul sferic stă spre interior, iar tija lui trece prin brațul fuzetei
    ball = turned([(-13, 9), (-11, 14), (5, 15), (8, 12)], b, n, 32)
    boot = turned([(7, 13), (9, 13.6), (14, 10), (17, 7.5)], b, n, 28)
    stud = cylinder(b+n*6, b+n*50, 5.4, n=20)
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
            239: {STEEL: [through(P['camber_in'], x, 24), through(P['camber_out']-[16, 0, 0], x, 36)]},
            241: {STEEL: [through(P['pull_in'], [1, 0, .25], 22), through(P['pull_out']+AXIS['pull']*16, -AXIS['pull'], 34)]},
            243: {STEEL: [through(P['toe_in'], [1, 0, .2], 24), nut(P['toe_out']-AXIS['toe']*38, P['toe_out']-AXIS['toe']*48, 17)]},
            245: {STEEL: [through(P['thrust_in'], [.25, 0, 1], 26, 7, 19), through(P['thrust_out']-AXIS['thrust']*15, -AXIS['thrust'], 37, 7, 19)]},
            61: {STEEL: [through(A(1283, D[1], D[2]), [-1, 0, 0], 44, 6, 17, 7)]}}


def parts():
    x = O
    joint = {STEEL: [cylinder(x-[18, 0, 0], x+[18, 0, 0], 21, n=40)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 17.6, n=36)],
             RUBBER: [turned([(-20, 11), (-17, 17.1), (17, 17.1), (20, 11)], x, [1, 0, 0], 36)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 10, n=28)],
             MACHINED: [cylinder(x-[20.5, 0, 0], x+[17.5, 0, 0], 10, n=28)-cylinder(x-[30, 0, 0], x+[30, 0, 0], 7, n=20)]}
    top = A(S[0], 498, S[2])
    pad = turned([(0, 44), (0, 58), (6, 62), (34, 66), (36, 62), (36, 44)], top, [0, 1, 0], 56)-cylinder(top-[0, 5, 0], top+[0, 60, 0], 40, n=48)
    return {232: {CASTIRON: [knuckle()]}, 234: joint, 235: arm(), 237: cover(), 238: camber(), 240: pull(), 242: toe(), 244: thrust(), 246: thrust_cover(),
            58: {SPRINGPAINT: [spring()]}, 59: {RUBBER: [pad]}, 60: damper(), **bolts()}


def turn(v, normal=False):
    """Etrierul din spate stă în spatele axei (evo_8 și 27), nu în fața ei: rotire în jurul butucului."""
    q = np.radians(-167+SWING)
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
    from forms import mesh

    def redo(i, place, spin=lambda n: n):
        for k, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            atlas.parts(i)[k] = atlas.primitive(p['material'], place(v), spin(n), f, color, uv)
    for i, k in DAMPER.items():
        redo(i, lambda v: lean(v, k))
    for i in CORE:
        redo(i, lambda v: (v-[1209, 190, np.sign(v[0, 2])*565])*[.72, .93, .93]+[O[0], O[1], np.sign(v[0, 2])*O[2]])
    for i in CALIPER:
        redo(i, turn, lambda n: turn(n, True))
    for i in OUT:                                              # discul, butucul, rulmentul, etrierul și scutul, la fața de prindere a jantei
        redo(i, lambda v: v+[0, 0, np.sign(v[0, 2])*FACE])
    for i in (217, 233, *range(1364, 1367), *range(1378, 1381)):   # rulmentul 84x45x39 umple scaunul; butucul are fusul de 45
        def fit(v):
            d = v[:, :2]-P['wheel'][:2]
            r = np.hypot(*d.T)
            k = (r > 17.5) & (r < 39) & (np.abs(v[:, 2]) > 655) & (np.abs(v[:, 2]) < 703)
            v[:, :2] += d*np.where(k, (22.5+(np.maximum(r, 19)-19)*19.5/19)/np.maximum(r, 1)-1, 0)[:, None]
            return v
        redo(i, fit)
    for i in (605, 611):                                       # scutul stă pe gulerul suportului, nu pe rulment
        def collar(v):
            d = v[:, :2]-P['wheel'][:2]
            r = np.maximum(np.hypot(*d.T), 1)
            v[:, :2] += d*(np.where(r < 62, 51+(r-39)*11/23, r)/r-1)[:, None]
            return v
        redo(i, collar)
        p = atlas.parts(i)[0]                                  # gaura cablului frânei de mână, în dreptul celei din suport
        v, n, f, color, uv = atlas.data_of(p)
        assert color is None and uv is None
        u, back = np.unique(v.round(3), axis=0, return_inverse=True)
        g = back.ravel()[f]
        g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
        plate = Manifold(Mesh(u.astype('f4'), g.astype('u4')))
        assert plate.volume() > 0, plate.status()
        atlas.parts(i)[0] = atlas.primitive(p['material'], *mesh(plate-cylinder([1166, 256, 680*np.sign(v[0, 2])], [1166, 256, 710*np.sign(v[0, 2])], 9, n=40), 34))
    for i, k in ((603, -1), (609, 1)):                         # șuruburile M12 ale etrierului, cu capul spre interior (fotografia 10 din aceeași serie)
        atlas.parts(i).append(atlas.primitive(STEEL, *mesh(union([cylinder([x, y, 655*k], [x, y, 688*k], 6, n=20)+cylinder([x, y, 655*k], [x, y, 657*k], 11.5, n=28)+nut(A(x, y, 647*k), A(x, y, 655*k), 17) for x, y in EARS]), 34)))
    for i in (945, 952):                                       # arborele planetar se lungește între burdufuri
        redo(i, lambda v: v+np.c_[np.zeros((len(v), 2)), np.sign(v[:, 2])*FACE*np.clip((np.abs(v[:, 2])-292)/(429-292), 0, 1)])
    for i in (730, 735):
        rim(atlas, i)


# Discul jantei, (rază, Z): se bombează spre exterior peste etrier și se sudează în obadă.
OLD_DISH = [(35, 646), (85, 646), (100, 651), (125, 661), (150, 669), (162, 672)]
DISH = [(35, 758), (85, 758), (100, 766), (125, 772), (150, 767), (162, 749)]


def rim(atlas, i, hub=None, old=0., new=0.):
    """Discul jantei, întors spre exterior. Obada, cu canalul ei, rămâne."""
    hub = P['wheel'] if hub is None else hub
    out = []
    for p in atlas.parts(i):
        v, n, f, color, uv = atlas.data_of(p)
        r, z = np.hypot(v[:, 0]-hub[0], v[:, 1]-hub[1]), np.abs(v[:, 2])
        dish = (r[f] < 151.5).any(1) & (z[f] < 676+old).all(1)
        assert dish.any()
        side = np.sign(v[0, 2])
        for part, turned_ in ((f[~dish], False), (f[dish], True)):
            if not len(part):
                continue
            k, g = np.unique(part, return_inverse=True)
            w, m = v[k].astype(float), n[k].astype(float)
            g = g.reshape(-1, 3)
            if turned_:
                q = np.hypot(w[:, 0]-hub[0], w[:, 1]-hub[1])
                depth = np.abs(w[:, 2])-np.interp(q, *zip(*OLD_DISH))-old
                w[:, 2] = side*(np.interp(q, *zip(*DISH))+new-depth)
                w[:, :2] = hub[:2]+(w[:, :2]-hub[:2])*np.where(q > 156, 165.5/np.maximum(q, 1), 1)[:, None]
                m[:, 2] *= -1
                g = g[:, ::-1]
            out.append(atlas.primitive(p['material'], w, m, g, None if color is None else color[k], None if uv is None else uv[k]))
    atlas.parts(i)[:] = out


RIGHT = {**{i: i-16 for i in range(232, 247)}, **{i: i-6 for i in range(58, 63)}}
