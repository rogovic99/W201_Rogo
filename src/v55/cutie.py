"""Interiorul cutiei 717.412, refăcut după planșele 26/530, 26/545 și 26/560.

Ce era greșit până la V52: arborele intermediar stătea la 56 mm de cel secundar, iar alezajele piesei intermediare la 72 mm; sincronul treptei a
5-a era pe arborele secundar, deși planșa 26/545 (pozițiile 184–202) îl pune pe cel intermediar; rulmenții erau inele fără corpuri de rulare.

Distanța dintre arbori: 65 mm, citită la scară din piesa intermediară 26/560:5 (47 px între alezaje la 155 px înălțime de garnitură); aici 62 mm,
cât încape treapta a 5-a peste fundul carcasei. Dinții sunt cei din V48, măriți cu același raport. Toate celelalte cote sunt estimate.
Nu s-a găsit nicio fotografie a interiorului care să se poată citi, deci formele vin numai din planșe. Rulmenții sunt varianta cu role conice.
"""
import numpy as np
from base import module
from bay import across, area
from kit import cylinder, hull, nut, union
from manifold3d import CrossSection, Error, Manifold, Mesh, OpType
from solid import circle, sweep

old = module('cutie', 'v48', 'cutie_v48')
AXIS, PLANE, bolt = old.AXIS, old.PLANE, old.bolt
D = 62.
K = D/56.17
S, C = np.array([0., AXIS, 0.]), np.array([0., AXIS-D, 0.])  # arborele secundar și cel intermediar
ALU, GEAR, STEEL, BRASS, RUBBER, GASKET, ZINC, COPPER = 0, 76, 3, 77, 47, 111, 21, 5
SPLINE = 36
RODY, RODZ, RODR = AXIS+54.6, 28.8*K, 7.                     # axele furcilor, peste pinionul treptei 1


def ring(x0, x1, r0, r1, c=S, n=64):
    e = np.array([1., 0, 0])
    s = cylinder(c+e*x0, c+e*x1, r1, n=n)
    return s-cylinder(c+e*(x0-1), c+e*(x1+1), r0, n=n) if r0 else s


def turned(profile, c=S, n=64):
    return old.round_(profile, c, n)


def shaft(profile, c=S, n=64):
    """Trepte de arbore: (x0, x1, rază), cu teșituri de 0,6 mm."""
    e, out = np.array([1., 0, 0]), []
    for a, b, r in profile:
        out += [cylinder(c+e*(a+.6), c+e*(b-.6), r, n=n), cylinder(c+e*a, c+e*(a+.61), r-.6, r, n), cylinder(c+e*(b-.61), c+e*b, r, r-.6, n)]
    return union(out)


def star(n, lo, hi, w=.5):
    """Dantură scurtă de cuplare: trapeze între două raze."""
    p = np.radians(360/n)
    q = [(k*p+a*p, r) for k in range(n) for a, r in ((-.5*w-.13, lo), (-.5*w+.1, hi), (.5*w-.1, hi), (.5*w+.13, lo))]
    return CrossSection([[(r*np.sin(a), r*np.cos(a)) for a, r in q][::-1]])


def spline(x0, x1, lo, hi, c=S, w=.5, n=SPLINE):
    return across(star(n, lo, hi, w), x0, x1).translate(list(map(float, c)))


def taper(x0, x1, r0, r1, c=S, flip=1, n=17):
    """Rulment cu role conice: inel interior, role, colivie, inel exterior."""
    mid, s, q = (r0+r1)/2, 1.5*flip, (r1-r0)*.17
    e = np.array([1., 0, 0])
    inner = turned([(x0, r0), (x0, mid-s-q-.05), (x1, mid+s-q-.05), (x1, r0)], c)
    outer = turned([(x0, mid-s+q+.05), (x0, r1-.8), (x0+.8, r1), (x1-.8, r1), (x1, r1-.8), (x1, mid+s+q+.05)], c)
    at = lambda x, r, a: c+e*x+[0, r*np.cos(a), r*np.sin(a)]
    rolls = [cylinder(at(x0+2, mid-s*.75, a), at(x1-2, mid+s*.75, a), q, n=14) for a in np.arange(n)*2*np.pi/n]
    cage = ring(x0+1, x0+1.8, mid-s-q*.6, mid-s+q*.6, c)+ring(x1-1.8, x1-1, mid+s-q*.6, mid+s+q*.6, c)
    return union([inner, outer]), union(rolls)+cage


