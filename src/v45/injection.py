"""Injecția și accelerația după fotografiile proprietarului: 797, 800, 816–818, 1134–1138, 1310, 1316, 1322, 1328.

Conductele 1–3 urcă de la injectoare spre spate, se întorc în buclă și coboară în fascicul prin fața galeriei, prinse de un suport
perforat. Conductele 4 și 5 coboară printre tuburi. Cotele sunt estimate; piulițele și racordurile pompei rămân cele vechi.
"""
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from bay import *
from intake import HEAD

LINES = (817, 1310, 1316, 1322, 1328)
OUTLET = [-1688, -1655, -1622, -1589, -1556]                # axele racordurilor de la pompa de injecție
RUN = [(-1718, 152), (-1725, 160), (-1732, 168)]            # x la coborâre și z în fascicul pentru conductele 1–3
BRAID = 155
BOSS = [(-1701, 789, 208), (-1487, 789, 208), (-1387, 779, 203)]   # bosajele de pe tuburile 1, 3 și 4; turnate în intake.py


def poly(points, holes=()):
    c = CrossSection([points])
    c = c if c.area() > 1 else CrossSection([points[::-1]])
    for h in holes:
        c -= h
    return c


def hole(a, b, r, long=0, n=24):
    """Gaură rotundă sau alungită pe a doua axă."""
    q = [CrossSection.circle(r, n).translate([a, b+s]) for s in ((-long, long) if long else (0,))]
    return CrossSection.batch_hull(q)


def upright(c, x0, x1):
    """Profil (z, y) extrudat pe X."""
    return c.extrude(x1-x0).transform(np.array([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]], float))


