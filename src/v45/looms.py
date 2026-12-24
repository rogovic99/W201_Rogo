"""284, 287, 289 cablajele motorului, 657 și 800 aerisirea carterului, 824 și 825 filtrul de ulei, 384 rezervorul servodirecției, 985 cablul bujiilor.

În fotografiile proprietarului cablajul trece pe peretele despărțitor și peste galerie, iar discul cu piuliță dintre tuburile 2 și 3
este capacul filtrului de ulei (piesa 25364). Cotele sunt estimate. Traseele ascunse sunt presupuse.
"""
from bay import *
from engine import CRANK, TURN, body, engine, tilted
from rocker import VENT
from injection import tube

OIL = np.array([-1467., -4, 187])                         # triangulat; reperul motorului
TANK = np.array([-1787., 0, 320])
CASE = np.array([-1265., 15, 173])
UP = 22.                                                  # capacul rezervorului servodirecției, ridicat după fotografii
LOOM, TAPE, PLUG, BLUE = 7, 8, 6, 201
TRUNK = [(-1112, 783, -262), (-1150, 786, -226), (-1153, 822, -198), (-1140, 829, -110), (-1138, 829, 60), (-1180, 825, 140), (-1245, 802, 222), (-1296, 787, 266)]


def along(path, r, n=24):
    """Tub cu rază variabilă, cu reper transportat, bun și pentru traseele în lungul mașinii."""
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    t, u, rings = np.linspace(0, 2*np.pi, n+1)[:-1], np.cross(d[0], (0, 0, 1.)), []
    for q, e, a in zip(path, d, r):
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        rings.append(q+a*(np.cos(t)[:, None]*u+np.sin(t)[:, None]*np.cross(e, u)))
    return loft(rings)


def ribbed(points, r, radius=30):
    """Cablaj înfășurat: bandă cu spire vizibile."""
    p = smooth_path(points, 5, radius)
    return sweep(p, circle(r, 12)), p


def bands(p, r, every=60, start=20):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    out = []
    for d in np.arange(start, s[-1]-10, every):
        k = min(np.searchsorted(s, d), len(p)-2)
        out.append(turned([(-2.4, r-.4), (-2.4, r+.9), (2.4, r+.9), (2.4, r-.4)], p[k], p[k+1]-p[k], 20))
    return out


def trunk(atlas):
    """284: capătul vechi din compartimentul bateriei, apoi peretele despărțitor, diagonala și golul dintre galerie și filtru."""
    keep = cut_start(atlas, 284, lambda c, m: c[:, 0] > -1112)
    main, p = ribbed(TRUNK, 9)
    front, q_ = ribbed([TRUNK[-1], (-1340, 798, 244), (-1412, 803, 230), (-1500, 801, 239), (-1564, 797, 236), (-1592, 776, 238), (-1602, 720, 236)], 7)
    slim = pipe([(-1147, 825, -180), (-1190, 819, -160), (-1218, 790, -134), (-1236, 720, -190), (-1262, 700, -208), *body([(-1300, 738, -108), (-1318, 734, -110), (-1332, 712, -111), (-1404, 712, -111), (-1420, 734, -110), (-1440, 738, -108), (-1760, 738, -108), (-1797, 733, -103), (-1806, 727, -100)])], 4, 26, 12, 6)
    plug = rbox((-1420, 779, 260), (-1376, 793, 276), 1.5, axis=0)+rbox((-1376, 781, 262), (-1360, 791, 274), 1.2, axis=0)
    for x in (-1412, -1404, -1396):
        plug += box((x-1.5, 792, 262), (x+1.5, 794, 274))
    plug = plug.translate([-14, 17, -38])
    # Mănunchiul în tub lucios din fața capului filtrului de motorină, cu coliere și un inel albastru; capătul de jos este presupus.
    wrap = smooth_path([(-1688, 716, 24), (-1702, 742, 40), (-1727, 754, 64), (-1761, 761, 90), (-1790, 768, 116), (-1813, 776, 148), (-1819, 778, 180), (-1814, 776, 212), (-1800, 771, 238), (-1780, 764, 255), (-1755, 759, 264), (-1738, 752, 262), (-1734, 700, 256)], 4, 22)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(wrap, axis=0), axis=1))]
    ties = []
    for q in ((-1728, 755, 65), (-1788, 768, 114), (-1816, 777, 160), (-1814, 776, 212)):
        k = int(np.argmin(np.linalg.norm(wrap-q, axis=1)))
        d = wrap[k+1]-wrap[k]
        d /= np.linalg.norm(d)
        ties.append(turned([(-2, 7), (-2, 8.5), (2, 8.5), (2, 7)], wrap[k], d, 28)+box((-2, 0, -2.4), (2, 5, 2.4)).translate((wrap[k]+[0, 8, 0]).tolist()))
    collars = []
    for q in ((-1748, 758, 264), (-1703, 743, 41)):
        k = int(np.argmin(np.linalg.norm(wrap-q, axis=1)))
        collars.append(turned([(-4, 7), (-4, 8.8), (4, 8.8), (4, 7)], wrap[k], wrap[k+1]-wrap[k], 32))
    return keep, {LOOM: [main, front, slim], TAPE: bands(p, 9)+bands(q_, 7), PLUG: [plug], BLACK: [sweep(wrap, circle(7.4, 20)), *ties], BLUE: collars}