def balls(x0, x1, r0, r1, c=S, n=9):
    mid, q, x = (r0+r1)/2, (r1-r0)*.3, (x0+x1)/2
    t = np.linspace(-1, 1, 11)*.72
    race = lambda g: [(x+q*1.02*np.sin(a), mid+g*q*1.02*np.cos(a)) for a in t]
    outer = turned([(x0, r1), *[(x0, mid+q*.72)], *race(1), (x1, mid+q*.72), (x1, r1)], c)
    inner = turned([(x0, r0), (x0, mid-q*.72), *race(-1), (x1, mid-q*.72), (x1, r0)], c)
    b = [Manifold.sphere(q, 20).translate([float(x), float(c[1]+mid*np.cos(a)), float(c[2]+mid*np.sin(a))]) for a in np.arange(n)*2*np.pi/n]
    return union([outer, inner]), union(b)


def needles(x0, x1, r0, r1, c=S):
    """Colivie cu ace."""
    q = (r1-r0)/2
    n = int(np.pi*(r0+q)/q*.72)
    e = np.array([1., 0, 0])
    at = lambda x, a: c+e*x+[0, (r0+q)*np.cos(a), (r0+q)*np.sin(a)]
    return union([ring(a, a+1.6, r0+.25, r1-.25, c) for a in (x0, x1-1.6)]+[cylinder(at(x0+1.4, a), at(x1-1.4, a), q-.03, n=10) for a in np.arange(n)*2*np.pi/n])


def axial(x0, x1, r0, r1, c=S, n=20):
    """Rulment axial cu ace, așezate radial."""
    q, x = (x1-x0)/2, (x0+x1)/2
    at = lambda r, a: c+[x, r*np.cos(a), r*np.sin(a)]
    return union([ring(x-q*.6, x+q*.6, r0, r0+1.2, c), ring(x-q*.6, x+q*.6, r1-1.2, r1, c)]+[cylinder(at(r0+1, a), at(r1-1, a), min(q, 1.1), n=8) for a in np.arange(n)*2*np.pi/n])


def circlip(x0, x1, r0, r1, c=S, gap=26, ears=1):
    """Inel de siguranță deschis sus; urechile stau spre interior (ears −1) sau spre exterior (1)."""
    s = ring(x0, x1, r0, r1, c)
    g = np.radians(gap/2)
    s -= hull([c+[x, r*np.cos(a), r*np.sin(a)] for x in (x0-1, x1+1) for r, a in ((0, 0), (r1*1.4, g), (r1*1.4, -g))])
    for a in (g*1.3, -g*1.3):
        r = r1-.6 if ears > 0 else r0+.2
        p = c+[0, r*np.cos(a), r*np.sin(a)]
        s += cylinder(p+[x0, 0, 0], p+[x1, 0, 0], 2, n=16)-cylinder(p+[x0-1, 0, 0], p+[x1+1, 0, 0], .9, n=12)
    return s


def spring(x, r, c=S, turn=0.):
    """Arcul sincronului: sârmă de 1,3 mm, inel deschis cu un capăt îndoit (26/545, pozițiile 11, 65, 109, 127, 190)."""
    a = np.radians(turn+np.linspace(12, 338, 70))
    p = c+np.c_[np.full(70, x), r*np.cos(a), r*np.sin(a)]
    end = p[-1]-(p[-1]-c-[x, 0, 0])*.05
    return sweep(np.vstack([p, end]), circle(.65, 8), up=(1, 0, 0))


def slots(x0, x1, r0, r1, w, c, turn=0):
    out = []
    for k in range(3):
        a = np.radians(120*k+turn)
        u, v = np.array([0, np.cos(a), np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)])
        out.append(hull([c+[x, 0, 0]+u*r+v*g*w/2 for x in (x0, x1) for r in (r0, r1) for g in (-1, 1)]))
    return union(out)


