"""Distribuția, carcasa ei, cureaua și agregatele, mutate pe pozițiile din manualul de reparații.

Lanț: 01.10-040 (secțiunea frontală) și 05; curea: 13.10-342/6, configurația B, cu servodirecție, 2030 mm. Termostatul stă în
corpul pompei de apă, pe intrarea dinspre radiator (20.10-005/1). Numărul de dinți vine din V13; cu el și cu pozițiile din manual
ies 122 de zale. Formele carcasei sunt estimate.
"""
import units
from bay import *
from engine import *
from head import TONGUE, replace, slab

PITCH, TEETH = 9.525, (19, 38, 38)
CENTERS = np.array([CRANK[1:], PUMP, CAM])[:, ::-1]                  # (z, y)
RADII = np.array([PITCH/2/np.sin(np.pi/n) for n in TEETH])
X = -1783.                                                           # mijlocul puțului din chiulasă
AX = np.array([-1., 0, 0])


def chain_path():
    """Conturul închis al lanțului și lungimea cumulată, în planul (z, y)."""
    ang = []
    for j in range(3):
        d = CENTERS[(j+1) % 3]-CENTERS[j]
        ang.append(np.arctan2(d[1], d[0])-np.arccos((RADII[j]-RADII[(j+1) % 3])/np.hypot(*d)))
    pts = []
    for j in range(3):
        a = ang[j-1]+np.linspace(0, (ang[j]-ang[j-1]) % (2*np.pi), 160)
        pts.append(CENTERS[j]+RADII[j]*np.c_[np.cos(a), np.sin(a)])
    pts = np.vstack(pts+[pts[0][:1]])
    return pts, np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]


def at(x, q):
    return np.array([x, q[1], q[0]])


def chain():
    pts, s = chain_path()
    n = round(s[-1]/PITCH/2)*2
    assert n == 122 and abs(s[-1]/PITCH-n) < .35, s[-1]/PITCH
    t = np.arange(n)*s[-1]/n
    q = np.c_[np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])]
    pins, rollers, plates = [], [], []
    for k in range(n):
        a, b = q[k], q[k-1]
        pins.append(cylinder(at(X-10, a), at(X+10, a), 1.65, n=10))
        for side in (-1, 1):
            rollers.append(cylinder(at(X+side*1.3, a), at(X+side*7.8, a), 2.7, n=12))
            for d in (1, 8):
                w = d+.82*(k % 2)
                plates.append(Manifold.batch_hull([cylinder(at(X+side*w, p), at(X+side*(w+.77), p), 3.55, n=10) for p in (a, b)]))
    return {182: pins, STEEL: rollers, 183: plates}


def sprocket(k):
    n, r, c = TEETH[k], RADII[k], CENTERS[k]
    pts = []
    for j in range(n):
        for f, h in ((-.5, -2.8), (-.28, -2.3), (-.12, 1.9), (.12, 1.9), (.28, -2.3)):
            t = (j+f)*2*np.pi/n
            pts.append((c[0]+(r+h)*np.cos(t), c[1]+(r+h)*np.sin(t)))
    bore = 20 if k == 0 else 12
    rows = []
    for s in (-1, 1):
        g = across(area(pts), X+s*4.6-2.25, X+s*4.6+2.25)-cylinder(at(X-20, c), at(X+20, c), bore, n=40)
        if k:
            for a in np.arange(6)*np.pi/3:
                p = c+r*.62*np.array([np.cos(a), np.sin(a)])
                g -= cylinder(at(X-20, p), at(X+20, p), 11, n=28)
        rows.append(g)
    hub = cylinder(at(X-9, c), at(X+(25 if k == 1 else 1), c), bore+4, n=40)-cylinder(at(X-20, c), at(X+30, c), bore, n=40)
    out = {76: rows, 182: [hub]}
    if k:
        out[STEEL] = [nut(at(X-9, c), at(X-17, c), 22)+cylinder(at(X-9, c), at(X+6, c), 8, n=20)]
    return out


