"""Fața motorului: carcasa distribuției 801, pompa de vacuum 967 și traseele ei, termostatul 803 cu furtunul 975,
pompa hidraulică ASD 1411 și rezervorul ei 1412.

Formele vin din fotografiile proprietarului și din piesele 25361 (pompă de vacuum), 25363 (racord termostat),
28496 (pompă hidraulică A 116 236 00 08) și 32521 (rezervor de ulei hidraulic A 000 989 91 03). Cotele sunt estimate.
"""
from manifold3d import Manifold, Mesh
from bay import *

COVER, HOSE_GREEN = 113, None
GREEN = dict(name='Etichetă verde ulei hidraulic', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.09, .23, .16, 1], metallicFactor=0, roughnessFactor=.5))
GASKET, FACE = 724., -1813.
ARM = 106.                                   # capătul brațului capacului; fotografiile dau z 85–105
CAM = np.array([-1812., 738., 0.])                       # capătul arborelui cu came
BOTTLE = np.array([-1852., 44., -360.])                 # triangulat; numerele de mai jos sunt cotele buteliei în locul vechi, cu 44 mm mai jos
ASD_LINE = [(-1858, 722, -232), (-1832, 703, -270), (-1807, 692, -297), (-1782, 685, -320), (-1757, 678, -343), (-1729, 676, -360), (-1701, 684, -364), (-1677, 692, -361), (-1643, 690, -361),
            (-1602, 680, -364), (-1563, 674, -365), (-1520, 671, -368), (-1483, 675, -368)]      # din cele două fotografii, eroare între raze sub 2 mm
SUCTION = np.array([-1838., 671., -66.])                  # capătul țevii de aspirație, sub pompă
LIFT = np.array([0., 28., -21.])                          # termostatul stă mai sus și mai spre motor decât în prima variantă; triangulat
OUT_T = np.array([-1845., 690., 181.])+LIFT                   # ieșirea termostatului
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


# ---------------------------------------------------------------- carcasa distribuției
def timing_case(atlas):
    """801: partea de sus nu mai este un arc în fața capacului, ci o masă plană sub garnitură, lungă cât brațul în L."""
    body = solid_of(atlas, 801, CAST).trim_by_plane([0, -1, 0], -(GASKET-2))
    shelf = hull([(x, y, z) for x in (-1812, -1761) for y, z in ((722, 40), (722, 118), (690, 118), (640, 131), (640, 40))])
    shelf += hull([(x, y, z) for x in (-1812, -1761) for y, z in ((722, -60), (722, -104), (708, -104), (672, -86), (672, -60))])
    # Locul termostatului: marginea carcasei coboară lângă capătul brațului.
    pocket = CrossSection([[(112, 760), (113, 700), (121, 677), (190, 677), (190, 760)]])
    pocket = pocket if pocket.area() > 1 else CrossSection([[(190, 760), (190, 677), (121, 677), (113, 700), (112, 760)]])
    solid = body+shelf-pocket.extrude(80).transform(np.array([[0, 0, 1, -1830], [0, 1, 0, 0], [1, 0, 0, 0]], float))
    # Buza prelucrată de lângă capac și urechea turnată din capătul ei, cu scobitura din față.
    lip = rbox((-1811, 700, ARM+2.6), (-1757, 750, ARM+11), 3)-cylinder((-1764, 750, ARM+12), (-1764, 740, ARM+12), 5.5, n=28)
    ear = hull([(x, y, z) for x, z in ((-1803, ARM+6), (-1781, ARM+6), (-1801, 141), (-1797, 145), (-1786, 145), (-1782, 141)) for y in (741.5, 750)]+[(x, 712, z) for x in (-1802, -1784) for z in (ARM+6, ARM+9)])
    ear -= Manifold.sphere(1, 40).scale([8.5, 6.5, 11]).translate([-1804, 745, 129])
    machined = hull([(x, y, z) for x, z in ((-1799, ARM+9), (-1783, ARM+9), (-1798, 141), (-1785, 142)) for y in (749.5, 750.3)])
    solid += lip+ear+machined
    # Suportul negru, piulița și ochiul de sârmă groasă din fața capătului de braț.
    side = lambda c, x0, x1: c.extrude(x1-x0).transform(np.array([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]], float))
    shape = [(70, 713), (69, 727), (98, 746), (118, 745), (122, 735), (117, 726), (100, 722), (84, 709)]
    shape = CrossSection([shape]) if CrossSection([shape]).area() > 1 else CrossSection([shape[::-1]])
    bracket = side(shape.offset(-3).offset(3)-CrossSection.circle(5.2, 28).translate([82, 722]), -1819.4, -1815.4)
    stud = np.array([-1811., 735, 111.5])
    spacer = cylinder(stud, stud-[4.6, 0, 0], 8, n=28)
    fixing = nut(stud-[8.2, 0, 0], stud-[15.5, 0, 0], 15, 1)+cylinder(stud-[8.2, 0, 0], stud-[19.5, 0, 0], 4, n=20)
    loop = pipe([(-1821.5, 742, 121), (-1822, 751, 112), (-1822, 749, 98), (-1822, 741, 88), (-1822, 737, 91), (-1821.8, 743, 101), (-1821.5, 742, 108)], 2.3, 4.5, 12, 3)
    keep = [p for p in atlas.parts(801) if p['material'] != CAST]
    return keep, {CAST: [solid], BLACK: [bracket, spacer], ZINC: [fixing], GALV: [loop]}