def hub(x0, x1, bore, c=S):
    """Corpul sincronului: butuc, inimă subțire, coroană canelată și trei locașuri."""
    m = 3.
    body = turned([(x0, bore), (x0, 17), (x0+m, 17.2), (x0+m, 19.6), (x0, 19.8), (x0, 23), (x1, 23), (x1, 19.8), (x1-m, 19.6), (x1-m, 17.2), (x1, 17), (x1, bore)], c)
    s = spline(x0, x1, 22.6, 24, c)-ring(x0-1, x1+1, 0, 22.7, c)+body
    return s-slots(x0-1, x1+1, 20.6, 26, 7.4, c)


def collar(x, w, c=S):
    """Manșon: caneluri înăuntru, canal pentru furcă, muchii teșite."""
    a, b, g = x-w/2, x+w/2, 3.7
    s = turned([(a, 21), (a, 27.6), (a+1.8, 29.4), (x-g-.6, 29.4), (x-g, 26.2), (x+g, 26.2), (x+g+.6, 29.4), (b-1.8, 29.4), (b, 27.6), (b, 21)], c, 96)
    return s-spline(a-1, b+1, 23, 24.4, c, .58)


def blocker(x0, x1, c=S):
    """Inelul de sincronizare din alamă; dantura stă spre pinion (x0), umerii intră în corp (x1)."""
    g = np.sign(x1-x0)
    p = [(x0, 22.05), (x0, 23), (x1, 23), (x1, 21.0)]
    s = turned(p if g > 0 else p[::-1], c)
    a, b = sorted((x0, x0+g*2.2))
    s += spline(a, b, 22.6, 23.9, c)-ring(a-1, b+1, 0, 22.6, c)
    return s+(slots(*sorted((x1-g*.6, x1+g*2.4)), 21.1, 23.2, 6.6, c))


def dog(x0, x1, bore, c=S):
    """Coroana de cuplare și conul pinionului; x0 este pe fața pinionului."""
    g = np.sign(x1-x0)
    a, b = sorted((x0-g*.5, x0+g*3))
    p = [(x0, bore), (x0, 21.9), (x0+g*3, 21.8), (x1-g*.4, 20.75), (x1-g*.4, bore)]
    return spline(a, b, 22.8, 23.9, c)-ring(a-1, b+1, 0, bore, c)+turned(p if g > 0 else p[::-1], c)


def pieces(atlas, i, material, c):
    """Roțile dințate ale unui nod, mărite cu K în jurul axei `c`, după centrul lor propriu."""
    out = []
    for p in atlas.parts(i):
        if p['material'] != material:
            continue
        v, n, f, *_ = atlas.data_of(p)
        u, inv = np.unique(v.astype('f4').round(3), axis=0, return_inverse=True)
        f = inv.ravel()[f]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        s = Manifold(Mesh(u.astype('f4'), f.astype('u4')))
        assert s.status() == Error.NoError, (i, s.status())
        for q in s.decompose():
            b = np.array(q.bounding_box())
            m = (b[1:3]+b[4:])/2 if c is not None else None
            if len(q.to_mesh().vert_properties) < 240:
                continue                                    # canelurile și butucii vechi
            out.append(q.translate([0, float(-m[0]), float(-m[1])]).scale([1, K, K]).translate([0, float(c[1]), float(c[2])]))
    return sorted(out, key=lambda q: q.bounding_box()[0])


INPUT = [(-1180, -1155, 8.45), (-1155.6, -1090, 12.4), (-1090.6, -1028, 13.9), (-1028.6, -1019, 14.6), (-1019.6, -1003, 15), (-1003.6, -987, 17.5)]
MAIN = [(-994.5, -981, 7.9), (-981.5, -967, 10.5), (-968, -953.2, 13), (-954, -925.2, 14.4), (-925.3, -913.4, 21), (-914, -884.6, 14.4), (-885, -865, 14.1), (-866, -836, 14.4),
        (-837, -766, 14), (-767, -746, 13.4), (-747, -718, 13), (-719, -702.5, 12.5), (-703.2, -688, 10.4), (-689, -647, 8.8)]
