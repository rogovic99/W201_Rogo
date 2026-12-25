"""Ce stă lângă lonjeroane și lângă direcție: conducte, cabluri, țeava din față, trecerea coloanei și piesele prinse de lonjeron.

Traseele sunt estimate: fotografiile arată un motor pe benzină. Locul conductelor de sub podea (spre interiorul lonjeronului) și trecerea
conductei de frână pe sub capătul lonjeronului vin din fotografia 04_2 a mașinii Evolution I (thembmarket.com).
"""
import numpy as np
from base import module
from kit import *
from forms import mesh
from manifold3d import Error
import lonjeron
import directie

routes = module('routes', 'v46')
firewall = module('firewall', 'v46')
TOUCHED = (925, 778, 164, 468, 469, 470, 457, 458, 463, 464, 467, 475, 1230, 968, 524, 290, 5, 473, 1123, 1125, 1168, 353, 356, 74, 1100, 396, 399, 401, 395, 400)


def swap(atlas, i, move):
    """Mută vârfurile; normalele rămân, fiindcă deplasarea este aproape rigidă pe fiecare bucată."""
    atlas.parts(i)[:] = [atlas.place(p, move(atlas.data_of(p)[0])) for p in atlas.parts(i)]


def bend(atlas, i, move):
    import clear
    clear.warp(atlas, i, move)


def main(atlas, i, name):
    return routes.material_of(atlas, i, name)


def boss(d=0.):
    """Bosajul din V46, lățit cu 17 mm spre tunel, cât cere noul loc al axului."""
    f = firewall
    c = np.array([-1058., 540.])+f.SLOPE*4
    up_ = np.array([f.SLOPE[1], -f.SLOPE[0]])*np.sign(-f.SLOPE[0])
    q0, q1 = c+up_*((f.BOSS-c[0])/up_[0]), c-up_*74
    s = f.shape_of
    side = s([(-930, 782, 1), (-985, 778, 24), (f.BOSS, 764, 20), (*q0, 14), (*q1, 20), (-990, 487.6, 16), (-930, 487.6, 1)])
    front = s([(230, 440, 1), (230, 716, 44), (284, 786, 60), (506, 786, 50), (542, 738, 34), (542, 440, 1)])
    plan = s([(-930, 219, 1), (-990, 229, 14), (f.BOSS, 244, 14), (f.BOSS, 526, 24), (-990, 544, 14), (-930, 546, 1)])
    g = lambda q: q.offset(-d, JoinType.Round, 2, 20)
    return f.across(g(side), 160, 560) ^ f.facing(g(front), -1200, -900) ^ f.upright(g(plan), 400, 820)


def solid(atlas, p):
    """Corpul închis al unei fețe din model: vârfurile dublate pentru normale se sudează."""
    v, _, f, *_ = atlas.data_of(p)
    u, k = np.unique(v.round(3), axis=0, return_inverse=True)
    f = k.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    m = Manifold(Mesh(u.astype('f4'), f.astype('u4')))
    assert m.status() == Error.NoError and m.volume() > 0, m.status()
    return m