def guides():
    """Șina întinzătorului, pe ramura din dreapta, și patina lungă de pe ramura dinspre pompă."""
    pts, _ = chain_path()
    rubber, steel = [], []
    for j, (lo, hi) in ((1, (.12, .88)), (2, (.12, .88))):
        a, b = pts[160*j+159-160+0], pts[160*j]
        a, b = pts[160*j-1], pts[160*j]
        u = (b-a)/np.linalg.norm(b-a)
        n = np.array([u[1], -u[0]])
        mid = CENTERS.mean(0)
        n = n if n@(a-mid) > 0 else -n
        for h, m in ((6.4, rubber), (11, steel)):
            m.append(Manifold.batch_hull([cylinder(at(X-10, a+(b-a)*k+n*h), at(X+10, a+(b-a)*k+n*h), 2.2, n=14) for k in (lo, hi)]))
    return {BLACK: rubber, CAST: steel}


# ---------------------------------------------------------------- carcasa distribuției
def case_shape(d):
    """Conturul (z, y) al carcasei distribuției, strâns cu d."""
    crank, pump = CENTERS[0], CENTERS[1]
    ring = lambda c, r: CrossSection.circle(r, 72).translate(c.tolist())
    c = CrossSection.batch_hull([ring(crank, 52-d), ring(pump, 78-d), area([(-88+d, 619.6), (205-d, 619.6), (205-d, 600), (-88+d, 600)])])
    return c+CrossSection.batch_hull([ring(crank, 52-d), area([(-92+d, 291+d), (92-d, 291+d), (92-d, 330), (-92+d, 330)])])


def timing_case():
    """801: capacul din față, până la planul blocului; deasupra lui chiulasa acoperă lanțul."""
    crank, pump, shape = CENTERS[0], CENTERS[1], case_shape
    solid = across(shape(0), -1807, -1762)-across(shape(5), -1802, -1750)
    solid += across(shape(0)-shape(12), -1768, -1762)
    rim = [(z, 601) for z in (-76, -30, 60, 120, 186)]+[(-70, 548), (-62, 470), (-68, 400), (-82, 306), (82, 306), (100, 380), (pump[0]+66, 470), (207, 520)]
    bolts = []
    for z, y in rim:
        solid += cylinder((-1808, y, z), (-1762, y, z), 9, n=24)
        bolts.append(cylinder((-1812, y, z), (-1806, y, z), 7.4, n=22)-cylinder((-1814, y, z), (-1809, y, z), 3.6, n=6))
    solid += cylinder(at(-1814, crank), at(-1803, crank), 39, 41, 56)+cylinder(at(-1812, pump), at(-1803, pump), 44, 46, 56)
    solid -= cylinder(at(-1820, crank), at(-1750, crank), 31.5, n=56)+cylinder(at(-1820, pump), at(-1750, pump), 26, n=48)
    z, y, _ = PULLEY['water']
    solid -= cylinder((-1820, y, z), (-1790, y, z), 40, n=56)            # rotorul pompei de apă
    seal = cylinder(at(-1812.5, crank), at(-1804, crank), 31.4, n=56)-cylinder(at(-1820, crank), at(-1750, crank), 25.5, n=56)
    for z, y0, y1 in ((-30, 440, 612), (30, 440, 612)):                # nervurile verticale dintre ax și chiulasă
        solid += hull([(x, y, z+w) for x, g in ((-1806, 2.4), (-1810, 1.4)) for y in (y0, y1) for w in (-g, g)])
    solid += cylinder((-1812, 498.6-30, 25), (-1800, 498.6-30, 25), 15, 17, 32)              # scaunul brațului întinzător
    solid += rbox((-1812, 560, 196), (-1764, 612, 222), 5)+rbox((-1812, 505, 212), (-1770, 540, 226), 4)   # prinderea pompei de servodirecție
    # Ansamblul de lângă capătul brațului: buza prelucrată, urechea, suportul negru și ochiul de sârmă. Triangulate.
    lip = rbox((-1808, 706, 118.5), (-1752, 762, 127), 3)
    ear = hull([(x, y, z) for x, z in ((-1786, 125), (-1758, 125), (-1782, 150), (-1777, 155), (-1766, 155), (-1761, 150)) for y in (734, 743.5)]+[(x, 700, z) for x in (-1784, -1760) for z in (120, 132)])
    ear -= Manifold.sphere(1, 40).scale([8.5, 6.5, 11]).translate([-1787, 737, 141])
    machined = hull([(x, y, z) for x, z in ((-1783, 128), (-1761, 128), (-1779, 151), (-1764, 152)) for y in (743, 744)])
    ear += rbox((-1786, 668, 120), (-1758, 712, 134), 4)
    side = lambda c, x0, x1: across(c, x0, x1)
    d = np.array([10., 5])                                             # (z, y) față de prima variantă
    shape_ = area([(70, 713), (69, 727), (98, 746), (118, 745), (122, 735), (117, 726), (100, 722), (84, 709)])
    bracket = side((shape_.offset(-3).offset(3)-CrossSection.circle(5.2, 28).translate([82, 722])).translate((d-[0, 15]).tolist()), -1819.4, -1815.4)
    stud = np.array([-1808., 725, 119])
    spacer = cylinder(stud, stud-[7.6, 0, 0], 8, n=28)
    fixing = nut(stud-[11.2, 0, 0], stud-[18.5, 0, 0], 15, 1)+cylinder(stud-[11.2, 0, 0], stud-[22.5, 0, 0], 4, n=20)
    loop = pipe([(-1821.5, y-10, z+7) for y, z in ((742, 121), (751, 112), (749, 98), (741, 88), (737, 91), (743, 101), (742, 108))], 2.3, 4.5, 12, 3)
    return {CAST: [solid], RUBBER: [seal], STEEL: bolts, BLACK: [bracket, spacer], ZINC: [fixing], GALV: [loop]}, [lip, ear, machined]