LAY = [(-1021, -1004, 11.5), (-1005, -811, 14), (-812, -796.4, 12), (-797, -788.5, 11.8), (-789, -759, 12.4), (-760, -743, 11.6), (-744, -720, 9.6)]


def cones(x0, x1, r0, r1):
    return cylinder(S+[x0, 0, 0], S+[x1, 0, 0], r0, r1, 64)


def speedo():
    """Roata melcată de pe arborele secundar și pinionul antrenării (26/560, poziția 44)."""
    p, d = old.PLANE_(old.DRIVE[0]), old.DRIVE[1]
    d = d/np.linalg.norm(d)
    t = -((p-S)[1:]@d[1:])/(d[1:]@d[1:])                    # apropierea minimă de axa arborelui
    q = p+d*t
    far = float(np.hypot(*(q-S)[1:]))
    r = far-8.6
    x = q[0]
    twist = lambda s, h: s.extrude(h, 12, 40*h/18).transform([[0, 0, 1, x-h/2], [1, 0, 0, S[1]], [0, 1, 0, S[2]]])
    wheel = twist(star(15, r-1.7, r+1.5), 18.)-ring(x-20, x+20, 0, 12.9)
    m = np.cross(d, [1, 0, 0])
    m /= np.linalg.norm(m)
    n = np.cross(d, m)
    a = q-d*10
    pin = star(9, 5.6, 8.2).extrude(20, 12, -60).transform(np.c_[m, n, d, a])
    return wheel, pin+cylinder(q-d*11, p-d*29, 4.5, n=24), float(x), r


def outline(extra=0.):
    d = lambda y, z, r: CrossSection.circle(r+extra, 40).translate([float(z), float(y)])
    P = [(q[1], q[0]) for q in old.PLATE]
    core = CrossSection.batch_hull([d(0, 0, 36), d(-D, 0, 31)])
    lugs = [CrossSection.batch_hull([d(y, z, 9), d(y*.55 if y > 0 else y+12, z*.5, 14)]) for y, z in P]
    return CrossSection.batch_boolean([core, *lugs], OpType.Add)


SCREWS = [(q[1], q[0]) for q in old.PLATE]+[(-33, -33), (-33, 33)]        # Y, Z față de ax; primele două și ultimele două prind și tubul


