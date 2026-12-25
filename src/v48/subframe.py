"""Cadrul auxiliar din spate, lagărele lui și diferențialul. EPC 35/045 și 35/015; evo_6, 7, 8, 13 și 28; 54207.

Lagărele din față sunt depărtate, cele din spate apropiate. Brațele oblice se strâng spre placa din spate, de care atârnă diferențialul.
"""
from kit import *
from suspension import strut

F, R, I = P['front'], P['rear'], P['pivot']
PLATE = 1357.                                              # fața din față a plăcii din spate
LOCK = [(75., 372.), (75., 426.)]                          # șuruburile diferențialului, în Z și Y


def beam(stations):
    """Grindă presată: stații (centru, direcție în plan, lățime, înălțime)."""
    rings = []
    for c, d, w, h in stations:
        c, d = np.asarray(c, float), unit([d[0], 0, d[1]])
        n = np.cross([0, 1, 0], d)
        ring = rounded(w, h, 9, 6)
        rings.append(c+ring[:, :1]*n+ring[:, 1:]*A(0, 1, 0))
    return loft(rings)


def cheeks(c, axis, half, r, to, t=3.5):
    """Doi obraji de tablă la capetele unei bucșe, legați de punctele `to`."""
    c, e = np.asarray(c, float), unit(axis)
    out = []
    for k in (-1, 1):
        q = c+e*k*(half+1+t/2)
        out.append(Manifold.batch_hull([cylinder(q-e*t/2, q+e*t/2, r, n=32)]+[cylinder(np.asarray(p, float)+e*(((q-p)@e)-t/2), np.asarray(p, float)+e*(((q-p)@e)+t/2), 9, n=16) for p in to]))
    return out


def frame_half():
    s = []
    add, cut = s.append, []
    for c, r in ((F, 46), (R, 46)):
        add(cylinder([c[0], 398, c[2]], [c[0], 464, c[2]], r, n=64)+cylinder([c[0], 396, c[2]], [c[0], 401, c[2]], r+5, n=64)+cylinder([c[0], 460, c[2]], [c[0], 464, c[2]], r+4, n=64))
        cut.append(cylinder([c[0], 300, c[2]], [c[0], 600, c[2]], 42.4, n=64))
    # traversa din față, dreaptă, cu talpă jos
    add(beam([((980, 430, -1), (0, 1), 46, 50), ((980, 430, 150), (0, 1), 46, 50), ((980, 430, 400), (0, 1), 52, 54), ((966, 431, 486), (-.12, 1), 66, 58)]))
    add(beam([((981, 404, -1), (0, 1), 60, 4), ((981, 404, 400), (0, 1), 66, 4), ((968, 402, 490), (-.12, 1), 80, 4)]))
    # brațul oblic, spre placa din spate
    way = [((985, 431, 487), 74, 58), ((1040, 431, 424), 66, 58), ((1146, 432, 306), 60, 58), ((1250, 433, 222), 58, 58), ((1352, 434, 184), 66, 60)]
    pts = np.array([q[0] for q in way], float)
    d = np.gradient(pts, axis=0)
    add(beam([(c, (e[0], e[2]), w, h) for (c, w, h), e in zip(way, d)]))
    add(beam([((c[0], 402, c[2]), (e[0], e[2]), w+12, 3.4) for (c, w, h), e in zip(way, d)]))
    # cornul spre lagărul din spate
    add(beam([((1268, 433, 226), (1, .35), 50, 56), ((1340, 433, 250), (1, .75), 64, 58), ((1398, 432, 296), (.6, .8), 70, 58)]))
    add(beam([((1268, 403, 226), (1, .35), 60, 3.4), ((1340, 403, 250), (1, .75), 76, 3.4), ((1400, 402, 298), (.6, .8), 88, 3.4)]))
    # placa din spate, în Z și Y: marginea de jos coboară la urechea brațului
    z = [(-1, 466), (150, 466), (238, 462), (252, 440), (246, 330), (238, 214), (222, 201), (196, 201), (180, 214), (166, 300), (120, 330), (-1, 336)]
    c = shape(z, 9)+shape([(-1, 336), (40, 336), (40, 466), (-1, 466)])
    holes = disc((0, 398), 29, 48)+CrossSection.circle(1, 48).scale([46, 54]).translate([152, 396])
    for z0, y0 in LOCK:
        holes += disc((z0, y0), 7)
    holes += disc((I[2], I[1]), 6.6)
    wall = lambda cs, x0, x1: cs.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])
    keep = CrossSection.square([400, 400]).translate([-1, 180])
    add(wall((c ^ keep)-holes, PLATE, PLATE+4))
    lip = lambda q, w: (q.offset(w, JoinType.Round, 2, 32)-q)
    add(wall((lip(disc((0, 398), 29, 48), 4)+lip(CrossSection.circle(1, 48).scale([46, 54]).translate([152, 396]), 5)) ^ keep, PLATE, PLATE+9))
    add(wall(((c-c.offset(-4, JoinType.Round, 2, 24)) ^ keep), PLATE-14, PLATE+4))
    add(wall(disc((I[2], I[1]), 21, 32)-disc((I[2], I[1]), 6.6), PLATE-1, PLATE+6))
    # urechea din față a brațului arcului
    ear = shape([(180, 420), (250, 420), (236, 216), (222, 203), (196, 203), (182, 216)], 8)-disc((I[2], I[1]), 6.6)
    add(wall(ear, 1300, 1304)+wall((ear.offset(.01)-ear.offset(-4, JoinType.Round, 2, 24))-disc((I[2], I[1]), 30), 1290, 1304))
    # prinderile barelor
    T = P['thrust_in']
    s += cheeks(T, [.25, 0, 1], 20, 27, [(930, 430, 520), (948, 405, 520), (916, 400, 520)], 4)
    add(Manifold.batch_hull([cylinder([914, 436, z], [946, 436, z], 9, n=16) for z in (492, 545)]+[cylinder([940, 410, z], [946, 410, z], 9, n=16) for z in (492, 545)]))
    s += cheeks(P['pull_in'], [1, 0, .25], 17, 20, [(1046, 440, 440), (1046, 440, 464)])
    s += cheeks(P['camber_in'], [1, 0, 0], 19, 22, [(1236, 450, 245), (1236, 450, 275)])
    s += cheeks(P['toe_in'], [1, 0, .2], 19, 21, [(1000, 412, 440), (1000, 412, 466)])
    # capătul de țeavă de scurgere din corn și găurile din traversă
    add(cylinder([1392, 360, 262], [1384, 410, 262], 8.5, n=24))
    cut.append(cylinder([1394, 350, 262], [1382, 420, 262], 6.4, n=24))
    for q in (90, 190, 250, 330):
        cut.append(cylinder([981, 390, q], [981, 409, q], 5.5, n=20))
        cut.append(cylinder([940, 430, q], [962, 430, q], 6.5 if q != 190 else 13, n=24))
    for q in ((1066, 397), (1106, 354), (1190, 268)):
        cut.append(cylinder([q[0], 390, q[1]], [q[0], 409, q[1]], 8, n=24))
    # miez gol
    core = beam([(c, (e[0], e[2]), w-7, h-7) for (c, w, h), e in zip(way[1:4], d[1:4])])
    front = beam([((980, 430, -3), (0, 1), 40, 44), ((980, 430, 380), (0, 1), 45, 47)])
    return union(s)-union(cut)-core-front


