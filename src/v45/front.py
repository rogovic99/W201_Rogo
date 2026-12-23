"""Fața motorului: capacul în L 798, carcasa distribuției 801, pompa de vacuum 967 și traseele ei, termostatul 803 cu furtunul 975,
pompa hidraulică ASD 1411 și rezervorul ei 1412.

Formele vin din fotografiile proprietarului și din piesele 25361 (pompă de vacuum), 25363 (racord termostat),
28496 (pompă hidraulică A 116 236 00 08) și 32521 (rezervor de ulei hidraulic A 000 989 91 03). Cotele sunt estimate.
"""
from manifold3d import Manifold, Mesh
from bay import *

COVER, HOSE_GREEN = 113, None
GREEN = dict(name='Etichetă verde ulei hidraulic', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.09, .23, .16, 1], metallicFactor=0, roughnessFactor=.5))
GASKET, FACE = 724., -1813.
CAM = np.array([-1812., 738., 0.])                       # capătul arborelui cu came
BOTTLE = np.array([-1846., 0., -350.])
SUCTION = np.array([-1838., 671., -66.])                  # capătul țevii de aspirație, sub pompă
OUT_T = np.array([-1845., 690., 181.])                   # ieșirea termostatului
AX = np.array([-1., 0, 0])


def solid_of(atlas, i, material):
    """Primitiva veche, sudată pe poziții, ca solid pe care se pot face tăieturi."""
    found = [p for p in atlas.parts(i) if p['material'] == material]
    assert len(found) == 1
    v, _, f, _, _ = atlas.data_of(found[0])
    u, inverse = np.unique(v.round(3), axis=0, return_inverse=True)
    f = inverse.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return Manifold(Mesh(u.astype('f4'), f.astype('u4')))


def rings(rows):
    """Înfășurătoare a unor dreptunghiuri rotunjite (y sau funcție de z, x0, x1, z0, z1, rază)."""
    pts = []
    for y, x0, x1, z0, z1, r in rows:
        q = rounded(x1-x0, z1-z0, r, 6)+[(x0+x1)/2, (z0+z1)/2]
        pts.append(np.c_[q[:, 0], y(q[:, 1]) if callable(y) else np.full(len(q), y), q[:, 1]])
    return hull(np.vstack(pts))


# ---------------------------------------------------------------- capacul în L și carcasa distribuției
def cover():
    """Partea din față: lată cât capacul, plus brațul spre pompa de injecție, cu creasta care coboară spre capăt."""
    main = rings([(GASKET+1, FACE, -1690, -107, 103, 9), (738, FACE, -1690, -107, 103, 10), (770, FACE+4, -1690, -102, 98, 14),
                  (790, FACE+5, -1690, -95, 91, 16), (800, FACE+9, -1690, -87, 83, 16), (804, FACE+16, -1690, -79, 75, 16)])
    # Creasta din față îmbracă pinionul și lanțul; bușonul stă într-un locaș decupat în ea.
    main -= turned([(794.5, 51), (803, 53), (812, 53)], (-1667, 0, -24), (0, 1, 0), 72)
    crest = lambda top: lambda z: np.minimum(top, top-.2*(z-62))
    arm = rings([(GASKET+1, FACE, -1750, 0, 172, 11), (738, FACE, -1750, 0, 172, 12), (756, FACE+4, -1751, 0, 169, 13),
                 (crest(784), FACE+11, -1755, 0, 161, 14), (crest(791), FACE+21, -1762, 0, 152, 14)])
    solid = main+arm
    # Colțul dintre braț și corp este racordat.
    solid += hull([(x, y, z) for x, z in ((-1752, 98), (-1752, 122), (-1728, 98)) for y in (GASKET+1, 764)]+[(-1754, 776, 98), (-1754, 776, 106), (-1742, 776, 96)])
    # Interiorul gol, prin care trec pinionul, lanțul și patina.
    hollow = rings([(GASKET-4, -1809, -1755, -64, 118, 6), (740, -1809, -1755, -64, 112, 6), (795, -1804, -1755, -62, 62, 6), (801, -1801, -1757, -56, 56, 6)])
    solid -= hollow-cylinder((FACE+8, 700, 113), (FACE+8, 810, 113), 17.5, n=40)
    solid -= box((-1746, 700, -130), (-1600, 787, 97))                 # în spate rămâne capacul vechi
    solid -= cylinder((-1811.5, 738, 0), (-1800, 738, 0), 20, n=40)
    bolts = []
    for z in (-84, 113):                                 # locașurile șuruburilor din fața înclinată
        solid -= cylinder((FACE+9, 739, z), (FACE-3, 805, z), 13, 15, 40)
        bolts.append(nut((FACE+10, 739, z), (FACE+10, 746, z), 13)+cylinder((FACE+10, 737.5, z), (FACE+10, 740, z), 9.5, n=28))
    seal = rings([(GASKET-2, FACE-1, -1700, -108, 104, 10), (GASKET+1.4, FACE-1, -1700, -108, 104, 10)])
    seal += rings([(GASKET-2, FACE-1, -1748.5, 0, 173.5, 12), (GASKET+1.4, FACE-1, -1748.5, 0, 173.5, 12)])
    seal -= box((-1806, 700, -90), (-1600, 740, 97))+box((-1806, 700, 90), (-1757, 740, 118))
    return {COVER: [solid], STEEL: bolts, RUBBER: [seal]}