def wall(atlas):
    """925 și 778: bosajul vechi se scoate din panou, cel nou intră în loc; trecerea coloanei se mută cu 45 mm spre motor."""
    f, col = firewall, directie.column
    parts_ = atlas.parts(925)
    body = next(p for p in parts_ if p['material'] == f.BLACK_IN and atlas.data_of(p)[0][:, 1].min() < 840)
    old = solid(atlas, body)
    inside = lambda q: q ^ rbox([-1200, 380, 100], [f.FACE-f.SHELL-.02, 900, 650], .01, 0)
    s = old-inside(f.boss_shape(-7))
    s -= (boss(f.SHELL) ^ rbox([-1200, 380, 100], [-960, 900, 650], .01, 0))+rbox([-990, 470, 232], [-940, 488.6, 250], .01, 0)
    skin = (boss()-boss(f.SHELL)-boss(f.SHELL).translate([20, 0, 0])) ^ rbox((-1200, 400, 100), (f.FACE+.2, 900, 600), .01, 0)
    z = [0, 0, directie.SHIFT]
    t = lambda *rows: col.lathe(rows, 72).translate(z)
    skin -= t((560, 56), (760, 56))
    skin -= cylinder([-1110, 668, 430], [-1060, 668, 430], 35, n=64)
    skin -= union([cylinder([-1110, y, q], [-1060, y, q], 4.6, n=20) for y in (645.8, 690.2) for q in (396, 464)])
    k = float((A(-1058, 540)-np.array(col.SEAT[:2]))@np.array(col.D[:2]))
    sg = 1 if f.SLOPE@np.array(col.D[:2]) > 0 else -1
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1134)])
    gate = v[np.abs(v[:, 0]+1090) < 12].mean(0)
    away = unit(gate-v[v[:, 0] > v[:, 0].max()-6].mean(0))
    holes = [(gate, away, 9.6), (A(-1034, 612, 535), A(0, 0, 1), 9.6), (A(-1052, 587, 237), unit(A(-13, 17, 25)), 7)]
    skin -= union([cylinder(q-n*14, q+n*14, w, n=28) for q, n, w in holes])
    lip = t(*sorted([(k+sg*1.6, 63), (k+sg*4.2, 63)]))-t((k-30, 51.4), (k+30, 51.4))
    s = s+skin+lip
    s = union([q for q in s.decompose() if q.volume() > 400])
    parts_[parts_.index(body)] = atlas.primitive(f.BLACK_IN, *mesh(s, 34))
    # garnitura conductei ambreiajului se mută la gaura ei nouă
    from shop import RUBBER
    c, n, w = holes[2]
    for q, p in enumerate(list(parts_)):
        if p['material'] == f.RUBBER_IN:
            v, m, g, *_ = atlas.data_of(p)
            near = np.linalg.norm(v-A(-1061, 602, 257), axis=1) < 26
            keep = ~near[g].any(1)
            ring = mesh(f.turned_ring(c, n, 3., 6.5), 34)
            parts_[q] = atlas.primitive(p['material'], np.vstack([v, ring[0]]), np.vstack([m, ring[1]]), np.vstack([g[keep], ring[2]+len(v)]))
    # izolația din habitaclu și talpa cutiei pentru picioare se deschid după bosajul lățit
    felt = atlas.parts(778)
    felt[0] = atlas.primitive(felt[0]['material'], *mesh(solid(atlas, felt[0])-(boss(-5) ^ rbox([-974, 380, 100], [-900, 900, 650], .01, 0)), 34))
    for q, p in enumerate(atlas.parts(926)):
        if p['material'] == f.BLACK_IN and atlas.data_of(p)[0][:, 0].max() > -980:
            try:
                body = solid(atlas, p)
            except AssertionError:
                continue
            atlas.parts(926)[q] = atlas.primitive(p['material'], *mesh(body-rbox([-980, 482, 232], [-960, 510, 250], .01, 0), 34))