# ---------------------------------------------------------------- pompa hidraulică ASD
def ray(a):
    return np.array([0, np.sin(np.radians(a)), np.cos(np.radians(a))])


def asd_pump():
    """Cilindru prelucrat cu capac turnat: șaisprezece nervuri radiale, șase șuruburi, racord de presiune și racord de aspirație."""
    flange = turned([(0, 55), (4, 55), (5, 54), (7, 54)], CAM, AX, 80)
    ears = [CAM+ray(18)*66, CAM+ray(198)*69]                          # flanșa se subțiază tangent spre cele două urechi
    round_ = lambda c, q: [c+AX*h+ray(a)*q for h in (0, 6.4) for a in range(0, 360, 6)]
    flange += union([hull(round_(CAM, 54)+round_(e, 8)) for e in ears])
    bolts = [nut(e+AX*6, e+AX*12, 11) for e in ears]
    body = turned([(6, 50), (32, 50), (33, 49), (33, 46.5), (35.5, 46.5)], CAM, AX, 96)
    lid = turned([(35, 50.5), (36, 51.6), (43, 51.6), (45, 50), (45, 44.5), (43, 43.5), (44.5, 14.5), (52, 14.5), (53, 13.5), (53, .5)], CAM, AX, 96)
    for k in range(16):
        d = ray(11+k*22.5)
        w = np.cross(AX, d)
        lid += hull([CAM+AX*h+d*r+w*s for r, top in ((10, 52.5), (48, 44.8)) for h in (41, top) for s in (-1.7, 1.7)])
    screws = []
    for k in range(6):
        q = CAM+ray(33+k*60)*41
        lid += cylinder(q+AX*38, q+AX*47, 8.2, n=28)
        lid -= cylinder(q+AX*41, q+AX*60, 6.3, n=24)+hull([q+AX*h-ray(33+k*60)*d+np.cross(AX, ray(33+k*60))*w for h in (42.5, 60) for d in (0, 12) for w in (-6.3, 6.3)])
        screws.append(cylinder(q+AX*41, q+AX*47.5, 4.6, n=24)-cylinder(q+AX*44, q+AX*49, 2.4, n=6))
    port = CAM+AX*42
    out = ray(4)
    lid += cylinder(port+out*14, port+out*44, 7.5, 10.5, 32)
    w = np.cross(AX, out)                                            # capătul racordului este un bloc dreptunghiular
    lid += hull([port+out*d+AX*a*k+w*b*k for d, k in ((38, .9), (42, 1), (60, 1), (62, .9)) for a, b in ((-9, -12), (-9, 12), (10, -12), (10, 12), (12, -8), (12, 8))])
    # Țeava din stânga trece pe sub pompă la furtunul de aspirație; cea din dreapta coboară la racordul furtunului gros.
    intake = pipe([port+out*62, port+out*82, port+out*94+[6, -4, 0], (-1838, 728, 95), (-1838, 690, 86), (-1838, 672, 62), (-1838, 671, -30), SUCTION], 6.6, 15, 20, 4)
    fittings = [nut(port+out*62, port+out*74, 17)+cylinder(port+out*73, port+out*79, 6.4, 5, 24)]
    side = ray(142)
    base = CAM+AX*19
    body += cylinder(base+side*42, base+side*56, 15, 12.5, 40)
    head = nut(base+side*68.5, base+side*78, 19)+cylinder(base+side*67.5, base+side*68.7, 11, n=32)
    banjo = turned([(56, 10), (57.5, 11.6), (62, 12.6), (66, 11.6), (67.5, 10), (67.5, .5), (56, .5)], base, side, 40)
    eye = base+side*62
    down = np.array([-.25, -.45, -.86])
    down /= np.linalg.norm(down)
    fittings.append(union([head, banjo, cylinder(eye, eye+down*22, 7.4, 6.6, 28), cylinder(eye+down*21, eye+down*25, 7.6, n=28)]))
    q = np.array([-1856., 722, -112])
    fittings.append(pipe([eye+down*14, eye+down*34, q+[0, 4, 22], q+[0, 0, 6], q-[0, 0, 4]], 5.2, 10, 14, 4))
    ferrule = union([nut(q, q-[0, 0, 12], 18), turned([(12, 8.6), (24, 8.6), (25, 11.2), (27, 12), (62, 12), (64, 10.4)], q, (0, 0, -1), 40)])
    hose = pipe([q-[0, 0, 58], q-[0, 0, 74], (-1857, 722.5, -200), *ASD_LINE], 12.3, 34, 26, 5)
    grey = turned([(0, 12.6), (0, 14.6), (54, 14.6), (54, 12.6)], (-1541, 672.4, -367), (1, 0, 0), 32)     # manșonul textil de la capăt
    end = np.array(ASD_LINE[-1], float)
    fittings.append(union([turned([(-14, 12.6), (-14, 13.8), (2, 13.8), (2, 12.6)], end, (1, 0, 0), 32), nut(end+[2, 0, 0], end+[12, 0, 0], 17), pipe([end+[4, 0, 0], end+[20, 0, 0], (-1450, 655, -364), (-1458, 560, -336), (-1481, 485, -323)], 5, 14, 14, 5)]))
    return {CAST: [flange, lid], MACHINED: [body], STEEL: screws+bolts, GALV: fittings+[intake], 200: [ferrule], RUBBER: [hose], 213: [grey]}, SUCTION


