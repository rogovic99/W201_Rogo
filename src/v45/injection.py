"""Injecția și accelerația după fotografiile proprietarului: 797, 816–818, 1134–1138, 1310, 1316, 1322, 1328.

Conductele 1–3 urcă de la injectoare spre spate, se întorc în buclă și coboară în fascicul prin fața galeriei, prinse de un suport
perforat. Conductele 4 și 5 coboară printre tuburi. Cotele sunt estimate; piulițele și racordurile pompei rămân cele vechi.
"""
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from bay import *
from engine import AXIS, PUMP, PUMP_OLD, body, engine, injector, tilted
from head import replace
from intake import BOSS, HEAD

LINES = (817, 1310, 1316, 1322, 1328)
OUTLET = [-1688, -1655, -1622, -1589, -1556]                # axele racordurilor de la pompa de injecție
PORT_Y, PORT_Z = 567+PUMP[0]-PUMP_OLD[0], 177+PUMP[1]-PUMP_OLD[1]
RUN = [(-1676, 94), (-1683, 102), (-1690, 110)]            # x la coborâre și z în fascicul pentru conductele 1–3
CLIP = np.array([-1574., 750, 102])                         # clema albă de pe fascicul; triangulată, reperul motorului
BRAID, IN = 155, 18


def hole(a, b, r, long=0, n=24):
    """Gaură rotundă sau alungită pe a doua axă."""
    q = [CrossSection.circle(r, n).translate([a, b+s]) for s in ((-long, long) if long else (0,))]
    return CrossSection.batch_hull(q)


def upright(c, x0, x1):
    """Profil (z, y) extrudat pe X."""
    return c.extrude(x1-x0).transform(np.array([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]], float))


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
    """Conducta k, în reperul motorului: buclele și fasciculul sunt triangulate, coborârea spre pompă este presupusă."""
    x, o, y0 = HEAD[k], OUTLET[k], PORT_Y
    tip = injector([[x, 780, 106]])[0]
    up = [tip, tip+AXIS*15]
    if k < 3:
        d, w = RUN[k]
        top, side = [-1532, -1499, -1461][k], [80, 80, 78][k]
        path = up+[(x+12, 768, 66), (top-14, 772, side-7), (top, 772, side), (top-2, 770, w), (top-44, 749, w), (d, 749, w), (d, 738, w+4), (d, 700, 122+8*k), (d, y0+73-13*k, 150)]
        path += [(o, y0+66-13*k, PORT_Z), (o, y0+44, PORT_Z)] if k else [(d-6, y0+62, PORT_Z), (o, y0+50, PORT_Z)]
    elif k == 3:
        path = up+[(x-4, 762, 74), (-1401, 763, 86), (-1403, 757, 108), (-1403, 742, 122), (-1403, 690, 132), (-1405, 664, 137), (-1430, 655, 137), (-1560, 650, 137), (o, 646, 150), (o, 632, PORT_Z)]
    else:
        path = up+[(x-3, 758, 76), (x-8, 758, 96), (-1304, 744, 112), (-1304, 700, 126), (-1306, 656, 130), (-1330, 646, 130), (-1530, 640, 130), (o, 638, 148), (o, 628, PORT_Z)]
    return pipe(path+[(o, y0, PORT_Z)], 3, 11, 12, 4)