def branch(atlas):
    """287: coboară din trunchi în spatele galeriei; de la z 212 în jos este cea veche."""
    keep = cut_start(atlas, 287, lambda c, m: (c[:, 2] > 212) | (c[:, 1] < 690))
    return keep, {LOOM: [pipe([(-1172, 826, 125), (-1174, 812, 150), (-1168, 799, 172), (-1166, 794, 205), (-1161, 785, 226)], 7, 14, 12, 5)]}


def clips():
    """289: clema metalică și jgheabul de pe perete, colierele de plastic și cel alb."""
    p = smooth_path(TRUNK, 5, 30)
    at = lambda f: min(range(1, len(p)-1), key=lambda k: abs(f(p[k])))
    metal = []
    for z in (-70, 30):
        k = at(lambda q: q[2]-z)
        metal.append(turned([(-7, 10), (-7, 11.2), (7, 11.2), (7, 10)], p[k], p[k+1]-p[k], 28)+rbox((-1129, 824, z-7), (-1112, 826, z+7), .6))
    tray = rbox((-1131, 808, -96), (-1114, 819, 88), 2)-box((-1129, 810, -94), (-1116, 823, 86))
    ties = []
    for d in (-1240, -1290):
        k = at(lambda q: q[0]-d)
        ties.append(turned([(-1.8, 9.2), (-1.8, 11.4), (1.8, 11.4), (1.8, 9.2)], p[k], p[k+1]-p[k], 24)+rbox(p[k]+[-4, 10, -3], p[k]+[4, 15, 3], 1))
    white = turned([(-1.8, 7), (-1.8, 9), (1.8, 9), (1.8, 7)], (-1512, 801, 239.3), (1, 0, 0), 24)+rbox((-1516, 809, 236), (-1508, 814, 242), 1)+rbox((-1514, 812, 238), (-1511, 828, 240), .6)
    small = []
    for x in (-1290, -1550):
        small.append(tilted(turned([(-5, 4), (-5, 5.2), (5, 5.2), (5, 4)], (x, 738, -107), (1, 0, 0), 20)+box((x-5, 737, -104.4), (x+5, 739, -98))))
    return {GALV: metal+small, PLASTIC: [tray]+ties, WHITE: [white]}


