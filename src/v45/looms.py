"""284, 287, 289 cablajele motorului, 657 și 800 aerisirea carterului, 824 și 825 filtrul de ulei, 384 rezervorul servodirecției, 985 cablul bujiilor.

În fotografiile proprietarului cablajul trece pe peretele despărțitor și peste galerie, iar discul cu piuliță dintre tuburile 2 și 3
este capacul filtrului de ulei (piesa 25364). Cotele sunt estimate. Traseele ascunse sunt presupuse.
"""
from bay import *
from rocker import VENT
from injection import flat, tube

OIL = np.array([-1548., 0, 205])
TANK = np.array([-1784., 0, 321])
CASE = np.array([-1214., 0, 205])
UP = 26.                                                  # capacul rezervorului servodirecției, ridicat după fotografii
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
    front, q_ = ribbed([TRUNK[-1], (-1340, 785, 268), (-1564, 786, 267), (-1579, 738, 262)], 7)
    slim = pipe([(-1147, 825, -180), (-1190, 819, -160), (-1218, 790, -134), (-1236, 746, -124), (-1290, 742, -124), (-1760, 742, -123), (-1797, 743, -117), (-1806, 741, -113)], 4, 26, 12, 6)
    plug = rbox((-1420, 779, 260), (-1376, 793, 276), 1.5, axis=0)+rbox((-1376, 781, 262), (-1360, 791, 274), 1.2, axis=0)
    for x in (-1412, -1404, -1396):
        plug += box((x-1.5, 792, 262), (x+1.5, 794, 274))
    # Mănunchiul în tub lucios din fața capului filtrului de motorină, cu coliere și un inel albastru; capătul de jos este presupus.
    wrap = smooth_path([(-1714, 736, 122), (-1736, 754, 116), (-1757, 770, 124), (-1778, 780, 143), (-1800, 780, 166), (-1819, 777, 191), (-1829, 775, 220), (-1826, 774, 250), (-1811, 772, 273), (-1788, 766, 286), (-1764, 759, 285), (-1751, 746, 280), (-1750, 690, 280)], 4, 22)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(wrap, axis=0), axis=1))]
    ties = []
    for q in ((-1772, 777, 137), (-1800, 780, 166), (-1824, 776, 207), (-1825, 774, 252)):
        k = int(np.argmin(np.linalg.norm(wrap-q, axis=1)))
        d = wrap[k+1]-wrap[k]
        d /= np.linalg.norm(d)
        ties.append(turned([(-2, 7), (-2, 8.5), (2, 8.5), (2, 7)], wrap[k], d, 28)+box((-2, 0, -2.4), (2, 5, 2.4)).translate((wrap[k]+[0, 8, 0]).tolist()))
    collars = []
    for q in ((-1770, 762, 285), (-1740, 757, 117)):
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
    white = turned([(-1.8, 7), (-1.8, 9), (1.8, 9), (1.8, 7)], (-1500, 785, 268), (1, 0, 0), 24)+rbox((-1504, 793, 265), (-1496, 798, 271), 1)+rbox((-1502, 796, 267), (-1499, 812, 269), .6)
    small = []
    for x in (-1350, -1550):
        small.append(turned([(-5, 4), (-5, 5.2), (5, 5.2), (5, 4)], (x, 742, -123.5), (1, 0, 0), 20)+box((x-5, 730, -124), (x+5, 738, -122.8)))
    return {GALV: metal+small, PLASTIC: [tray]+ties, WHITE: [white]}


