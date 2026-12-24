"""Tabla interioară a ușilor, citită din fotografii ale ușilor fără panou, făcute aproape din față.

Față: 42971 și 38749. Spate: 42972. Fotografia a fost îndreptată pe reperele modelului (balamale, broască, belt, marginea de jos),
iar punctele de mai jos sunt pixeli din imaginea îndreptată. Abaterea reperelor este de 13–47 mm în față și mai mică în spate.
Latura oblică a golului mare din față este mutată cu 30 mm, ca motorul macaralei să treacă prin el.
Adâncimea nervurilor și a adânciturilor este estimată.
"""
import numpy as np
from manifold3d import Mesh
from scipy.spatial import Delaunay, cKDTree
from shop import *

SCALE = {True: (230., 1190/1500), False: (1160., 970/1500)}


def at(front, points):
    """Pixeli din imaginea îndreptată → X, Y în mașină."""
    x0, k = SCALE[front]
    q = np.atleast_2d(np.asarray(points, float))
    return np.c_[x0-q[:, 0]*k, 1000-q[:, 1]*k]


# Goluri: contur și raza colțurilor, în milimetri.
SEAT = 755.8                                               # fața dinspre habitaclu a tablei sub suporții macaralei

OPEN = {
    True: [([(258, 353), (446, 357), (444, 460), (303, 490)], 9), ([(664, 361), (747, 361), (745, 388), (664, 402)], 7),
           ([(208, 662), (660, 553), (706, 560), (882, 762), (866, 803), (238, 774)], 12), ([(1022, 390), (1070, 392), (1073, 428), (1010, 436)], 6),
           ([(112, 312), (140, 296), (171, 298), (171, 312), (148, 331), (128, 327)], 3)],
    False: [([(285, 455), (320, 411), (402, 417), (402, 536), (338, 537)], 8), ([(460, 409), (704, 428), (704, 572), (460, 568)], 10),
            ([(790, 484), (806, 457), (1032, 474), (1069, 530), (1064, 594), (952, 593)], 12),
            ([(590, 742), (594, 698), (618, 682), (1052, 704), (1080, 930), (1066, 950), (930, 945), (915, 960), (664, 942)], 12),
            ([(1132, 559), (1181, 559), (1181, 635), (1132, 634), (1114, 600)], 4), ([(168, 278), (232, 272), (252, 290), (247, 314), (190, 318), (170, 300)], 8)]}
# Găuri mici și fante: contur ascuțit.
SMALL = {
    True: [[(956, 373), (992, 379), (987, 392), (954, 386)], [(946, 399), (982, 407), (975, 430), (942, 420)], [(778, 369), (827, 368), (824, 378), (780, 382)],
           [(812, 249), (830, 249), (830, 265), (812, 265)], [(867, 267), (885, 267), (883, 297), (865, 297)], [(806, 301), (824, 301), (824, 316), (806, 316)], [(698, 266), (714, 266), (714, 292), (698, 292)],
           [(932, 262), (954, 262), (954, 292), (932, 292)], [(1148, 207), (1174, 207), (1174, 217), (1148, 217)], [(155, 616), (184, 616), (184, 624), (155, 624)], [(980, 869), (1030, 870), (1030, 880), (980, 879)], [(1164, 717), (1190, 717), (1190, 725), (1164, 725)],
           [(247, 813), (290, 818), (285, 825), (245, 823)], [(562, 828), (606, 832), (603, 843), (560, 840)], [(782, 854), (830, 856), (830, 865), (780, 863)],
           [(1064, 522), (1072, 524), (1067, 543), (1058, 540)], [(938, 428), (946, 420), (955, 436), (944, 438)]],
    False: [[(1227, 440), (1262, 442), (1276, 490), (1235, 495)], [(1066, 310), (1087, 310), (1087, 329), (1066, 329)], [(1128, 338), (1149, 338), (1149, 369), (1128, 369)], [(1065, 372), (1087, 372), (1087, 389), (1065, 389)],
            [(1352, 664), (1382, 668), (1382, 706), (1362, 703)], [(1108, 854), (1128, 854), (1128, 864), (1108, 864)], [(1225, 955), (1238, 955), (1238, 976), (1225, 976)],
            [(1266, 677), (1282, 677), (1282, 686), (1266, 686)], [(1300, 675), (1316, 675), (1316, 684), (1300, 684)]]}
# Locașurile clemelor panoului (boltite) și gurile de scurgere în semilună: x0, x1, y0, y1.
ARCH = {True: [(154, 183, 559, 602), (1259, 1290, 316, 361), (1242, 1282, 503, 553), (1216, 1255, 795, 845), (543, 597, 497, 511), (1165, 1190, 690, 708)],
        False: [(503, 531, 692, 741), (1348, 1387, 543, 601), (1351, 1391, 790, 847), (803, 862, 573, 613), (1236, 1308, 1036, 1065), (708, 780, 998, 1018)]}