def asd_reservoir(eye):
    """Butelie ovală de plastic, cu trei caneluri, inel verde cu numărul uleiului, capac canelat și trei racorduri."""
    c, up = BOTTLE, (0, 1, 0)
    wide = lambda m: m.translate((-c).tolist()).scale([1.06, 1, 1.06]).translate(c.tolist())
    bottle = wide(turned([(542, 12), (543, 26), (556, 36), (580, 42.5), (606, 44), (612, 45.5), (618, 44), (624, 45.5), (630, 44), (636, 45.5), (642, 44),
                     (676, 44), (688, 42.6), (697, 40), (703, 36), (706, 32), (706, 24)], c, up, 72))
    foot = c+[0, 543, 0]
    bottle += cylinder(foot+[0, 3, 0], foot-[0, 14, 0], 6.5, n=24)
    ring = turned([(705.6, 24), (705.6, 32.4), (701.4, 38.4), (702.4, 38.9), (706.9, 32.6), (706.9, 24)], c, up, 72)
    ring = wide(ring)
    # Numărul uleiului, așezat pe umărul buteliei spre motor.
    text = []
    for k, ch in enumerate('0009899103'):
        a = np.radians(40-(k+(k > 2)*.5+(k > 5)*.5+(k > 7)*.5)*11.2)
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
    out = np.array([-.94, 0, -.34])                                          # racordurile privesc spre far; furtunurile se întorc pe sub ele
    for side, end in ((-1, [(-1927, 754, -366), (-1929, 730, -349), (-1924, 680, -341), (-1899, 590, -338)]), (1, [(-1920, 742, -342), (-1919, 716, -326), (-1913, 666, -318), (-1896, 590, -318)])):
        a = c+[0, 722, 0]+out*17+np.array([-out[2], 0, out[0]])*-7.5*side
        cap += hull([a+[8, -5, -4], a+[8, -5, 4], a+[8, 4, -4], a+[8, 4, 4], a+[-6, 4, -4], a+[-6, 4, 4], a+[-6, -4, 0]])
        cap += cylinder(a, a+out*20, 3.6, n=16)
        s = cylinder(a+out*9, a+out*29, 6.2, 5.4, 24)
        for k in range(12):                                              # striurile mânerului de cauciuc
            r = np.cross(out, [0, 1, 0])*np.cos(k*np.pi/6)+np.array([0, 1, 0])*np.sin(k*np.pi/6)
            s += cylinder(a+out*10+r*6, a+out*28+r*5.4, .7, n=8)
        sleeves.append(s)
        hoses.append(pipe([a+out*14, a+out*36, *end], 3.4, 8, 12, 5))
    suction = pipe([foot+[0, -5, -2], foot-[0, 26, 0], (-1858, 540, -335), (-1850, 520, -290), (-1851, 600, -215), (-1845, 668, -130), eye-[0, 0, 24], eye+[0, 0, 12]], 7.5, 22, 18, 5)
    clamps = [turned([(-4, 7), (-4, 9), (4, 9), (4, 7)], foot-[0, 9, 0], (0, 1, 0), 28)]
    return {'wax': [bottle], 'green': [ring], BLACK: [cap, *sleeves, wide(union(text))], RUBBER: hoses+[suction], GALV: clamps}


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
    first = cut_start(atlas, 1082, lambda c, m: c[:, 2] > 200)
    tee = np.array([-1819.6, 666, 161])
    booster = pipe([(-1837, 741, 206), (-1834, 726, 198), (-1828, 700, 190), (-1822, 680, 172), tee+[0, 1, 1], (-1819.6, 652, 162), (-1819.6, 612, 168), (-1819.6, 575, 179), port+[0, 14, 0], port], 5.3, 16, 18, 5)
    old = cut_start(atlas, 968, lambda c, m: (m == 4) & (c[:, 0] > -1748))
    join = [cylinder(tee-[0, 9, 0], tee+[0, 7, 1], 7.4, n=24)+cylinder(tee, tee+[15, 3, -4], 4.6, n=20)]
    line = pipe([tee+[8, 1.6, -2], tee+[22, 4.4, -7], (-1787, 650, 149), (-1764, 616, 164), (-1744, 608.4, 168.5), (-1736, 607, 170.5)], 3, 12, 12, 5)
    return (first, {RUBBER: [booster]}), (old, {BLACK: [line, *join]})