# ---------------------------------------------------------------- cureaua
ROUTE = [('servo', 1), ('water', 1), ('alternator', 1), ('water', -1), ('idler', -1), ('crank', 1)]
FACE = -1838.                                                        # planul din mijloc al curelei


def belt_path():
    """Traseul curelei: puncte și normale spre exteriorul buclei, apoi lungimea ei."""
    C = [np.array(PULLEY[k][:2]) for k, _ in ROUTE]
    R, S = [PULLEY[k][2] for k, _ in ROUTE], [s for _, s in ROUTE]
    n, T = len(ROUTE), []
    for i in range(n):
        j = (i+1) % n
        d = C[j]-C[i]
        far = np.hypot(*d)
        u = d/far
        k = (S[i]*R[i]-S[j]*R[j])/far
        w = u*k+np.array([u[1], -u[0]])*np.sqrt(1-k*k)
        T.append((C[i]+w*S[i]*R[i], C[j]+w*S[j]*R[j], w))
    pts, out, total = [], [], 0
    for i in range(n):
        a, b = T[i-1][1]-C[i], T[i][0]-C[i]
        t0 = np.arctan2(a[1], a[0])
        arc = ((np.arctan2(b[1], b[0])-t0)*S[i]) % (2*np.pi)
        t = t0+S[i]*np.linspace(0, arc, max(3, int(np.degrees(arc)/3)))
        r = np.c_[np.cos(t), np.sin(t)]
        pts.append(C[i]+r*R[i])
        out.append(r*S[i])
        total += R[i]*arc+np.linalg.norm(T[i][1]-T[i][0])
    return np.vstack(pts), np.vstack(out), total


