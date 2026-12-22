"""Ornamentele montanților A și C și trecerea centurilor spate prin ele. Estimări în mm glTF.

Marginile vin din caroseria atlasului: rama ușii, chederul parbrizului, montantul C interior și căptușeala.
Formele urmează patru prim-planuri ale unui Evolution I (docs/V38.md). Partea dreaptă este oglindită.
"""
import importlib.util
from pathlib import Path

import numpy as np
from manifold3d import Manifold, Mesh

from doors import poly, slab2, smooth
from solid import box, cylinder, loft, merge, mesh, ray_depth, rounded



def older(version, name):
    """Un modul din altă versiune, încărcat sub nume propriu ca să nu se confunde cu cele curente."""
    spec = importlib.util.spec_from_file_location(f'{name}_{version}', Path(__file__).resolve().parent.parent/version/f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v30 = older('v30', 'profiles')

VINYL, BLACK, STEEL, ZINC, WEB = 43, 30, 20, 200, 63
LABELS = {
    860: 'Ornament bombat pe toată lățimea montantului, de la bord la traversă',
    863: 'Panou întreg de la rama ușii la lunetă, cu fantă pentru centură',
    864: 'Ramă în D pentru centura spate. Glisorul față este cel din V33',
    408: 'Rulou ascuns sub poliță, cu ax longitudinal',
    409: 'Ghidaj în spatele fantei din ornament',
    938: 'Căptușeală fără trapă, prelungită până la rama ușii spate, panourile C și lunetă',
    134: 'Spătar coborât la nivelul poliței, cu umerii și canalele din V29',
    410: 'Chingă ieșită prin fanta ornamentului, trecută peste umărul spătarului',
}
MIRROR = {860: 865, 863: 868, 864: 869, 408: 416, 409: 417, 410: 418}


def cut_at(tri, y):
    """Punctele (x, z) în care triunghiurile taie planul orizontal y."""
    h = tri[:, :, 1]-y-.013
    out = []
    for u, w in ((0, 1), (1, 2), (2, 0)):
        m = h[:, u]*h[:, w] < 0
        t = (h[m, u]/(h[m, u]-h[m, w]))[:, None]
        out.append(tri[m, u]+(tri[m, w]-tri[m, u])*t)
    return np.vstack(out)[:, [0, 2]]


def edge(tri, ys, pick):
    """Marginea piesei pe fiecare plan, trecută printr-un polinom ca să nu preia fațetele."""
    pts = np.array([pick(cut_at(tri, y)) for y in ys])
    fit = [np.polyfit(ys, pts[:, k], 3) for k in (0, 1)]
    error = np.abs(np.c_[np.polyval(fit[0], ys), np.polyval(fit[1], ys)]-pts).max()
    assert error < 4, error
    lo, hi = ys[0], ys[-1]
    def at(y):
        q = np.clip(y, lo, hi)
        return np.array([np.polyval(f, q)+np.polyval(np.polyder(f), q)*(y-q) for f in fit])
    return at


class Body:
    """Repere citite din piesele vecine, partea stângă."""
    def __init__(self, atlas):
        tri = lambda i: np.concatenate([atlas.data_of(p)[0][atlas.data_of(p)[2]] for p in atlas.parts(i)]).astype(float)
        left = lambda i: (lambda t: t[t[:, :, 2].min(1) > 300])(tri(i))
        # Montantul A: capătul din spate al chederului și al ramei ușii.
        self.glass = edge(left(914), np.arange(940, 1246, 15.), lambda q: q[(q[:, 0] > q[:, 0].max()-3)].min(0)+[1.5, 0])
        self.frame = edge(left(306), np.arange(935, 1201, 15.), lambda q: q[q[:, 0] > q[:, 0].max()-3].min(0)+[1.5, 0])
        # Montantul C: rama ușii spate și flanșa de lângă lunetă.
        self.door = edge(left(307), np.arange(965, 1196, 15.), lambda q: q[q[:, 0] < q[:, 0].min()+3].min(0))
        rear = left(1108)
        self.rear = edge(rear, np.arange(1015, 1261, 15.), lambda q: q[q[:, 0] > q[:, 0].max()-2].mean(0))
        self.lip = edge(rear, np.arange(1015, 1261, 15.), lambda q: q[q[:, 1] < q[:, 1].min()+1].mean(0))


def shell(P, thick, inward):
    """Placă închisă pe o rețea de puncte. `inward` este sensul spre habitaclu."""
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n, axis=2)[..., None]
    n *= np.sign((n@np.asarray(inward, float)).mean())
    Q = P-n*thick
    m, k = P.shape[:2]
    g = np.arange(m*k).reshape(m, k)
    a, b, c, d = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel()
    up = np.vstack([np.c_[a, b, c], np.c_[a, c, d]])
    rim = np.r_[g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]
    nxt, s = np.roll(rim, -1), m*k
    f = np.vstack([up, up[:, ::-1]+s, np.c_[nxt, rim, rim+s], np.c_[nxt, rim+s, nxt+s]])
    solid = Manifold(Mesh(np.vstack([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype('f4'), f.astype('u4')))
    if solid.volume() < 0:
        solid = Manifold(Mesh(np.vstack([P.reshape(-1, 3), Q.reshape(-1, 3)]).astype('f4'), f[:, ::-1].astype('u4')))
    assert solid.status().name == 'NoError' and solid.volume() > 0, solid.status()
    return solid


# --- montantul A ----------------------------------------------------------------------------------------
def a_trim(body):
    """Secțiune în C aplatizat între cheder și rama ușii, bombată cu 13 mm spre habitaclu."""
    u = np.linspace(0, 1, 33)
    u = .5-.5*np.cos(np.pi*u)                                  # puncte dese la muchii
    h = np.maximum(1-np.abs(2*u-1)**3.2, 0)**.55
    rings = []
    for y in np.r_[np.arange(926, 1280, 9.), 1284]:
        f, b = body.glass(y), body.frame(y)
        t = (b-f)/np.linalg.norm(b-f)
        n = np.array([t[1], -t[0]])                            # spre habitaclu
        n *= -np.sign(n[1])
        a, c = f-t*3, b+t*4
        base = a+(c-a)*u[:, None]
        outer = base+n*(1.6+13*h)[:, None]
        inner = (base+n*(.7+np.maximum(13*h-2.6, 0))[:, None])[::-1]
        q = np.vstack([outer, inner])
        rings.append(np.c_[q[:, 0], np.full(len(q), y), q[:, 1]])
    return loft(rings)


# --- montantul C ----------------------------------------------------------------------------------------
def bezier(points):
    """Curbă Bezier prin algoritmul lui de Casteljau."""
    points = np.array(points, float)
    def at(t):
        p = points
        while len(p) > 1:
            p = p[:-1]*(1-t)+p[1:]*t
        return p[0]
    return at


class CTrim:
    TOP = 1200                     # de aici colțul din față se rotunjește spre căptușeală
    HIGH = 1281                    # colțul din spate, la chederul lunetei

    def __init__(self, body):
        self.body = body
        ys = np.r_[np.arange(918, self.HIGH-6, 8.), self.HIGH-6, self.HIGH]
        front, back = [], []
        x0 = body.door(self.TOP)[0]+3
        corner = bezier([[x0, self.TOP], [x0-26, self.TOP+24], [x0+12, 1262], [x0+82, 1264]])
        for y in ys:
            h = y
            d = body.door(y)-[-3, 2.4]
            if y > self.TOP:
                q = corner((y-self.TOP)/(self.HIGH-self.TOP))
                h = q[1]
                d = np.array([q[0], body.door(h)[1]-2.4])
            front.append([d[0], h, d[1]])
            back.append([body.rear(y)[0]-3, y, body.lip(y)[1]-1.8])
        self.front, self.back = np.array(front), np.array(back)
        u = np.linspace(0, 1, 41)[None, :, None]
        P = self.front[:, None]*(1-u)+self.back[:, None]*u
        u, y = u[0, :, 0][None], P[..., 1]
        # Bombare spre habitaclu, mai mare jos, unde panoul coboară pe marginea poliței.
        low = smooth((1040-y)/110)
        P[..., 2] -= (7+27*low)*np.sin(np.pi*u**(1+.25*low))**(1-.25*low)
        self.P = P
        self.solid = shell(P, 3., [0, 0, -1])

    def at(self, x, y):
        """Punctul de pe fața vizibilă și normala spre habitaclu."""
        g = lambda x, y: self._z(x, y)
        z = g(x, y)
        n = np.array([-(g(x+4, y)-g(x-4, y))/8, -(g(x, y+4)-g(x, y-4))/8, 1])
        return np.array([x, y, z]), -n/np.linalg.norm(n)

    def _z(self, x, y):
        k = np.array([np.interp(x, row[:, 0], row[:, 2]) for row in self.P])
        return float(np.interp(y, self.P[:, 0, 1], k))


SLOT = (1322., 1046.)              # centrul fantei
ALONG = np.array([.83, -.557, 0])  # latura dreaptă a ramei, paralelă cu luneta


def slot_frame(trim):
    """Reper în planul panoului: a pe latura dreaptă, b în sus spre lunetă, n spre habitaclu."""
    o, n = trim.at(*SLOT)
    a = ALONG-n*(ALONG@n)
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    if b[1] < 0:
        b = -b
    return o, a, b, n


def put(solid, m):
    o, a, b, n = m
    return solid.transform(np.c_[a, b, n, o].tolist())


D = [(-32, 13, 4), (32, 13, 4), (32, 1, 9), (25, -16, 9), (-25, -16, 9), (-32, 1, 9)]


def c_trim(trim):
    solid = trim.solid-put(slab2(poly(D, 4), -20, 20), slot_frame(trim))
    # Panoul se oprește deasupra poliței și a cantului ei din față.
    # Jos în față lasă loc chederului ușii, iar în spate ramei lunetei.
    solid -= box([1000, 880, 400], [1257, 938, 700])+box([1536, 880, 400], [1700, 964, 700])
    return solid-box([1256, 880, 400], [1700, 947, 700])


def grommet(trim):
    m = slot_frame(trim)
    outer, inner = poly(D, 4).offset(3.4), poly(D, 4).offset(-1.6)
    ring = slab2(outer, .4, 3.6, 1.8)+slab2(poly(D, 4).offset(-.2), -7, 1)
    return {BLACK: [put(ring-slab2(inner, -20, 20), m)]}


# --- spătarul banchetei ------------------------------------------------------------------------------------
DROP = 131.                        # cât coboară marginea de sus, ca să ajungă la nivelul poliței


def lower(y):
    """Baza până la 640 rămâne. Mijlocul se scurtează, iar inserția de stofă urcă până aproape de muchie."""
    return np.interp(y, *KNEES)


xs = np.array([560, 640, 700, 780, 860, 940, 1000, 1024, 1060, 1104.])
ys = np.array([560, 640, 690, 752, 813, 877, 927, 950, 962, 1104-DROP])
fine = np.linspace(560, 1104, 545)
bend = np.interp(fine, xs, ys)
for _ in range(3):                 # rotunjirea genunchilor
    bend[1:-1] = np.convolve(np.pad(bend, 12, mode='reflect', reflect_type='odd'), np.ones(25)/25, 'valid')[1:-1]
KNEES = fine, bend


class Seat:
    def __init__(self):
        trim = older('v29', 'trim')
        table = np.array(trim.BACK, float)
        y0, x0 = table[:, 0], np.polynomial.Polynomial.fit(table[4:17, 0], table[4:17, 1:3].mean(1), 3)
        lean = lambda y: x0(np.clip(y, 640, 1035))
        skins = trim.skins

        def lowered(v, other, *rest):
            out = []
            for w in (v, other):
                w = w.copy()
                h = lower(w[..., 1])
                w[..., 0] += lean(h)-lean(w[..., 1])
                w[..., 1] = h
                out.append(w)
            return skins(*out, *rest)

        trim.skins = lowered
        self.data = trim.surface(True)
        v, n, f = self.data[:3]
        self.tri = v[f].astype(float)

    def front(self, y, z=530., half=23):
        """Cel mai avansat punct al feței pe lățimea chingii."""
        d = [ray_depth(self.tri*[-1, 1, 1], 0, y+.13, z+k+.17, 1) for k in np.linspace(-half, half, 7)]
        return float(-np.nanmax(d))

    def top(self, x, z, half=20):
        return float(np.nanmax([ray_depth(self.tri, 1, x+.13, z+k+.17, 1) for k in np.linspace(-half, half, 7)]))


# --- centura spate ----------------------------------------------------------------------------------------
REEL = np.array([1300., 880, 596])


def reel():
    """Ruloul V30, întors cu axul pe lungimea mașinii și coborât sub poliță."""
    x, y, z = REEL
    axle = lambda a, b, r: cylinder([x+a, y, z], [x+b, y, z], r, n=48)
    parts = {WEB: [axle(-23, 23, 29)], STEEL: [axle(-26, -23, 32), axle(23, 26, 32)],
             BLACK: [axle(-32, -26, 33), axle(26, 33, 33), axle(33, 35, 29)], ZINC: [axle(-34, 35, 6)]}
    # Brida coboară sub tambur, cu șurub spre pasajul roții.
    for s in (-1, 1):
        parts[STEEL].append(box([x+s*25-1.6, y-46, z-22], [x+s*25+1.6, y+4, z+22]))
    parts[ZINC] += [box([x-27, y-49, z-24], [x+27, y-46, z+24]), cylinder([x, y-58, z], [x, y-46, z], 4.9),
                    cylinder([x, y-46, z], [x, y-38, z], 9, n=6)]
    return parts


def guide(trim):
    """Placă triunghiulară cu bară, prinsă de montant în spatele panoului."""
    o, a, b, n = slot_frame(trim)
    m = (o-n*13+b*6, a, b, n)
    plate = slab2(poly([(-33, -13), (33, -13), (33, 2), (12, 27), (-12, 27), (-33, 2)], 6), -1.6, 1.6, .7)
    plate -= slab2(poly([(-26, -7), (26, -7), (26, 4), (-26, 4)], 3), -9, 9)
    plate -= cylinder([0, 16, -9], [0, 16, 9], 5, n=28)
    bar = cylinder([-27, -10, 0], [27, -10, 0], 4.2, n=32)
    bolt = [cylinder([0, 16, -14], [0, 16, 3], 4.8, n=24), cylinder([0, 16, 1.6], [0, 16, 4.4], 9, n=32), cylinder([0, 16, 4.4], [0, 16, 9], 7, n=6)]
    return {STEEL: [put(plate, m)], BLACK: [put(bar, m)], ZINC: [put(s, m) for s in bolt]}


def strap(rows, width=46., depth=1.65):
    """Bandă cu direcția lățimii dată în fiecare reper: (punct, direcție)."""
    p = np.array([r[0] for r in rows], float)
    w = np.array([np.asarray(r[1], float)/np.linalg.norm(r[1]) for r in rows])
    q = np.c_[p, w]
    for _ in range(3):
        lo, hi = q[:-1], q[1:]
        q = np.vstack([q[0], np.stack([.75*lo+.25*hi, .25*lo+.75*hi], axis=1).reshape(-1, 6), q[-1]])
    p, w = q[:, :3], q[:, 3:]
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    profile = rounded(width, depth, .43, 4)
    rings = []
    for c, d, across in zip(p, t, w):
        x = across-d*(d@across)
        x /= np.linalg.norm(x)
        rings.append(c+profile[:, :1]*x+profile[:, 1:]*np.cross(d, x))
    return loft(rings)


def belt(trim, seat):
    """Partea de jos, limba și ancora sunt cele din V30. De la limbă în sus, traseul trece prin fantă."""
    o, a, b, n = slot_frame(trim)
    Z = [0, 0, 1]
    low = [([965, 595, 568], Z), ([963, 608, 570], Z), ([963, 635, 570], Z), ([966, 661, 568], Z)]
    low += [([seat.front(q, c)-3.2-2.5*smooth((q-840)/60), q, c], Z) for q, c in ((690, 565), (716, 557), (745, 549), (775, 543), (805, 539), (835, 536), (865, 534), (892, 533), (915, 533))]
    bar = o-n*13+b*(-4)
    x, y, z = REEL
    # Peste umărul spătarului, apoi liber până la fantă, cu răsucirea lățimii spre latura ei.
    over = [([q, seat.top(q, c, 16)+h, c], w) for q, c, h, w in ((1140, 534, 14, [0, -.02, 1]), (1164, 535, 9, [0, -.05, 1]), (1190, 541, 7, [.05, -.12, .98]))]
    end = o+n*9-b*7-a*4
    start = np.array(over[-1][0])
    for k in (.3, .55, .8):
        c = start+(end-start)*k-np.array([0, 13*np.sin(np.pi*k), 0])
        w = np.array([.05, -.12, .98])*(1-smooth(k))+a*smooth(k)
        over.append((c, w))
    over += [(end, a), (o+n*1-b*3.4-a*1, a), (bar+n*5.2+b*4.2, a), (bar+b*5.4, a), (bar-n*5.4+b*1, a), (bar-n*7-b*14, a+[.3, .1, 0]),
             ([1306, 985, 618], [1, -.1, 0]), ([x, 950, z+29], [1, 0, 0]), ([x, 915, z+29.6], [1, 0, 0]), ([x, y, z+29.6], [1, 0, 0])]
    pose, rim = v30.pose, v30.rim
    # Limba stă pe chingă, sub umăr.
    q = 862.
    up = np.array([-1, (seat.front(q+20)-seat.front(q-20))/40, 0])
    up /= np.linalg.norm(up)
    face = lambda s: pose(s, np.array([seat.front(q)-3.2, q, 534])+up*7, [0, 0, 1], up)
    anchor = rim(43, 45, 7, 5)-rim(35, 6, 2, 9).translate([0, 12, 0])-cylinder([0, -8, -6], [0, -8, 6], 5.2)
    fold = [[-3, -9], [-2, -5], [2, -3], [5, -1], [5, 1], [2, 3], [-2, 5], [-3, 9]]
    s = rounded(45, 1.35, .4, 4)
    loop = face(loft([np.c_[s[:, 0], np.full(len(s), h), s[:, 1]+d] for d, h in fold]))
    stitches = [cylinder([959.7+.13*(k == 0), 608+6*k, 554+k*.5+j*4], [959.7+.13*(k == 0), 608+6*k, 557+k*.5+j*4], .35, n=8) for k in range(3) for j in range(8)]
    return {WEB: [loop, strap(low+over), v30.ribbon([[965, 596, 568], [961, 600, 568], [960, 616, 570], [960, 633, 570]], 39, 1.4)],
            STEEL: [face(rim(62, 27, 5, 6)-rim(49, 12, 2, 10))], 32: [face(v30.eye())],
            BLACK: [*stitches, face(rim(54, 7, 2, 5).translate([0, 0, 3])), face(cylinder([0, -54, -6], [0, -54, 0], 4, n=24))],
            ZINC: [pose(anchor, [963.5, 585.6, 568], [0, 0, 1], [-1, 0, 0]), cylinder([953, 577.6, 568], [980, 577.6, 568], 5),
                   cylinder([958, 577.6, 568], [961.4, 577.6, 568], 9), cylinder([952, 577.6, 568], [958, 577.6, 568], 8, n=6)]}


# --- marginea căptușelii ----------------------------------------------------------------------------------
def border(atlas, body, trim):
    """Fâșia care lipsea între căptușeală, rama ușii spate, panoul C și lunetă."""
    tri = lambda i: np.concatenate([atlas.data_of(p)[0][atlas.data_of(p)[2]] for p in atlas.parts(i)]).astype(float)
    liner, flange = tri(938), tri(787)
    height = lambda x, z: float(ray_depth(liner*[1, -1, 1], 1, x+.11, z+.13, 1))*-1
    t = np.linspace(0, 1, 15)
    rows = []
    def add(inner, control, outer):
        rows.append((1-t)[:, None]**2*inner+2*(t*(1-t))[:, None]*np.array(control, float)+t[:, None]**2*np.array(outer, float))
    # De-a lungul ramei ușii.
    # Peste Y 1195 rama se curbează, deci marginea se citește direct din ea.
    rail = tri(307)
    rail = rail[rail[:, :, 2].min(1) > 300]
    line = []
    for y in np.arange(1185, 1273, 4.):
        q = cut_at(rail, y)
        q = q[q[:, 0] < q[:, 0].min()+3].min(0)
        line.append([q[0], y, q[1]])
    line = np.array(line)[::-1]
    for x, w in ((746, 21.5), (760, 20), (775, 19.5), (790, 19.5), (806, 19.5), (820, 19), (834, 18)):
        low = np.array([np.interp(x, line[:, 0], line[:, k]) for k in (1, 2)])
        a = np.array([x, height(x, 487)+.6, 487])
        add(a, [x, a[1]-4, 541], [x, low[0]+w, low[1]+2])
    first = np.array([[746, height(746, z)+.6, z] for z in np.linspace(487, 565, 15)])
    for k, w in enumerate((1, .8, .45, .15)):
        rows[k] = rows[k]*(1-w)+(first+[rows[k][0, 0]-746, rows[k][0, 1]-first[0, 1], 0])*w
    # În spatele muchiei de sus a panoului.
    edge = np.vstack([trim.front[-10:-2], trim.P[-3][3:-2]])
    s = np.linspace(0, 1, 22)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))]/np.linalg.norm(np.diff(edge, axis=0), axis=1).sum()
    for k in s[2:]:
        o = np.array([np.interp(k, arc, edge[:, q]) for q in range(3)])+[0, 1-10*max(1-k/.35, 0), 6.5]
        x = 838+(992-838)*k
        a = np.array([x, height(x, 487)+.6, 487])
        add(a, [x+(o[0]-x)*.5, a[1]-3, 487+(o[2]-487)*.62], o)
    # Peste traversa din fața lunetei, până la buza ei neagră.
    def lip(z):
        q = cut_at(flange[:, :, [0, 2, 1]], z)
        return q[q[:, 1] < q[:, 1].min()+1].mean(0)
    sample = np.arange(120, 486, 15.)
    lips = np.array([lip(z) for z in sample])
    fx, fy = np.polyfit(sample**2, lips[:, 0], 2), np.polyfit(sample**2, lips[:, 1], 2)
    zs = np.r_[484, 470, 450, 420, np.arange(380, -1, -40.)]
    for z in zs:
        a = np.array([993, height(993, z)+.6, z])
        o = [np.polyval(fx, z*z)-2, np.polyval(fy, z*z)-.5, z]
        add(a, [(993+o[0])/2, (a[1]+o[1])/2+4, z], o)
    half = np.array(rows)
    whole = np.concatenate([half, half[-2::-1]*[1, 1, -1]])
    return shell(whole, 1.4, [0, -1, 0])