ROUND = {
    True: [(905, 486, 26), (1196, 250, 20), (98, 282, 13), (171, 357, 12), (209, 427, 12), (169, 480, 12), (1180, 314, 8), (1176, 377, 8), (190, 232, 9), (1094, 545, 13), (1116, 786, 13), (1145, 757, 8), (1139, 820, 7),
           (1257, 608, 6), (1254, 660, 6), (739, 452, 5), (924, 527, 5), (742, 544, 5), (1087, 617, 7), (147, 394, 6), (603, 555, 4), (532, 571, 4), (500, 578, 3),
           (281, 630, 4), (260, 636, 4), (768, 670, 4), (770, 806, 4), (533, 286, 4), (361, 286, 4), (915, 357, 4), (922, 286, 4), (766, 310, 5), (732, 280, 4), (197, 742, 5), (1052, 856, 4), (149, 273, 4), (381, 304, 7),
           (330, 225, 6), (460, 226, 6), (1041, 262, 3)],
    False: [(229, 429, 13), (208, 365, 5), (1313, 940, 17), (1207, 742, 9), (1208, 806, 9), (1122, 1050, 8), (1361, 1058, 9), (1101, 758, 5), (1146, 540, 5), (1151, 653, 5), (1346, 413, 5), (1354, 884, 5), (1121, 975, 5),
            (564, 633, 7), (565, 342, 5), (982, 343, 6), (1205, 380, 6), (1110, 879, 6), (956, 1028, 8), (642, 259, 6), (787, 265, 6), (655, 351, 7), (775, 354, 7), (443, 326, 7), (845, 385, 7), (1326, 666, 4), (1346, 697, 4), (1291, 680, 4)]}
BARS = {True: [(222, 261, 248, 259, 13), (758, 535, 782, 527, 3), (127, 456, 136, 463, 5), (202, 456, 211, 463, 5), (202, 489, 211, 496, 5)], False: [(1232, 604, 1248, 605, 6), (1340, 642, 1354, 644, 6)]}
# Relief: linii (nervuri spre habitaclu) și câmpuri (adâncituri spre stradă). Raza în pixeli, înălțimea în milimetri; plus = spre habitaclu.
RIDGE = {
    True: [([(228, 540), (330, 522), (560, 462), (760, 402), (905, 366), (1155, 344)], 13, 4), ([(180, 318), (600, 318), (780, 330), (900, 348)], 7, 3.2), ([(180, 318), (235, 400), (262, 492), (215, 520), (165, 525)], 6, 2.6),
           ([(205, 640), (258, 592), (440, 556), (632, 536)], 8, 3.4), ([(652, 498), (788, 640), (884, 716), (1010, 728), (1192, 738), (1200, 836), (1100, 846), (870, 838)], 8, 3.4),
           ([(200, 640), (196, 760), (232, 796), (420, 800), (470, 812), (560, 800), (846, 820), (892, 800), (892, 730)], 8, 3),
           ([(690, 497), (900, 510), (985, 486), (1005, 468)], 6, 2.6), ([(650, 492), (800, 474), (1000, 452), (1160, 412), (1225, 408), (1236, 300)], 8, 3.4), ([(638, 486), (720, 440), (880, 392), (930, 404)], 7, 3),
           ([(858, 678), (876, 692), (985, 694), (1118, 462)], 7, 3), ([(850, 676), (1035, 486), (1085, 480)], 7, 3), ([(1015, 655), (1105, 690), (1240, 642)], 6, 3), ([(890, 771), (1108, 771)], 6, 2.6), ([(888, 806), (1108, 812)], 6, 2.6),
           ([(820, 530), (888, 530), (888, 565), (826, 565), (820, 530)], 4, 2), ([(1120, 498), (1262, 482)], 8, 3), ([(200, 812), (330, 846), (700, 862), (1090, 890), (1220, 872)], 9, 2.6), ([(300, 556), (300, 600)], 4, 1.8)],
    False: [([(165, 372), (258, 366), (420, 392), (700, 402), (1085, 436), (1180, 470), (1372, 470)], 9, 3.4), ([(430, 396), (432, 560), (472, 603), (680, 604), (832, 552), (950, 612), (1100, 606), (1118, 455)], 8, 3.4),
            ([(752, 420), (757, 500), (820, 540)], 6, 2.4), ([(468, 627), (812, 645)], 7, -2.6), ([(640, 950), (575, 740), (585, 688), (614, 660), (1050, 684), (1078, 716)], 8, 3.2), ([(1112, 612), (1096, 730), (1165, 740), (1212, 706), (1366, 712)], 8, 3.2),
            ([(1112, 830), (1150, 900), (1230, 966), (1352, 1052)], 9, 3), ([(1118, 900), (1124, 1044)], 8, 2.6), ([(1212, 802), (1312, 806)], 7, 2.6), ([(1192, 500), (1216, 650), (1232, 664), (1312, 668), (1326, 634), (1370, 634)], 5, 2.6),
            ([(260, 400), (262, 455)], 6, 2.4), ([(645, 975), (690, 980)], 6, 2), ([(815, 998), (930, 1000)], 7, 2.4)]}
