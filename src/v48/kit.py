"""Unelte pentru piesele de sub mașină. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii.

Punctele de prindere (`P`) vin din fotografiile făcute de dedesubt unui 190 E 2.5-16 Evolution I: șase imagini care se suprapun,
puncte comune, simetria mașinii și scara dată de ampatament. Cota pe verticală este estimată la înălțimea de mers.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from shop import *
from manifold3d import Mesh
from materials48 import *

STEELDARK = 2
BLK, EXHAUST, DARKPIPE, CASTIRON, SPRINGPAINT, TANK, FELT, GALVANIZED, STRAP = 2, 119, 160, 28, 10, 142, 143, 233, 18


def A(*p):
    return np.array(p, float)


P = dict(front=A(957, 432, 515), rear=A(1416, 430, 312), pivot=A(1331, 226, 209), knuckle=A(1266, 217, 641), spring=A(1306, 0, 428),
         shock=A(1312, 214, 514), thrust_in=A(893, 322, 520), thrust_out=A(1175, 183, 619), toe_in=A(1000, 372, 452), toe_out=A(1118, 266, 647),
         pull_in=A(1046, 462, 452), pull_out=A(1141, 395, 646), camber_in=A(1236, 486, 262), camber_out=A(1219, 435, 645), wheel=A(1209, 305, 0))


def unit(v):
    v = np.asarray(v, float)
    return v/np.linalg.norm(v)


class Field:
    """Distanța cu semn până la marginea unui contur, citită oriunde în plan: pozitivă înăuntru."""
    def __init__(self, contour, step=1.5, margin=30):
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = contour.bounds()
        self.lo, self.step = np.array([x0-margin, y0-margin]), step
        n = np.ceil((np.array([x1, y1])+margin-self.lo)/step).astype(int)+1
        grid = np.zeros((n[1], n[0]), np.uint8)
        for r in contour.to_polygons():
            im = Image.new('L', (int(n[0]), int(n[1])))
            ImageDraw.Draw(im).polygon([tuple(q) for q in ((np.asarray(r)-self.lo)/step)], fill=1)
            grid ^= np.asarray(im)
        self.grid = gaussian_filter((distance_transform_edt(grid)-distance_transform_edt(1-grid))*step, .8)

    def __call__(self, u, v):
        return map_coordinates(self.grid, [(np.asarray(v)-self.lo[1])/self.step, (np.asarray(u)-self.lo[0])/self.step], order=1, mode='nearest')


def ease(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def raised(contour, height, wall=10, start=0., step=1.5):
    """Treaptă ambutisată: urcă de la 0 la `height` pe lățimea `wall`, spre interiorul conturului."""
    d = Field(contour, step, wall+20)
    return lambda u, v: height*ease(start, start+wall, d(u, v))


def bead(points, r, height, step=1.5):
    """Nervură presată de-a lungul unei linii frânte."""
    d = Field(trail(points, r), step, 8)
    return lambda u, v: height*ease(-2, 10, d(u, v))


def sheet(contour, relief, t=1.5, size=5., tolerance=.06):
    """Tablă presată: conturul din plan, înălțimea după `relief(u, v)`, grosimea `t`. Reper local (u, v, h)."""
    x0, y0, x1, y1 = contour.bounds()
    n, m = max(int((x1-x0+4)/size), 2), max(int((y1-y0+4)/size), 2)
    u, v = np.meshgrid(np.linspace(x0-2, x1+2, n+1), np.linspace(y0-2, y1+2, m+1), indexing='ij')
    h = relief(u, v)
    slope = np.hypot(*np.gradient(h, (x1-x0+4)/n, (y1-y0+4)/m))
    thick = t*np.sqrt(1+np.minimum(slope, 3)**2)/2
    k = (n+1)*(m+1)
    p = np.vstack([np.c_[u.ravel(), v.ravel(), (h-thick).ravel()], np.c_[u.ravel(), v.ravel(), (h+thick).ravel()]])
    i = np.arange(k).reshape(n+1, m+1)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = [np.c_[a, c, b], np.c_[a, d, c], np.c_[a, b, c]+k, np.c_[a, c, d]+k]
    rim = np.r_[i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]
    q = np.roll(rim, -1)
    f += [np.c_[rim, q, q+k], np.c_[rim, q+k, rim+k]]
    s = Manifold(Mesh(p.astype('f4'), np.vstack(f).astype('u4')))
    assert s.status().name == 'NoError', s.status()
    lo, hi = h.min()-3*t-20, h.max()+3*t+20
    return (s ^ contour.extrude(hi-lo).translate([0, 0, lo])).simplify(tolerance)


def level(s):
    """Din reperul local (u, v, h) în mașină: u → X, v → Z, h → Y."""
    return s.transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])


def at(s, origin, u, v):
    """Reper local pus în mașină: axele u și v date, h = u×v."""
    return s.transform(frame(origin, u, v))


def bush(c, axis, r, length, bore=6, inner=9.5, steel=2.):
    """Bucșă elastică: manșon exterior, cauciuc cu buze și manșon interior."""
    c, d = np.asarray(c, float), unit(axis)*length/2
    ring = cylinder(c-d, c+d, r, n=40)-cylinder(c-d*1.1, c+d*1.1, r-steel, n=40)
    rubber = turned([(-length/2-2, inner+1.5), (-length/2+1, r-steel-1.5), (length/2-1, r-steel-1.5), (length/2+2, inner+1.5)], c, axis, 36)-cylinder(c-d*1.3, c+d*1.3, inner, n=28)
    sleeve = cylinder(c-d*1.12, c+d*1.12, inner, n=28)-cylinder(c-d*1.3, c+d*1.3, bore, n=20)
    return ring, rubber, sleeve


def through(c, axis, half, r=6., flat=18, head=9, washer=13):
    """Șurub trecut prin prindere: cap spre `axis`, piuliță la capătul celălalt."""
    c, d = np.asarray(c, float), unit(axis)
    s = cylinder(c-d*(half+15), c+d*half, r, n=18)
    s += nut(c+d*(half+2), c+d*(half+2+head), flat)+cylinder(c+d*half, c+d*(half+2.6), washer, n=28)
    return s+nut(c-d*(half+2+head*1.2), c-d*(half+2), flat)+cylinder(c-d*(half+2.6), c-d*half, washer, n=28)


def channel(path, w, h, t=3.2, up=(0, 1, 0), narrow=None, turn=None):
    """Bară presată în U, deschisă în jos. `narrow` scalează lățimea de-a lungul ei."""
    path = np.asarray(path, float)
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.cross(up, d)
    side /= np.linalg.norm(side, axis=1)[:, None]
    top = np.cross(d, side)
    k = np.ones(len(path)) if narrow is None else narrow(np.linspace(0, 1, len(path)))
    outer, inner = rounded(1, 1, .16, 5), rounded(1, 1, .12, 5)
    a = [q+(o[:, :1]*w*e)*s+(o[:, 1:]*h)*u for q, s, u, e, o in zip(path, side, top, k, [outer]*len(path))]
    ext = np.vstack([path[:1]-d[:1]*2, path[1:-1], path[-1:]+d[-1:]*2])
    b = [q+(o[:, :1]*(w*e-2*t))*s+(o[:, 1:]*h-t)*u for q, s, u, e, o in zip(ext, side, top, k, [inner]*len(path))]
    return loft(a)-loft(b)


def both(groups):
    """Piesa din stânga împreună cu perechea ei din dreapta."""
    return {m: list(items)+[flip(s) for s in items] for m, items in groups.items()}


def curve(points, step=6, radius=40):
    return smooth_path([A(*p) for p in points], step, radius)


def replace_material(atlas, i, new, old=None):
    for p in atlas.parts(i):
        if old is None or p['material'] == old:
            p['material'] = new


def cast(solid, blend=3., step=2.4, tolerance=.12):
    """Racordări de turnătorie: volumul se netezește la scara `blend`, iar suprafața se reface prin mijlocul trecerii.

    Fețele plane rămân pe loc; muchiile se rotunjesc, iar colțurile interioare se umplu."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import gaussian_filter
    q = np.array(solid.bounding_box())
    lo = np.floor(q[:3])-12
    n = np.ceil(q[3:]-lo).astype(int)+12
    grid = np.zeros(n, np.float32)
    for k in range(n[2]):
        rings = [np.asarray(r) for r in solid.slice(float(lo[2]+k)).to_polygons()]
        layer = np.zeros((n[1], n[0]), np.uint8)
        for r in rings:                                      # par-impar: contururile interioare scot materialul
            im = Image.new('L', (int(n[0]), int(n[1])))
            ImageDraw.Draw(im).polygon([tuple(e) for e in (r-lo[:2])], fill=1)
            layer ^= np.asarray(im)
        grid[:, :, k] = layer.T
    grid = gaussian_filter(grid, blend)
    flat, sy, sz = grid.ravel().tolist(), int(n[1]*n[2]), int(n[2])
    x0, y0, z0 = lo.tolist()

    def field(x, y, z):
        x, y, z = x-x0, y-y0, z-z0
        i, j, k = int(x), int(y), int(z)
        a, b, c, o = x-i, y-j, z-k, i*sy+j*sz+k
        f = lambda o: (flat[o]*(1-c)+flat[o+1]*c)*(1-b)+(flat[o+sz]*(1-c)+flat[o+sz+1]*c)*b
        return f(o)*(1-a)+f(o+sy)*a-.5
    out = Manifold.level_set(field, (lo+3).tolist()+(lo+n-4).tolist(), step)
    return max(out.decompose(), key=lambda s: s.volume()).simplify(tolerance)


def pipe(points, r, n=20, step=None, radius=None):
    """Țeavă de-a lungul unei linii dese; reperul secțiunii este transportat paralel, deci merge și pe porțiuni verticale."""
    p = np.asarray(points, float)
    if radius:
        p = curve(p, step or 6, radius)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > .4]]
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d[0], [0, 1, 0] if abs(d[0][1]) < .9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    o = circle(r, n)
    rings = []
    for q, e in zip(p, d):
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        rings.append(q+o[:, :1]*u+o[:, 1:]*np.cross(e, u))
    s = loft(rings)
    return s if s.volume() > 0 else loft([k[::-1] for k in rings])