def belt():
    p, n, length = belt_path()
    assert abs(length-2030) < 6, length
    profile = [(-10.45, 2), (10.45, 2), (10.45, -1.7)]
    for j in range(6):
        x = 8.9-j*3.56
        profile += [(x+1.31, -2), (x, -3.76), (x-1.31, -2)]
    profile.append((-10.45, -1.7))
    q = np.array(profile)
    rows = [np.c_[FACE+q[:, 0], a[1]+b[1]*q[:, 1], a[0]+b[0]*q[:, 1]] for a, b in zip(p, n)]
    m, k = len(q), len(rows)
    v = np.vstack(rows)
    f = [t for i in range(k) for j in range(m) for t in ((i*m+j, i*m+(j+1) % m, ((i+1) % k)*m+j), (i*m+(j+1) % m, ((i+1) % k)*m+(j+1) % m, ((i+1) % k)*m+j))]
    from manifold3d import Mesh
    s = Manifold(Mesh(v.astype('f4'), np.array(f, 'u4')))
    if s.volume() < 0:
        s = Manifold(Mesh(v.astype('f4'), np.array(f, 'u4')[:, ::-1]))
    assert s.status().name == 'NoError' and s.volume() > 0
    return s


def damper():
    """807: fulia arborelui cotit, cu canelurile mici ale curelei în fața masei de amortizare."""
    z, y, r = PULLEY['crank']
    c = np.array([0., y, z])
    top = r-2.
    rim = [(-1850, 24), (-1850, top), (-1848.7, top)]
    for j in range(6):
        x = -1848.68+j*3.56
        rim += [(x+.4, top-1.8), (x+1.78, top-3.6), (x+3.16, top-1.8)]
    rim += [(-1827.3, top), (-1826, top), (-1826, 24)]
    groove = turned(rim, c, (1, 0, 0), 96)-union([cylinder((-1860, y+38*np.sin(a), z+38*np.cos(a)), (-1842, y+38*np.sin(a), z+38*np.cos(a)), 6.4, n=24) for a in np.arange(6)*np.pi/3])
    mass = turned([(-1826.5, 24), (-1826.5, 74), (-1822.5, 78), (-1816.8, 79), (-1815.6, 77), (-1815.6, 24)], c, (1, 0, 0), 96)
    ring = turned([(-1822.5, 78.4), (-1822.5, 82), (-1817, 82), (-1817, 78.4)], c, (1, 0, 0), 96)
    outer = turned([(-1822.5, 81.8), (-1822.5, 86.5), (-1821, 88), (-1816.6, 88), (-1815.4, 86.5), (-1815.4, 81.8)], c, (1, 0, 0), 96)
    hub = turned([(-1846, 11), (-1846, 25), (-1804, 25), (-1804, 11)], c, (1, 0, 0), 56)
    bolts = [nut(c+[-1842, 38*np.sin(a), 38*np.cos(a)], c+[-1848, 38*np.sin(a), 38*np.cos(a)], 10) for a in np.arange(6)*np.pi/3]
    bolts.append(nut(c+[-1846, 0, 0], c+[-1858, 0, 0], 27)+cylinder(c+[-1846, 0, 0], c+[-1800, 0, 0], 9, n=24))
    pointer = [box((-1822, y+87.8, -4), (-1819, y+88.7, 4))]
    return {ENAMEL: [groove, outer], STEEL: bolts+[mass], RUBBER: [ring], MACHINED: [hub]+pointer}


# ---------------------------------------------------------------- agregatele
def moved(atlas, i, d):
    replace(atlas, i, lambda v: v+np.asarray(d, float))


WATER = np.array([0, PULLEY['water'][1]-509.6, PULLEY['water'][0]+71.8])
HEATER = np.array([-1816., 588., -132.])+WATER                       # intrarea returului de încălzire


