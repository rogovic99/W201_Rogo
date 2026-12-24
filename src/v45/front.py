"""Fața motorului: pompa de vacuum 967 și traseele ei, ieșirea din chiulasă 803 cu furtunul 975,
pompa hidraulică ASD 1411 și rezervorul ei 1412.

Formele vin din fotografiile proprietarului și din piesele 25361 (pompă de vacuum), 25363 (racord termostat),
28496 (pompă hidraulică A 116 236 00 08) și 32521 (rezervor de ulei hidraulic A 000 989 91 03). Cotele sunt estimate.
"""
from manifold3d import Manifold, Mesh
import engine
from bay import *
from engine import PUMP, PUMP_OLD, body
from head import slab

E = engine.engine                            # punct din reperul caroseriei, folosit într-o piesă care se înclină cu motorul

COVER, HOSE_GREEN = 113, None
GREEN = dict(name='Etichetă verde ulei hidraulic', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.09, .23, .16, 1], metallicFactor=0, roughnessFactor=.5))
CAM = np.array([-1807.5, *engine.CAM])                    # capătul arborelui cu came
BOTTLE = np.array([-1785., -8., -476.])                 # triangulat; numerele de mai jos sunt cotele buteliei în primul ei loc
ASD_LINE = [(-1848, 695, -296), (-1826, 684, -322), (-1790, 675, -358), (-1747, 663, -394), (-1700, 648, -431), (-1653, 641, -457), (-1612, 644, -458), (-1575, 655, -444),
            (-1538, 660, -435), (-1497, 657, -433), (-1453, 648, -432), (-1409, 650, -432)]      # triangulat în fotografii, în reperul caroseriei
SUCTION = np.array([-1838., 695., -74.])                  # capătul țevii de aspirație, sub pompă
FIRST = np.array([-1852., 44., -360.])                    # primul loc al buteliei
ELBOW = np.array([-1800., 684., 184.])                    # ieșirea spre radiator, pe limba chiulasei; triangulată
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
    intake = pipe([port+out*62, port+out*82, port+out*94+[6, -4, 0], (-1838, 751, 88), (-1838, 713, 79), (-1838, 696, 54), (-1838, 695, -38), SUCTION], 6.6, 15, 20, 4)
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
    q, r = E([-1853., 703, -212]), E([-1853., 702, -275])                    # mufa sertizată, măsurată în ambele fotografii
    aim = (r-q)/np.linalg.norm(r-q)
    fittings.append(pipe([eye+down*14, eye+down*30, q-aim*18, q-aim*4, q+aim*4], 5.2, 10, 14, 4))
    ferrule = union([nut(q, q+aim*12, 18), turned([(12, 8.6), (24, 8.6), (25, 11.2), (27, 12), (62, 12), (64, 10.4)], q, aim, 40)])
    line = E(np.array(ASD_LINE, float))
    hose = pipe([q+aim*58, q+aim*74, *line], 12.3, 34, 26, 5)
    path = smooth_path(line, 5, 34)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    m = (far > far[-1]-62) & (far < far[-1]-8)
    grey = sweep(path[m], circle(14.4, 28))                                  # manșonul textil de la capăt
    end, d = line[-1], line[-1]-line[-2]
    d = d/np.linalg.norm(d)
    fittings.append(union([turned([(-14, 12.6), (-14, 13.8), (2, 13.8), (2, 12.6)], end, d, 32), nut(end+d*2, end+d*12, 17), pipe([end+d*4, end+d*20, E((-1385, 634, -430)), E((-1400, 560, -400)), E((-1440, 485, -340))], 5, 14, 14, 5)]))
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
        hoses.append(pipe([a+out*14, a+out*36, *(np.array(end, float)+BOTTLE-FIRST)], 3.4, 8, 12, 5))
    a, b = body(eye-[0, 0, 24]), body(eye+[0, 0, 12])
    suction = pipe([foot+[0, -5, -2], foot-[0, 26, 0], (-1800, 480, -440), (-1836, 472, -385), (-1846, 530, -315), (-1845, 612, -262), a+(a-b)*.6, a, b], 7.5, 22, 18, 5)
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
    first = cut_start(atlas, 1082, lambda c, m: c[:, 2] > 172)
    p = body(port+[0, *(PUMP-PUMP_OLD)])
    q = body(port+[0, *(PUMP-PUMP_OLD)]+[0, 14, 0])
    tee = np.array([-1821., 662, 131])
    booster = pipe([(-1833, 713, 176), (-1828, 700, 156), (-1822, 687, 140), tee+[0, 1, 1], (-1820, 640, 128), q, p], 5.3, 16, 18, 5)
    old = cut_start(atlas, 968, lambda c, m: (m == 4) & (c[:, 0] > -1700))
    join = [cylinder(tee-[0, 9, 1], tee+[0, 7, 2], 7.4, n=24)+cylinder(tee, tee+[13, 3, 8], 4.6, n=20)]
    line = pipe([tee+[6, 1.6, 3], tee+[16, 4.4, 10], (-1790, 663, 172), (-1764, 650, 190), (-1730, 640, 190), (-1700, 634, 187)], 3, 12, 12, 5)
    return (first, {RUBBER: [booster]}), (old, {BLACK: [line, *join]})


# ---------------------------------------------------------------- ieșirea spre radiator
NOZZLE = np.array([-1808., 706., 148.])                                # racordul furtunului 1207, sub ureche; reperul motorului