def cover():
    """Capacul din față: talpă, bosaje pentru rulmenți, nervuri în partea de jos; tub de ghidare cu flanșă în patru colțuri (26/530:20, 24)."""
    at = lambda c, a, b: across(c, a, b).translate([0, float(AXIS), 0])
    s = at(outline(), -1028, -1023.4)+ring(-1033, -1023.4, 0, 31)+ring(-1033, -1023.4, 0, 19, C)
    for y, z in SCREWS:
        s += cylinder(S+[-1033, y, z], S+[-1023.4, y, z], 8.5, n=32)
    rib = lambda a, b: hull([S+[x, *(np.array(p)+np.array([-(b[1]-a[1]), b[0]-a[0]])[::-1]/np.hypot(b[0]-a[0], b[1]-a[1])*g*1.6)] for p in (a, b) for g in (-1, 1) for x in (-1032, -1027)])
    knots = {'a': (-26, -24), 'b': (-26, 24), 'c': (-D, -28), 'd': (-D, 28), 'e': (-D+14, 0), 'f': (-D-22, -20), 'g': (-D-22, 20), 'h': (-D-8, 0)}
    for q in ('ac', 'bd', 'ae', 'be', 'ce', 'de', 'ch', 'dh', 'fh', 'gh', 'cf', 'dg', 'fg'):
        s += rib(knots[q[0]], knots[q[1]]) ^ at(outline(-1), -1040, -1020)
    s -= ring(-1040, -1020, 0, 17.6)+ring(-1031, -1020, 0, 24.2)
    for y, z in SCREWS:
        s -= cylinder(S+[-1040, y, z], S+[-1020, y, z], 4.4, n=24)
    top = [q for q in SCREWS if q[0] > -50]
    d = lambda y, z, r: CrossSection.circle(r, 36).translate([float(z), float(y)])
    foot = old.joined([d(0, 0, 30), *[CrossSection.batch_hull([d(y, z, 8.5), d(y*.45, z*.45, 14)]) for y, z in top]])
    tube = at(foot, -1036.4, -1033)+ring(-1104, -1033, 0, 18.6, n=72)+cones(-1041, -1036.3, 18.6, 23)-ring(-1110, -1030, 0, 16.8, n=72)
    for y, z in top:
        tube -= cylinder(S+[-1040, y, z], S+[-1030, y, z], 4.4, n=24)
    heads = []
    for y, z in SCREWS:
        x = -1036.4 if y > -50 else -1033
        heads += [cylinder(S+[x-1.4, y, z], S+[x, y, z], 7.6, n=28), bolt(S+[x-1.4, y, z], [-1, 0, 0], 13, 5.5, 0, 0, 4), cylinder(S+[x-1, y, z], S+[-1012, y, z], 3.9, n=20)]
    joint = at(outline(-.4), -1023.4, -1023)-ring(-1030, -1020, 0, 24.5)-ring(-1030, -1020, 0, 21, C)
    for y, z in SCREWS:
        joint -= cylinder(S+[-1040, y, z], S+[-1020, y, z], 4.4, n=24)
    seal = turned([(-1031, 24.1), (-1023.8, 24.1), (-1023.8, 21.5), (-1029, 21), (-1029, 17), (-1026.5, 14.7), (-1027.5, 14.7), (-1031, 17.5)])
    shim = ring(-1022.9, -1022.3, 22.5, 27.6)
    return {ALU: [s], STEEL: [tube, shim], ZINC: heads, GASKET: [joint], RUBBER: [seal]}


def stack():
    """Între arborele primar și cel secundar: 26 șaibă, 29 axial, 32 ace, 35 și 38 șaibe, 41 axial, 44 șaibă cu guler, 47 arc disc, 50 distanțier."""
    disc = turned([(-972.2, 10.8), (-971.5, 10.8), (-969.9, 17.4), (-970.6, 17.4)])
    return {STEEL: [ring(-1000.9, -996.7, 3, 10.8), ring(-980.9, -980, 10.8, 15), ring(-979.8, -978, 10.8, 17.8), ring(-975.4, -973.6, 10.8, 17.8)+ring(-973.8, -972.4, 10.8, 13),
                    disc, ring(-969.8, -969, 10.8, 15.5)],
            182: [axial(-996.6, -994.6, 3, 10.6), needles(-993.6, -981.8, 8.05, 11.1), axial(-977.9, -975.5, 10.9, 17.6)]}


def fork(x, y, z, c, away=None):
    """Furcă turnată: gheare în canalul manșonului, braț și bucșă pe ax. `away` este direcția brațului când trece pe lângă alt arbore."""
    q, r = c+[x, 0, 0], np.array([x, y, z], float)
    up = np.array([0, y-c[1], z-c[2]]) if away is None else np.array([0, *away], float)
    up /= np.linalg.norm(up)
    side = np.cross([1, 0, 0], up)
    claw = ring(x-3.2, x+3.2, 26.7, 34.5, c, 96).trim_by_plane(list(map(float, up)), float(up@q)-7)
    knee = r if away is None else np.array([x, c[1]+38, z])
    pad = lambda p, u, w, t: [p+u*g*w+[e*t, 0, 0] for g in (-1, 1) for e in (-1, 1)]
    wide = side if away is None else np.array([0, 0, 1.])
    s = claw+(hull([*pad(q+up*28, side, 15, 3.2), *pad(knee, wide, 6.5, 3.2)])-ring(x-9, x+9, 0, 31, c, 96))
    if away is not None:
        s += hull([*pad(knee-[0, 6, 0], wide, 6.5, 3.2), *pad(r, wide, 6.5, 3.2)])
    s += hull([*pad(knee-[0, 0, 0] if away is not None else q+up*36, wide, 1.6, 6.5), *pad(r, wide, 1.6, 6.5)])
    s += cylinder(r-[9, 0, 0], r+[9, 0, 0], RODR+2, n=36)+cylinder(r+[0, 0, 7], r+[0, 0, 11.5], 4, n=20)
    return s-cylinder(r-[20, 0, 0], r+[20, 0, 0], RODR+.05, n=36)