def rail():
    """818: placa perforată înclinată, urechile de pe tuburile 1 și 3, limba din față și clemele de plastic."""
    x0, x1 = -1712, -1474
    edge = [(x0, 0), (x0, 24), (-1668, 27), (-1640, 22), (-1560, 22), (-1530, 27), (-1492, 27), (x1, 18), (x1, 0)]
    slots = [hole(x, 13, 3.6, 4) for x in (-1694, -1682, -1628, -1616, -1540, -1528)]
    slots += [hole(x, 12, 5) for x in (-1655, -1594, -1579, -1512)]
    web = area(edge, slots).extrude(2)
    d, n = np.array([0, .894, .447]), np.array([0, -.447, .894])
    web = web.transform(np.c_[[1, 0, 0], d, n, [0, 787, 174-IN]])
    lip = rbox((x0, 785.6, 173-IN), (x1, 787.8, 180-IN), .8)
    a, b = BOSS[0], BOSS[1]
    slide = np.array([[.907, 0, 0, a[0]+1701*.907], [0, 1, 0, 9], [0, 0, 1, -145]])            # din locul vechi al suportului în cel triangulat
    tab = upright(area([(180, 740), (202, 740), (204, 791.4), (180, 791.4)], [area([(186, y), (198, y), (198, y+7), (186, y+7)]) for y in (752, 766)]), -1727, -1725)
    tab += rbox((-1727, 789, 180), (-1700, 791.4, 203), .8)
    pad = [Manifold.cube([24, 13, 3]).transform(np.c_[[1, 0, 0], d, n, np.array([x, 787, 174-IN])+d*6+n*1.6]) for x in (-1634, -1546)]
    yellow = rbox((-1731, 741, 184), (-1724, 750, 198), 1.5)
    web, lip, tab, yellow, *pad = [m.transform(slide) for m in (web, lip, tab, yellow, *pad)]
    ears, bolts = [], []
    for x, y, z in (a, b):
        c = CrossSection.batch_hull([CrossSection.circle(15, 40).translate([x, z]), area([(x-22, 12), (x+22, 12), (x+22, 18), (x-22, 18)])])
        ears.append(flat(c, y, y+2.4)+hull([(x+s, h, w) for s in (-20, 20) for h, w in ((y, 16), (y+2.4, 16), (794.6, 11), (797, 11))]))
        bolts.append(cylinder((x, y+2, z), (x, y+4, z), 9, n=28)+nut((x, y+3.5, z), (x, y+10, z), 13))
    # Clema albă stă pe fasciculul celor trei conducte, deci se desenează înclinată odată cu ele.
    clip = rbox(CLIP+[-9, -4.5, -12], CLIP+[9, 3.5, 12], 2)
    for w in (-4, 4):
        clip += rbox(CLIP+[-5, 3, w-1.5], CLIP+[5, 11, w+1.5], 1)
    clip += rbox(CLIP+[-3, -15, -13], CLIP+[2, 0, -10], 1)
    return {GALV: [union([web, lip, tab]+ears)]+bolts, WHITE: [tilted(clip)], BRAID: pad+[yellow]}


def returns():
    """816: patru furtunuri textile crem, în arc deasupra marginii capacului."""
    out = []
    for a, b in zip(HEAD[:-1], HEAD[1:]):
        m, e = (a+b)/2, 33
        t = np.linspace(np.pi, 0, 15)
        arc = [(m+e*np.cos(q), 793+(62 if a == HEAD[1] else 33)*np.sin(q), 100-3*np.sin(q)+(29 if a == HEAD[1] else 9 if a == HEAD[0] else 7)*np.sin(q)) for q in t]
        p = smooth_path([(a+14, 757, 95), (a+24, 757.5, 96), (m-e, 766, 99), arc[0]], 4, 9)
        q = smooth_path([arc[-1], (m+e, 766, 99), (b-24, 757.5, 96), (b-14, 757, 95)], 4, 9)
        out.append(sweep(injector(np.vstack([p[:-1], arc, q[1:]])), circle(4.3, 14)))
    return out


def tube(path, r, n=28):
    """Tub rotund cu rază variabilă."""
    from intake import ovals
    return ovals(path, r, r, n)


PLATE, LEVER = np.array([2., 0, -170]), np.array([22., 0, -188])     # din locul vechi al grupului în cel triangulat (cotă, pârghie)