def outlet():
    """803: cot turnat pe limba chiulasei, prin care pleacă furtunul de sus al radiatorului (20.10-005/1, poziția 3)."""
    x, y, z = ELBOW
    flange = slab([(-1799, 142), (-1722, 142), (-1722, 200), (-1799, 200)], 662.2, 670, 9)
    dome = rings([(668, -1786, -1734, 150, 206, 12), (700, -1786, -1734, 150, 206, 13), (709, -1782, -1738, 154, 202, 14), (714, -1774, -1746, 162, 194, 12)])
    tube = turned([(-18, 22), (4, 19), (14, 17), (22, 16.2), (28, 16.2), (30, 17.6), (33, 17.6), (35, 16), (42, 15.5), (42, 12.5), (8, 12.5), (8, .5), (-18, .5)], (x+14, y, z), AX, 40)
    boss = cylinder((-1772, *NOZZLE[1:]), (-1796, *NOZZLE[1:]), 9, n=28)
    pipe_ = cylinder((-1794, *NOZZLE[1:]), NOZZLE, 6, n=20)
    plug = cylinder((-1758, 712, 190), (-1757, 719, 191), 6, n=24)-box((-1766, 717, 189.6), (-1750, 722, 191.4))
    sensor = nut((-1750, 708, 170), (-1750, 718, 170), 13)+cylinder((-1750, 718, 170), (-1750, 726, 170), 4.5, n=20)
    return {ALU: [flange+dome+boss, tube], GALV: [pipe_], ZINC: [plug], STEEL: [sensor]}


def radiator_hose(atlas):
    """975: cot strâns la chiulasă, apoi traversează spre aripa stângă, peste puntea ventilatorului, la colierul vechi al radiatorului."""
    from nose import NECK
    end = NECK[-1]
    e = (NECK[-1]-NECK[-2])/np.linalg.norm(NECK[-1]-NECK[-2])
    a, d = body(ELBOW-[8, 0, 0]), np.array([-1., 0, 0])
    path = [a, a+d*26, (-1846, 700, 108), (-1859, 683, 123), (-1865, 664, 147), (-1865, 659, 175), (-1866, 663, 208), (-1868, 672, 240), (-1871, 685, 272), (-1874, 701, 303), (-1880, 719, 334), (-1893, 727, 356), end+e*7, end-e*16]
    hose = pipe(path, 19.5, 30, 28, 8)-cylinder(end-e*40, end+e*1, 16.6, n=40)
    q = a+d*10
    band_ = turned([(-6, 19.7), (-6, 21.3), (6, 21.3), (6, 19.7)], q, d, 48)
    for k in range(9):                                                      # filetul melcat al colierului
        t = np.radians(62+3.4*k)
        band_ += cylinder(q+[-4, 21.3*np.sin(t), 21.3*np.cos(t)], q+[4, 21.3*np.sin(t), 21.3*np.cos(t)], .45, n=8)
    screw = rbox(q+[-6.5, 13, 13], q+[6.5, 21, 21], 1.5)+cylinder(q+[0, 20, 8], q+[0, 10, 24], 3.4, n=16)
    c = end-e*8                                                             # colierul de la radiator, cu șurubul spre motor
    second = turned([(-6, 19.7), (-6, 21.3), (6, 21.3), (6, 19.7)], c, e, 48)
    w = np.cross(e, [0, 0, 1.])
    w /= np.linalg.norm(w)
    w *= -1 if w[1] < 0 else 1
    s_ = w*.9+np.array([0, 0, -.43])
    second += cylinder(c+s_*24+[0, 0, 13], c+s_*24-[0, 0, 13], 5, n=16)+cylinder(c+s_*24-[0, 0, 12], c+s_*24-[0, 0, 17], 6.5, n=6)
    return [], {RUBBER: [hose], GALV: [band_, screw, second]}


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
    group, eye = asd_pump()
    put(atlas, 1411, group)
    put(atlas, 1412, {special.get(m, m): s for m, s in asd_reservoir(eye).items()})
    group, port = vacuum_pump()
    put(atlas, 967, group)
    for i, (keep, group) in zip((1082, 968), vacuum_lines(atlas, port)):
        put(atlas, i, group, keep)
    put(atlas, 803, outlet())
    keep, group = radiator_hose(atlas)
    put(atlas, 975, group, keep)
    front = cut_start(atlas, 816, lambda c, m: c[:, 0] > -1713)
    atlas.g['meshes'][atlas.g['nodes'][816]['mesh']]['primitives'] = front
    shift(atlas, 286, [-9, -2, -6])
    probe = [atlas.place(p, atlas.data_of(p)[0]+[4, -14, -79]) for p in atlas.parts(986) if p['material'] in (3, 6)]
    put(atlas, 986, {8: [pipe([(-1799, 734, -93), (-1801, 720, -103), (-1785, 706, -108), (-1771, 698, -101), (-1771, 690, -99)], 3, 9, 12, 4)]}, probe)
    return {
        286: 'Conectorii vechi, mutați 9 mm spre față, în fața capacului nou',
        986: 'Senzorul vechi, mutat pe fața dreaptă a chiulasei, cu cablu nou',
        803: 'Cot turnat pe limba din fața chiulasei: ieșirea spre radiator, cu racordul furtunului de aerisire',
        967: 'Pompă cu placă rotundă și corp excentric, pe carcasa distribuției, în fața pinionului pompei de injecție',
        968: 'Racord în T la furtunul servofrânei; restul traseului este cel vechi',
        975: 'Furtun de la chiulasă, pe lângă inelul ventilatorului, la radiator; colierul radiatorului este cel vechi',
        1082: 'Capătul din față coboară la pompa de vacuum; restul furtunului este cel vechi',
        1411: 'Piesă nouă: cilindru prelucrat cu capac nervurat, în capătul arborelui cu came, cu racord de presiune și aspirație',
        1412: 'Piesă nouă: butelie de plastic cu caneluri, etichetă verde cu numărul uleiului, capac canelat și furtune',
    }