# ---------------------------------------------------------------- conductele
def lines(atlas):
    r, S = routes.respan, directie.SIDEWAYS
    # cablul plus al bateriei: ajunge la borna solenoidului, mutată în V48, peste tabla casetei
    m = main(atlas, 164, 'Oțel vopsit')
    old = [(-1398, 359, 259), (-1380, 389, 267), (-1360, 412, 274), (-1340, 426, 276), (-1300, 443, 277), (-1260, 470, 265), (-1220, 516, 235), (-1200, 539, 214), (-1180, 560, 183), (-1160, 577, 144)]
    drop_near(atlas, 164, old[:-1], 14)
    path = [(-1404, 509, 180), (-1404, 520, 173), (-1396, 530, 170), (-1370, 533, 171), (-1330, 532, 174), (-1270, 533, 178), (-1215, 548, 160), (-1180, 566, 147), (-1160, 577, 144)]
    lug = union([cylinder([-1405.2, 501.2, 187], [-1402.8, 501.2, 187], 8, n=28)-cylinder([-1407, 501.2, 187], [-1400, 501.2, 187], 4.2, n=20), cylinder([-1404, 506.5, 182.5], [-1404, 516, 175.5], 4.4, 7, n=20)])
    atlas.parts(164).append(atlas.primitive(m, *mesh(sweep(smooth_path(np.array(path, float), 4, 24), circle(6.4, 16)), 40)))
    atlas.parts(164).append(atlas.primitive(5, *mesh(lug, 34)))
    # combustibilul: prefiltrul stă mai aproape de motor, iar furtunurile trec peste casetă și coboară prin spatele cuplajului
    near = lambda v: (v[:, 0] < -1390) & (v[:, 0] > -1482) & (v[:, 1] < 460)
    for i, name, r_, a, b in (
            (468, 'Cauciuc', 4.4, [(-1519, 554, 222), (-1510, 543, 231), (-1500, 512, 255), (-1492, 470, 280), (-1489, 440, 286), (-1477, 436, 287), (-1469, 436, 287)],
             [(-1519, 554, 222), (-1512, 540, 228), (-1502, 500, 240), (-1494, 455, 252), (-1488, 438, 258), (-1477, 436, 260), (-1469, 436, 260)]),):
        r(atlas, i, main(atlas, i, name), a, b, r_, 14)
    r(atlas, 468, main(atlas, 468, 'Cauciuc'), [(-1406, 436, 287), (-1396, 436, 286), (-1374, 426, 249), (-1338, 392, 262), (-1285, 386, 267), (-1235, 378, 266), (-1205, 345, 270), (-1188, 326, 285), (-1174, 325, 300), (-1160, 326, 300)],
      [(-1406, 436, 260), (-1394, 437, 259), (-1374, 448, 234), (-1346, 482, 225), (-1318, 518, 226), (-1284, 531, 231), (-1210, 534, 230), (-1174, 520, 225), (-1160, 480, 225), (-1157, 410, 228), (-1157, 352, 250), (-1158, 326, 266), (-1160, 326, 276)], 4.4, 14, 18)
    routes.shift(atlas, 468, A(0, 0, -27), lambda v: near(v) & (v[:, 2] > 276))
    m = main(atlas, 468, 'Oțel')
    for i in (468, 470):                                     # colierele de la capătul dinspre podea
        atlas.parts(i)[:] = [atlas.place(p, atlas.data_of(p)[0]-np.c_[0*atlas.data_of(p)[0][:, :2], 24.*(atlas.data_of(p)[0][:, 0] > -1180)]) if p['material'] == m else p for p in atlas.parts(i)]
    swap(atlas, 469, lambda v: v+[0, 0, -27])
    r(atlas, 470, main(atlas, 470, 'Cauciuc'), [(-1465, 552, 262), (-1455, 535, 262), (-1420, 480, 254), (-1385, 452, 240), (-1340, 385, 243), (-1285, 384, 255), (-1235, 372, 254), (-1210, 335, 262), (-1196, 318, 290), (-1190, 318, 320), (-1184, 322, 334), (-1172, 330, 334)],
      [(-1465, 552, 262), (-1452, 542, 258), (-1420, 538, 250), (-1350, 540, 246), (-1280, 543, 245), (-1205, 545, 244), (-1172, 532, 239), (-1155, 490, 240), (-1152, 410, 247), (-1151, 356, 280), (-1158, 338, 298), (-1172, 330, 310)], 3.6, 14, 18)
    # capetele conductelor de sub podea, lângă caseta mutată
    side = lambda v: v-np.c_[0*v[:, :2], 24*(1-ease(-1100, -1035, v[:, 0]))+12*ease(-868, -812, v[:, 0])*(1-ease(-770, -700, v[:, 0]))]
    for i in (457, 458):
        bend(atlas, i, side)
    swap(atlas, 467, side)
    for i in (457, 458):
        pass
    # conducta de frână spre spate: coboară pe dinafara lonjeronului și trece pe sub capătul lui, ca în fotografie
    m = main(atlas, 475, 'Conductă')
    r(atlas, 475, m, [(-1170, 481, 436), (-1168, 440, 424), (-1163, 380, 396), (-1146, 300, 376), (-1090, 232, 372), (-1010, 172, 376), (-950, 146+12, 378), (-900, 158, 371), (-850, 158, 366), (-800, 158, 363), (-760, 159, 362)],
      [(-1172, 481, 436), (-1165, 455, 436), (-1160, 390, 428), (-1156, 300, 424), (-1140, 212, 414), (-1122, 204, 380), (-1100, 200, 340), (-1070, 192, 334), (-1010, 162, 333), (-950, 157, 334), (-900, 158, 341), (-850, 158, 344), (-800, 158, 346), (-775, 158, 352), (-760, 159, 362)], 2.5, 12, 22)
    k = lambda v: v-np.c_[0*v[:, :2], 26*np.clip((v[:, 2]-326)/42, 0, 1)*(np.abs(v[:, 0]+885) < 40)]
    for i in (463, 464):
        swap(atlas, i, k)
    # conducta de vacuum ocolește bosajul lățit
    r(atlas, 968, main(atlas, 968, 'Plastic negru'), [(-1122, 605, 300), (-1114, 607, 268), (-1100, 612, 240), (-1062, 616, 226), (-1028, 648, 212), (-1012, 684, 203), (-1003, 702, 200)],
      [(-1126, 605, 300), (-1122, 607, 262), (-1110, 612, 212), (-1062, 618, 190), (-1024, 650, 182), (-1010, 690, 188), (-1003, 702, 200)], 3.6, 20, 18)
    # conducta de frână spre roata din dreapta trece peste ambele lonjeroane
    m = main(atlas, 473, 'Conductă')
    for s in (1, -1):
        a = [(-1700, 478, 401), (-1720, 467, 398), (-1750, 420, 378), (-1760, 390, 358), (-1782, 311, 280), (-1797, 278, 238)] if s < 0 else [(-1690, 480, 409), (-1720, 467, 412), (-1750, 435, 400), (-1760, 385, 360), (-1770, 345, 320), (-1782, 311, 280), (-1797, 278, 240)]
        b = [a[0], (-1722, 472, 402), (-1742, 450, 392), (-1762, 437, 366), (-1772, 414, 334), (-1778, 380, 321), (-1786, 325, 304), a[-1]]
        r(atlas, 473, m, A(*a)*[1, 1, s] if False else np.array(a, float)*[1, 1, s], np.array(b, float)*[1, 1, s], 2.5, 24, 14)
    # conductele servodirecției, lângă lonjeronul mutat
    for i, d in S.items():
        w = (lambda v: 1.) if i in (396, 399, 401) else (lambda v: 1-ease(440, 545, v[:, 1]))
        swap(atlas, i, lambda v: v+np.c_[0*v[:, :2], d*w(v)*np.ones(len(v))])
    for i, z in ((290, lambda v: v+np.c_[0*v[:, :2], 53*ease(300, 385, -v[:, 2])]),
                 (5, lambda v: v+np.c_[0*v[:, 0], 14*ease(-1395, -1362, v[:, 0])*(1-ease(-1300, -1262, v[:, 0])), 0*v[:, 0]])):
        swap(atlas, i, z)