def half(s):
    return s+flip(s)


def mounts():
    """295 și 296: lagăre de cauciuc cu miez, disc jos și șurub. Discul din față e ruginit, cel din spate zincat."""
    out = {}
    for i, c, top, disc_, bolt_ in ((295, F, 540, RUST, RUST), (296, R, 578, STAINED, RUST)):
        o = lambda y: A(c[0], y, c[2])
        body = turned([(0, 38), (4, 45), (9, 45), (12, 41.6), (68, 41.6), (71, 46), (78, 46), (84, 40), (100, 34)], o(393), [0, 1, 0], 56)
        slots = union([rbox([c[0]-60, 470, c[2]-7], [c[0]+60, 482, c[2]+7], 1)])
        core = cylinder(o(470), o(top), 21, 19, 40)
        plate = turned([(-8, 34), (-6, 40), (-2, 42), (0, 42), (1, 36)], o(392), [0, 1, 0], 56)-turned([(-9, 22), (-5, 17)], o(392), [0, 1, 0], 36)
        head = nut(o(374), o(386), 19)+cylinder(o(384), o(388), 17, n=36)+cylinder(o(380), o(top-20), 6, n=20)
        g = {RUBBER: [body-slots, turned([(0, 42), (6, 45), (14, 36)], o(top-16), [0, 1, 0], 48)], GALVANIZED: [core], disc_: [plate]}
        g.setdefault(bolt_, []).append(head)
        out[i] = both(g)
    return out


def oct_ring(x, b, m, y0, y1, c):
    return A(*[(x, y, z) for z, y in ((-b, y0), (b, y0), (m, y0+c), (m, y1-c), (b, y1), (-b, y1), (-m, y1-c), (-m, y0+c))])


