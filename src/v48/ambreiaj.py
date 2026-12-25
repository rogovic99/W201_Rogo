"""Volanta, discul, placa de presiune și electromotorul, plus locașul electromotorului din clopotul cutiei. EPC 25/015 și 54/030.

Clopotul 717.412 fotografiat din față (classicmercedesparts.co.uk 43032) are locașul electromotorului pe stânga mașinii, aproape la nivelul
arborelui cotit. În V8 electromotorul stătea cu 97 mm mai jos și la 210 mm de arbore, deci pinionul nu ajungea la coroană. Acum pinionul
și coroana sunt la distanța de angrenare, iar solenoidul stă deasupra, ca pe 42928. Cotele sunt estimate din fotografii.
"""
from kit import *
from conducte import BLACKPL

SHAFT = A(0, 398.6, 0)                                      # axa cutiei de viteze la gura clopotului
TILT = np.radians(2.8)                                     # cutia coboară spre spate, ca arborele primar 528
MOUTH = A(-1202, 398.6, 0)
TURN = np.array([[np.cos(TILT), np.sin(TILT), 0], [-np.sin(TILT), np.cos(TILT), 0], [0, 0, 1]])
C = A(0, 396., 175.6)                                      # axa electromotorului
S = A(0, 451., 204.6)                                      # axa solenoidului
EAR = ((-7, 62), (7, -62))                               # urechile, Z și Y față de axă
TEETH = 134


def lean(q):
    """Trece un corp sau un punct din reperul cutiei în cel al mașinii."""
    if isinstance(q, Manifold):
        return q.transform(np.c_[TURN, MOUTH-TURN@MOUTH])
    if isinstance(q, tuple) and len(q) == 3 and np.ndim(q[0]) == 2:
        return ((q[0]-MOUTH)@TURN.T+MOUTH, q[1]@TURN.T, q[2])
    return TURN@(np.asarray(q, float)-MOUTH)+MOUTH


def across(cs, x0, x1, c=(0, 0, 0)):
    """Contur (Z, Y) extrudat de-a lungul axei X."""
    return cs.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, c[1]], [1, 0, 0, c[2]]])


def rod(x0, x1, r, c=C, r1=None, n=48):
    return cylinder([x0, c[1], c[2]], [x1, c[1], c[2]], r, r if r1 is None else r1, n)


def round_(profile, c, n=96):
    if profile[0][1] == 0 or profile[-1][1] == 0:
        return turned(profile, [0, c[1], c[2]], [1, 0, 0], n)
    t = np.linspace(0, 2*np.pi, n, endpoint=False)         # inel: profilul se închide pe el însuși
    rings = [np.array([(x, c[1]+r*np.cos(q), c[2]+r*np.sin(q)) for x, r in profile]) for q in t]
    s = loft(rings, closed=True)
    return s if s.volume() > 0 else loft(rings[::-1], closed=True)


def polar(r, q):
    return r*np.sin(q), r*np.cos(q)                         # Z, Y


def spur(tip, root, teeth):
    p = []
    for k in range(teeth):
        q = 2*np.pi*k/teeth
        w = 2*np.pi/teeth
        for r, d in ((root, -.33), (tip, -.14), (tip, .14), (root, .33)):
            p.append(polar(r, q+d*w))
    return area(np.array(p))


def flywheel():
    s = round_([(-1202, 17), (-1202, 58), (-1196, 62), (-1196, 92), (-1200, 96), (-1200, 141), (-1188, 141), (-1188, 150), (-1157, 150), (-1157, 141), (-1161, 139),
                (-1161, 121), (-1170, 119), (-1170, 70), (-1178, 66), (-1178, 60), (-1184, 56), (-1184, 17)], SHAFT, 144)
    heads = []
    for k in range(8):
        z, y = polar(37, 2*np.pi*k/8+.2)
        s -= rod(-1210, -1180, 5.6, SHAFT+[0, y, z], n=20)
        heads.append(bolt([-1184, SHAFT[1]+y, z], [1, 0, 0], 16, 6, 0, 0, 0))
    for k in range(6):
        z, y = polar(123, 2*np.pi*k/6+.26)
        s -= rod(-1175, -1150, 4, SHAFT+[0, y, z], n=16)
    ring = across(spur(158.4, 153.4, TEETH)-disc((0, 0), 141, 96), -1199.6, -1189, SHAFT)
    return {8: {3: [s], RUST: [round_([(-1171, 72), (-1169.6, 74), (-1169.6, 116), (-1171, 118)], SHAFT)], 10: [ring], STEEL: heads}}