def breather():
    """800 și 657: cotul din capac, conducta lungă de lângă injectoare și caseta rotundă din spatele galeriei."""
    o = VENT
    cap = turned([(-2, 18.5), (3, 18.5), (4.5, 16), (4.5, 12.5), (7, 11.5), (24, 9.5), (26.5, 9.5), (27.5, 8), (27.5, .5), (-2, .5)], o, (0, 1, 0), 48)
    path = smooth_path([o+[0, 18, 0], o+[3, 21, 12], (-1600, 832, -2), (-1566, 806, 27), (-1546, 769, 44), (-1530, 751, 65), (-1522, 745, 84), (-1545, 742, 87), (-1575, 735, 84), (-1598, 720, 90), (-1606, 698, 108), (-1612, 672, 130), (-1632, 648, 132)], 2, 16)      # colierul și capătul manșonului gofrat sunt triangulate
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    r = np.where(s < 16, 8.8, np.where((s < 44) | (s > 74) & (s < 118), 8.1+.8*np.sin(2*np.pi*s/8), 7.6))
    hose = tube(path, r)
    k = int(np.argmin(np.linalg.norm(path-[-1524, 746, 80], axis=1)))
    d = path[k+1]-path[k]
    d /= np.linalg.norm(d)
    side = np.cross(d, [1, 0, 0])
    side /= np.linalg.norm(side)
    clamp = turned([(-5, 7.2), (-5, 8.6), (5, 8.6), (5, 7.2)], path[k], d, 40)
    clamp += cylinder(path[k]+[13, 0, 0]-side*7, path[k]+[13, 0, 0]+side*7, 3, n=16)
    main = smooth_path([(-1621, 662, 131), (-1632, 646, 132), (-1632, 628, 128), (-1608, 612, 123), (-1300, 612, 121), (-1262, 640, 130), *engine([CASE+[0, 690, 0], CASE+[0, 722, 0]])], 3, 22)      # traseu presupus, sub galerie
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(main, axis=0), axis=1))]
    ring = (t > 60) & (t < 100) | (t > 330) & (t < 390)
    long = along(main, np.where(ring, 9+.9*np.sin(2*np.pi*t/7), 9), 24)
    can = turned([(712, 10), (716, 13), (748, 14), (756, 22), (762, 56), (764, 60), (774, 60), (777, 58), (778, 56), (778, .5)], CASE, (0, 1, 0), 72)
    ringed = turned([(777, 47), (779.2, 47), (779.2, 44), (777, 44)], CASE, (0, 1, 0), 72)
    marks = ringed ^ (box(CASE+[-50, 770, -50], CASE+[50, 785, -18])+box(CASE+[-50, 770, 18], CASE+[50, 785, 50]))
    marks += turned([(777, 15), (779, 15), (779, 12.5), (777, 12.5)], CASE, (0, 1, 0), 48)
    lug = flat(CrossSection.batch_hull([CrossSection.circle(9, 28).translate([-1238, 238]), CrossSection.circle(8, 28).translate([-1248, 216])]), 779, 784)
    screw = cylinder((-1238, 783, 238), (-1238, 785.5, 238), 7.5, n=24)+nut((-1238, 785, 238), (-1238, 791, 238), 11)
    outlet = [CASE+[0, 730, 8], CASE+[0, 730, 84], (-1284, 726, 304), (-1330, 720, 306)]
    link = pipe(outlet, 9, 16, 20, 4)
    rings = [turned([(-4, 8.6), (-4, 10.4), (4, 10.4), (4, 8.6)], q, d_, 28) for q, d_ in ((CASE+[0, 730, 34], (0, 0, 1)),)]
    return {RUBBER: [tilted(hose), tilted(cap)], ZINC: [tilted(clamp), screw], SATIN: [tilted(long), union([can, marks, lug])]}, {RUBBER: [link], GALV: rings}


def oil_filter(atlas):
    """824 și 825: carcasa coboară între tuburile 2 și 3, cu capac bombat și piuliță în centru; cartușul vechi, micșorat."""
    rim = turned([(670, 38), (673, 40), (678, 40), (679, 38), (679, 34.6), (670, 34.6)], OIL, (0, 1, 0), 72)
    lid = turned([(678.6, 40.5), (682, 40.5), (684, 38), (686, 20), (687, 10), (687, .5), (678.6, .5)], OIL, (0, 1, 0), 72)
    case = turned([(603, .5), (603, 26), (607, 30), (625, 33), (662, 34.5), (671, 38), (671, 34.6), (662, 31.5), (625, 30), (609, 27), (607, .5)], OIL, (0, 1, 0), 64)
    stud = cylinder(OIL+[0, 686, 0], OIL+[0, 701, 0], 4, n=20)+cylinder(OIL+[0, 686.5, 0], OIL+[0, 688.5, 0], 9, n=28)+nut(OIL+[0, 688, 0], OIL+[0, 697, 0], 14)
    paper = []
    for p in atlas.parts(825):
        v = atlas.data_of(p)[0]
        paper.append(atlas.place(p, np.c_[(v[:, 0]+1845)*.72+OIL[0], 610+(v[:, 1]-550)*.42, (v[:, 2]-322)*.72+OIL[2]]))
    return {ALU: [case, union([rim, lid])], GALV: [stud]}, paper