# ---------------------------------------------------------------- termostatul
def thermostat():
    """Corp turnat pe partea stângă a chiulasei, sub urechea carcasei, cu ieșirea lungă spre față și două racorduri, ca în 25363."""
    lift = lambda m: m.translate(LIFT.tolist())
    body = lift(rings([(653, -1796, -1746, 146, 196, 10), (657, -1798, -1744, 143, 198, 11), (700, -1798, -1744, 143, 198, 11), (707, -1795, -1747, 146, 195, 13), (710.5, -1788, -1754, 153, 188, 12)]))
    body += rings([(680, -1758, -1743, 115, 160, 3), (724, -1758, -1743, 115, 160, 3)])
    tube = lift(turned([(0, 17), (24, 16.5), (34, 16.2), (40, 16.2), (42, 17.6), (45, 17.6), (47, 16), (54, 15.5), (54, 12.5), (20, 12.5), (20, .5)], (-1792, 687.5, 181), AX, 40))
    nozzle = np.array([-1812., 727., 130.])                                # racordul furtunului 1207, sub ureche
    boss = cylinder((-1788, 727, 130), (-1801, 727, 130), 8.5, n=28)
    pipe_ = cylinder((-1800, 727, 130), nozzle, 6, n=20)
    plug = lift(cylinder((-1788, 709, 158), (-1792, 716, 156), 6, n=24)-box((-1800, 714.6, 155.2), (-1780, 720, 156.8)))   # șurubul crestat de pe umăr
    sensor = lift(nut((-1758, 711, 176), (-1758, 720, 176), 13)+cylinder((-1758, 720, 176), (-1758, 727, 176), 4.5, n=20))
    return {ALU: [body+boss, tube], GALV: [pipe_], ZINC: [plug], STEEL: [sensor]}, nozzle