def friction():
    lining = []
    for x in (-1169.4, -1164.4):
        s = round_([(x, 75), (x, 114), (x+3.4, 114), (x+3.4, 75)], SHAFT)
        for k in range(20):
            z, y = polar(1, 2*np.pi*k/20)
            face = x if x < -1168 else x+3.4
            s -= Manifold.batch_hull([rod(face-.7, face+.7, .9, SHAFT+[0, y*r, z*r], n=8) for r in (70, 118)])
        lining.append(s)
    wave = round_([(-1166, 60), (-1166, 112), (-1164.4, 112), (-1164.4, 60)], SHAFT)
    hub = round_([(-1168, 40), (-1168, 66), (-1166, 66), (-1166, 40)], SHAFT)+round_([(-1162, 36), (-1162, 66), (-1160, 66), (-1160, 36)], SHAFT)
    core = across(disc((0, 0), 19, 40)-spur(15.2, 13, 10), -1172, -1150, SHAFT)+round_([(-1166, 18), (-1166, 60), (-1162, 60), (-1162, 18)], SHAFT)
    springs = []
    for k in range(6):
        q = 2*np.pi*k/6
        z, y = polar(50, q)
        t = A(0, -np.sin(q), np.cos(q))
        m = A(-1164, SHAFT[1]+y, z)
        window = Manifold.batch_hull([cylinder(m-t*13, m+t*13, 7.2, n=16)])
        hub, core = hub-window, core-window
        springs.append(coil(m-t*12, m+t*12, 5.6, 1.6, 5, 10, 8))
    rivets = [rod(-1169, -1159, 3, SHAFT+[0, *polar(62.5, 2*np.pi*k/9)[::-1]], n=12) for k in range(9)]
    return {9: {71: lining, 3: [wave, hub, core], 10: springs, 17: rivets}}


def pressure():
    cover = round_([(-1156, 121), (-1156, 117), (-1139, 113.5), (-1132, 107), (-1130, 98), (-1130.6, 76), (-1129, 66), (-1131, 55), (-1133.4, 55), (-1131.6, 66), (-1133.2, 76),
                    (-1132.6, 97), (-1134.6, 105), (-1141, 111), (-1158.4, 115), (-1158.4, 121)], SHAFT, 144)
    pads, rivets, bolts = [], [], []
    wedge = lambda q, w, r: area(np.array([(0, 0), *[polar(r, q+t*w) for t in (-1, -.5, 0, .5, 1)]]))
    for k in range(6):
        q = 2*np.pi*k/6+.26
        ring = disc((0, 0), 130, 120)-disc((0, 0), 114, 96)
        pad = across(ring ^ wedge(q, .27, 160), -1161, -1158.6, SHAFT)
        ramps = []
        for g in (-1, 1):
            a, b = across(ring ^ wedge(q+g*.262, .012, 160), -1161, -1158.6, SHAFT), across((disc((0, 0), 126, 120)-disc((0, 0), 114, 96)) ^ wedge(q+g*.32, .012, 160), -1158.4, -1156, SHAFT)
            ramps.append(Manifold.batch_hull([a, b]))
        high = across((disc((0, 0), 126, 120)-disc((0, 0), 114, 96)) ^ wedge(q+np.pi/6, .21, 160), -1158.4, -1156, SHAFT)
        for d in (-.15, .15):
            z, y = polar(123, q+d)
            pad -= rod(-1170, -1150, 4, SHAFT+[0, y, z], n=20)
        z, y = polar(123, q)
        bolts.append(bolt([-1158.6, SHAFT[1]+y, z], [1, 0, 0], 13, 5.5, 0, 0, 7.6))
        pads += [pad, high, *ramps]
        z, y = polar(118, q+np.pi/6)
        cover -= rbox([-1152, SHAFT[1]+y-7, z-7], [-1143, SHAFT[1]+y+7, z+7], 3, 0)
    for k in range(9):
        z, y = polar(84, 2*np.pi*k/9)
        rivets.append(rod(-1134, -1128, 3.6, SHAFT+[0, y, z], n=16))
    fingers = []
    for k in range(18):
        q = 2*np.pi*k/18
        f = []
        for r, x, w in ((70, -1137, 10.4), (53, -1135, 7.6), (20, -1129.4, 2.6)):
            z, y = polar(r, q)
            t = A(0, -np.sin(q), np.cos(q))
            f += [A(x+e, SHAFT[1]+y, z)+t*g*w for e in (0, 2.2) for g in (-1, 1)]
        fingers.append(hull(f))
    plate = round_([(-1161, 76), (-1161, 114), (-1150, 114), (-1144, 96), (-1144, 82), (-1150, 76)], SHAFT)
    return {10: {3: [cover+union(pads)], 28: [plate], 10: fingers, 17: rivets, STEEL: bolts}}