def flat(c, y0, y1):
    """Profil (x, z) extrudat pe Y."""
    return c.extrude(y1-y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def kept(atlas, i, test):
    """Componentele vechi ale nodului i care trec testul pe (minim, maxim, material)."""
    out = []
    for p in atlas.parts(i):
        v, _, f, *_ = atlas.data_of(p)
        _, k = np.unique(v.round(2), axis=0, return_inverse=True)
        k = k.ravel()
        g, n = k[f], k.max()+1
        _, label = connected_components(coo_matrix((np.ones(2*len(g)), (g[:, [0, 1]].ravel(), g[:, [1, 2]].ravel())), shape=(n, n)), directed=False)
        ok = np.zeros(label.max()+1, bool)
        for c in range(len(ok)):
            w = v[label[k] == c]
            ok[c] = test(w.min(0), w.max(0), p['material'])
        m = ok[label[g[:, 0]]]
        if m.any():
            out.append(p if m.all() else atlas.keep(p, m))
    return out


def line(k):
    x, o = HEAD[k], OUTLET[k]
    up = [(x, 780, 106), (x, 797, 116)]
    if k < 3:
        d, z = RUN[k]
        top, side = [-1535, -1503, -1468][k], [131, 124, 123][k]
        path = up+[(x+2, 812, side-4), (top, 834, side), (top, 835, z), (top-18, 796, z), (d, 796, z)]
        path += [[(d, 650, z), (d, 648, 177), (o, 640, 177)], [(d, 636, z), (d, 635, 166), (o, 634, 166), (o, 624, 177)],
                 [(d, 624, z), (d, 623, 157), (o, 622, 157), (o, 611, 177)]][k]
    elif k == 3:
        path = up+[(x, 813, 122), (x-9, 826, 137), (-1424, 814, 168), (-1424, 770, 174), (-1424, 690, 160), (-1424, 634, 152), (-1576, 618, 151), (o, 608, 165), (o, 592, 177)]
    else:
        path = up+[(x-2, 808, 122), (x-18, 812, 130), (-1341, 800, 136), (-1341, 771, 137), (-1340, 690, 158), (-1342, 628, 158), (-1360, 621, 146), (-1541, 609, 141), (o, 603, 158), (o, 590, 177)]
    return pipe(path+[(o, 567, 177)], 3, 11, 12, 4)


def rail():
    """818: placa perforată înclinată, urechile de pe tuburile 1 și 3, limba din față și clemele de plastic."""
    x0, x1 = -1712, -1474
    edge = [(x0, 0), (x0, 24), (-1668, 27), (-1640, 22), (-1560, 22), (-1530, 27), (-1492, 27), (x1, 18), (x1, 0)]
    slots = [hole(x, 13, 3.6, 4) for x in (-1694, -1682, -1628, -1616, -1540, -1528)]
    slots += [hole(x, 12, 5) for x in (-1655, -1594, -1579, -1512)]
    web = poly(edge, slots).extrude(2)
    d, n = np.array([0, .894, .447]), np.array([0, -.447, .894])
    web = web.transform(np.c_[[1, 0, 0], d, n, [0, 787, 174]])
    lip = rbox((x0, 785.6, 173), (x1, 787.8, 180), .8)
    ears, bolts = [], []
    for x, y, z in BOSS[:2]:
        c = CrossSection.batch_hull([CrossSection.circle(15, 40).translate([x, z]), poly([(x-20, 175), (x+20, 175), (x+20, 180), (x-20, 180)])])
        ears.append(flat(c, y, y+2.4))
        bolts.append(cylinder((x, y+2, z), (x, y+4, z), 9, n=28)+nut((x, y+3.5, z), (x, y+10, z), 13))
    tab = upright(poly([(180, 740), (202, 740), (204, 791.4), (180, 791.4)], [poly([(186, y), (198, y), (198, y+7), (186, y+7)]) for y in (752, 766)]), -1727, -1725)
    tab += rbox((-1727, 789, 180), (-1704, 791.4, 204), .8)
    pad = [Manifold.cube([24, 13, 3]).transform(np.c_[[1, 0, 0], d, n, np.array([x, 787, 174])+d*6+n*1.6]) for x in (-1634, -1546)]
    clip = rbox((-1618, 790.5, 147), (-1602, 801.5, 173), 2)
    for z in (155.5, 164):
        clip += rbox((-1615, 799, z-1.5), (-1605, 808, z+1.5), 1)
    clip += rbox((-1612, 778, 149), (-1608, 792, 152), 1)
    yellow = rbox((-1731, 741, 184), (-1724, 750, 198), 1.5)
    return {GALV: [union([web, lip, tab]+ears)], ZINC: bolts, WHITE: [clip], BRAID: pad+[yellow]}


def returns():
    """816: patru furtunuri textile crem, în arc deasupra marginii capacului."""
    out = []
    for a, b in zip(HEAD[:-1], HEAD[1:]):
        m, e = (a+b)/2, 33
        t = np.linspace(np.pi, 0, 15)
        arc = [(m+e*np.cos(q), 793+(38 if a == HEAD[1] else 33)*np.sin(q), 100-3*np.sin(q)) for q in t]
        p = smooth_path([(a+14, 757, 95), (a+24, 757.5, 96), (m-e, 766, 99), arc[0]], 4, 9)
        q = smooth_path([arc[-1], (m+e, 766, 99), (b-24, 757.5, 96), (b-14, 757, 95)], 4, 9)
        out.append(sweep(np.vstack([p[:-1], arc, q[1:]]), circle(4.3, 14)))
    return out


def breather():
    """800: cotul cu garnitură din capac, manșonul gofrat și furtunul care coboară printre injectoarele 2 și 3."""
    o = np.array([-1598., 801, 5])
    cap = turned([(-2, 21), (3, 21), (5, 18), (5, 15), (28, 15), (31, 13)], o, (0, 1, 0), 40)
    path = smooth_path([(-1598, 821, 5), (-1580, 823, 45), (-1541, 816, 80), (-1536, 803, 110), (-1545, 772, 134), (-1561, 771, 165), (-1561, 771, 204)], 2.2, 20)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    r = np.where(s < 26, 13, np.where(s < 62, 11.6+1.1*np.sin(2*np.pi*(s-26)/6), 10.6))
    hose = tube(path, r)
    q = np.searchsorted(s, s[-1]-52)
    d = path[q+1]-path[q]
    d /= np.linalg.norm(d)
    band_ = turned([(-5, 10.4), (-5, 11.7), (5, 11.7), (5, 10.4)], path[q], d, 40)
    side = np.cross(d, [0, 1, 0])
    screw = cylinder(path[q]+[0, 12.5, 0]-side*7, path[q]+[0, 12.5, 0]+side*7, 3, n=16)
    return {RUBBER: [hose, cap], ZINC: [band_+screw]}


def tube(path, r, n=28):
    """Tub rotund cu rază variabilă."""
    from intake import ovals
    return ovals(path, r, r, n)


def lever_group():
    """1135 și 1136: placa pe tubul 4, axul în bucșă de plastic crem, pârghia de tablă cu arc și microîntrerupătorul."""
    arm = poly([(150, 762), (180, 762), (196, 777), (214, 777), (216, 799), (236, 799), (236, 829), (208, 829), (184, 806), (168, 796), (150, 782)],
               [hole(160, 772, 2.6), hole(208, 818, 2.6), hole(190, 792, 2.6)])
    plate = upright(arm.offset(-3).offset(3), -1354, -1352)
    c = poly([(-1386, 799), (-1352, 799), (-1352, 829), (-1378, 829), (-1386, 821)], [poly([(-1378, 806), (-1362, 806), (-1362, 822), (-1378, 822)])])
    flange = c.extrude(2.2).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 234]], float))
    x, y, z = BOSS[2]
    foot = flat(CrossSection.batch_hull([CrossSection.circle(12, 32).translate([x, z]), poly([(-1354, 192), (-1352, 192), (-1352, 213), (-1354, 213)])]), y, y+2.4)
    seat = flat(CrossSection.batch_hull([CrossSection.circle(12, 32).translate([-1336, 168]), poly([(-1354, 158), (-1352, 158), (-1352, 179), (-1354, 179)])]), 764, 766.4)
    bolt = cylinder((x, y+2, z), (x, y+4, z), 9, n=28)+nut((x, y+3.5, z), (x, y+10, z), 13)
    rivets = [cylinder((-1357, yy, zz), (-1350, yy, zz), 3.6, n=18) for zz, yy in ((160, 772), (208, 818))]
    switch = rbox((-1351, 806, 190), (-1332, 822, 226), 1.5)
    plug = rbox((-1349, 821, 199), (-1334, 838, 221), 1.5)+rbox((-1347, 836, 203), (-1336, 842, 217), 1)
    bracket = {GALV: [union([plate, flange, foot, seat])], ZINC: [bolt]+rivets, PLASTIC: [plug], CAST: [switch]}

    sleeve = turned([(0, 12), (6, 12), (8, 9.5), (46, 8), (47, 11)], (-1336, 767, 168), (0, 1, 0), 36)
    head = rbox((-1350, 812, 152), (-1322, 826, 184), 5)+rbox((-1347, 825, 155), (-1325, 829, 181), 5)
    for zz in (159, 177):
        head -= box((-1352, 818, zz-1), (-1320, 821, zz+1))
    shaft = cylinder((-1336, 700, 168), (-1336, 768, 168), 4, n=20)
    low = flat(CrossSection.batch_hull([CrossSection.circle(8, 28).translate([-1336, 168]), CrossSection.circle(6, 28).translate([-1336, 205])]), 698, 701.5)
    blade = poly([(121, 797), (134, 794), (150, 806), (164, 808), (164, 830), (150, 836), (138, 834), (128, 818), (121, 812)], [hole(144, 824, 2.8), hole(131, 804, 2.8), hole(154, 816, 2.4)])
    blade = upright(blade.offset(-3).offset(3), -1359, -1357)
    lip = Manifold.batch_hull([box((-1381, 799, 121), (-1357, 812, 123))])
    lip -= cylinder((-1370, 804, 118), (-1370, 804, 126), 2.4, n=16)
    top = rbox((-1359, 829, 148), (-1330, 831.4, 164), .8)
    a = np.linspace(0, 2*np.pi*6, 97)
    spring = sweep(np.c_[-1376+4*np.cos(a), 809+4*np.sin(a), np.linspace(107, 120, len(a))], circle(.8, 8))
    lever = {GALV: [union([blade, lip, top])], STEEL: [shaft, low, spring], BRAID: [union([sleeve, head])]}
    return bracket, lever