def water_pump():
    """802: corpul spiral, carcasa termostatului și racordurile."""
    z, y, _ = PULLEY['water']
    c = np.array([0., y, z])
    cast = turned([(-1826, .5), (-1826, 24), (-1806, 27), (-1800, 44), (-1796, 52), (-1771, 54), (-1771, .5)], c, (1, 0, 0), 64)
    bolts = []
    for a in np.radians([25, 80, 135, 190, 245, 300, 350]):
        q = c+[0, 58*np.sin(a), 58*np.cos(a)]
        cast += Manifold.batch_hull([cylinder(q+[-1786, 0, 0], q+[-1771, 0, 0], 8.5, n=24), cylinder(c+[-1786, 0, 0], c+[-1771, 0, 0], 36, n=36)])
        bolts.append(nut(q+[-1786, 0, 0], q+[-1792, 0, 0], 10)+cylinder(q+[-1786, 0, 0], q+[-1764, 0, 0], 3.6, n=14))
    house, way = np.array([-1790., 545., -146.])+WATER, np.array([0., -.23, -.97])
    way = way/np.linalg.norm(way)
    cast += Manifold.batch_hull([cylinder(house+way*-6, house+way*4, 32, n=48), cylinder(WATER+[-1794, 528, -96], WATER+[-1776, 528, -96], 30, n=40)])
    cover = turned([(4.6, 34), (11, 34), (15, 30), (26, 23), (34, 19), (76, 18.2), (78, 20), (81, 20), (83, 18), (83, .5), (4.6, .5)], house, way, 56)
    out = house+way*83
    side = np.cross(way, [1, 0, 0])
    for s in (-1, 1):
        q = house+side*s*36
        cast += Manifold.batch_hull([cylinder(q+way*-6, q+way*4, 8, n=24), cylinder(house+way*-6, house+way*4, 26, n=36)])
        cover += Manifold.batch_hull([cylinder(q+way*4.6, q+way*11, 8, n=24), cylinder(house+way*4.6, house+way*11, 26, n=36)])
        bolts.append(nut(q+way*11, q+way*17, 10))
    cast += cylinder(WATER+[-1796, 572, -118], HEATER, 11, 9.4, 28)
    cast -= across(case_shape(0), -1807, -1740)                        # pompa stă în fața carcasei distribuției
    cast -= cylinder(house+way*-30, house+way*6, 27.5, n=48)+cylinder((-1822, y, z), (-1760, y, z), 15.4, n=36)+cylinder((-1797, y, z), (-1760, y, z), 39, n=56)
    seal = turned([(3.9, 31), (4.7, 31), (4.7, 27.6), (3.9, 27.6)], house, way, 48)
    return {CAST: [cast], ALU: [cover-cylinder(house, house+way*84, 15.6, n=40)-cylinder(house-way, house+way*20, 24, n=40)], STEEL: bolts, RUBBER: [seal]}, house, way, out


def bend(atlas, i, pairs, zero=(), kernel='thin_plate_spline'):
    """Curbează un nod vechi: fiecare pereche (vechi, nou) este atinsă exact, iar punctele din `zero` rămân pe loc."""
    from scipy.interpolate import RBFInterpolator
    a = np.array([p for p, _ in pairs]+list(zero), float)
    b = np.array([q for _, q in pairs]+list(zero), float)
    f = RBFInterpolator(a, b-a, kernel=kernel, degree=0 if kernel == 'linear' else 1)
    replace(atlas, i, lambda v: v+f(v))