FLANGE = -1219.


def starter():
    outer = round_([(FLANGE-1, 0), (FLANGE-1, 41), (-1208, 40), (-1190, 35), (-1168, 26), (-1154, 18), (-1150, 14), (-1146, 13), (-1146, 0)], C, 72)
    ribs = []
    for q in np.radians([20, 60, 100, 140, 180]):            # nervurile dintre flanșă și bot, în afara ferestrei
        z, y = polar(1, q)
        o = lambda x, r: A(x, C[1]+y*r, C[2]+z*r)
        t = A(0, -z, y)*1.8
        ribs.append(hull([p+g for p in (o(FLANGE, 38), o(FLANGE, 45), o(-1192, 36), o(-1192, 32)) for g in (-t, t)]))
    window = shape([(-1213, -32), (-1184, -32), (-1164, -12), (-1164, 12), (-1184, 32), (-1213, 32)], 4)
    cut = window.extrude(60).translate([0, C[1], C[2]-68])
    nose = outer+union(ribs)-round_([(FLANGE-20, 0), (FLANGE-20, 34), (-1208, 34), (-1190, 29), (-1168, 20), (-1160, 12), (-1160, 0)], C, 60)-cut
    plate = joined([disc((0, 0), 45, 72), *[CrossSection.batch_hull([disc((0, 0), 26, 40), disc(e, 12, 32)]) for e in EAR]])
    flange = across(plate, FLANGE-8, FLANGE, C)-rod(FLANGE-20, FLANGE+2, 33)
    for e in EAR:
        flange -= rod(FLANGE-20, FLANGE+5, 5.4, C+[0, e[1], e[0]], n=24)
    barrel = rod(-1283, FLANGE-7, 38.4, n=72)-rod(-1290, FLANGE, 33)
    barrel -= rbox([-1262, C[1]-6, C[2]-50], [-1240, C[1]+6, C[2]-20], 2, 2)
    neck = Manifold.batch_hull([rod(-1288, -1240, 24.5, S), rod(-1286, -1236, 30, C)])-rod(-1300, FLANGE, 37)
    neck += rod(-1240, FLANGE-7, 15, S-[0, 2, 0], n=36)+rod(-1290, -1284, 27.5, S)
    for e in ((-22, 17), (22, 17), (0, -27)):                # prinderile solenoidului
        neck += rod(-1290, -1262, 6, S+[0, e[1], e[0]], n=20)
    body = rod(-1419, -1283, 37.2, n=80)
    for q, x in ((.4, -1300), (1.6, -1300), (2.6, -1360)):
        z, y = polar(37, q)
        body -= rbox([x-2, C[1]+y-4, C[2]+z-4], [x+2, C[1]+y+4, C[2]+z+4], .6, 0)
    seam = rod(-1284, -1282, 37.8, n=80)+rod(-1420, -1418, 37.8, n=80)
    end = round_([(-1419, 0), (-1419, 36.8), (-1425, 36), (-1427, 33), (-1427, 0)], C, 72)+rod(-1437, -1426, 11, r1=12)
    for k in range(6):                                       # steaua de nervuri de pe capac
        z0, y0 = polar(33, np.pi*k/3)
        z1, y1 = polar(33, np.pi*k/3+1.9)
        end += hull([A(x, C[1]+y+d, C[2]+z+d) for x in (-1429.4, -1426) for y, z in ((y0, z0), (y1, z1)) for d in (-1, 1)])
    screws = [bolt([-1427, C[1]+y, C[2]+z], [-1, 0, 0], 8, 5, 0, 0, 6) for z, y in (polar(27, .5), polar(27, .5+np.pi))]
    shaft = [rod(-1230, -1152, 6, n=24), rod(-1168, -1163, 9, n=24), round_([(-1232, 0), (-1232, 25), (-1218, 27), (-1217, 14), (-1217, 0)], C, 48)]
    pinion = [across(spur(19, 14.2, 10), -1217, -1201, C), rod(-1201, -1199, 14)]
    sole = rod(-1371, -1290, 26, S, n=72)+rod(-1372.5, -1368, 26.8, S, n=72)
    cap = rod(-1386, -1371, 25, S, 25.6, 64)+rbox([-1392, S[1]-3, S[2]-20], [-1380, S[1]+3, S[2]+20], 1, 0)+rod(-1392, -1384, 9, S+[0, 9, 9], n=28)
    strap = pipe([(-1388, 445, 190), (-1408, 443, 192), (-1421, 437, 188), (-1420, 426, 182)], 4.2, n=16, step=4, radius=9)
    main = A(0, 9, 9)
    out = {613: {0: [nose, flange, barrel, neck], 18: [body, seam], BLK: [end, strap], STEEL: screws}, 614: {STEEL: [*shaft, *pinion]},
           615: {17: [sole], BLACKPL: [cap], STEEL: [bolt([-1283+17, S[1]+y, S[2]+z], [1, 0, 0], 8, 4, 0, 0, 0) for z, y in ((-22, 17), (22, 17), (0, -27))]},
           616: {STEEL: [rod(-1408, -1390, 4, S+main, n=20), nut(A(-1398, *(S+main)[1:]), A(-1392, *(S+main)[1:]), 13)]},
           617: {STEEL: [rod(-1402, -1384, 2.5, S+[0, -12, 11], n=16), nut(A(-1396, S[1]-12, S[2]+11), A(-1392, S[1]-12, S[2]+11), 8)], RUBBER: [rbox([-1397, S[1]-7, S[2]+16.5], [-1386, S[1]+.5, S[2]+24], 2, 0)]}}
    return out