FIELD = {
    True: [([(700, 456), (900, 400), (936, 412), (928, 446), (720, 478)], 5, -3.4), ([(890, 250), (1080, 250), (1080, 318), (905, 322)], 6, -2), ([(1160, 525), (1250, 515), (1250, 590), (1165, 592)], 5, -1.6),
           ([(878, 678), (948, 684), (1072, 482), (1046, 488)], 4, -2.6), ([(690, 505), (840, 660), (1010, 470), (900, 520)], 8, -2.4), ([(880, 745), (1185, 748), (1185, 830), (880, 830)], 6, -2.4)],
    False: [([(255, 318), (520, 322), (536, 380), (285, 372)], 6, -2.4), ([(600, 330), (925, 336), (925, 395), (610, 386)], 6, -2.4), ([(1040, 295), (1205, 290), (1205, 400), (940, 398), (1030, 340)], 6, -2), ([(1255, 305), (1340, 300), (1340, 380), (1300, 385)], 6, -2.4),
            ([(945, 962), (1050, 965), (1050, 1035), (975, 1035)], 6, -3.4), ([(1125, 500), (1190, 505), (1200, 700), (1120, 700)], 6, -2.4)]}
# Adâncituri rotunde în jurul găurilor filetate: x, y, raza, adâncimea.
DIMPLE = {True: [(656, 474, 15, -4), (739, 452, 14, -3), (924, 527, 17, -5), (1087, 617, 44, -7), (147, 394, 15, -4), (131, 460, 14, -3), (206, 459, 14, -3), (206, 492, 14, -3), (381, 304, 18, -3)],
          False: [(1240, 605, 17, -3), (1347, 643, 17, -3), (1110, 868, 24, -3)]}


def cuts(front):
    """(conturul golurilor mari, conturul găurilor mici)."""
    k = SCALE[front][1]
    big = joined([shape(at(front, p), r) for p, r in OPEN[front]])
    small = [shape(at(front, p), 1) for p in SMALL[front]]+[disc(at(front, p[:2])[0], p[2]*k, 24) for p in ROUND[front]]
    small += [bar(*at(front, [p[:2], p[2:4]]), p[4]*k) for p in BARS[front]]
    for x0, x1, y0, y1 in ARCH[front]:
        a, b = at(front, [(x0, y0), (x1, y1)])
        r = abs(a[0]-b[0])/2
        h = min(r, abs(a[1]-b[1])*.8)
        t = np.linspace(0, np.pi, 13)
        small.append(shape([((a[0]+b[0])/2+r*np.cos(q), a[1]-h+h*np.sin(q)) for q in t]+[(b[0], b[1]), (a[0], b[1])], 1.5))
    return big, joined(small)


def rings(c):
    return [np.asarray(p, float) for p in c.to_polygons()]


def resample(p, step, closed=True):
    q = np.roll(p, -1, 0) if closed else p[1:]
    out = []
    for a, b in zip(p, q):
        n = max(1, int(np.ceil(np.linalg.norm(b-a)/step)))
        out.append(a+(b-a)*np.arange(n)[:, None]/n)
    return np.vstack(out)


