"""Aripile față, ca suprafață continuă sub muchia de centură (punctul 33 din GRESELI.md).

În V49 panoul dintre semnalizator, pasaj și ușă avea ondulații de 1–3 mm, iar arcul roții era format din 12 laturi drepte. Reflexiile
arătau ca niște lovituri. Suprafața nouă are trei părți: panoul B(x, s), netezit pe lungime, cu s = distanța pe verticală până la muchia
de centură; buza din jurul roții, plată; scobitura care o leagă de panou. Proporțiile buzei și ale scobiturii vin din fotografiile 0010
și 0014 ale unui 190 D din 1992 (Anglia Car Auctions). Rosturile cu farul, capota, ușa și bara rămân cele vechi.
Lucrează pe stânga; dreapta se oglindește la citire și la scriere. Milimetri glTF.
"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator, UnivariateSpline, make_smoothing_spline
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import spsolve
from scipy.spatial import Delaunay, cKDTree

HUB = np.array([-1455.7, 312.])
PAINT, ENAMEL = 'Vopsea 355', 'Email negru'
CHROME, RUBBER, SATIN = 'Crom periat • pasaj roată', 'Cauciuc profil', 'Crom satinat'
TOP = (34., 62.)                                           # peste muchie suprafața nouă trece treptat în cea veche
LIP, HOLLOW = 27., 46.                                     # lățimea buzei și a scobiturii (estimat din 0014: 1,15 mm pe pixel)
SMOOTH = 420.                                              # ondulațiile mai scurte de atât, pe lungime, dispar


def step(t):
    t = np.clip(t, 0, 1)
    return t*t*t*(10+t*(6*t-15))


def polar(p):
    d = np.asarray(p, float)[..., :2]-HUB
    return np.degrees(np.arctan2(d[..., 1], -d[..., 0])), np.hypot(d[..., 0], d[..., 1])     # 0 spre far, 180 spre ușă


def ray(tris, x, y):
    """Fața exterioară z(x, y) pe o grilă; NaN unde nu este tablă."""
    Z, N = np.full((len(y), len(x)), -np.inf), np.full((len(y), len(x)), -1)
    dx, dy = x[1]-x[0], y[1]-y[0]
    for k, (a, b, c) in enumerate(tris):
        lo, hi = np.min([a, b, c], 0), np.max([a, b, c], 0)
        i0, i1 = max(int(np.ceil((lo[0]-x[0])/dx-1e-6)), 0), min(int((hi[0]-x[0])/dx+1e-6), len(x)-1)
        j0, j1 = max(int(np.ceil((lo[1]-y[0])/dy-1e-6)), 0), min(int((hi[1]-y[0])/dy+1e-6), len(y)-1)
        d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if i1 < i0 or j1 < j0 or abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(x[i0:i1+1], y[j0:j1+1])
        u, v = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d, ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d
        z, q = a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]), Z[j0:j1+1, i0:i1+1]
        w = (u >= -1e-7) & (v >= -1e-7) & (u+v <= 1+1e-7) & (z > q)
        q[w] = z[w]
        N[j0:j1+1, i0:i1+1][w] = k
    return np.where(np.isfinite(Z), Z, np.nan), N


def named(atlas, i, name):
    return [k for k, p in enumerate(atlas.parts(i)) if atlas.g['materials'][p['material']]['name'] == name]


def read(atlas, p, side):
    v, n, f, c, t = atlas.data_of(p)
    return (v, n, f, c) if side > 0 else (v*[1, 1, -1], n*[1, 1, -1], f[:, ::-1], c)


def store(atlas, material, v, n, f, c, side):
    return atlas.primitive(material, v, n, f, c) if side > 0 else atlas.primitive(material, v*[1, 1, -1], n*[1, 1, -1], f[:, ::-1], c)


class Panel:
    """Suprafața aripii stângi, calculată din aripa veche și din ușă."""

    def __init__(self, atlas):
        skin, = named(atlas, 77, PAINT)
        v, _, f, _ = read(atlas, atlas.parts(77)[skin], 1)
        stripe = atlas.data_of(atlas.parts(77)[named(atlas, 77, ENAMEL)[0]])[0]
        # muchia: 6,6 mm peste linia subțire a benzii (src/v42/stripe.py)
        x = np.arange(-1840, -870, 10.)
        top = np.array([stripe[abs(stripe[:, 0]-q) < 9, 1].max() for q in x])+6.6
        fit = np.polynomial.Chebyshev.fit(x, top, 4)
        slope = fit.deriv()(-870.)
        self.crease = lambda q: np.where(np.asarray(q) > -870, fit(-870.)+slope*(np.asarray(q)+870), fit(np.clip(q, -1850, -870)))
        # arcul: marginea dinspre roată a ornamentului vechi
        a, r = polar(atlas.data_of(atlas.parts(77)[named(atlas, 77, CHROME)[0]])[0])
        t = np.arange(39, 143, 1.5)
        inner = np.array([r[abs(a-q) < 1.3].min() for q in t])
        self.edge = make_smoothing_spline(t, inner, lam=60.)
        self.span = np.array([a.min(), a.max()])
        self.fit(v[f], atlas)

    @staticmethod
    def lamp(y):
        """Marginea dinspre semnalizator."""
        return np.interp(y, [548, 552, 580, 706, 730, 745], [-1770, -1884, -1885, -1849.5, -1886, -1890])

    def arch(self, p):
        """Unghiul și distanța până la marginea arcului, pozitivă spre tablă."""
        a, r = polar(p)
        q = np.clip(a, 30, 156)
        e, d = self.edge(q), self.edge.derivative()(q)/np.radians(1)
        return a, (r-e)/np.sqrt(1+(d/e)**2)

    def fit(self, tris, atlas):
        gx, gy = np.arange(-1890, -700, 5.), np.arange(500, 900, 3.)
        Z, _ = ray(tris, gx, gy)
        for k in named(atlas, 1201, PAINT)[:1]:            # ușa continuă suprafața dincolo de rost
            v, _, f, _ = read(atlas, atlas.parts(1201)[k], 1)
            door, _ = ray(v[f], gx, gy)
            Z = np.where(gx > -845, door, Z)
        X, Y = np.meshgrid(gx, gy)
        s, (_, rho) = Y-self.crease(X), self.arch(np.stack([X, Y], -1))
        ok = np.isfinite(Z) & (s < 74) & (s > -232) & ((rho > 74) | (s > -4)) & (Z > 740) & ((X < -876) | (X > -838))
        ok &= X > self.lamp(Y)+1.5
        lx, ls = np.arange(-1900, -690, 10.), np.arange(-240, 81, 4.)
        n = len(lx)*len(ls)
        at = lambda i, j: i*len(ls)+j
        u, w = (X[ok]-lx[0])/10, (s[ok]-ls[0])/4
        i, j = np.minimum(u.astype(int), len(lx)-2), np.minimum(w.astype(int), len(ls)-2)
        u, w, row = u-i, w-j, np.arange(ok.sum())
        D = coo_matrix((np.r_[(1-u)*(1-w), u*(1-w), (1-u)*w, u*w], (np.tile(row, 4), np.r_[at(i, j), at(i+1, j), at(i, j+1), at(i+1, j+1)])), (len(row), n)).tocsr()
        z = Z[ok]

        def second(di, dj, scale):
            i, j = np.meshgrid(np.arange(di, len(lx)-di), np.arange(dj, len(ls)-dj), indexing='ij')
            i, j = i.ravel(), j.ravel()
            c = scale(lx[i], ls[j])
            r = np.arange(len(i))
            return coo_matrix((np.r_[c, -2*c, c], (np.tile(r, 3), np.r_[at(i-di, j-dj), at(i, j), at(i+di, j+dj)])), (len(r), n))
        along = lambda x, s: (np.interp(x-self.lamp(s+self.crease(x)), [2, 26, 60, 130], [55, 80, 220, SMOOTH])/2/np.pi)**2/100
        down = lambda x, s: (np.interp(s, [-70, -27, 80], [300, 22, 26])/2/np.pi)**2/16
        R = vstack([second(1, 0, along), second(0, 1, down)]).tocsr()
        weight = np.ones(len(z))
        for _ in range(4):                                 # punctele care ies din suprafață cântăresc mai puțin
            W = coo_matrix((weight, (row, row))).tocsr()
            b = spsolve((D.T@W@D+R.T@R*2.).tocsc(), D.T@(weight*z))
            weight = 1/(1+(abs(D@b-z)/.8)**2)
        self.miss = abs(D@b-z)
        self.plain = RegularGridInterpolator((lx, ls), b.reshape(len(lx), len(ls)), method='cubic', bounds_error=False, fill_value=None)
        # cât iese buza față de panou, din aripa veche, netezit pe unghi
        t = np.arange(38, 151, 4.)
        q = np.radians(t)
        p = HUB+np.c_[-np.cos(q), np.sin(q)]*(self.edge(t)+5)[:, None]
        lip = np.array([np.nanmax(Z[max(int((y-500)/3)-1, 0):int((y-500)/3)+3, int((x+1890)/5)-1:int((x+1890)/5)+2]) if y > 503 else np.nan for x, y in p])
        good = np.isfinite(lip)
        self.rise = make_smoothing_spline(t[good], (lip-self.base(p))[good], lam=400.)

    def base(self, p):
        p = np.asarray(p, float)
        return self.plain(np.stack([p[..., 0], np.clip(p[..., 1]-self.crease(p[..., 0]), -240, 80)], -1))

    def flare(self, p):
        """Buza plată, puțin rotunjită, apoi scobitura spre panou; sus, scobitura se termină sub muchia de centură."""
        a, d = self.arch(p)
        q = np.clip(a, 30, 150)
        edge = self.edge(q)
        room = (self.crease(p[..., 0])-8-HUB[1])/np.sin(np.radians(q))-edge          # pe rază, până sub muchia de centură
        k = room/(LIP+HOLLOW)
        k = np.maximum(-.06*np.logaddexp(-k/.06, -1/.06), .72)
        lip, wide = LIP*k, HOLLOW*k
        u = np.clip((d-lip)/wide, 0, 1)
        flat = 1-.07*(np.clip(d, 0, lip)/lip)**2
        # rotunjirea muchiei dintre buză și scobitură
        curve = (1-u)**2.1
        soft = np.clip((d-lip+4)/8, 0, 1)
        return self.rise(np.clip(a, 38, 150))*(np.where(d < lip, flat, .93*curve)-.035*np.exp(-((d-lip)/3.)**2)*(soft > 0))

    def z(self, p):
        return self.base(p)+self.flare(p)

    def normal(self, p, e=.6):
        q = lambda i, h: self.z(p+np.eye(2)[i]*h)
        n = np.stack([-(q(0, e)-q(0, -e))/2/e, -(q(1, e)-q(1, -e))/2/e, np.ones(len(p))], -1)
        return n/np.linalg.norm(n, axis=1)[:, None]


def loops(edges):
    """Contururi închise din laturi orientate."""
    follow = {}
    for a, b in edges:
        follow.setdefault(a, []).append(b)
    out = []
    while follow:
        a = next(iter(follow))
        ring = [a]
        while True:
            b = follow[ring[-1]].pop()
            if not follow[ring[-1]]:
                del follow[ring[-1]]
            if b == a or b not in follow:
                break
            ring.append(b)
        out.append(ring)
    return sorted(out, key=len, reverse=True)


def inside(ring, p):
    a, b = ring, np.roll(ring, -1, 0)
    flag = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1:
            flag ^= ((y0 > p[:, 1]) != (y1 > p[:, 1])) & (p[:, 0] < x0+(p[:, 1]-y0)/(y1-y0)*(x1-x0))
    return flag


def outer(panel, v, n, f, c):
    """Alege fața exterioară de înlocuit: triunghiurile și conturul lor."""
    u, w = np.unique(v.round(3), axis=0, return_inverse=True)
    g = w.ravel()[f]
    q = v[f]
    m = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    s = q[:, :, 1]-panel.crease(q[:, :, 0])
    x, y = q[:, :, 0], q[:, :, 1]
    out = (m[:, 2] > .3) & (q[:, :, 2].min(1) > 735) & (s.max(1) < TOP[1]+10) & (x.min(1) > -1888) & ((x.max(1) < -838) | ((y.min(1) > 775) & (x.max(1) < -800)))
    out &= (y.min(1) > 510) & ((x.max(1) > -1884) | (y.min(1) > 565))
    # numai bucata legată de mijlocul panoului
    from scipy.sparse.csgraph import connected_components
    e = np.sort(np.vstack([g[out][:, [0, 1]], g[out][:, [1, 2]], g[out][:, [2, 0]]]), 1)
    code, back = np.unique(e, axis=0, return_inverse=True)
    k = out.sum()
    link = coo_matrix((np.ones(3*k), (np.tile(np.arange(k), 3), k+back.ravel())), (k+len(code),)*2)
    label = connected_components(link, directed=False)[1][:k]
    main = np.argmax(np.bincount(label))
    idx = np.flatnonzero(out)
    out[idx[label != main]] = False
    t = g[out]
    d = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    code = d[:, 0]*len(u)+d[:, 1]
    rim = d[~np.isin(code, d[:, 1]*len(u)+d[:, 0])]
    ring = loops(rim.tolist())
    return out, u[ring[0]]


def hit(tris, normals, p):
    """z și normala feței vechi în punctele p; NaN în afara ei."""
    lo, hi = tris[:, :, :2].min(1), tris[:, :, :2].max(1)
    z, n = np.full(len(p), np.nan), np.zeros((len(p), 3))
    a, b, c = tris.transpose(1, 0, 2)
    e, g = (b-a)[:, :2], (c-a)[:, :2]
    d = e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0]
    for k, q in enumerate(p):
        t = np.flatnonzero((lo[:, 0] <= q[0]+1e-6) & (hi[:, 0] >= q[0]-1e-6) & (lo[:, 1] <= q[1]+1e-6) & (hi[:, 1] >= q[1]-1e-6) & (abs(d) > 1e-9))
        r = q-a[t, :2]
        u, w = (r[:, 0]*g[t, 1]-r[:, 1]*g[t, 0])/d[t], (e[t, 0]*r[:, 1]-e[t, 1]*r[:, 0])/d[t]
        ok = np.minimum(np.minimum(u, w), 1-u-w) > -1e-6
        if ok.any():
            h = a[t, 2]+u*(b-a)[t, 2]+w*(c-a)[t, 2]
            j = np.flatnonzero(ok)[h[ok].argmax()]
            z[k], n[k] = h[j], normals[t[j]].T@[1-u[j]-w[j], u[j], w[j]]
    return z, n


def polyline(q, size):
    out = []
    for a, b in zip(q, q[1:]):
        m = max(1, int(np.ceil(np.linalg.norm(b[:2]-a[:2])/size)))
        out.append(a+(b-a)*np.arange(m)[:, None]/m)
    return np.vstack([*out, q[-1:]])


def contour(panel, ring):
    """Conturul nou: laturile vechi, împărțite fin, și arcul roții, neted. Al doilea rezultat arată ce puncte sunt pe arc."""
    a, d = panel.arch(ring)
    wheel = (abs(d) < 7) & (a > 34) & (a < 151)
    k = np.flatnonzero(wheel & ~np.roll(wheel, 1))
    runs = [(np.roll(wheel, -i).argmin(), i) for i in k]
    n, i = max(runs)
    ring, a = np.roll(ring, -i, 0), np.roll(a, -i)
    t = np.linspace(a[0], a[n-1], 260)
    q = np.radians(t)
    arc = HUB+np.c_[-np.cos(q), np.sin(q)]*panel.edge(np.clip(t, 30, 156))[:, None]
    rest = polyline(np.vstack([ring[n-1:], ring[:1]]), 6.)
    rest = rest[1:-1]
    return np.vstack([np.c_[arc, panel.z(arc)], rest]), np.r_[np.ones(len(arc), bool), np.zeros(len(rest), bool)]


def fill(panel, ring):
    """Puncte dese pe buză și pe muchie, rare în rest; triangulare numai în interiorul conturului."""
    flat = ring[:, :2]
    t = np.radians(np.arange(34, 153, .8))
    rows = []
    for d in [2, 5, 10, 16, 21, *np.arange(23, 33, 2.), *np.arange(34, 78, 4.)]:
        e = panel.edge(np.clip(np.degrees(t), 30, 156))
        g = panel.edge.derivative()(np.clip(np.degrees(t), 30, 156))/np.radians(1)
        rows.append(HUB+np.c_[-np.cos(t), np.sin(t)]*(e+d*np.sqrt(1+(g/e)**2))[:, None])
    x = np.arange(-1900, -780, 9.)
    for s in np.r_[np.arange(-46, -32, 3.5), np.arange(-32, 6, 2.), np.arange(6, 80, 4.)]:      # rânduri drepte, fără zimți pe muchie
        rows.append(np.c_[x, panel.crease(x)+s])
    for k, y in enumerate(np.arange(505, 740, 10.4)):
        q = np.arange(-1900, -780, 12.)+6*(k % 2)
        rows.append(np.c_[q, np.full(len(q), y)][y < panel.crease(q)-50])
    p = np.vstack(rows)
    p = p[inside(flat, p) & (cKDTree(flat).query(p)[0] > 1.8)]
    # punctele date întâi au prioritate
    near = cKDTree(p).query_pairs(1.8, output_type='ndarray')
    drop = np.zeros(len(p), bool)
    for a, b in near[np.lexsort((near[:, 1], near[:, 0]))]:
        if not drop[a]:
            drop[b] = True
    p = np.vstack([flat, p[~drop]])
    f = Delaunay(p).simplices
    a, b, c = p[f].transpose(1, 0, 2)
    area = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
    f[area < 0] = f[area < 0][:, ::-1]
    return p, f[inside(flat, p[f].mean(1)) & (abs(area) > .02)]


def wing(atlas, i, side, panel):
    k, = named(atlas, i, PAINT)
    p = atlas.parts(i)[k]
    v, n, f, c = read(atlas, p, side)
    out, ring = outer(panel, v, n, f, c)
    mid = v[f].mean(1)                                     # așchiile rămase între rândurile vechi, în interiorul conturului
    splinter = ~out & (mid[:, 2] > 740) & inside(ring[:, :2], mid[:, :2])
    splinter[splinter] = mid[splinter, 2] > panel.z(mid[splinter, :2])-9
    before = ring
    ring, wheel = contour(panel, ring)
    q, g = fill(panel, ring)
    old, facing = hit(v[f[out]], n[f[out]], q)
    miss = ~np.isfinite(old)
    if miss.any():
        near = cKDTree(q[~miss]).query(q[miss])[1]
        old[miss], facing[miss] = old[~miss][near], facing[~miss][near]
    old[:len(ring)][~wheel] = ring[~wheel, 2]
    # pe cusătură normala este chiar cea a feței păstrate
    used = np.unique(f[~out])
    used = used[n[used, 2] > .05]
    tree = cKDTree(v[used])
    edge, normal = [], []
    for a, b in zip(before, np.roll(before, -1, 0)):
        pick = []
        for q_ in (a, b):
            near = tree.query_ball_point(q_, .02)
            here = facing[np.linalg.norm(q-q_[:2], axis=1).argmin()]
            near = [k_ for k_ in near if n[used[k_]]@here > .8]
            pick.append(n[used[max(near, key=lambda k_: n[used[k_]]@here)]] if near else None)
        if pick[0] is not None and pick[1] is not None:
            t = np.linspace(0, 1, 40)[:, None]
            edge.append(a+(b-a)*t)
            normal.append(pick[0]+(pick[1]-pick[0])*t)
    edge, normal = np.vstack(edge), np.vstack(normal)
    d, near = cKDTree(edge).query(np.c_[ring[:, :2], ring[:, 2]])
    on = np.flatnonzero(~wheel & (d < 2))
    facing[on] = normal[near[on]]
    s = q[:, 1]-panel.crease(q[:, 0])
    w = 1-step((s-TOP[0])/(TOP[1]-TOP[0]))
    # lângă far, deasupra muchiei, conturul se leagă de umărul vechi: acolo fața și normala trec treptat în cele vechi
    seam = ring[~wheel & (ring[:, 0] < -1500) & (ring[:, 1]-panel.crease(ring[:, 0]) > 8)]
    w = w*step(cKDTree(seam[:, :2]).query(q)[0]/40)
    z = w*panel.z(q)+(1-w)*old
    m = w[:, None]*panel.normal(q)+(1-w)[:, None]*facing
    m /= np.linalg.norm(m, axis=1)[:, None]
    # marginile întoarse (far, bară, ușă, capotă) urmează conturul
    rim = np.flatnonzero(~wheel)
    move = (z[:len(ring)]-ring[:, 2])[rim]
    keep = f[~out & ~splinter]
    d, near = cKDTree(ring[rim]).query(v)
    v = v.copy()
    v[:, 2] += move[near]*(1-step(d/22))*(v[:, 2] > 640)
    used, keep = np.unique(keep, return_inverse=True)
    one = np.ones((len(q), c.shape[1]))
    skin = store(atlas, p['material'], np.vstack([v[used], np.c_[q, z]]), np.vstack([n[used], m]), np.vstack([keep.reshape(-1, 3), g+len(used)]),
                 np.vstack([c[used], one]), side)
    atlas.parts(i)[k] = skin
    far = rim[abs(move) > 2]
    return dict(far=np.c_[ring[far], move[abs(move) > 2]][::4].round(1).tolist(), move=np.percentile(abs(move), [50, 95, 100]).round(2).tolist(), faces=len(g))


def bead(panel, profile, t, closed=True):
    """Profil (distanță pe tablă, înălțime peste ea) dus în lungul arcului."""
    from solid import loft
    q = np.radians(t)
    e, g = panel.edge(t), panel.edge.derivative()(t)/np.radians(1)
    rings = []
    for a, r, h in zip(q, e, g):
        u = np.array([-np.cos(a), np.sin(a)])
        w = np.array([np.sin(a), np.cos(a)])                                                 # sensul în care crește unghiul
        out = u-w*(h/r)
        out /= np.linalg.norm(out)
        p = HUB+u*r+np.outer([k[0] for k in profile], out)
        z = panel.z(HUB+u*r+np.outer([max(k[0], .5) for k in profile], out))
        rings.append(np.c_[p, z+[k[1] for k in profile]])
    return loft(rings)


def trim(atlas, i, side, panel):
    """Ornamentul cromat stă lipit pe buza netedă, cu garnitura la marginea dinspre tablă."""
    from solid import mesh
    t = np.linspace(38.3, 143, 170)
    ball = lambda x, y, r: [(x+r*np.cos(b), y+r*np.sin(b)) for b in np.radians(np.arange(0, 360, 45))]
    for name, profile in ((CHROME, [(-1.2, -4), (-.6, 1.8), (1.2, 3.2), (4.5, 3.9), (9, 4), (16, 3.5), (21, 2.7), (24.5, 1.7), (25.6, .6), (25.8, -1)]),
                          (RUBBER, ball(26.4, .5, 1.3)), (SATIN, ball(.4, 2.7, .8))):
        k, = named(atlas, i, name)
        v, n, f = mesh(bead(panel, profile, t), 40)[:3]
        if side < 0:
            v, n, f = v*[1, 1, -1], n*[1, 1, -1], f[:, ::-1]
        atlas.parts(i)[k] = atlas.primitive(atlas.parts(i)[k]['material'], v, n, f)


def band(atlas, sides):
    """Banda decorativă din V42, trasă din nou peste suprafața nouă."""
    from base import module
    from solid import merge, mesh
    stripe = module('stripe', 'v42')
    found, _ = stripe.stripes(atlas)
    for i, _ in sides:
        k, = named(atlas, i, ENAMEL)
        atlas.parts(i)[k] = atlas.primitive(atlas.parts(i)[k]['material'], *merge(*[mesh(s, 34) for s in found[i]]))


def lining(atlas, panel):
    """Carenajul 1098 rămâne la 3 mm sub tabla nouă; în față ieșea prin ea."""
    for k, p in enumerate(atlas.parts(1098)):
        v = atlas.data_of(p)[0]
        q = v*[1, 1, 0]+np.c_[np.zeros((len(v), 2)), abs(v[:, 2])]
        _, d = panel.arch(q)
        near = (d > -12) & (q[:, 2] > 740) & (q[:, 1] < 720)
        top = np.where(near, panel.z(HUB+(q[:, :2]-HUB)*np.maximum(1, 1+(1-d)/np.hypot(*(q[:, :2]-HUB).T))[:, None])-3, np.inf)
        w = np.minimum(q[:, 2], top)
        if (w < q[:, 2]).any():
            v[:, 2] = np.sign(v[:, 2])*w
            atlas.parts(1098)[k] = atlas.place(p, v)


def patch(atlas):
    panel = Panel(atlas)
    sides = ((77, 1), (76, -1))
    info = [wing(atlas, i, s, panel) for i, s in sides]
    for i, s in sides:
        trim(atlas, i, s, panel)
    band(atlas, sides)
    lining(atlas, panel)
    return info


def parts():
    return {}