def timing_case(atlas):
    """801: partea de sus nu mai este un arc în fața capacului, ci o masă plană sub garnitură, lungă cât brațul în L."""
    body = solid_of(atlas, 801, CAST).trim_by_plane([0, -1, 0], -(GASKET-2))
    shelf = hull([(x, y, z) for x in (-1812, -1761) for y, z in ((722, 40), (722, 173), (708, 173), (690, 150), (640, 131), (640, 40))])
    shelf += hull([(x, y, z) for x in (-1812, -1761) for y, z in ((722, -60), (722, -104), (708, -104), (672, -86), (672, -60))])
    # Urechea de ridicare de la capătul brațului.
    eye = rbox((-1778, 713, 168), (-1756, 722, 194), 3)
    eye += hull([(x, y, z) for x, z in ((-1776, 180), (-1776, 190), (-1758, 180), (-1758, 190)) for y in (720, 738)])
    eye -= cylinder((-1767, 730, 170), (-1767, 730, 200), 5, n=24)
    keep = [p for p in atlas.parts(801) if p['material'] != CAST]
    return keep, {CAST: [body+shelf], ALU: [eye]}


# ---------------------------------------------------------------- pompa hidraulică ASD
def ray(a):
    return np.array([0, np.sin(np.radians(a)), np.cos(np.radians(a))])