def reservoir(atlas):
    """384, 1356 și 814: rezervorul negru al servodirecției stă lângă filtrul de motorină, cu capac gri presat și buton în stea."""
    grow = lambda m: m.translate((-TANK).tolist()).scale([1.2, 1, 1.2]).translate(TANK.tolist())      # diametrul capacului: 97 mm, triangulat
    can = turned([(636, .5), (636, 30), (640, 36), (648, 38.5), (700+UP, 38.5), (700+UP, 36.5), (650, 36.5), (642, 34), (640, 28), (640, .5)], TANK, (0, 1, 0), 72)
    can = grow(can)+cylinder((-1783, 618, 309), (-1783, 640, 309), 11, n=28)
    lid = turned([(696, 38.7), (696, 40.3), (702, 40.3), (704, 38.5), (703, 35), (701.5, 33), (703, 30), (706, 14), (706, .5), (704, .5), (701, 30), (699.5, 34), (700.5, 38.7)], TANK+[0, UP, 0], (0, 1, 0), 72)
    lid = grow(lid)
    lobes = CrossSection.circle(10, 40)
    for a in np.arange(5)*2*np.pi/5:
        lobes += CrossSection.circle(4, 20).translate([9.5*np.cos(a), 9.5*np.sin(a)])
    knob = flat(lobes.translate([TANK[0], TANK[2]]), 706.2+UP, 719+UP)+turned([(719, 11), (724, 10), (726, 7), (726, .5), (719, .5)], TANK+[0, UP, 0], (0, 1, 0), 40)
    rod = cylinder(TANK+[0, 641, 0], TANK+[0, 706+UP, 0], 3.5, n=20)
    filt = []
    for p in atlas.parts(1356):
        v = atlas.data_of(p)[0]
        filt.append(atlas.place(p, np.c_[(v[:, 0]+1781)*.85+TANK[0], 642+(v[:, 1]-638)*.7, (v[:, 2]-260)*.85+TANK[2]]))
    hose = [p if p['material'] != RUBBER else atlas.keep(p, atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 1] < 548) for p in atlas.parts(814)]
    # Fața cutiei atingea fulia și cureaua; rezervorul stă cu 6 mm mai în spate, pe gâtul pompei.
    can, lid, rod, knob = (m.translate((6, 0, 0)) for m in (can, lid, rod, knob))
    return {ENAMEL: [can], GALV: [lid], MACHINED: [rod], SATIN: [knob]}, filt, hose


def glow_loom(atlas):
    """985: cablul bujiilor ocolește carcasa filtrului de ulei prin spate."""
    out = []
    for p in atlas.parts(985):
        still = lambda q: atlas.move(q, TURN.T, CRANK-TURN.T@CRANK)          # capătul de la releu nu se înclină odată cu motorul
        if p['material'] != 7:
            out.append(still(p))
            continue
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        m = (c[:, 0] < -1553) & (c[:, 2] > 262)
        if m.any():
            out.append(still(atlas.keep(p, m)))
    return out, {LOOM: [pipe([(-1555, 670, 124), (-1549, 669, 124), (-1530, 662, 130), (-1524, 640, 150), *engine([(-1530, 612, 210), (-1544, 594, 250), (-1562, 590, 284)])], 5.2, 16, 12, 5)]}


def update(atlas):
    for i, (keep, group) in ((284, trunk(atlas)), (287, branch(atlas))):
        put(atlas, i, group, keep)
    put(atlas, 289, clips(), [])
    vent, link = breather()
    put(atlas, 800, vent, [])
    put(atlas, 657, link, [])
    case, paper = oil_filter(atlas)
    put(atlas, 824, case, [])
    atlas.g['meshes'][atlas.g['nodes'][825]['mesh']]['primitives'] = paper
    group, filt, hose = reservoir(atlas)
    put(atlas, 384, group, [])
    for i, part in ((1356, filt), (814, hose)):
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = part
    keep, group = glow_loom(atlas)
    put(atlas, 985, group, keep)
    return {
        284: 'Trece pe peretele despărțitor și peste capătul galeriei, apoi între galerie și filtrul de aer; capătul din dreapta este cel vechi',
        287: 'Coboară din trunchi în spatele galeriei; partea de jos este cea veche',
        289: 'Cleme metalice și jgheab pe perete, coliere negre și un colier alb',
        657: 'Furtun scurt de la caseta rotundă la filtrul de aer',
        800: 'Cot în capac, manșon gofrat, conductă lungă pe lângă injectoare și casetă rotundă în spatele galeriei',
        824: 'Mutată sub galerie, între tuburile 2 și 3, cu capac bombat și piuliță centrală',
        825: 'Cartușul vechi, micșorat și mutat în carcasa nouă',
        384: 'Mutat lângă filtrul de motorină, cu capac gri presat și buton negru în stea',
        1356: 'Filtrul vechi, micșorat și mutat odată cu rezervorul',
        814: 'Pompa veche; furtunul ocolește pompa de servodirecție și se oprește sub filtrul de motorină',
    }