def signed(c, x):
    """Distanța până la contur, pozitivă înăuntru."""
    d, inside = np.full(len(x), 1e9), np.zeros(len(x), bool)
    for p in rings(c):
        for a, b in zip(p, np.roll(p, -1, 0)):
            u = b-a
            t = np.clip((x-a)@u/max(u@u, 1e-12), 0, 1)
            d = np.minimum(d, np.linalg.norm(x-a-t[:, None]*u, axis=1))
            cross = (a[1] > x[:, 1]) != (b[1] > x[:, 1])
            if cross.any():
                inside ^= cross & (x[:, 0] < a[0]+(x[:, 1]-a[1])/(b[1]-a[1] if b[1] != a[1] else 1)*u[0])
    return np.where(inside, d, -d)


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def plate(front, outline, bolts, level, skin, thick=1.2):
    """Solidul tablei: triangulare pe liniile reliefului, apoi grosime. `level`: (punct, rază, adâncime) pentru locurile unde tabla trebuie să fie plană; fără adâncime, tabla vine la SEAT."""
    big, small = cuts(front)
    keep = joined([disc(p, r+3, 32) for p, r, _ in level])
    region = outline-((big+small)-keep)-joined([disc(b, 3.6, 20) for b in bolts])
    region = max(region.decompose(), key=lambda c: c.area())
    k = SCALE[front][1]
    relief = [(trail(at(front, p), r*k), h, 5.) for p, r, h in RIDGE[front]]+[(shape(at(front, p), r), h, 6.) for p, r, h in FIELD[front]]
    relief += [(disc(at(front, p[:2])[0], p[2]*k, 32), p[3], min(8., p[2]*k*.8)) for p in DIMPLE[front]]
    relief.append(((big-keep).offset(4.5, JoinType.Round, 2, 24), -3.6, 4.))          # marginile golurilor mari sunt răsfrânte spre stradă

    def finish(h, x):
        h = np.clip(h, -8, 4)*ease(signed(outline, x)/14)                       # marginea rămâne pe linia cantului
        h = np.where(h > 0, h*(1-.8*ease((x[:, 1]-745)/35)), h)                   # sub belt panoul este mai aproape de tablă
        for p, r, z in level:
            m = 1-ease((np.linalg.norm(x-p, axis=1)-r)/5)
            h = h*(1-m)+(-z if z is not None else skin(x[:, 0], x[:, 1], front)-SEAT)*m
        return skin(x[:, 0], x[:, 1], front)-h
    return pressed(region, relief, finish, [(p, q) for p, r, _ in level for q in (r, r+5)], thick)


def pressed(region, relief, finish, circles=(), thick=1.2):
    """Tablă ambutisată: `relief` = (contur, înălțime, lățimea flancului); `finish` întoarce cota din înălțime și punct."""
    edge = np.vstack([resample(p, 7) for p in rings(region)])
    pts = [edge]
    for c, h, w in relief:
        for o in (-w/2, 0, w/2):
            for p in rings(c.offset(o, JoinType.Round, 2, 16)):
                pts.append(resample(p, 7))
    pts += [disc(p, r, 20).to_polygons()[0] for p, r in circles]
    lo, hi = edge.min(0), edge.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0]+8, hi[0], 15), np.arange(lo[1]+8, hi[1], 15)), -1).reshape(-1, 2)
    g[::2, 1] += .9; g[1::3, 0] += .7                                             # fără patru puncte pe același cerc
    inner = np.vstack(pts[1:]+[g])
    inner = inner[signed(region, inner) > 1.6]
    free, order = np.ones(len(inner), bool), cKDTree(inner)
    for i in range(len(inner)):
        if free[i]:
            near = order.query_ball_point(inner[i], 2.4)
            free[[j for j in near if j > i]] = False
    inner = inner[free]
    loops = [resample(p, 7) for p in rings(region)]
    for _ in range(12):                                                         # până când fiecare latură a conturului apare în triangulare
        edge = np.vstack(loops)
        x = np.vstack([edge, inner])
        tri = Delaunay(x).simplices
        have = {tuple(sorted(e)) for t in tri for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
        base, missing, fresh = 0, 0, []
        for p in loops:
            n, out = len(p), []
            for a in range(n):
                b = (a+1) % n
                out.append(p[a])
                if tuple(sorted((base+a, base+b))) not in have:
                    out.append((p[a]+p[b])/2); missing += 1
            base += n
            fresh.append(np.array(out))
        if not missing:
            break
        loops = fresh
    assert not missing, missing
    a, b, c = x[tri].transpose(1, 0, 2)
    area2 = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
    tri[area2 < 0] = tri[area2 < 0][:, ::-1]
    tri = tri[(signed(region, (a+b+c)/3) > 0) & (np.abs(area2) > 1e-7)]
    h = np.zeros(len(x))
    for c, height, w in relief:
        t = ease((signed(c, x)+w/2)/w)*height
        h = np.where(height > 0, np.maximum(h, t), h+t)
    z = finish(h, x)
    n = len(x)
    v = np.vstack([np.c_[x, z], np.c_[x, z+thick]])
    faces = [tri[:, ::-1], tri+n]
    e = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    code = {(p, q) for p, q in e}
    rim = np.array([(p, q) for p, q in code if (q, p) not in code])
    faces += [np.c_[rim[:, 0], rim[:, 1], rim[:, 1]+n], np.c_[rim[:, 0], rim[:, 1]+n, rim[:, 0]+n]]
    s = Manifold(Mesh(v.astype('f4'), np.vstack(faces).astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, (s.status(), s.volume())
    return s