H = (36.6**2-54.8**2+D**2)/2/D                              # distanțele la care roata intermediară angrenează cu ambele vecine
IDLER = np.array([0, AXIS-D+H, np.sqrt(36.6**2-H**2)])


def guard():
    """Tabla 26/545:163 de lângă pinionul de marșarier; planșa îi arată numai conturul, locul este dedus."""
    at = lambda x, y, z: IDLER+[x, y, z]
    s = hull([at(x, *p) for x in (-812.4, -811) for p in ((-14, -12), (-14, 21.6), (12, 21.6), (12, -12))])
    s += hull([at(x, *p) for x in (-822, -811) for p in ((-12, 21.6), (-12, 23), (9, 23), (9, 21.6))])+hull([at(x, *p) for x in (-812.4, -811) for p in ((-14, 21), (-14, 23), (12, 23), (12, 21))])
    return s-ring(-830, -800, 0, 9.4, IDLER)


def fit(gear, others, c, span=24., steps=48):
    """Rotește roata până când dinții ei intră în golurile vecinei: cel mai mic volum comun."""
    turn = lambda a: gear.translate([0, float(-c[1]), float(-c[2])]).rotate([a, 0, 0]).translate([0, float(c[1]), float(c[2])])
    cost = lambda a: sum((turn(a) ^ o).volume() for o in others)
    v = [(cost(a), a) for a in np.linspace(0, span, steps, endpoint=False)]
    best = min(v)
    best = min([(cost(a), a) for a in np.linspace(best[1]-.5, best[1]+.5, 9)]+[best])
    print(f'angrenare: {best[0]:.1f} mm³ la {best[1]:.2f}°')
    return turn(float(best[1]))


def parts():
    return {}


def solid_of(p, atlas):
    v, n, f, *_ = atlas.data_of(p)
    u, inv = np.unique(v.astype('f4').round(3), axis=0, return_inverse=True)
    f = inv.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    s = Manifold(Mesh(u.astype('f4'), f.astype('u4')))
    assert s.status() == Error.NoError, s.status()
    return s


def cases(atlas):
    """Alezajele carcaselor pe axele adevărate și locul capacului separat."""
    from forms import mesh
    def write(i, material, s, keep):
        atlas.parts(i)[:] = [atlas.primitive(material, *mesh(s, 34)), *keep]
    box = lambda x0, x1, r, c: ring(x0, x1, 0, r, c)
    at = lambda c, a, b: across(c, a, b).translate([0, float(AXIS), 0])
    a, b = atlas.parts(515)
    s = solid_of(a, atlas)
    s -= ring(-1110, -1022.99, 0, 100) ^ at(outline(13)+old.joined([CrossSection.circle(20, 24).translate([float(z), float(y)]) for y, z in ((48, -32), (45, 36), (-72, -40), (-70, 38))]), -1110, -1022.99)
    s += box(-1023, -1011, 40, S)+box(-1023, -1003, 34, S)+box(-1023, -1003, 29.4, C)
    s -= box(-1023.5, -1000, 28, S)+box(-1023.5, -1000, 26, C)
    for y, z in SCREWS:
        s -= cylinder(S+[-1030, y, z], S+[-1012, y, z], 3.9, n=20)
    pins = [q for q in solid_of(b, atlas).decompose() if q.bounding_box()[0] < -1060]     # știfturile rămân; șuruburile trec la capac
    write(515, ALU, max(s.decompose(), key=lambda q: q.volume()), [atlas.primitive(b['material'], *mesh(union(pins), 34))] if pins else [])
    m = atlas.parts(519)[0]
    s = solid_of(m, atlas)+box(-810, -796, 40, S)+box(-810, -796, 36, C)+box(-797, -791.5, 34.6, S)+box(-797, -791.5, 29, C)
    s -= box(-812, -796.7, 31, S)+box(-796.8, -790, 28, S)+box(-812, -790, 26, C)+ring(-796, -794.2, 0, 32.6)
    s -= union([cylinder([-812, RODY, z], [-790, RODY, z], RODR+.1, n=36) for z in (-RODZ, 0, RODZ)])+ring(-812, -798.8, 0, 8.9, IDLER)
    write(519, ALU, s, atlas.parts(519)[1:])
    m = atlas.parts(520)[0]
    s = solid_of(m, atlas)+(ring(-739, -704, 0, 17.6, C)-ring(-760, -708, 0, 13.3, C))
    s -= ring(-760, -714, 0, 13.3, C)
    write(520, ALU, s, atlas.parts(520)[1:])


