"""Pasajele roților și turnurile amortizoarelor față: 64–66, 69–71, 93, 34, 36–40, 44, 46–50, 1387–1389, 1396–1398.

Tabla este o singură ambutisare, calculată ca suprafață de nivel: turn cu umeri rotunjiți, umăr larg spre față și jgheab lângă aripă.
Poziția turnului vine din vederea frontală 76 Hagerty: distanța dintre piulițe / distanța dintre marginile aripilor = 970/1302 = 0,745,
iar marginea aripii este la z 696 în model, deci axul este la circa 520 mm de mijlocul mașinii (înainte 550).
"""
from functools import lru_cache

from bay import *
from manifold3d import Error, Mesh
from brakes import STEEL as ROUTE

PAINT = 15
CX, CZ = -1370., 528.
BACK = 116.                       # cu cât a trecut axul spre spate față de V44, după triangulația din cele două fotografii ale proprietarului
LEDGE, TOP_R = 769., 70.
OLD_Z, PIVOT = 551.5, 430.        # axul vechi la nivelul suportului și înălțimea fuzetei, unde amortizorul nu se mută
X0, XS, X1 = -1845., -1699.5, -1256.
SHEET = 1.8


def step(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def smin(a, b, k):
    h = np.maximum(k-abs(a-b), 0)/k
    return np.minimum(a, b)-h*h*k/4


def smax(a, b, k):
    return -smin(-a, -b, k)


def rail(x):
    """Marginea de sus a pasajului, neschimbată."""
    return np.interp(x, [-1845, -986], [754, 866])


def ease(t, knots, values, w):
    """Linie frântă cu colțurile rotunjite pe lățimea ±w."""
    return np.mean([np.interp(t+d*w, knots, values) for d in np.linspace(-1, 1, 9)], axis=0)


def shelf(x, z):
    """Înălțimea tablei între jgheab și marginea dinspre motor."""
    back = rail(x)-.36*(690-z)
    high = ease(x, [-1845, -1764, -1716, -1660, -1610, -1560, -1505, -1449, -1404, -1324, -1294], [470, 572, 604, 645, 662, 675, 694, 712, 726, 738, 748], 20)
    high = high+(back-high)*np.maximum(step(-1728, -1808, x), step(-1308, X1-4, x))      # se leagă de tabla veche
    low = smin(high, ease(z, [470, 540, 575, 592], [560, 583, 593, 625], 6), 16)
    near = step(-1534, -1432, x)*step(488, 566, z)                       # lângă turn umărul rămâne sus și lat
    t = step(570, 608, z)
    return low+(high-low)*(1-(1-t)*(1-near))


def body(p):
    """Volumul de sub tablă: negativ în interior."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    e = .5
    s = shelf(x, z)
    slope = np.hypot((shelf(x+e, z)-shelf(x-e, z))/(2*e), (shelf(x, z+e)-shelf(x, z-e))/(2*e))
    belly = step(478, 575, y)
    inner = 594-belly*ease(x, [-1845, -1692, -1662, -1630, -1570, -1444, -1384, -1294, X1], [0, 0, 62, 92, 116, 108, 60, 0, 0], 12)
    arch = smax((y-s)/np.sqrt(1+slope**2), inner-z, np.interp(x, [-1309, X1], [30, 11]))
    gutter = smax(y-(rail(x)-.36*(690-z)), 663-z, 14)
    arch = np.maximum(smin(arch, gutter, 20), y-(rail(x)-.36*(690-z)))     # racordul nu ridică marginea de sus
    flare = step(620, 472, y)
    r = np.hypot(x-CX, z-(CZ+30*flare))-(TOP_R+42*flare)
    return smin(smax(r, y-LEDGE, 13), arch, 34)


def grad(p, e=.4):
    g = np.stack([body(p+e*d)-body(p-e*d) for d in np.eye(3)], 1)
    return g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


@lru_cache(1)
def solid():
    """Suprafața de nivel zero pe o grilă de 7 mm, prin tetraedre, cu vârfurile așezate apoi exact pe suprafață."""
    lo, h, shape = np.array([X0-20, 270., 400.]), 7., np.array([90, 89, 47])
    axes = [lo[k]+h*np.arange(shape[k]) for k in range(3)]
    p = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
    f = body(p)
    q = p.reshape(*shape, 3)
    rim = np.zeros(shape, bool)                                          # marginea grilei rămâne afară: solid închis
    for k in range(3):
        rim[tuple(slice(None) if j != k else [0, -1] for j in range(3))] = True
    f = np.where(rim.ravel(), np.maximum(f, 1), f)
    f = np.where(abs(f) < 1e-6, 1e-6, f)
    index = np.arange(len(p)).reshape(shape)
    corner = lambda d: index[tuple(slice(d[k], shape[k]-1+d[k]) for k in range(3))].ravel()
    tets = []
    for order in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
        d, path = np.zeros(3, int), [corner((0, 0, 0))]
        for k in order:
            d[k] = 1
            path.append(corner(tuple(d)))
        tets.append(np.stack(path, 1))
    tets = np.vstack(tets)
    inside = f[tets] < 0
    tets = tets[inside.any(1) & ~inside.all(1)]
    tets = np.take_along_axis(tets, np.argsort(f[tets] >= 0, axis=1, kind='stable'), 1)      # întâi cele din interior
    count = (f[tets] < 0).sum(1)
    edges = []
    for n, faces in ((1, [[(0, 1), (0, 2), (0, 3)]]), (3, [[(0, 3), (1, 3), (2, 3)]]), (2, [[(0, 2), (0, 3), (1, 3)], [(0, 2), (1, 3), (1, 2)]])):
        t = tets[count == n]
        for face in faces:
            edges.append(np.stack([t[:, list(e)] for e in face], 1))
    edges = np.sort(np.vstack(edges), axis=2)
    u, k = np.unique(edges.reshape(-1, 2), axis=0, return_inverse=True)
    t = f[u[:, 0]]/(f[u[:, 0]]-f[u[:, 1]])
    t = np.clip(t, .02, .98)[:, None]
    v, faces = p[u[:, 0]]*(1-t)+p[u[:, 1]]*t, k.ravel().reshape(-1, 3)
    c = v[faces]
    n = np.cross(c[:, 1]-c[:, 0], c[:, 2]-c[:, 0])
    out = np.zeros(len(faces))                                           # sensul: spre exteriorul volumului
    for j in range(3):
        a, b = u[faces.ravel()].reshape(-1, 3, 2)[:, j].T
        d = p[b]-p[a]
        out += (n*d*np.sign(f[b]-f[a])[:, None]).sum(1)
    faces = np.where((out < 0)[:, None], faces[:, ::-1], faces)
    free = (v > lo+2*h).all(1) & (v < lo+h*(shape-3)).all(1)
    for _ in range(3):
        v[free] -= np.clip(body(v[free]), -1, 1)[:, None]*grad(v[free])
    return v, faces


def make(v, faces):
    m = Manifold(Mesh(v.astype('f4'), faces.astype('u4')))
    assert m.status() == Error.NoError, m.status()
    return m


def swollen(d, side=-1):
    """Volumul de sub pasajul roții, umflat cu d mm; `side` −1 este dreapta mașinii."""
    v, faces = solid()
    w = v+d*grad(v)
    return make(w*[1, 1, -1], faces[:, ::-1]) if side < 0 else make(w, faces)


def pressed():
    v, faces = solid()
    outer, inner = make(v, faces), make(v-SHEET*grad(v), faces)
    s = outer-inner
    s = s ^ box((X0, 280, 400), (X1, 880, 690))
    s -= box((-1700, 270, 400), (X1+1, 472, 588))                       # sub turn rămâne inelul 67 / 72
    s -= box((-1585, 270, 400), (X1+1, 430, 700))
    s -= box((X0-1, 270, 400), (X1+1, 300, 700))
    s -= cylinder((CX, 736, CZ), (CX, 796, CZ), 44, n=48)
    return s.simplify(.12)


def smooth(part):
    """Normalele tablei vin din gradientul suprafeței, nu din triunghiuri."""
    v, n, f, *rest = part
    g = grad(v)
    side = (g*n).sum(1)
    on = np.minimum(abs(body(v)), abs(body(v)+SHEET)) < .35
    n = np.where((on & (side > .8))[:, None], g, np.where((on & (side < -.8))[:, None], -g, n))
    return (v, n, f, *rest)


def ring():
    """Întăritura de pe turn, cu urechea crestată spre balama."""
    disc = CrossSection.circle(TOP_R-6, 64)
    ear = CrossSection.batch_hull([CrossSection.circle(20, 24).translate([-14, 48]), CrossSection.circle(9, 24).translate([30, 78])])
    lug = CrossSection.batch_hull([CrossSection.circle(24, 24).translate([14, -40]), CrossSection.circle(6.5, 20).translate([26, -68])])   # urechea mică dinspre motor
    s = disc+(disc+ear+lug).offset(5).offset(-5)-CrossSection.circle(44, 48)-CrossSection.circle(2.6, 14).translate([26.5, -69])
    s -= CrossSection.batch_hull([CrossSection.circle(3.4, 14).translate(q) for q in ([12, 66], [24, 73])])
    rim = (disc-CrossSection.circle(TOP_R-8.5, 64)).extrude(2)
    turn = lambda m, y: m.transform(np.array([[1, 0, 0, CX], [0, 0, 1, y], [0, 1, 0, CZ]], float))
    return turn(s.extrude(2.2), LEDGE-.2)+turn(rim, LEDGE+1.6)


def upright(profile, y):
    """Corp de rotație pe axul turnului; perechi (înălțime, rază)."""
    return turned([(h+y, r) for h, r in profile], (CX, 0, CZ), (0, 1, 0), 64)


STUDS = [np.array([CX+51*np.cos(a), LEDGE, CZ+51*np.sin(a)]) for a in np.radians([90, 210, 330])]


def mount():
    """39 / 49: flanșă cu trei prezoane și corp de cauciuc cu două trepte."""
    y = LEDGE+2
    lobes = CrossSection.batch_hull([CrossSection.circle(46, 48)]+[CrossSection.circle(11, 20).translate([q[0]-CX, q[2]-CZ]) for q in STUDS])
    plate_ = (lobes-CrossSection.circle(15, 32)).extrude(3).transform(np.array([[1, 0, 0, CX], [0, 0, 1, y], [0, 1, 0, CZ]], float))
    rubber = upright([(3, 43), (12, 44), (16, 42.5), (17, 39), (20, 38.5), (21, 42), (29, 41), (33, 38)], y)
    rubber -= cylinder((CX, y-5, CZ), (CX, y+40, CZ), 13, n=32)
    core = cylinder((CX, y-4, CZ), (CX, y+34, CZ), 13, n=32)-cylinder((CX, y-6, CZ), (CX, y+40, CZ), 7.1, n=24)
    nuts, bolts = [], []
    for q in STUDS:
        a = q+[0, 5, 0]
        nuts.append(cylinder(a-[0, .3, 0], a+[0, 1.4, 0], 8, n=24)+nut(a+[0, 1, 0], a+[0, 8, 0], 13))
        bolts.append(cylinder(q-[0, 6, 0], q+[0, 19, 0], 3.9, n=16))
    return {STEEL: [plate_]+bolts, MACHINED: nuts+[core], RUBBER: [rubber]}


def stop(yaw):
    """40 / 50: placă opritoare în formă de jgheab, circa 80 × 47 mm față de inelul de cauciuc de 84 mm, și piulița tijei."""
    y = LEDGE+36
    rows = []
    for x in np.r_[-40., -39.2, -37.4, -34, np.linspace(-28, 28, 9), 34, 37.4, 39.2, 40]:
        w = 23.6-.9*np.cos(x/28*np.pi/2)**2*(abs(x) < 28)-6*(1-np.sqrt(max(0, 1-max(0, abs(x)-34)**2/36.01)))
        z = np.r_[-1., -.93, -.8, -.62, -.42, 0, .42, .62, .8, .93, 1]*w
        h = 12*np.clip((abs(z)-6)/17.6, 0, 1)**1.8-2.4*(x/40)**2          # marginile lungi ridicate, capetele puțin lăsate
        rows.append(np.vstack([np.c_[np.full(11, x), h+3, z], np.c_[np.full(11, x), h, z][::-1]]))
    dish = loft(rows)
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    dish = dish.transform(np.array([[c, 0, s, CX], [0, 1, 0, y], [-s, 0, c, CZ]]))-cylinder((CX, y-2, CZ), (CX, y+6, CZ), 7, n=24)
    top = np.array([CX, y+2, CZ])
    return {GALV: [dish], ZINC: [cylinder(top, top+[0, 2, 0], 13, n=32)+nut(top+[0, 1.8, 0], top+[0, 13, 0], 22, 6.15)]}


def mirrored(group):
    m = np.diag([1., 1., -1.])
    return {k: [s.transform(np.c_[m, np.zeros(3)]) for s in v] for k, v in group.items()}


def clip(part, x):
    """Partea din spatele planului X, cu triunghiurile tăiate exact."""
    v, n, f, *_ = part
    out = []
    for t in f:
        q = [np.r_[v[k], n[k]] for k in t]
        r = []
        for a, b in zip(q, q[1:]+q[:1]):
            if a[0] >= x:
                r.append(a)
            if (a[0] >= x) != (b[0] >= x):
                r.append(a+(b-a)*(x-a[0])/(b[0]-a[0]))
        out += [np.stack([r[0], r[k], r[k+1]]) for k in range(1, len(r)-1)]
    w = np.array(out).reshape(-1, 6)
    u, k = np.unique(w.round(5), axis=0, return_inverse=True)
    f = k.ravel().reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return u[:, :3], u[:, 3:]/np.linalg.norm(u[:, 3:], axis=1, keepdims=True), f


# ---------------------------------------------------------------- ce se mută odată cu turnul
def lean(p, side):
    """Amortizorul se înclină spre motor în jurul fuzetei."""
    q = p.copy()
    t = np.maximum(q[:, 1]-PIVOT, 0)/(LEDGE+17-PIVOT)
    q[:, 0] += BACK*t
    q[:, 2] -= side*(OLD_Z-CZ)*t
    return q


def plumb(p, side):
    """Capătul filetat al tijei iese drept prin piuliță; înclinarea amortizorului o preia articulația din cauciuc."""
    q = p.copy()
    top = p[:, 1] > LEDGE+43.4                                         # numai capătul subțire, peste umărul tijei
    end = p[p[:, 1] > p[:, 1].max()-2]                                  # fața de sus a tijei; șaiba veche este descentrată
    c = end.min(0)/2+end.max(0)/2
    q[top, 0] += CX-c[0]-.133*(p[top, 1]-c[1])
    q[top, 2] += side*CZ-c[2]+side*.1225*(p[top, 1]-c[1])
    return q


def around_tower(angle):
    """Cablurile senzorilor urcă răsucit în jurul amortizorului și ies prin fața turnului."""
    def move(p, side):
        q = lean(p, side)
        t = step(500, 655, p[:, 1])
        up = np.clip((p[:, 1]-PIVOT)/(LEDGE+17-PIVOT), 0, 1)
        axis, ax = CZ+(OLD_Z-CZ)*(1-up), CX-BACK*(1-up)
        a = np.radians(angle)*t
        dx, dz = q[:, 0]-ax, q[:, 2]*side-axis
        out = q.copy()
        out[:, 0] = CX*t+ax*(1-t)+np.cos(a)*dx+np.sin(a)*dz
        out[:, 2] = side*(CZ*t+axis*(1-t)-np.sin(a)*dx+np.cos(a)*dz)
        return out
    return move


def moved(atlas, i, change, side):
    parts = []
    for p in atlas.parts(i):
        v, n, f, c, uv = atlas.data_of(p)
        assert uv is None
        w = change(v, side)
        e = .05                                                          # normalele urmează deformarea
        a = np.cross(n, np.where(abs(n[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]))
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(n, a)
        m = np.cross(change(v+e*a, side)-w, change(v+e*b, side)-w)
        m /= np.linalg.norm(m, axis=1, keepdims=True)
        parts.append(atlas.primitive(p['material'], w, m, f, c))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts


def hug(x):
    """Conducta 473 trece pe lângă turn la distanță constantă."""
    d = (TOP_R+4.6)**2-(x-CX)**2
    return np.minimum(469., CZ-np.sqrt(np.maximum(d, 0)))


def brake_line(atlas):
    old, runs = [], []
    for p in atlas.parts(473):
        v, n, f, c, uv = atlas.data_of(p)
        if p['material'] != ROUTE:
            old.append(p)
            continue
        keep = np.ones(len(f), bool)
        for side in (1, -1):
            z = v[:, 2]*side
            top = (v[:, 1] > 692) & (z > 455) & (z < 482) & (v[:, 0] > -1612) & (v[:, 0] < -1222)
            if not top.any():
                continue
            xs = np.sort(v[top, 0])
            groups = np.split(xs, np.where(np.diff(xs) > 1.5)[0]+1)
            rings = [g.mean() for g in groups]
            if not min(rings) < -1520 < -1322 < max(rings):
                continue                                                  # conductele noi din mănunchi
            a, b = max(r for r in rings if r < -1520), min(r for r in rings if r > -1322)
            centre = lambda r: v[top & (abs(v[:, 0]-r) < 1.6)].mean(0)
            m = v[f][:, :, 0]
            inside = top[f].all(1) & (m.min(1) > a-1.7) & (m.max(1) < b+1.7) & (np.ptp(m, axis=1) > 2)
            keep &= ~inside
            pa, pb = centre(a), centre(b)
            x = np.r_[a-1, np.arange(a+6, b-6, 6), b+1]
            y = np.interp(x, [a, b], [pa[1], pb[1]])
            blend = np.minimum(step(a, a+14, x), step(b, b-14, x))
            z = np.interp(x, [a, b], [abs(pa[2]), abs(pb[2])])
            runs.append(pipe(np.c_[x, y, side*(z+(np.minimum(hug(x), z)-z)*blend)], 2.5, 10, 10, 5))
        old.append(p if keep.all() else atlas.keep(p, keep))
    assert len(runs) == 2, len(runs)
    put(atlas, 473, {ROUTE: runs}, old)


GAS_END, GAS_TOP = np.array([-1294., 802., 596.]), -1080.              # capătul de jos, triangulat din cele două fotografii


def gas_spring(atlas):
    """93: capătul de jos stă în spatele turnului, pe un știft cu piuliță și siguranță de sârmă; capătul de sus nu se mută."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(93)])
    low = v[v[:, 0] < v[:, 0].min()+14].mean(0)

    def change(p, side):
        t = np.clip((GAS_TOP-p[:, :1])/(GAS_TOP-low[0]), 0, 1)
        return p+(GAS_END-low)*t
    moved(atlas, 93, change, 1)
    q = GAS_END+[0, 0, -11]
    foot = float(shelf(q[0], np.array(q[2]-8)))
    plate = hull([(q[0]+a, y, q[2]-9+d) for a, y in ((-13, foot+1), (13, foot+1), (-9, q[1]+9), (9, q[1]+9)) for d in (0, 2.2)])
    plate += box((q[0]-13, foot-.6, q[2]-24), (q[0]+13, foot+1.8, q[2]-6.8))
    stud = cylinder(q-[0, 0, 26], q+[0, 0, 5], 3.8, n=20)+nut(q-[0, 0, 17], q-[0, 0, 9], 12)
    wire = pipe([q+[-10, -8, -22], q+[-13, 14, -20], q+[-3, 20, -6], q+[7, 12, 3]], 1.1, 6, 8, 3)
    put(atlas, 93, {GALV: [plate], ZINC: [stud], STEEL: [wire]}, atlas.parts(93))


def update(atlas):
    gas_spring(atlas)
    sheet = pressed()
    front, rear = sheet.trim_by_plane([-1, 0, 0], -XS), sheet.trim_by_plane([1, 0, 0], XS)
    # Turnul este nodul separat 66 / 71: discul din jurul axului, restul rămâne la pasaj.
    around = cylinder((CX, 440, CZ+8), (CX, 796, CZ+8), 108, n=96)^box((-1700, 440, 400), (-1240, 796, 588))
    tower, rear = rear ^ around, rear-around
    for side, ids in ((1, (64, 65, 66)), (-1, (69, 70, 71))):
        for i, s in zip(ids, (front, rear, tower)):
            v, n, f, *_ = smooth(mesh(s, 34))
            parts = [atlas.primitive(PAINT, *[(q*[1, 1, side]) for q in (v, n)], f if side > 0 else f[:, ::-1])]
            for p in atlas.parts(i):
                if p['material'] != PAINT and i not in (66, 71):
                    parts.append(p)
                elif p['material'] == PAINT and i in (65, 70):
                    parts.append(atlas.primitive(PAINT, *clip(atlas.data_of(p)[:3], X1)))
            atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts
        i = ids[2]
        extra = {PAINT: [ring()]}
        extra = extra if side > 0 else mirrored(extra)
        put(atlas, i, extra, atlas.parts(i))
        base = 44 if side > 0 else 34
        for k in (base, base+2, base+3, base+4, *((1396, 1397, 1398) if side > 0 else (1387, 1388, 1389))):
            moved(atlas, k, lean, side)
        moved(atlas, 1396 if side > 0 else 1387, plumb, side)
        a, b = mount(), stop(16 if side > 0 else -14)
        put(atlas, base+5, a if side > 0 else mirrored(a))
        put(atlas, base+6, b if side > 0 else mirrored(b))
        first = 1055 if side > 0 else 1065
        twist = around_tower(74 if side > 0 else 40)
        for k in range(first, first+(6 if side > 0 else 7)):
            moved(atlas, k, lean if k == first+1 else twist, side)
    # Ramificația din stânga ajunge la cablajul ABS deasupra pasajului.
    # Mufa de lângă turn și cele trei fire subțiri care urcă peste umăr, pe sub ureche, la cablajul ABS de lângă aripă.
    e = np.array([.62, .45, .30])
    e /= np.linalg.norm(e)
    q = np.array([-1533., 723, 472])
    frame = np.c_[e, np.cross([0, 0, 1], e)/np.linalg.norm(np.cross([0, 0, 1], e)), np.cross(e, np.cross([0, 0, 1], e))/np.linalg.norm(np.cross([0, 0, 1], e)), q]
    plug = [rbox((-14, -7, -5), (6, 7, 5), 2, 0), rbox((6, -5.5, -4), (13, 5.5, 4), 2, 0), box((-8, 6, -2), (3, 9, 2)), cylinder((13, 0, 0), (20, 0, 0), 4, n=16)]
    wires = {}
    for m, s in ((WHITE, -1), (BLACK, 0), (RED, 1)):
        side = np.array([s*2.6, 0, -s*1.2])
        line = [q+e*16+side*.4, q+e*27+side*.6, np.array([-1502, 743, 490])+side, np.array([-1487, 744, 512])+side, np.array([-1481, 743, 545])+side, np.array([-1478, 742, 580])+side, np.array([-1480, 740, 604])+side, [-1488+3*s, 738, 621]]
        wires.setdefault(m, []).append(pipe(line, 1.25, 14, 8, 4))
    a = np.array([-1514., 668, 482])
    tail = pipe([a, a+[-3, 20, 2], a+[-8, 38, 5], a+[-16, 47, 0], q-e*24, q-e*13], 3, 9, 10, 4)
    wires[BLACK] += [tail]+[m.transform(frame) for m in plug]
    put(atlas, 1061, wires)
    brake_line(atlas)
    text = {93: 'Telescopul vechi, cu capătul de jos pe un știft în spatele turnului, ca pe mașina proprietarului'}
    for side, (f, r, t, base, first, name) in ((1, (64, 65, 66, 44, 1055, 'stânga')), (-1, (69, 70, 71, 34, 1065, 'dreapta'))):
        text[f] = text[r] = 'Tablă ambutisată cu umăr larg și rotunjit spre motor, jgheab lângă aripă; marginea de sus este cea veche'
        text[t] = 'Turn cu umeri rotunjiți unit cu pasajul, axul cu 24 mm mai spre motor și cu 116 mm mai în spate, inel de întărire cu ureche crestată'
        for k in (base, base+2, base+3, base+4, *((1396, 1397, 1398) if side > 0 else (1387, 1388, 1389))):
            text[k] = 'Forma veche, înclinată spre motor și spre spate în jurul fuzetei până la noul turn'
        text[base+5] = 'Flanșă cu trei prezoane și corp de cauciuc în două trepte'
        text[base+6] = 'Placă opritoare dreptunghiulară cu buză ridicată și piuliță hexagonală'
        for k in range(first, first+7):
            text[k] = 'Forma veche, mutată odată cu amortizorul și ieșirea din turn'
    return text