def drop_near(atlas, i, line, reach):
    """Scoate fețele de lângă o linie."""
    out, n = [], 0
    for p in atlas.parts(i):
        v, m, f, c, t = atlas.data_of(p)
        k = routes.reach(v[f].mean(1), np.array(line, float)) < reach
        n += k.sum()
        if k.all():
            continue
        if k.any():
            used, g = np.unique(f[~k], return_inverse=True)
            p = atlas.primitive(p['material'], v[used], m[used], g.reshape(-1, 3), None if c is None else c[used], None if t is None else t[used])
        out.append(p)
    assert n, i
    atlas.parts(i)[:] = out


def exhaust(atlas):
    """Țeava din față coboară între motor și levierul pendular, apoi trece pe sub flanșa clopotului."""
    m = max(atlas.parts(1230), key=lambda p: -atlas.data_of(p)[0][:, 0].min())['material']
    a = [(-1249, 455, -198), (-1260, 430, -190), (-1275, 405, -185), (-1255, 380, -195), (-1229, 355, -202), (-1212, 330, -219), (-1192, 305, -222), (-1175, 280, -215), (-1162, 255, -209), (-1154, 230, -211), (-1145, 205, -214), (-1125, 180, -219), (-1110, 155, -222), (-1095, 130, -228), (-1074, 122, -237.4), (-1050, 120.2, -232.7), (-1026, 121.8, -226), (-1008, 123.4, -222.8)]
    b = [(-1249, 455, -198), (-1260, 432, -190), (-1266, 405, -180), (-1262, 365, -170), (-1250, 310, -174), (-1228, 266, -183), (-1192, 232, -192), (-1150, 198, -204), (-1118, 163, -214), (-1084, 134, -222), (-1048, 121, -225.6), (-1000, 124, -222), (-958, 127.9, -218)]
    routes.respan(atlas, 1230, m, a, b, 23, 40, 40)
    # capătul rămas al țevii vechi este zimțat; tubul nou îl îmbracă pe 30 mm, cu 0,6 mm
    over = sweep(smooth_path([(-972, 126.6, -219.4), (-954, 128.3, -217.8), (-930, 130.7, -216.7)], 4, 40), circle(23.3, 28))
    atlas.parts(1230).append(atlas.primitive(m, *mesh(over, 40)))