def update(atlas):
    body = Body(atlas)
    trim = CTrim(body)
    seat = Seat()
    made = {860: {VINYL: [a_trim(body)]}, 863: {VINYL: [c_trim(trim)]}, 864: grommet(trim), 408: reel(), 409: guide(trim), 410: belt(trim, seat)}
    v, n, f, m, uv = seat.data
    atlas.parts(134)[:] = [atlas.primitive(k, v, n, f[m == k], uv=uv if k == 220 else None) for k in (220, 192, 193, 222, 21) if (m == k).any()]
    v, n, f = mesh(border(atlas, body, trim), 50)
    # Umbrirea de pe marginea veche dispare, pentru că marginea nu mai e la vedere.
    cloth = atlas.parts(938)[0]
    p, q, g, c, uv = atlas.data_of(cloth)
    c = np.array(c)
    near = np.clip((p[:, 0]-840)/60, 0, 1)*(np.abs(p[:, 2]) < 500)
    c[:, :3] += (np.maximum(c[:, :3], .9)-c[:, :3])*near[:, None]
    atlas.parts(938)[0] = atlas.primitive(130, p, q, g, color=c)
    atlas.parts(938).append(atlas.primitive(130, v, n, f, color=np.tile([.9, .9, .9, 1.], (len(v), 1))[:, :c.shape[1]]))
    changed = {134: LABELS[134], 938: LABELS[938]}
    for i, groups in made.items():
        data = {m: merge(*[mesh(s, 50 if i in (860, 863) else 40) for s in items]) for m, items in groups.items()}
        for k, sign in ((i, 1), (MIRROR[i], -1)):
            kept = []
            if i == 864:
                # Glisorul față rămâne; se înlocuiește numai inelul de pe montantul C.
                for p in atlas.parts(k):
                    if atlas.data_of(p)[0][:, 0].max() < 900:
                        kept.append(p)
                assert len(kept) == len(atlas.parts(k))-1, k
            atlas.parts(k)[:] = kept+[atlas.primitive(m, v*[1, 1, sign], n*[1, 1, sign], f[:, ::sign]) for m, (v, n, f) in data.items()]
            changed[k] = LABELS[i]
    return changed