def lever_group():
    """1135 și 1136: placa pe tubul 4, axul în bucșă de plastic crem, pârghia de tablă cu arc și microîntrerupătorul."""
    arm = area([(150, 762), (180, 762), (196, 777), (214, 777), (216, 799), (236, 799), (236, 829), (208, 829), (184, 806), (168, 796), (150, 782)],
               [hole(160, 772, 2.6), hole(208, 818, 2.6), hole(190, 792, 2.6)])
    plate = upright(arm.offset(-3).offset(3), -1354, -1352)
    c = area([(-1386, 799), (-1352, 799), (-1352, 829), (-1378, 829), (-1386, 821)], [area([(-1378, 806), (-1362, 806), (-1362, 822), (-1378, 822)])])
    flange = c.extrude(2.2).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 234]], float))
    x, y, z = BOSS[2]-PLATE
    foot = flat(CrossSection.batch_hull([CrossSection.circle(12, 32).translate([x, z]), area([(-1354, 204), (-1352, 204), (-1352, 226), (-1354, 226)])]), y, y+2.4)
    sx, _, sz = LEVER-PLATE
    seat = flat(CrossSection.batch_hull([CrossSection.circle(12, 32).translate([-1336+sx, 168+sz]), area([(-1354, 158), (-1352, 158), (-1352, 179), (-1354, 179)])]), 764, 766.4)
    bolt = cylinder((x, y+2, z), (x, y+4, z), 9, n=28)+nut((x, y+3.5, z), (x, y+10, z), 13)
    rivets = [cylinder((-1357, yy, zz), (-1350, yy, zz), 3.6, n=18) for zz, yy in ((160, 772), (208, 818))]
    switch = rbox((-1351, 806, 190), (-1332, 822, 226), 1.5)
    plug = rbox((-1349, 821, 199), (-1334, 838, 221), 1.5)+rbox((-1347, 836, 203), (-1336, 842, 217), 1)
    bracket = {GALV: [union([plate, flange, foot, seat]), bolt]+rivets, PLASTIC: [plug], CAST: [switch]}

    sleeve = turned([(0, 12), (6, 12), (8, 9.5), (46, 8), (47, 11)], (-1336, 767, 168), (0, 1, 0), 36)
    head = rbox((-1350, 812, 152), (-1322, 826, 184), 5)+rbox((-1347, 825, 155), (-1325, 829, 181), 5)
    for zz in (159, 177):
        head -= box((-1352, 818, zz-1), (-1320, 821, zz+1))
    shaft = cylinder((-1336, 733, 168), (-1336, 768, 168), 4, n=20)
    low = flat(CrossSection.batch_hull([CrossSection.circle(8, 28).translate([-1336, 168]), CrossSection.circle(6, 28).translate([-1336, 200])]), 731, 734.5)
    blade = area([(121, 797), (134, 794), (150, 806), (164, 808), (164, 830), (150, 836), (138, 834), (128, 818), (121, 812)], [hole(144, 824, 2.8), hole(131, 804, 2.8), hole(154, 816, 2.4)])
    blade = upright(blade.offset(-3).offset(3), -1359, -1357)
    lip = Manifold.batch_hull([box((-1381, 799, 121), (-1357, 812, 123))])
    lip -= cylinder((-1370, 804, 118), (-1370, 804, 126), 2.4, n=16)
    top = rbox((-1359, 829, 148), (-1330, 831.4, 164), .8)
    a = np.linspace(0, 2*np.pi*6, 97)
    spring = sweep(np.c_[-1376+4*np.cos(a), 809+4*np.sin(a), np.linspace(107, 120, len(a))], circle(.8, 8))
    lever = {GALV: [union([blade, lip, top])], STEEL: [shaft, low, spring], BRAID: [union([sleeve, head])]}
    put_at = lambda g, q: {m: [union(k).translate(q.tolist())] for m, k in g.items()}
    return put_at(bracket, PLATE), put_at(lever, LEVER)


def cable():
    """1134: miezul spre pârghie, dopul pătrat, reglajul alb, cămașa și manșonul gros spre peretele despărțitor."""
    a = np.array([-1370., 814, 235])+PLATE
    grommet = rbox(a-[7.5, 7.5, 11], a+[7.5, 7.5, -1.4], 2, axis=2)+rbox(a-[5, 5, 2], a+[5, 5, 5], 2, axis=2)
    white = turned([(0, 3), (0, 4.2), (9, 4.2), (9, 3)], a-[0, 0, 20], (0, 0, 1), 20)
    body_ = turned([(5, 5), (16, 5), (17, 7.5), (32, 7.5), (35, 5)], a, (0, 0, 1), 6)
    hook = np.array([-1370, 804.5, 134])+LEVER
    core = pipe([a-[0, 0, 18], (a*.5+hook*.5), hook], 1.3, 30, 10, 8)
    end = turned([(0, 2.5), (1, 4.5), (8, 4.5), (10, 3), (17, 2.2)], hook+[0, 0, 2], (0, .02, -1), 20)
    outer = [a+[0, 0, 33], a+[4, 3, 70], (-1330, 824, 190), (-1262, 818, 250), (-1196, 782, 292), (-1120, 757, 303), (-1050, 737, 304), (-994, 727, 304)]
    jacket = pipe(outer, 3.6, 30, 14, 6)
    path = smooth_path(outer, 6, 30)
    m = (path[:, 2] > 140) & (path[:, 0] < -1140)
    sleeve = sweep(path[m], circle(6.5, 18))
    tie = turned([(-2, 6.3), (-2, 7.6), (2, 7.6), (2, 6.3)], path[m][3], path[m][4]-path[m][3], 24)
    return {BLACK: [grommet, end], WHITE: [white, body_], BRAID: [core], RUBBER: [jacket, sleeve], PLASTIC: [tie]}