NOSE = 28.                                                     # planșa 35/015 pentru ASD: urechea stă în spatele flanșei cardanului, deci nasul este mai lung
SECTIONS = [(1018, 24, 47, 268, 366, 25), (1042, 27, 52, 260, 374, 28), (1099, 38, 64, 242, 388, 38), (1160, 54, 85, 214, 406, 50), (1230, 62, 90, 202, 416, 55), (1314, 62, 94, 202, 418, 50)]
EAR = A(1003, 392, -66)


COLLAR = np.radians(np.arange(8)*45+22.5)
FILL = A(1140, 303, 92)


def housing():
    """568: carcasa de fontă din 54207: con octogonal, brâu transversal, trei nervuri pe flanc, tuburi laterale și urechea din față."""
    s = loft([oct_ring(*q) for q in SECTIONS])
    s += cylinder([1012, 317, 0], [1040, 317, 0], 46, 48, 56)
    s += loft([oct_ring(1150, 55, 88, 209, 412, 50), oct_ring(1158, 58, 91, 206, 415, 52)])
    for k in (-1, 1):
        s += cylinder([1209, 310, 80*k], [1209, 310, 129*k], 56, 53, 56)+cylinder([1209, 310, 119*k], [1209, 310, 129*k], 58, n=56)
        for y0, y1, z1 in ((352, 372, 88), (318, 322, 92), (284, 262, 88)):
            s += hull([(x, y+d, z*k) for x, y, zz in ((1042, y0, (40, 55)), (1168, y1, (70, z1+4))) for z in zz for d in (-3.5, 3.5)])
        s += hull([(x, y, z*k) for x, y, z in ((1170, 405, 40), (1170, 405, 47), (1312, 424, 40), (1312, 424, 47), (1170, 390, 40), (1312, 400, 47))])
        s += hull([(x, y, (z+e)*k) for x, y, z in ((1160, 212, 36), (1310, 196, 42), (1310, 206, 42), (1160, 220, 36)) for e in (0, 7)])
    s += Manifold.batch_hull([cylinder(EAR-[0, 13, 0], EAR+[0, 8, 0], 14, n=32), cylinder([1032, 352, -34], [1032, 376, -30], 14, n=24)])
    s += Manifold.batch_hull([cylinder(EAR-[-8, 13, 0], EAR-[-8, 5, 0], 9, n=20), cylinder([1040, 312, -46], [1044, 330, -44], 8, n=20)])
    for k in (-1, 1):                                          # gulerul înșurubat de pe tuburi, la ASD
        s += cylinder([1209, 310, 94*k], [1209, 310, 108*k], 60, n=64)
        for a in COLLAR:
            s += cylinder([1209+60*np.cos(a), 310+60*np.sin(a), 92*k], [1209+60*np.cos(a), 310+60*np.sin(a), 109*k], 9, n=24)
    s += cylinder(FILL-[0, 0, 26], FILL, 17, n=36)             # bosajul dopului de umplere, pe flancul stâng
    s = cast(s, 3., 3.2, .12)
    s -= loft([oct_ring(x+(8 if n == 0 else 1 if n == 5 else 0), b-7, m-7, y0+7, y1-7, c-2) for n, (x, b, m, y0, y1, c) in enumerate(SECTIONS)])
    s -= cylinder([992, 317, 0], [1056, 317, 0], 36, n=48)+cylinder([1209, 310, -140], [1209, 310, 140], 45.5, n=56)
    s -= cylinder(EAR-[0, 40, 0], EAR+[0, 40, 0], 6.4, n=20)
    s -= cylinder(FILL-[0, 0, 40], FILL+[0, 0, 2], 11.5, n=32)
    heads = [bolt([1209+60*np.cos(a), 310+60*np.sin(a), 109*k], [0, 0, k], 11, 6, 10, 3, 7) for k in (-1, 1) for a in COLLAR]
    return {AXLECAST: [s], STEELDARK: heads}


def plugs():
    """569: cele două dopuri 11 din planșa 35/015, cu locaș hexagonal: golire jos și umplere pe flancul stâng."""
    drain = A(1246, 201, 0)
    out = []
    for c, n in ((drain, A(0, -1, 0)), (FILL, A(0, 0, 1))):
        out.append(cylinder(c-n*14, c, 11.4, n=32)+cylinder(c-n*.2, c+n*4, 15, n=40)-cylinder(c-n*7, c+n*5, 8.1, n=6))
    return {STEEL: out}


def outputs():
    """579: discurile mari de ieșire, negre, cu butucul lor (evo_16)."""
    bore = joined([disc((0, 0), 56, 64)])-joined([disc((60*np.cos(a), 60*np.sin(a)), 13, 28) for a in np.radians(np.arange(6)*60)])
    s = turned([(131, 40), (133, 70), (136, 72), (155, 72), (158, 70), (159, 52)], [1209, 310, 0], [0, 0, 1], 72)
    s -= bore.extrude(18).translate([1209, 310, 146])          # locașul cu șase lobi, pentru șuruburile semiaxei
    s += cylinder([1209, 310, 96], [1209, 310, 134], 36, n=48)
    return both({AXLECAST: [s]})


