"""Podeaua văzută de dedesubt: 960/961 presate, cu nervuri și locașul tobei, 956–958, 959, 1103, 1114 și roata de rezervă. EPC 61/015 și 61/045.

Traseul nervurilor, pragurile, benzile cu găuri și steaua din locașul roții sunt măsurate pe evo_2, 3, 4 și 7, cu camera reconstituită.
Adâncimea nervurilor (6 mm) și înălțimile sunt estimate. Capacul pompei de benzină din stânga nu există la diesel.
"""
from kit import *
import rear
from tailor import bump, clip, outside

Y = 189.5
END = 846.
RIBS = [[(-244, 269), (-113, 270)], [(-239, 357), (0, 360), (67, 308)], [(-31, 269), (85, 270), (151, 327)], [(79, 361), (186, 362), (243, 320)],
        [(130, 247), (206, 180), (299, 181)], [(164, 278), (261, 279), (323, 333)], [(255, 365), (358, 366), (415, 315)],
        [(302, 242), (371, 181), (431, 179)], [(334, 275), (425, 274)], [(-783, 233), (-739, 272), (-655, 275)], [(-660, 337), (-596, 278)]]
RECESS = [(502, -30), (497, -240), (514, -330), (560, -364), (850, -364), (1100, -364), (1100, -30)]
DEEP = 36.
SEAM = 602.


def inner_edge():
    return [(-801, 185), (-700, 158), (-600, 128), (-510, 106), (-400, 96), (END, 95)]


def recess():
    return raised(shape(RECESS, 34), DEEP, 34, step=2.)


def floor(right):
    k = -1 if right else 1
    outline = shape([*inner_edge(), (END, 812), (-801, 812)])
    ribs = [bead(r, 14, -8.) for r in RIBS if not (right and max(x for x, _ in r) < -590)]
    ribs += [bead([(-271, 431), (433 if right else 560, 431)], 6, -4.5)]
    ribs += [bead([(-560, 690), (780, 690)], 9, 5)]
    plugs = [raised(disc(q, 21, 40), 3, 6) for q in ((-600, 549), (790, 549), (425, 410))]
    ease_in = lambda u: 176.5+(Y-176.5)*ease(-801, -560, u)
    pit = recess() if right else None

    def relief(u, v):
        h = ease_in(u)-5*ease(SEAM-6, SEAM+8, v)
        for r in (*ribs, *plugs):
            h = h+r(u, v)
        return h+pit(u, -np.asarray(v)) if right else h
    s = level(sheet(outline, relief, 1.5, 4., .07))
    if not right:                                           # degajare pentru cablul frânei de mână
        s -= rbox([26, 160, 80], [68, 215, 107], 4, 1)
    else:                                                   # degajare pentru suportul țevii din față, 1233
        s -= rbox([-606, 160, 60], [-566, 215, 152], 5, 1)
    a, b = s.split_by_plane([0, 0, 1], SEAM+1)
    wall = curve([(END-1, Y, 0), (END+4, Y+4, 0), (857.6, 215, 0), (857.6, 300, 0), (859, 340, 0), (880, 388, 0), (898, 430, 0)], 5, 14)          # lasă loc bucșei barei de împingere
    if right:                                               # locașul tobei iese prin peretele din spate
        wall_low = curve([(END-1, Y+DEEP, 0), (862, Y+DEEP+3, 0), (874, 250, 0), (884, 320, 0), (898, 430, 0)], 5, 10)
        back = [panel(wall_low, 95, 330), panel(wall, 364, 812), ]
        back.append(loft([np.c_[w[:, :2], np.full(len(w), z)] for w, z in ((outline_of(wall_low), 330), (outline_of(wall, len(outline_of(wall_low))), 364))]))
    else:
        back = [panel(wall, 95, 812)]
    # benzile cu găuri de pe marginea tunelului
    strip = []
    for x0, z0, x1, z1 in ((-845, 160, -508, 113), (-318, 104, -262, 104), (228, 104, 276, 104)):
        d = unit([x1-x0, 0, z1-z0])
        n = np.array([-d[2], 0, d[0]])
        c = shape([(0, 0), (np.hypot(x1-x0, z1-z0), 0), (np.hypot(x1-x0, z1-z0), 32), (0, 32)], 4)
        for q in np.arange(18, np.hypot(x1-x0, z1-z0)-8, 40):
            c -= disc((q, 16), 5, 20)
        y = 174 if x0 < -800 else Y-1.6
        strip.append(c.extrude(2).transform(np.c_[d, n, np.cross(d, n), [x0, y, z0]]))
    if right:
        strip[0] -= rbox([-606, 160, 60], [-566, 215, 200], 5, 1)
    caps = [cylinder([x, y-4.4, z], [x, y+2, z], 18, 16, 32) for x, z, y in ((425, 410, Y),)]
    out = {PVC: [a if a.bounding_box()[2] < SEAM-50 else b, *back], PVCDARK: [b if a.bounding_box()[2] < SEAM-50 else a], GALVANIZED: strip, RUBBER: caps}
    return {m: [flip(s) for s in q] for m, q in out.items()} if right else out