def asd_pump():
    """Cilindru prelucrat cu capac turnat: șaisprezece nervuri radiale, șase șuruburi, racord de presiune și racord de aspirație."""
    flange = turned([(0, 55), (4, 55), (5, 54), (7, 54)], CAM, AX, 80)
    flange += hull([CAM+AX*h+ray(18)*d+np.array([0, a, 0]) for h in (0, 7) for d, a in ((30, -24), (30, 24), (66, -8), (66, 8))])
    body = turned([(6, 50), (32, 50), (33, 49), (33, 46.5), (35.5, 46.5)], CAM, AX, 96)
    lid = turned([(35, 50.5), (36, 51), (43, 51), (44, 50), (44, 46.5), (43, 46), (44.5, 14.5), (52, 14.5), (53, 13.5), (53, .5)], CAM, AX, 96)
    for k in range(16):
        d = ray(11+k*22.5)
        w = np.cross(AX, d)
        lid += hull([CAM+AX*h+d*r+w*s for r, top in ((10, 52.5), (48, 44.8)) for h in (41, top) for s in (-1.7, 1.7)])
    screws = []
    for k in range(6):
        q = CAM+ray(33+k*60)*41
        lid += cylinder(q+AX*38, q+AX*45, 7.5, n=28)
        lid -= cylinder(q+AX*42, q+AX*60, 5.6, n=24)
        screws.append(cylinder(q+AX*41, q+AX*47.5, 4.6, n=24)-cylinder(q+AX*44, q+AX*49, 2.4, n=6))
    port = CAM+AX*42
    out = ray(4)
    lid += cylinder(port+out*14, port+out*50, 7, 9.5, 28)+cylinder(port+out*50, port+out*63, 11, n=32)
    # Țeava din stânga trece pe sub pompă la furtunul de aspirație; cea din dreapta coboară la racordul furtunului gros.
    intake = pipe([port+out*62, port+out*82, port+out*94+[6, -4, 0], (-1838, 728, 95), (-1838, 690, 86), (-1838, 672, 62), (-1838, 671, -30), SUCTION], 5.5, 13, 16, 4)
    fittings = [nut(port+out*62, port+out*74, 17)+cylinder(port+out*73, port+out*79, 6.4, 5, 24)]
    side = ray(142)
    base = CAM+AX*19
    body += cylinder(base+side*42, base+side*57, 10, n=32)
    fittings.append(nut(base+side*57, base+side*65, 19)+cylinder(base+side*65, base+side*77, 8.5, n=32)+nut(base+side*77, base+side*86, 19))
    eye = base+side*71
    down = np.array([-.25, -.45, -.86])
    down /= np.linalg.norm(down)
    fittings.append(cylinder(eye, eye+down*22, 6, n=24))
    q = np.array([-1856., 722, -112])
    fittings.append(pipe([eye+down*14, eye+down*34, q+[0, 4, 22], q+[0, 0, 6], q-[0, 0, 4]], 4.6, 10, 14, 4))
    ferrule = union([nut(q, q-[0, 0, 12], 18), turned([(12, 8.6), (24, 8.6), (25, 11.2), (27, 12), (62, 12), (64, 10.4)], q, (0, 0, -1), 40)])
    hose = pipe([q-[0, 0, 58], q-[0, 0, 74], (-1850, 735, -222), (-1800, 712, -272), (-1740, 708, -294), (-1640, 706, -297), (-1570, 702, -304), (-1510, 640, -318), (-1484, 540, -322), (-1481, 485, -323)], 10, 34, 22, 6)
    return {CAST: [flange, lid], MACHINED: [body], STEEL: screws+[intake], GALV: fittings, 200: [ferrule], RUBBER: [hose]}, SUCTION


def asd_reservoir(eye):
    """Butelie ovală de plastic, cu trei caneluri, inel verde cu numărul uleiului, capac canelat și trei racorduri."""
    c, up = BOTTLE, (0, 1, 0)
    bottle = turned([(542, 12), (543, 26), (556, 36), (580, 42.5), (606, 44), (612, 45.5), (618, 44), (624, 45.5), (630, 44), (636, 45.5), (642, 44),
                     (676, 44), (692, 42), (701, 38), (706, 32), (706, 24)], c, up, 72)
    foot = c+[0, 543, 0]
    bottle += cylinder(foot+[0, 3, 0], foot-[0, 14, 0], 6.5, n=24)
    ring = turned([(705.6, 24), (705.6, 32.4), (701.4, 38.4), (702.4, 38.9), (706.9, 32.6), (706.9, 24)], c, up, 72)
    # Numărul uleiului, așezat pe umărul buteliei spre motor.
    text = []
    for k, ch in enumerate('0009899103'):
        a = np.radians(66-(k+(k > 2)*.5+(k > 5)*.5+(k > 7)*.5)*11.2)
        rad, tan = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])
        slope = np.array([0, 4.7, 0])-rad*6.3
        slope /= np.linalg.norm(slope)
        n = np.cross(tan, slope)
        n = n if n[1] > 0 else -n
        o = c+[0, 702.6, 0]+rad*38.2
        s, t = -slope, -tan                                          # citit în sensul acelor de ceasornic, cu baza spre capac
        text.append(letters(ch, np.c_[t, s, n, o+slope*5.8-t*1.8], 5.6, .5, .16))
    cap = turned([(700, 29), (701, 30), (716, 30), (718, 28), (718, 14)], c, up, 72)
    for k in range(20):
        a = 2*np.pi*k/20
        q = c+[30*np.cos(a), 0, 30*np.sin(a)]
        cap += cylinder(q+[0, 701, 0], q+[0, 716, 0], 2, n=12)
    cap += turned([(717, 15), (721, 13.5), (727, 15.5), (735, 16.5), (737, 15), (737, .5)], c+[6, 0, 4], up, 48)
    hoses, sleeves = [], []
    for z, end in ((-12, [(-1893, 712, -362), (-1896, 660, -350), (-1897, 590, -336)]), (4, [(-1892, 712, -340), (-1896, 660, -330), (-1896, 590, -318)])):
        a = c+[-17, 722, z]
        cap += hull([a+[8, -5, -4], a+[8, -5, 4], a+[8, 4, -4], a+[8, 4, 4], a+[-6, 4, -4], a+[-6, 4, 4], a+[-6, -4, 0]])
        cap += cylinder(a, a+[-20, 0, 0], 3.6, n=16)
        sleeves.append(cylinder(a+[-9, 0, 0], a+[-25, 0, 0], 5.6, n=20))
        hoses.append(pipe([a+[-14, 0, 0], a+[-34, 0, 0], *end], 3.4, 10, 12, 5))
    suction = pipe([foot+[0, -5, -2], foot-[0, 24, 0], (-1846, 512, -330), (-1850, 520, -290), (-1851, 600, -215), (-1845, 668, -130), eye-[0, 0, 24], eye+[0, 0, 12]], 7.5, 22, 18, 5)
    clamps = [turned([(-4, 7), (-4, 9), (4, 9), (4, 7)], foot-[0, 9, 0], (0, 1, 0), 28)]
    return {'wax': [bottle], 'green': [ring], BLACK: [cap, *sleeves, union(text)], RUBBER: hoses+[suction], GALV: clamps}