def lock(z):
    """Placa de siguranță 20: bandă cu două găuri, strânsă la mijloc."""
    c = joined([disc((z, LOCK[0][1]), 12.5), disc((z, LOCK[1][1]), 12.5), CrossSection.square([12, 54]).translate([z-6, LOCK[0][1]])]).offset(2, JoinType.Round, 2, 24).offset(-2, JoinType.Round, 2, 24)
    return c.extrude(2).transform([[0, 0, 1, PLATE+4], [0, 1, 0, 0], [1, 0, 0, 0]])


def fixings():
    ear = EAR
    front = {MACHINED: [cylinder(ear+[0, 8.5, 0], ear+[0, 13, 0], 11, n=28)-cylinder(ear, ear+[0, 30, 0], 6.4, n=20)],
             STEEL: [cylinder(ear-[0, 26, 0], ear+[0, 76, 0], 6, n=20), cylinder(ear-[0, 27, 0], ear-[0, 14.2, 0], 9.5, n=28), nut(ear+[0, 64, 0], ear+[0, 74, 0], 19), cylinder(ear+[0, 63, 0], ear+[0, 65, 0], 14, n=28)]}
    rear = {STEEL: [], RUST: []}
    for k in (-1, 1):
        rear[RUST].append(lock(LOCK[0][0]*k))
        for z, y in LOCK:
            rear[STEEL].append(bolt([PLATE+6, y, z*k], [1, 0, 0], 17, 10, 52, 5.8, 11))
    return {293: front, 294: rear}


def cap():
    """570: capacul din spate, octogonal, bombat, cu nervuri de răcire și patru bosaje pentru șuruburile cadrului."""
    oct_ = lambda g: shape([(-62-g, 206-g), (62+g, 206-g), (98+g, 244), (98+g, 372), (84+g, 416+g), (-84-g, 416+g), (-98-g, 372), (-98-g, 244)], 12)
    side = lambda cs, x0, x1, k=1.: cs.extrude(x1-x0, scale_top=[k, k]).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])
    centred = lambda cs: cs.translate([0, -311])
    lift = lambda s: s.translate([0, 311, 0])
    s = side(oct_(0), 1312, 1321)+lift(side(centred(oct_(-13)), 1320, 1336, .9))
    for y in range(236, 345, 18):
        s += rbox([1330, y-2.4, -62], [1345, y+2.4, 62], 2, 2)
    for k in (-1, 1):
        for z, y in LOCK:
            s += cylinder([1318, y, z*k], [PLATE-.5, y, z*k], 15, 13, 32)
    s += cylinder([1318, 300, 0], [1349, 300, 0], 15, n=32)-cylinder([1346, 300, 0], [1352, 300, 0], 8, n=6)
    ring = [(0, 212), (-52, 212), (52, 212), (90, 256), (-90, 256), (90, 316), (-90, 316), (90, 366), (-90, 366), (0, 410)]
    heads = [bolt([1321, y, z], [1, 0, 0], 13, 7, 20, 4, 9) for z, y in ring]
    return {570: {AXLECAST: [s]}, 571: {STEEL: heads}}


DARK = {3: AXLECAST, 182: AXLECAST}


def patch(atlas):
    """Flanșa cardanului urmează nasul mai lung, iar tubul cardanic din spate se scurtează cu aceeași măsură. Aerisitorul 167 stă în spate, sus."""
    def move(i, f):
        for k, p in enumerate(atlas.parts(i)):
            v, n, t, color, uv = atlas.data_of(p)
            atlas.parts(i)[k] = atlas.primitive(p['material'], f(v), n, t, color, uv)
    for i in (28, 29, 30, 573, 574, 575):
        move(i, lambda v: v-np.c_[NOSE*(1-ease(1060, 1112, v[:, 0])), np.zeros((len(v), 2))])
    move(27, lambda v: v-np.c_[NOSE*ease(450, 850, v[:, 0]), np.zeros((len(v), 2))])
    move(572, lambda v: v+[108, 9, 30])


RECOLOR = {942: DARK, 949: DARK, 943: {3: STEELDARK}, 950: {3: STEELDARK}, 945: {3: RUSTPIPE, 182: AXLECAST}, 952: {3: RUSTPIPE, 182: AXLECAST}, 573: {3: AXLECAST}}


def parts():
    return {292: {BLK: [half(frame_half())]}, **mounts(), **fixings(), **cap(), 568: housing(), 569: plugs(), 579: outputs()}