def cable():
    """1134: miezul spre pârghie, dopul pătrat, reglajul alb, cămașa și manșonul gros spre peretele despărțitor."""
    a = np.array([-1370., 814, 235])
    grommet = rbox((-1377.5, 806.5, 224), (-1362.5, 821.5, 233.6), 2, axis=2)+rbox((-1375, 809, 233), (-1365, 819, 240), 2, axis=2)
    white = turned([(0, 3), (0, 4.2), (9, 4.2), (9, 3)], a-[0, 0, 20], (0, 0, 1), 20)
    body = turned([(5, 5), (16, 5), (17, 7.5), (32, 7.5), (35, 5)], a, (0, 0, 1), 6)
    core = pipe([a-[0, 0, 18], (-1370, 807, 160), (-1370, 804.5, 134)], 1.3, 30, 10, 8)
    end = turned([(0, 2.5), (1, 4.5), (8, 4.5), (10, 3), (17, 2.2)], (-1370, 804.5, 136), (0, .02, -1), 20)
    outer = [a+[0, 0, 33], (-1368, 816, 292), (-1335, 818, 312), (-1250, 812, 308), (-1196, 772, 301), (-1120, 757, 303), (-1050, 737, 304), (-994, 727, 304)]
    jacket = pipe(outer, 3.6, 26, 14, 6)
    path = smooth_path(outer, 6, 26)
    m = (path[:, 0] > -1322) & (path[:, 0] < -1108)
    sleeve = sweep(path[m], circle(6.5, 18))
    tie = turned([(-2, 6.3), (-2, 7.6), (2, 7.6), (2, 6.3)], path[m][3], path[m][4]-path[m][3], 24)
    return {BLACK: [grommet, end], WHITE: [white, body], BRAID: [core], RUBBER: [jacket, sleeve], PLASTIC: [tie]}