def patch(atlas):
    import noduri
    from forms import mesh

    def write(i, groups):
        atlas.parts(i)[:] = [atlas.primitive(m, *mesh(union(s), 30)) for m, s in groups.items()]
    first, gears = pieces(atlas, 528, GEAR, S), {i: pieces(atlas, i, GEAR, S)[0] for i in range(530, 535)}
    lay = pieces(atlas, 538, GEAR, C)
    assert len(first) == 1 and len(lay) == 6, (len(first), len(lay))
    idler = pieces(atlas, 539, GEAR, IDLER)
    first = [fit(first[0], [lay[0]], S)]                    # lay: priza constantă, 3, 2, 1, marșarier, 5
    gears = {i: gears[i] if i == 533 else fit(gears[i], [lay[k]], S) for i, k in ((530, 1), (531, 2), (532, 3), (533, 4), (534, 5))}
    idler = [fit(idler[0], [lay[4]], IDLER)]
    gears[533] = fit(gears[533], idler, S)
    cases(atlas)
    # arborele primar
    b4, r4 = taper(-1019, -1004.5, 15, 28, S)
    s = shaft(INPUT)+first[0]+dog(-975, -967.5, 12)+spline(-1148, -1094, 12.2, 14.3, n=10)
    s -= ring(-1001, -960, 0, 11.2)+ring(-981.6, -960, 0, 18.4)
    write(528, {GEAR: [s], STEEL: [b4], 182: [r4]})
    # arborele secundar cu roțile lui
    b136, r136 = taper(-810.4, -796.8, 14, 31, S, -1)
    b50, r50 = balls(-717, -703.4, 12.6, 32.8)
    wheel, pinion, x, r = speedo()
    write(529, {STEEL: [shaft(MAIN)+spline(-966.9, -953.4, 12.8, 13.9, n=24)+spline(-884.4, -865.4, 13.9, 14.9, n=24)-ring(-968.7, -967.1, 12.5, 30)-ring(-865, -863.5, 14.35, 30), b136, b50, wheel], 182: [r136, r50]})
    loose = lambda i, x0, x1, bore: gears[i]+dog(x0, x1, bore)+ring(*sorted((x0, x0+np.sign(x0-x1)*20)), bore, 21)-ring(-1000, -700, 0, bore)
    write(530, {GEAR: [loose(530, -945.3, -953, 17.9)], 182: [needles(-945.5, -926.6, 14.45, 17.85)]})
    write(531, {GEAR: [loose(531, -892.5, -884.8, 17.9)], 182: [needles(-911.5, -892.4, 14.45, 17.85)]})
    write(532, {GEAR: [loose(532, -857.2, -864.9, 17.9)], 182: [needles(-857.4, -838.2, 14.45, 17.85)]})
    fixed = lambda i, a, b: gears[i]+ring(a, b, 13, 19.5)-ring(-1000, -700, 0, 14.02)
    write(533, {GEAR: [fixed(533, -836, -814.2)]})
    write(534, {GEAR: [fixed(534, -790.5, -764)]})
    # sincroanele
    write(535, {STEEL: [hub(-967, -953.3, 13.95), collar(-960.15, 20), circlip(-968.6, -967.2, 12.6, 15.4)], BRASS: [blocker(-971.7, -967.2), blocker(-948.6, -953.1)]})
    write(536, {STEEL: [hub(-884.5, -865.1, 14.95), collar(-874.85, 25), circlip(-864.9, -863.6, 14.4, 16.4)], BRASS: [blocker(-889.2, -884.7), blocker(-860.5, -865)]})
    write(537, {STEEL: [hub(-758.8, -745, 11.65, C), collar(-751.9, 18, C), circlip(-744.8, -743.5, 11.2, 14.4, C)], BRASS: [blocker(-763.5, -759, C)]})
    # arborele intermediar
    b154, r154 = taper(-1019, -1004.8, 11.6, 26, C)
    b160, r160 = taper(-810.4, -796.8, 12.1, 26, C, -1)
    fifth = lay[-1]+dog(-766.8, -759.1, 15.7, C)+ring(-787.5, -766, 15, 21, C)-ring(-800, -700, 0, 15.7, C)
    trunk = union([shaft(LAY, C), *lay[:-1]])-ring(-744.9, -743.4, 11.1, 30, C)
    write(538, {GEAR: [trunk, fifth], STEEL: [b154, b160], 182: [r154, r160, needles(-787, -766.6, 12.45, 15.65, C)]})
    c = IDLER
    keep = [cylinder(c+[-835.8, 0, 0], c+[-799, 0, 0], 8.8, n=40)]
    write(539, {GEAR: [idler[0]-ring(-850, -800, 0, 9, c)], STEEL: keep})
    # axele și furcile
    rods = [cylinder([-986.2, RODY, z], [-741, RODY, z], RODR, n=40) for z in (-RODZ, 0, RODZ)]
    write(540, {STEEL: rods, ALU: [fork(-960.15, RODY, RODZ, S), fork(-874.85, RODY, 0, S), fork(-751.9, RODY, -RODZ, C, (.5, -.87))]})
    old_drive = atlas.parts(521)[0]
    atlas.parts(521)[:] = [old_drive, atlas.primitive(4, *mesh(pinion, 30)), *atlas.parts(521)[1:]]
    # dopurile stau acum pe bosaje, cu inele de etanșare
    along = old.along
    fill = along((300, -45, -95.6), (300, -45, -103), 18.5, n=40)+along((300, -45, -75), (300, -45, -96), 14, n=32)-along((300, -45, -95.6), (300, -45, -105), 8.2, n=6)
    drain = along((298, -144.5, -20), (298, -150.5, -20), 14.5, n=40)+along((298, -122, -20), (298, -145, -20), 9.6, n=28)-along((298, -142, -20), (298, -152, -20), 8, n=6)
    write(518, {STEEL: [fill, drain]})
    write(noduri.ID['inele_dop'], {COPPER: [along((300, -45, -94), (300, -45, -95.6), 18, n=40)-along((300, -45, -90), (300, -45, -99), 14.1, n=40),
                                            along((298, -143, -20), (298, -144.5, -20), 14, n=40)-along((298, -140, -20), (298, -150, -20), 9.8, n=32)]})
    write(noduri.ID['capac_fata'], cover())
    write(noduri.ID['teanc_axial'], stack())
    write(noduri.ID['arcuri_sincron'], {ZINC: [spring(-966, 18.3), spring(-954.3, 18.3, turn=60), spring(-883.5, 18.3), spring(-866.2, 18.3, turn=60), spring(-757.8, 18.3, C)]})
    write(noduri.ID['distantiere'], {STEEL: [ring(-814, -810.6, 14.05, 20.5), ring(-796.7, -796.2, 24, 27.8), circlip(-796, -794.3, 27, 32.5, ears=-1)]})
    write(noduri.ID['lagar_spate'], {STEEL: [ring(-796.2, -788.9, 12.6, 20, C)], 182: [needles(-739.5, -721, 9.65, 13.2, C)]})
    write(noduri.ID['tabla_marsarier'], {ZINC: [guard()]})