def breather():
    """800 și 657: cotul din capac, conducta lungă de lângă injectoare și caseta rotundă din spatele galeriei."""
    o = VENT
    cap = turned([(-2, 18.5), (3, 18.5), (4.5, 16), (4.5, 12.5), (7, 11.5), (24, 9.5), (26.5, 9.5), (27.5, 8), (27.5, .5), (-2, .5)], o, (0, 1, 0), 48)
    path = smooth_path([o+[0, 18, 0], o+[7, 21, 14], (-1644, 823, 8), (-1639, 818, 44), (-1639, 806, 72), (-1640, 784, 91), (-1640, 762, 114), (-1640, 747, 126)], 2, 16)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    r = np.where(s < 16, 8.8, np.where(s < 50, 8.1+.8*np.sin(2*np.pi*(s-16)/8), 7.4))
    hose = tube(path, r)
    k = np.searchsorted(s, s[-1]-24)
    d = path[k+1]-path[k]
    d /= np.linalg.norm(d)
    side = np.cross(d, [1, 0, 0])
    side /= np.linalg.norm(side)
    clamp = turned([(-5, 7.2), (-5, 8.6), (5, 8.6), (5, 7.2)], path[k], d, 40)
    clamp += cylinder(path[k]+[-13, 0, 0]-side*7, path[k]+[-13, 0, 0]+side*7, 3, n=16)
    main = smooth_path([(-1713, 703, 137), (-1706, 734, 129), (-1690, 745, 126), (-1310, 745, 126), (-1270, 743, 141), (-1240, 742, 172), (-1222, 742, 190)], 3, 22)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(main, axis=0), axis=1))]
    ring = (t > 60) & (t < 100) | (t > 330) & (t < 390)
    long = along(main, np.where(ring, 9+.9*np.sin(2*np.pi*t/7), 9), 24)
    body = turned([(690, 20), (694, 30), (720, 35), (758, 36), (762, 58), (764, 60), (774, 60), (777, 58), (778, 56), (778, .5)], CASE, (0, 1, 0), 72)
    ringed = turned([(777, 47), (779.2, 47), (779.2, 44), (777, 44)], CASE, (0, 1, 0), 72)
    marks = ringed ^ (box(CASE+[-50, 770, -50], CASE+[50, 785, -18])+box(CASE+[-50, 770, 18], CASE+[50, 785, 50]))
    marks += turned([(777, 15), (779, 15), (779, 12.5), (777, 12.5)], CASE, (0, 1, 0), 48)
    lug = flat(CrossSection.batch_hull([CrossSection.circle(9, 28).translate([-1268, 247]), CrossSection.circle(8, 28).translate([-1244, 234])]), 764, 769)
    screw = cylinder((-1268, 768, 247), (-1268, 770.5, 247), 7.5, n=24)+nut((-1268, 770, 247), (-1268, 776, 247), 11)
    outlet = [CASE+[0, 738, 30], CASE+[0, 738, 84], (-1244, 738, 314), (-1322, 738, 314)]
    link = pipe(outlet, 9, 16, 20, 4)
    rings = [turned([(-4, 8.6), (-4, 10.4), (4, 10.4), (4, 8.6)], q, d_, 28) for q, d_ in ((CASE+[0, 738, 44], (0, 0, 1)), ((-1296, 738, 314), (-1, 0, 0)))]
    return {RUBBER: [hose, cap], ZINC: [clamp, screw], SATIN: [long, union([body, marks, lug])]}, {RUBBER: [link], GALV: rings}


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
    can = turned([(636, .5), (636, 30), (640, 36), (648, 38.5), (700+UP, 38.5), (700+UP, 36.5), (650, 36.5), (642, 34), (640, 28), (640, .5)], TANK, (0, 1, 0), 72)
    can += cylinder((-1783, 618, 297), (-1783, 638, 297), 11, n=28)
    lid = turned([(696, 38.7), (696, 40.3), (702, 40.3), (704, 38.5), (703, 35), (701.5, 33), (703, 30), (706, 14), (706, .5), (704, .5), (701, 30), (699.5, 34), (700.5, 38.7)], TANK+[0, UP, 0], (0, 1, 0), 72)
    lobes = CrossSection.circle(10, 40)
    for a in np.arange(5)*2*np.pi/5:
        lobes += CrossSection.circle(4, 20).translate([9.5*np.cos(a), 9.5*np.sin(a)])
    knob = flat(lobes.translate([TANK[0], TANK[2]]), 706.2+UP, 719+UP)+turned([(719, 11), (724, 10), (726, 7), (726, .5), (719, .5)], TANK+[0, UP, 0], (0, 1, 0), 40)
    rod = cylinder(TANK+[0, 641, 0], TANK+[0, 706+UP, 0], 3.5, n=20)
    filt = []
    for p in atlas.parts(1356):
        v = atlas.data_of(p)[0]
        filt.append(atlas.place(p, np.c_[(v[:, 0]+1781)*.85+TANK[0], 642+(v[:, 1]-638)*.7, (v[:, 2]-260)*.85+TANK[2]]))
    hose = [p if p['material'] != RUBBER else atlas.keep(p, atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 1] < 634) for p in atlas.parts(814)]
    for k, p in enumerate(hose):                                    # ocolește prin spate corpul pompei de servodirecție
        if p['material'] == RUBBER:
            v = atlas.data_of(p)[0].copy()
            t = np.clip((v[:, 1]-545)/35, 0, 1)
            v[:, 0] += 18*t*t*(3-2*t)*(v[:, 0] < -1700)
            hose[k] = atlas.place(p, v)
    return {ENAMEL: [can], GALV: [lid], MACHINED: [rod], SATIN: [knob]}, filt, hose


def glow_loom(atlas):
    """985: cablul bujiilor ocolește carcasa filtrului de ulei prin spate."""
    out = []
    for p in atlas.parts(985):
        if p['material'] != 7:
            out.append(p)
            continue
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        m = (c[:, 0] < -1553) & (c[:, 2] > 262)
        if m.any():
            out.append(atlas.keep(p, m))
    return out, {LOOM: [pipe([(-1555, 654, 162), (-1546, 653, 161), (-1512, 645, 162), (-1497, 626, 205), (-1500, 604, 246), (-1530, 595, 265), (-1562, 590, 284)], 5.2, 16, 12, 5)]}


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