# ---------------------------------------------------------------- pompa de vacuum
def vacuum_pump():
    """Placa rotundă prinsă pe carcasa distribuției, corpul excentric cu capac ambutisat și cele două racorduri din 25361."""
    base = np.array([-1812., 462., 160.])
    p = lambda h, y, z: np.array([-1812.-h, y, z])
    plate_ = turned([(0, 43), (6, 43), (7.5, 41.5), (7.5, 35), (4.5, 33)], base, AX, 72)+turned([(0, 36), (5, 36)], base, AX, 48)
    screws = []
    for a in (180, 262, 318):
        q = base+ray(a)*43
        plate_ += cylinder(q, q+AX*7, 8, n=24)
        screws.append(nut(q+AX*7, q+AX*12, 10))
    lobe = [(488, 199, 26), (470, 193, 21), (494, 176, 12), (457, 183, 13)]

    def outline(h, g):
        return [p(h, y+(r+g)*np.sin(t), z+(r+g)*np.cos(t)) for y, z, r in lobe for t in np.linspace(0, 2*np.pi, 40, endpoint=False)]
    body = hull(outline(2, -1)+outline(38, -1))
    cap = hull(outline(37, 1.5)+outline(46, 1.5)+outline(49, -2.5))
    for a in (40, 100, 330):
        q = p(43, 476+30*np.sin(np.radians(a)), 197+30*np.cos(np.radians(a)))
        cap -= rbox(q-[1.3, 9, 9], q+[1.3, 9, 9], 1) if False else cylinder(q-[1.2, 0, 0], q+[1.2, 0, 0], .5, n=8)
    port = p(8.5, 500, 187)
    body += cylinder(port, port+[0, 14, 0], 8, n=28)
    union_ = nut(port+[0, 14, 0], port+[0, 21, 0], 15)+cylinder(port+[0, 20, 0], port+[0, 28, 0], 5.6, n=24)
    small = p(20, 500, 205)
    body += cylinder(small, small+[0, 10, 0], 5.5, n=24)
    nipple = cylinder(small+[0, 9, 0], small+[0, 20, 0], 2.4, 1.6, 16)+cylinder(small+[0, 13, 0], small+[0, 15, 0], 3.1, 2.4, 16)
    return {CAST: [plate_, body], MACHINED: [cap], STEEL: screws, GALV: [union_], FITTING: [nipple]}, port+[0, 20, 0]