def ball(q, r=7):
    t = np.linspace(0, np.pi, 13)
    return turned([(-r*np.cos(a), max(r*np.sin(a), .05)) for a in t], q, (0, 1, 0), 24)


def rods(atlas):
    """1137 și 1138: tija trece pe sub tuburi până la pârghia de lângă pompă, care pierde brațul de deasupra."""
    a, b = np.array([-1336., 707, 205]), np.array([-1435., 716, 209])
    d = (b-a)/np.linalg.norm(b-a)
    rod = {STEEL: [cylinder(a+d*8, b-d*8, 2.4, n=14)], BLACK: [ball(a, 6.5)+cylinder(a+d*4, a+d*22, 4, 3.4, 16), ball(b, 6.5)+cylinder(b-d*4, b-d*22, 4, 3.4, 16)]}
    c = CrossSection.batch_hull([CrossSection.circle(6, 24).translate([-1435, 700]), CrossSection.circle(7.5, 24).translate([-1435, 740])])
    arm = c.extrude(3).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 218.5]], float))
    return rod, (kept(atlas, 1138, lambda lo, hi, m: m == STEEL), {GALV: [arm]})


def eye():
    """Urechea de ridicare din spatele chiulasei."""
    c = CrossSection.batch_hull([CrossSection.circle(15, 40).translate([126, 838]), poly([(108, 738), (146, 738), (146, 744), (108, 744)])])
    c -= CrossSection.batch_hull([CrossSection.circle(6.5, 28).translate([126, 838]), CrossSection.circle(6.5, 28).translate([126, 795])])
    plate = upright(c, -1262, -1258)+rbox((-1262, 736.5, 96), (-1236, 740.5, 128), 1)
    return {GALV: [plate], ZINC: [cylinder((-1246, 740, 112), (-1246, 742, 112), 9, n=28)+nut((-1246, 741.5, 112), (-1246, 749, 112), 13)]}


def update(atlas):
    nuts = lambda lo, hi, m: hi[1]-lo[1] < 60
    for k, i in enumerate(LINES):
        put(atlas, i, {GALV: [line(k)]}, kept(atlas, i, nuts))
    put(atlas, 818, rail(), atlas.parts(818))
    put(atlas, 816, {BRAID: returns()}, kept(atlas, 816, lambda lo, hi, m: hi[0]-lo[0] < 30))
    put(atlas, 800, breather(), [])
    bracket, lever = lever_group()
    rod, (old, arm) = rods(atlas)
    put(atlas, 1134, cable(), [])
    put(atlas, 1135, bracket, [])
    put(atlas, 1136, lever, [])
    put(atlas, 1137, rod, [])
    put(atlas, 1138, arm, old)
    put(atlas, 797, eye(), atlas.parts(797))
    loop = 'Urcă de la injector spre spate, se întoarce în buclă și coboară în fascicul prin fața galeriei; piulițele sunt cele vechi'
    return {
        **{i: loop for i in LINES[:3]},
        1322: 'Trece peste marginea galeriei și coboară printre tuburile 3 și 4; piulițele sunt cele vechi',
        1328: 'Coboară printre tuburile 4 și 5; partea de sus este mai joasă, sub pârghia accelerației',
        818: 'Suport zincat perforat pe tuburile 1 și 3, clemă albă și cleme galbene; colierele vechi de la pompă sunt păstrate',
        816: 'Patru furtunuri textile crem, în arc între injectoare; capetele sunt cele vechi',
        800: 'Cot cu garnitură în capac, manșon gofrat și furtun care coboară pe sub conductele de injecție',
        1134: 'Miez, dop pătrat, reglaj alb, cămașă neagră și manșon spre peretele despărțitor',
        1135: 'Placă zincată pe tubul 4, cu flanșă pentru cablu și microîntrerupător',
        1136: 'Ax în bucșă de plastic crem, pârghie de tablă cu arc și braț inferior',
        1137: 'Tijă scurtă cu articulații sferice, pe sub tubul 4',
        1138: 'Axul vechi, cu braț scurt sub galerie',
        797: 'Chiulasa veche, cu urechea de ridicare din spate',
    }