def radiator_hose(atlas):
    """975: cot strâns la termostat, apoi traversează spre aripa stângă, peste puntea ventilatorului, la colierul vechi al radiatorului."""
    keep = [p for p in atlas.parts(975) if p['material'] != RUBBER]
    hose = pipe([(-1824, 715.5, 160), (-1840, 717, 161), (-1854, 717, 173), (-1859, 715, 194), (-1862, 717, 216), (-1865, 724, 245), (-1870, 729, 272), (-1880, 727, 293), (-1893, 715, 302), (-1902, 702, 304), (-1909, 690, 305)], 16.8, 26, 28, 5)
    q = np.array([-1831., 716.2, 160.4])
    band_ = turned([(-6, 17.4), (-6, 19), (6, 19), (6, 17.4)], q, (-1, .06, .03), 48)
    for k in range(9):                                                      # filetul melcat al colierului
        a = np.radians(62+3.4*k)
        band_ += cylinder(q+[-4, 19*np.sin(a), 19*np.cos(a)], q+[4, 19*np.sin(a), 19*np.cos(a)], .45, n=8)
    screw = rbox(q+[-6.5, 13, 13], q+[6.5, 21, 21], 1.5)+cylinder(q+[0, 20, 8], q+[0, 10, 24], 3.4, n=16)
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
    shift(atlas, 1348, [20, 53.5+LIFT[1], 274+LIFT[2]])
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
        801: 'Partea de sus este o masă plană sub garnitura capacului, cu buză prelucrată, ureche turnată, suport negru și ochi de sârmă lângă termostat; restul carcasei este cel vechi',
        803: 'Corp turnat pe partea stângă a chiulasei, cu ieșire lungă spre față și două racorduri',
        967: 'Pompă cu placă rotundă și corp excentric, mutată pe carcasa distribuției, în fața pompei de injecție',
        968: 'Racord în T la furtunul servofrânei; restul traseului este cel vechi',
        975: 'Furtun de la termostat, pe lângă inelul ventilatorului, la radiator; colierul radiatorului este cel vechi',
        1082: 'Capătul din față coboară la pompa de vacuum; restul furtunului este cel vechi',
        1411: 'Piesă nouă: cilindru prelucrat cu capac nervurat, în capătul arborelui cu came, cu racord de presiune și aspirație',
        1412: 'Piesă nouă: butelie de plastic cu caneluri, etichetă verde cu numărul uleiului, capac canelat și furtune',
    }