def vacuum_lines(atlas, port):
    """1082 coboară între fulii la pompa de vacuum; 968 se leagă de el printr-un T, iar restul traseului este cel vechi."""
    first = cut_start(atlas, 1082, lambda c, m: c[:, 2] > 240)
    tee = np.array([-1819.6, 678, 152.5])
    booster = pipe([(-1846, 733.6, 246), (-1843, 731.5, 236), (-1839, 736, 214), (-1843, 735, 185), (-1826, 734, 151), (-1820, 704, 152.5), tee-[0, 8, -1], (-1819.6, 652, 162), (-1819.6, 612, 168), (-1819.6, 575, 179), port+[0, 14, 0], port], 6.2, 16, 18, 5)
    old = cut_start(atlas, 968, lambda c, m: (m == 4) & (c[:, 0] > -1748))
    join = [cylinder(tee-[0, 11, 0], tee+[0, 11, 0], 7.4, n=24)+cylinder(tee, tee+[13, -9, -8], 4.6, n=20)]
    line = pipe([tee+[7, -5, -4], tee+[17, -13, -10], (-1794, 641, 147), (-1764, 616, 164), (-1744, 608.4, 168.5), (-1736, 607, 170.5)], 3, 12, 12, 5)
    return (first, {RUBBER: [booster]}), (old, {BLACK: [line, *join]})


# ---------------------------------------------------------------- termostatul
def thermostat():
    """Corp turnat pe partea stângă a chiulasei, cu ieșirea lungă spre față și două racorduri, ca în 25363."""
    o = OUT_T
    body = rings([(653, -1796, -1746, 146, 196, 10), (657, -1798, -1744, 143, 198, 11), (707, -1798, -1744, 143, 198, 11), (712, -1794, -1748, 147, 194, 10)])
    body += rings([(660, -1759, -1743, 107, 160, 3), (704, -1759, -1743, 107, 160, 3)])
    tube = turned([(0, 17), (24, 16.5), (40, 16.2), (47, 16.2), (49, 17.6), (52, 17.6), (54, 16), (64, 15.5), (64, 12.5), (20, 12.5), (20, .5)], (-1792, 687.5, 181), AX, 40)
    nozzle = np.array([-1799., 721., 183.])
    boss = cylinder((-1786, 706, 183), (-1786, 717, 183), 9, n=28)+cylinder((-1788, 713, 183), nozzle, 7.5, n=24)
    pipe_ = cylinder(nozzle, nozzle+[-14, 6, 0], 6, n=20)
    screws = [nut((x, 711, z), (x, 717, z), 10) for x, z in ((-1786, 155),)]
    sensor = nut((-1752, 711, 156), (-1752, 718, 156), 13)+cylinder((-1752, 718, 156), (-1752, 725, 156), 4.5, n=20)
    return {ALU: [body+boss, tube], GALV: [pipe_], STEEL: screws, FITTING: [sensor]}, nozzle+[-6, 2.6, 0]


def radiator_hose(atlas):
    """975: pornește de la termostat, urcă pe lângă inelul ventilatorului și ajunge la colierul vechi al radiatorului."""
    keep = [p for p in atlas.parts(975) if p['material'] != RUBBER]
    hose = pipe([(-1829, 687.5, 181), (-1846, 690, 182), (-1853, 706, 195), (-1870, 726, 215), (-1888, 712, 246), (-1889, 692, 286), (-1909, 690, 305)], 18, 24, 28, 5)
    q = np.array([-1838., 688.6, 181.5])
    band_ = turned([(-6, 17.6), (-6, 19.4), (6, 19.4), (6, 17.6)], q, (-1, .1, 0), 48)
    screw = rbox(q+[-6, 18.5, -8], q+[6, 27, 8], 1.5)+cylinder(q+[0, 24, -13], q+[0, 24, 10], 3.2, n=16)
    return keep, {RUBBER: [hose], GALV: [band_, screw]}


def shift(atlas, i, d):
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = [atlas.place(p, atlas.data_of(p)[0]+np.asarray(d, float)) for p in atlas.parts(i)]