def parts():
    out = {**flywheel(), **friction(), **pressure(), **starter()}
    return {i: {m: [lean(q) for q in items] for m, items in g.items()} for i, g in out.items()}


FRONT = -1209.25                                           # fața clopotului, în reperul cutiei


def rear_sheet(atlas):
    """Tabla dintre bloc și clopot: conturul flanșei, cu trecere pentru arborele cotit, baie și electromotor."""
    from forms import mesh
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(516)])
    v = (v-MOUTH)@TURN+MOUTH
    v = v[:, [2, 1]]
    ring = [v[np.hypot(*(v-g).T) < 14] for g in (A(174.6*np.sin(q), SHAFT[1]+174.6*np.cos(q)) for q in np.linspace(0, 2*np.pi, 13)[:-1]+np.pi/12)]
    bolts = [(g.min(0)+g.max(0))/2 for g in ring if len(g)]  # mijlocul fiecărui șurub al clopotului
    outer = joined([disc((0, SHAFT[1]), 179.8, 120), *[disc(b, 12, 32) for b in bolts]])
    hole = disc((0, SHAFT[1]), 64, 72)
    for ids in ((793,), (794, 1271)):                        # ce iese din bloc și din baie prin planul tablei
        cut = []
        for i in ids:
            for p in atlas.parts(i):
                v, _, f, _, _ = atlas.data_of(p)
                t = ((v-MOUTH)@TURN+MOUTH)[f]
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    d, e = t[:, a, 0]-FRONT+2.4, t[:, b, 0]-FRONT+2.4
                    k = (d < 0) != (e < 0)
                    cut.append((t[k, a]+(t[k, b]-t[k, a])*(d[k]/(d[k]-e[k]))[:, None])[:, [2, 1]])
        cut = np.vstack(cut)
        cut = cut[np.hypot(cut[:, 0], cut[:, 1]-SHAFT[1]) < 186]
        hole += CrossSection.batch_hull([disc(q, 3, 10) for q in cut])
    nose = joined([disc((C[2], C[1]), 50, 72), *[CrossSection.batch_hull([disc((C[2]+e[0], C[1]+e[1]), 14, 24), disc((C[2]+e[0]*.4, C[1]+e[1]*.4), 22, 32)]) for e in EAR]])
    sheet = across(outer-hole-nose, FRONT-2, FRONT)
    for b in bolts:
        sheet -= rod(FRONT-9, FRONT+9, 5.8, [0, b[1], b[0]], n=24)
    assert len(sheet.decompose()) == 1
    atlas.parts(828)[:] = [atlas.primitive(atlas.parts(828)[0]['material'], *mesh(lean(sheet), 34))]