def ball(q, r=7):
    t = np.linspace(0, np.pi, 13)
    return turned([(-r*np.cos(a), max(r*np.sin(a), .05)) for a in t], q, (0, 1, 0), 24)


MIDDLE = np.array([24., -14., -15])                         # pârghia intermediară 1138, coborâtă odată cu galeria


def rods(atlas):
    """1137 și 1138: tija trece pe sub tuburi până la pârghia de lângă pompă, care pierde brațul de deasupra."""
    a, b = np.array([-1336., 740, 200])+LEVER, np.array([-1435., 716, 209])+MIDDLE
    d = (b-a)/np.linalg.norm(b-a)
    rod = {STEEL: [cylinder(a+d*8, b-d*8, 2.4, n=14)], BLACK: [ball(a, 6.5)+cylinder(a+d*4, a+d*22, 4, 3.4, 16), ball(b, 6.5)+cylinder(b-d*4, b-d*22, 4, 3.4, 16)]}
    c = CrossSection.batch_hull([CrossSection.circle(6, 24).translate([-1435, 700]), CrossSection.circle(7.5, 24).translate([-1435, 740])])
    arm = c.extrude(3).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 218.5]], float))
    return rod, (kept(atlas, 1138, lambda lo, hi, m: m == STEEL), {GALV: [arm]})


def update(atlas):
    nuts = lambda lo, hi, m: hi[1]-lo[1] < 60
    for k, i in enumerate(LINES):                             # piulițele sunt gri, nu galbene, ca în fotografie
        put(atlas, i, {}, [dict(p, material=GALV) if p['material'] == ZINC else p for p in kept(atlas, i, nuts)])
        replace(atlas, i, lambda v: np.where(v[:, 1:2] > 680, injector(v), v+np.r_[0, PUMP-PUMP_OLD]))
        put(atlas, i, {GALV: [line(k)]}, list(atlas.parts(i)))
    put(atlas, 818, rail())
    put(atlas, 816, {}, kept(atlas, 816, lambda lo, hi, m: hi[0]-lo[0] < 30))
    replace(atlas, 816, injector)
    put(atlas, 816, {BRAID: returns()}, list(atlas.parts(816)))
    bracket, lever = lever_group()
    rod, (old, arm) = rods(atlas)
    put(atlas, 1134, cable(), [])
    put(atlas, 1135, bracket, [])
    put(atlas, 1136, lever, [])
    put(atlas, 1137, rod, [])
    put(atlas, 1138, arm, old)
    replace(atlas, 1138, lambda v: v+MIDDLE)
    loop = 'Urcă de la injector spre spate, se întoarce în buclă și coboară în fascicul prin fața galeriei; piulițele sunt cele vechi'
    return {
        **{i: loop for i in LINES[:3]},
        1322: 'Trece peste marginea galeriei și coboară printre tuburile 3 și 4; piulițele sunt cele vechi',
        1328: 'Coboară printre tuburile 4 și 5; partea de sus este mai joasă, sub pârghia accelerației',
        818: 'Suport zincat perforat pe tuburile 1 și 3, clemă albă și cleme galbene',
        816: 'Patru furtunuri textile crem, în arc între injectoare; capetele sunt cele vechi',
        1134: 'Miez, dop pătrat, reglaj alb, cămașă neagră și manșon spre peretele despărțitor',
        1135: 'Placă zincată pe galerie, cu flanșă pentru cablu și microîntrerupător',
        1136: 'Ax în bucșă de plastic crem, pârghie de tablă cu arc și braț inferior',
        1137: 'Tijă scurtă cu articulații sferice, pe sub tubul 4',
        1138: 'Axul vechi, cu braț scurt sub galerie',
    }