def add_nodes(atlas, rows):
    """Două poziții noi, fără corespondență EPC: planșele din proiect nu cuprind grupa hidraulică ASD."""
    for i, name, group, label, offset in ((1411, 'Pompă hidraulică ASD', 'Motor și răcire', 'Pompă hidraulică ASD și racorduri', [-.25, .1, 0]),
                                          (1412, 'Rezervor ulei hidraulic ASD', 'Compartiment motor', 'Rezervor, capac și furtune', [-.2, .35, .2])):
        assert len(atlas.g['nodes']) == i
        atlas.g['nodes'].append(dict(name=name, mesh=len(atlas.g['meshes']), extras=dict(grupa=group, denumire=label, deplasare=offset, epc='', epc_pos='')))
        atlas.g['meshes'].append(dict(primitives=[]))
        atlas.g['scenes'][0]['nodes'].append(i)
        atlas.data['registry'].append(dict(name=name, group=group, epc=[], offset=offset, faces=0, subs=[dict(name=label, pos=[])]))
        atlas.data['geo9'][name] = [[]]
        rows.append([str(i), group, name, label]+['']*(len(rows[0])-4))


def update(atlas):
    names = [m['name'] for m in atlas.g['materials']]
    atlas.g['materials'].append(GREEN)
    special = {'wax': names.index('Plastic spălător îngălbenit'), 'green': len(names)}
    put(atlas, 798, cover(), atlas.parts(798))
    keep, group = timing_case(atlas)
    put(atlas, 801, group, keep)
    group, eye = asd_pump()
    put(atlas, 1411, group)
    put(atlas, 1412, {special.get(m, m): s for m, s in asd_reservoir(eye).items()})
    group, port = vacuum_pump()
    put(atlas, 967, group)
    for i, (keep, group) in zip((1082, 968), vacuum_lines(atlas, port)):
        put(atlas, i, group, keep)
    put(atlas, 803, thermostat()[0])
    keep, group = radiator_hose(atlas)
    put(atlas, 975, group, keep)
    front = cut_start(atlas, 816, lambda c, m: c[:, 0] > -1713)
    atlas.g['meshes'][atlas.g['nodes'][816]['mesh']]['primitives'] = front
    shift(atlas, 286, [-9, -2, -6])
    shift(atlas, 1348, [20, 53.5, 274])
    shift(atlas, 1343, [-5, 0, 0])
    shift(atlas, 1344, [-5, 0, -6])
    probe = [atlas.place(p, atlas.data_of(p)[0]+[4, -4, -98]) for p in atlas.parts(986) if p['material'] in (3, 6)]
    put(atlas, 986, {8: [pipe([(-1799, 744, -112), (-1801, 730, -122), (-1785, 716, -127), (-1771, 708, -120), (-1771, 700, -118)], 3, 9, 12, 4)]}, probe)
    return {
        286: 'Conectorii vechi, mutați 9 mm spre față, în fața capacului nou',
        986: 'Senzorul vechi, mutat pe fața dreaptă a chiulasei, cu cablu nou',
        1343: 'Amortizorul vechi, mutat 5 mm spre față',
        1344: 'Arcul vechi, mutat 5 mm spre față și 6 mm spre dreapta',
        1348: 'Termostatul vechi, mutat în corpul nou de pe partea stângă',
        798: 'Capac în L, cu brațul din față peste lanțul de distribuție; nervuri, stea și guler ca pe mașina proprietarului',
        801: 'Partea de sus este o masă plană sub garnitura capacului, cu ureche de ridicare; restul carcasei este cel vechi',
        803: 'Corp turnat pe partea stângă a chiulasei, cu ieșire lungă spre față și două racorduri',
        967: 'Pompă cu placă rotundă și corp excentric, mutată pe carcasa distribuției, în fața pompei de injecție',
        968: 'Racord în T la furtunul servofrânei; restul traseului este cel vechi',
        975: 'Furtun de la termostat, pe lângă inelul ventilatorului, la radiator; colierul radiatorului este cel vechi',
        1082: 'Capătul din față coboară la pompa de vacuum; restul furtunului este cel vechi',
        1411: 'Piesă nouă: cilindru prelucrat cu capac nervurat, în capătul arborelui cu came, cu racord de presiune și aspirație',
        1412: 'Piesă nouă: butelie de plastic cu caneluri, etichetă verde cu numărul uleiului, capac canelat și furtune',
    }