def patch(atlas):
    from forms import mesh
    # locașul electromotorului în clopot: cupolă cu două urechi, deschisă spre volantă
    p, *rest = atlas.parts(515)
    v, n, f, color, uv = atlas.data_of(p)
    u, back = np.unique(v.round(3), axis=0, return_inverse=True)
    g = back.ravel()[f]
    g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    bell = Manifold(Mesh(u.astype('f4'), g.astype('u4')))
    dome = round_([(FLANGE+.6, 0), (FLANGE+.6, 48), (-1190, 47), (-1160, 38), (-1140, 24), (-1128, 0)], C, 64)
    lugs = [Manifold.batch_hull([rod(FLANGE+.6, -1196, 12, C+[0, e[1], e[0]]), rod(FLANGE+.6, -1190, 20, C+[0, e[1]*.4, e[0]*.4])]) for e in EAR]
    shell = dome+union(lugs)-round_([(-1240, 0), (-1240, 164), (-1190, 162), (-1150, 156), (-1120, 148), (-1120, 0)], SHAFT, 96)
    room = round_([(-1240, 0), (-1240, 43), (-1190, 42), (-1162, 33), (-1144, 19), (-1136, 0)], C, 64)
    bell = bell+lean(shell)-lean(room)
    for e in EAR:
        bell -= lean(rod(-1240, -1180, 5, C+[0, e[1], e[0]], n=20))
    assert len(bell.decompose()) == 1
    atlas.parts(515)[:] = [atlas.primitive(p['material'], *mesh(bell, 34)), *rest]
    rear_sheet(atlas)
    # șurubul clopotului care cădea în locaș trece pe urechea de sus; pe cea de jos vine perechea lui
    p = atlas.parts(516)[0]
    v, n, f, color, uv = atlas.data_of(p)
    hit = (np.abs(v[:, 1]-443) < 14) & (v[:, 2] > 150)
    spots = [np.array([(C[1]+e[1]-MOUTH[1]-(443.2-MOUTH[1]))*np.tan(TILT), C[1]+e[1]-443.2, C[2]+e[0]-168.1]) for e in EAR]
    w, k = v[hit], np.cumsum(hit)-1
    g = k[f[hit[f].all(1)]]
    v = v.copy()
    v[hit] = w+spots[0]
    same = lambda q: None if q is None else np.vstack([q, q[hit]])
    atlas.parts(516)[0] = atlas.primitive(p['material'], np.vstack([v, w+spots[1]]), np.vstack([n, n[hit]]), np.vstack([f, g+len(v)]), same(color), same(uv))
    # cablajul: aceleași capete la senzori, ocolind electromotorul; firele groase ajung la bornele noi
    big, small = lean(A(-1398, S[1]+9.4, S[2]+9.4)), lean(A(-1399, S[1]-12, S[2]+11))
    p = atlas.parts(287)[0]                                     # ramificația trece pe deasupra solenoidului
    v, n, f, color, uv = atlas.data_of(p)
    atlas.parts(287)[0] = atlas.primitive(p['material'], v+np.c_[0*v[:, 0], 26*ease(-1262, -1340, v[:, 0]), 0*v[:, 0]], n, f, color, uv)
    hub = A(-1361, 496, 217)
    wires = [pipe(q, r, n=12, step=4, radius=12) for r, q in (
        (3.4, [hub, (-1376, 498, 218), big+[-3, 3, 18], big]),
        (2.2, [hub, (-1398, 492, 226), small+[-10, 12, 8], small]),
        (2.4, [hub, (-1410, 502, 224), (-1424, 470, 222), (-1420, 390, 224), (-1386, 322, 206), (-1370, 300, 176)]),
        (2.4, [hub, (-1405, 510, 214), (-1428, 484, 190), (-1436, 462, 150), (-1392, 453, 138), (-1360, 447, 141)]))]
    atlas.parts(287)[1] = atlas.primitive(atlas.parts(287)[1]['material'], *mesh(union(wires)))