def outline_of(path, n=None):
    """Conturul închis al unei table de 1,5 mm după un profil în X, Y."""
    p = np.asarray(path)[:, :2]
    if n:
        t = np.linspace(0, len(p)-1, n//2)
        p = np.c_[np.interp(t, np.arange(len(p)), p[:, 0]), np.interp(t, np.arange(len(p)), p[:, 1])]
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    m = np.c_[-d[:, 1], d[:, 0]]*.8
    return np.vstack([p-m, (p+m)[::-1]])


def panel(path, z0, z1):
    return area(outline_of(path)).extrude(z1-z0).translate([0, 0, z0])


# ---------------------------------------------------------------- locașul roții de rezervă
WHEEL, OLD = (1770., -125.), (1811., -45.)
LOW = 261.


def well(inset):
    x, z = WHEEL
    i = inset
    return turned([(LOW+i, 0), (LOW+i, 284), (LOW+i+5, 296-i/2), (LOW+16+i/2, 303-i), (LOW+38, 307-i), (rear.WELL_TOP-i, 316-i), (rear.WELL_TOP-i, 0)], [x, 0, z], [0, 1, 0], 128)


def star():
    """Fundul locașului: cinci câmpuri presate, între ele brațele stelei; un disc rotund în spate, o cupă de scurgere în față."""
    x, z = WHEEL
    c = disc((x, z), 300, 180)
    arms = []
    for q in np.radians([180, 180+72, 180+144, 180-72, 180-144]):
        d = np.array([np.cos(q), np.sin(q)])
        arms.append(trail([(x, z), tuple((x, z)+d*330)], 21))
    fields = (disc((x, z), 262, 96)-disc((x, z), 72, 48)-joined(arms)).offset(-12, JoinType.Round, 2, 24).offset(12, JoinType.Round, 2, 24)
    dish = disc((1858, -58), 64, 64)
    f = [raised(q, -4.5, 9, step=2.) for q in fields.decompose()]
    ring, inner = raised(dish, -5, 12, step=2.), raised(disc((1858, -58), 34, 48), 4, 12, step=2.)
    cup = raised(disc((1512, -112), 23, 40), 7, 9)
    tow = [bead([(1692, zz), (1808, zz)], 8, -4) for zz in (-304, -262)]
    def relief(u, v):
        r = np.hypot(u-x, v-z)
        rim = 19-np.sqrt(np.clip(19**2-np.clip(r-283, 0, 18.4)**2, 0, None))
        return LOW+1.1+rim+sum(q(u, v) for q in f)+ring(u, v)+inner(u, v)+cup(u, v)+sum(q(u, v) for q in tow)
    plate = level(sheet(c, relief, 1.8, 4., .04))
    return plate-cylinder([1512, 200, -112], [1512, 300, -112], 9, n=32)


def boot():
    saved = {k: getattr(rear, k) for k in ('WHEEL', 'BAY', 'well', 'WELL_R')}
    rear.WHEEL, rear.BAY, rear.well, rear.WELL_R = WHEEL, (203., 520.), well, 306.
    try:
        s = rear.floor()
    finally:
        for k, v in saved.items():
            setattr(rear, k, v)
    s = s-cylinder([WHEEL[0], LOW-9, WHEEL[1]], [WHEEL[0], LOW+13, WHEEL[1]], 298.6, n=180)
    s += cylinder([WHEEL[0], LOW+1, WHEEL[1]], [WHEEL[0], LOW+95, WHEEL[1]], 16, 11, 32)
    # ochiul de remorcare din spate dreapta, cu talpă sudată pe locaș
    eye = joined([shape([(1722, -388), (1722, -306), (1880, -312), (1928, -330), (1928, -372), (1880, -388)], 10), disc((1914, -348), 26, 40)])
    fold = raised(shape([(1730, -374), (1730, -322), (1866, -330), (1866, -366)], 12), -13, 9)
    lipped = raised(disc((1914, -348), 20, 40), 5, 5)
    tow = level(sheet(eye, lambda u, v: 256+fold(u, v)+lipped(u, v), 3., 4.))-cylinder([1914, 200, -348], [1914, 300, -348], 14, n=32)
    tow += union([rbox([1740, 243, z-2], [1920, 262, z+2], 1, 2) for z in (-384, -310)])-cylinder([1914, 200, -348], [1914, 300, -348], 22, n=32)
    side = [bead_solid(-452, 236, 279), bead_solid(494, 326, 375)]
    return {PVC: [s, star(), tow, *side]}


def bead_solid(z, y0, y1):
    """Lonjeronul din spate, de o parte și de alta a locașului."""
    return Manifold.batch_hull([rbox([1576, y0, z-22], [1944, y1-10, z+22], 8, 0), rbox([1566, y1-16, z-34], [1956, y1, z+34], 6, 0)])


def bench():
    """958: traversă în formă de pălărie sub bancheta din spate, pe fața de sus a podelei."""
    prof = shape([(800, Y+1), (806, Y+1), (812, 226), (836, 226), (842, Y+1), (848, Y+1), (848, Y+3), (844, Y+3), (838, 229), (810, 229), (804, Y+3), (800, Y+3)])
    left = prof.extrude(616).translate([0, 0, 190])
    right = prof.extrude(436).translate([0, 0, -806])
    return {PVC: [left, right]}


def caps():
    """959: capacele rotunde de sub prinderile din spate ale cadrului auxiliar, în podea."""
    out = []
    for z in (-60, 60):
        out.append(turned([(-1, 0), (-1, 24), (2, 24), (6, 20), (6, 0)], [1340, 623, z], unit([.32, 1, 0]), 40))
    return {RUBBER: out}


def parts():
    return {960: floor(False), 961: floor(True), 958: bench(), 959: caps(), 1114: boot()}


PAINTED = (956, 957, 1103, 1112, 1113)
TOOLS = np.array([0., 0., -56.])                            # trusa de scule stă lângă locaș, nu în el
SHIFT = np.array([WHEEL[0]-OLD[0], 0, WHEEL[1]-OLD[1]])


def patch(atlas):
    # culorile: bej în mijloc, aproape negru spre praguri (evo_2, evo_3)
    for i in PAINTED:
        out = []
        for p in atlas.parts(i):
            if p['material'] not in (135, 15):
                out.append(p)
                continue
            at, big = 560 if i in (956, 957) else 590, np.inf
            side = outside(atlas, p, (-big, -big, -at), (big, big, at), PVCDARK)
            mid = outside(atlas, p, (-big, -big, at), (big, big, big), PVC)
            mid = mid and outside(atlas, mid, (-big, -big, -big), (big, big, -at))
            out += [q for q in (mid, side) if q is not None]
        atlas.parts(i)[:] = out
    for p in atlas.parts(1191):
        p['material'] = PVC
    # tunelul și covorul se termină la peretele de sub banchetă; locașul tobei ridică podeaua din dreapta spate
    far = np.inf
    clip(atlas, 1191, (872, -far, -far), (far, far, far))
    for i in (772, 773):
        clip(atlas, i, (838, -far, -far), (far, far, far))
    clip(atlas, 1103, (-far, -far, -112), (far, 470, 112))
    p = atlas.parts(1103)[0]                                    # muchia de sus ajunge la traversa 1104; rămânea o fantă de 10 mm
    v, n, f, color, uv = atlas.data_of(p)
    top = v[:, 1] > 505
    v = v+top[:, None]*np.array([6.6, 12.4, 0])
    atlas.parts(1103)[0] = atlas.primitive(p['material'], v, n, f, color, uv)
    # sub picioare, covorul și izolația stau pe podea, nu prin ea
    ground = lambda x: 176.5+(Y-176.5)*ease(-801, -560, x)
    for i, up_ in ((1191, 2.6), (773, 3.4), (771, 9.)):
        base = lambda x, y, z, up_=up_: np.where((y < 200) & (x > -801) & (x < -430), np.maximum(y, ground(x)+up_), y)
        bump(atlas, i, ((-801, -600), (-440, 620)), base, 40.)
    pit = recess()
    for i, up_ in ((1191, 4.5), (773, 9.5), (772, 14.5), (777, 22.)):
        def rise(x, y, z, up_=up_, i=i):
            deep = pit(x, z)
            if i == 777:                                       # covorașul trece larg peste marginea adânciturii
                deep = np.max([pit(x+a, z+b) for a in (-16, 0, 16) for b in (-16, 0, 16)], axis=0)
            top = Y+deep+up_
            return np.where((deep > .3) & (y < 420), np.maximum(y, top+(y-205.5 if i == 777 else 0)), y)
        bump(atlas, i, ((480, -385), (900, -60)), rise)
    for i, move in ((1013, SHIFT), (1014, SHIFT), (1015, SHIFT), (507, TOOLS), (508, TOOLS), (509, TOOLS+[0, 0, -6])):
        atlas.parts(i)[:] = [atlas.move(p, np.eye(3), move) for p in atlas.parts(i)]