def update(atlas):
    put(atlas, 1299, chain())
    for k, i in enumerate((1296, 1297, 1298)):
        put(atlas, i, sprocket(k))
    put(atlas, 1300, guides())
    group, ear = timing_case()
    put(atlas, 801, group)
    put(atlas, 797, {CAST: ear}, list(atlas.parts(797)))              # urechea și buza sunt turnate în chiulasă
    put(atlas, 808, {RUBBER: [belt()]})
    put(atlas, 807, damper())
    d = np.r_[0, PUMP-PUMP_OLD]                                       # pompa de injecție urmează pinionul
    replace(atlas, 793, lambda v: np.c_[v[:, :2], np.where((v[:, 0] < -1640) & (v[:, 1] > 290) & (v[:, 1] < 545), np.maximum(v[:, 2], np.where(v[:, 0] < -1688, -93, -103)), v[:, 2])])      # blocul este drept lângă suportul alternatorului
    for i in (810, 811, 812, 813, *range(1329, 1343), 814, 967):
        moved(atlas, i, d)
    moved(atlas, 813, [-14, -24, 0])                                  # capsula stă sub filtrul de ulei
    z, y, _ = PULLEY['alternator']
    d = np.array([0, y-500, z+225])
    for i in (0, 1, 2, 3, 4, 1350, 1351, 1352, 1353):
        moved(atlas, i, d)
    eyes, units.EYES = units.EYES, tuple((a+d[1], b+d[2]) for a, b in units.EYES)
    old, units.Y = units.Y, y
    group = units.bracket()
    units.EYES, units.Y = eyes, old
    put(atlas, 827, group)
    z, y, _ = PULLEY['water']
    d = np.array([0, y-585, z])
    for i in (804, 805, 806, 1345, 1346, 1347, 1349):
        moved(atlas, i, d)
    replace(atlas, 1347, lambda v: v-[14, 0, 0])                      # rotorul stă în fața lanțului
    for i in (1345, 1346):
        replace(atlas, i, lambda v: np.c_[np.minimum(v[:, 0], -1795), v[:, 1:]])
    group, house, way, _ = water_pump()
    put(atlas, 802, group)
    q = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1348)])   # termostatul: axa verticală veche devine axa racordului
    c = (q.min(0)+q.max(0))/2
    u = np.cross(way, [1, 0, 0])
    m = np.c_[[1, 0, 0], way, -u]
    m = m if np.linalg.det(m) > 0 else np.c_[[1, 0, 0], way, u]
    replace(atlas, 1348, lambda v: ((v-c)*[.92, .8, .92])@m.T+house+way*-2)
    z, y, _ = PULLEY['idler']
    moved(atlas, 809, [0, y-510, z-113])

    def beside(v):                                                    # brațul trece pe lângă amortizorul de vibrații
        r = np.hypot(v[:, 1]-384, v[:, 2])
        k = np.where((v[:, 0] > -1826) & (r < 90.5), 90.5/np.maximum(r, 1), 1)
        return np.c_[v[:, 0], 384+(v[:, 1]-384)*k, v[:, 2]*k]
    replace(atlas, 809, beside)
    for i in (1343, 1344):                                            # între carcasă și planul curelei
        replace(atlas, i, lambda v: np.c_[-1817.5+(v[:, 0]+1804)*.55, v[:, 1]+y-516, v[:, 2]+z-130])
    return {
        801: 'Capac turnat până la planul blocului, pe pozițiile din manual ale pompei de injecție și arborelui cotit',
        802: 'Corp spiral cu carcasa termostatului pe intrarea dinspre radiator, ca în manual; forma este estimată',
        804: 'Fulia veche, pe axa din desenul curelei',
        805: 'Cuplajul vechi, pe axa pompei de apă din manual',
        806: 'Nouă pale la unghiuri inegale, pe un inel din nailon gălbui, după piesa 602 200 04 23; axa din manual',
        807: 'Fulie cu raza de lucru din manual, 57 mm, în fața masei de amortizare',
        808: 'Curea de 2030 mm pe cele șase contacte din configurația B',
        809: 'Rola veche, pe axa din desenul curelei',
        810: 'Pompa veche, mutată odată cu pinionul ei', 811: 'Mutată odată cu pompa', 812: 'Mutat odată cu pompa', 813: 'Mutată odată cu pompa',
        **{i: 'Mutat odată cu pompa de injecție' for i in range(1329, 1343)},
        1296: 'Pinion dublu cu 19 dinți', 1297: 'Pinion dublu cu 38 de dinți, pe axa pompei din manual', 1298: 'Pinion dublu cu 38 de dinți, în capătul axului cu came',
        1299: '122 de pași, traseu calculat pe pozițiile din manual', 1300: 'Patine pe ramurile drepte ale lanțului nou',
        1345: 'Pe axa nouă a pompei de apă', 1346: 'Pe axa nouă a pompei de apă', 1347: 'Pe axa nouă a pompei de apă', 1349: 'Pe axa nouă a pompei de apă',
        1351: 'Mutat odată cu alternatorul', 1352: 'Mutat odată cu alternatorul',
    }