# ---------------------------------------------------------------- piesele prinse de lonjeron
def fixed(atlas):
    for i, s in ((1123, 1), (1125, -1)):
        swap(atlas, i, lambda v: v-[0, 0, s*75])
    swap(atlas, 466, lambda v: v-[0, 0, 30])
    swap(atlas, 1168, lambda v: v+np.c_[0*v[:, 0]+185, 0*v[:, 0]+46, -np.sign(v[:, 2])*76.2])

    def hook(v):
        z = np.abs(v[:, 2])
        w = ease(314, 404, z)
        return np.c_[v[:, 0], v[:, 1]+58*w, np.sign(v[:, 2])*np.where(z > 314, 314+(z-314)*.42, z)]
    for i in (353, 356):
        swap(atlas, i, hook)
    swap(atlas, 74, lambda v: v+np.c_[0*v[:, 0]+20, 100*ease(205, 230, v[:, 1]), 0*v[:, 0]+78])


def plates():
    """1100: tabla dinspre roată care închide umerii traversei, sub lonjeron."""
    c = shape([(-1588, 236), (-1594, 262), (-1600, 296), (-1600, 316), (-1520, 314), (-1446, 309), (-1444, 290), (-1449, 256), (-1452, 236)], 6)-disc((-1520, 280), 13, 32)
    s = c.extrude(2.4).translate([0, 0, 367.7])
    return {1100: {2: [s, flip(s)]}}


def parts():
    return plates()


def trims(atlas):
    import clear
    clear.carve(atlas, 1046, [clear.frame_box([-1140, 270, -400], [-1020, 480, -339])])            # scutul se oprește lângă lonjeronul de sub podea
    edge = lambda x: np.interp(x, [-1090, -990, -930], [244, 229, 219])-1.5          # izolația se retrage de pe bosajul lățit
    for x in range(-1096, -970, 14):
        try:
            clear.carve(atlas, 930, [clear.frame_box([x, 480, float(edge(x+14))], [x+14.01, 790, 270])])
        except AssertionError:                               # aici nu era izolație
            pass


def patch(atlas):
    wall(atlas)
    trims(atlas)
    lines(atlas)
    exhaust(atlas)
    fixed(atlas)
    # conducta ambreiajului intră în bosaj prin peretele lui lățit; traseul din habitaclu rămâne
