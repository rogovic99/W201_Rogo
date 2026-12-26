"""Punctul 52 din docs/GRESELI.md: traversa din fața banchetei (958), podeaua de sub banchetă (960, 961) și tunelul (1191).

Cotele vin din două fotografii ale unui 190 E din 1987 fără interior (The MB Market, 3266 și 3267), cu camerele reconstituite și scara luată de
la bateria H6 (278 mm); eroarea estimată este de ±5%, adică 5–20 mm. Forma presată a traversei vine din planșa 61/015:35.
"""
import numpy as np
from base import module
from croi import ease, warp
from kit import cylinder
from manifold3d import Manifold, Mesh
from skin import mirror
from tailor import clip

podea = module('podea', 'v48', 'podea_v48')
K = podea                                                   # sheet, shape, bead, raised… din kit-ul V48
PVC, PVCDARK, RUBBER, BLACK = 273, 274, 47, 4
Y, FAR = 189.5, np.inf
XT = 445.                                                   # locul traversei pe lungime (±20)
CROWN = np.array([(200, 1.), (270, .925), (340, .85), (398, .806), (423, .772), (480, .752), (600, .724), (872, .724)])


def squeeze(x):
    """Cât din înălțimea veche a tunelului rămâne: 439–458 mm înainte, 392 la traversă și 384 sub banchetă."""
    return np.interp(np.asarray(x, float), CROWN[:, 0], CROWN[:, 1])


def tunnel(p):
    x, y, z = p.T
    return np.c_[x, np.where(y > 190, 190+(y-190)*squeeze(x), y), z]


# ---------------------------------------------------------------- podeaua
DOME = {-1: [(484, -20), (482, -200), (494, -300), (550, -362), (850, -368), (1100, -364), (1100, -20)],
        1: [(496, 20), (492, 190), (506, 285), (560, 346), (850, 354), (1100, 350), (1100, 20)]}
SLOPE = lambda u: np.clip((np.asarray(u, float)-600)*.075, -8, 24)
_dome = {}


def dome(side):
    """Cupola presată de sub banchetă; urcă ușor spre spate. `side`: 1 stânga, −1 dreapta."""
    if side not in _dome:
        lift = K.raised(K.shape(DOME[side], 60), 1., 58, step=2.)
        _dome[side] = lambda u, v: lift(u, v)*(145+SLOPE(u))
    return _dome[side]


def top(x, z):
    """Înălțimea podelei sub banchetă, peste nivelul drept."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    return np.where(z > 0, dome(1)(x, z), dome(-1)(x, z))


def pressings(side):
    """Nervurile cupolelor, în lung, și discul din dreapta."""
    if side < 0:
        r = [K.bead([(x0, z), (x1, z)], 5, h) for x0, x1, z, h in ((640, 868, -166, 5), (631, 868, -187, 5), (621, 862, -244, 5), (631, 862, -271, 5))]
        return r+[K.raised(K.disc((611, -133), 21, 40), -7, 9)]
    groove = [K.bead(q, 7, -9) for q in ([(640, 163), (888, 151)], [(664, 233), (838, 240)])]
    return groove+[K.bead([(842, 180), (842, 236)], 6, -7), K.bead([(616, 196), (640, 232)], 5, -8), K.raised(K.shape([(570, 212), (640, 262), (650, 300), (590, 296)], 14), -9, 12)]


def floor(right):
    side = -1 if right else 1
    outline = K.shape([*podea.inner_edge(), (podea.END, 812), (-801, 812)])
    ribs = [K.bead(r, 14, -8.) for r in podea.RIBS if not (right and max(x for x, _ in r) < -590)]
    ribs += [K.bead([(-271, 431), (433 if right else 560, 431)], 6, -4.5), K.bead([(-560, 690), (780, 690)], 9, 5)]
    plugs = [K.raised(K.disc(q, 21, 40), 3, 6) for q in ((-600, 549), (790, 549), (425, 410))]
    pit, press = dome(side), pressings(side)

    def relief(u, v):
        h = 176.5+(Y-176.5)*K.ease(-801, -560, u)-5*K.ease(podea.SEAM-6, podea.SEAM+8, v)
        for r in (*ribs, *plugs):
            h = h+r(u, v)
        w = side*np.asarray(v)
        up = pit(u, w)
        return h+up+sum(r(u, w) for r in press)*np.clip(up/140, 0, 1)
    s = K.level(K.sheet(outline, relief, 1.5, 3.2, .06))
    s -= K.rbox([-606, 160, 60], [-566, 215, 152], 5, 1) if right else K.rbox([26, 160, 80], [68, 215, 107], 4, 1)
    a, b = s.split_by_plane([0, 0, 1], podea.SEAM+1)
    e = podea.END
    h = 145+float(SLOPE(e))
    low = K.curve([(e-1, Y+h, 0), (858, Y+h+4, 0), (872, 385, 0), (898, 430, 0)], 5, 8)
    wall = K.curve([(e-1, Y, 0), (e+4, Y+4, 0), (857.6, 215, 0), (857.6, 300, 0), (859, 340, 0), (880, 388, 0), (898, 430, 0)], 5, 14)
    z0, z1 = (320, 376) if right else (306, 362)
    n = podea.outline_of(low)
    back = [podea.panel(low, 95, z0), podea.panel(wall, z1, 812)]
    ring = []
    for t in np.linspace(0, 1, 7):                          # flancul cupolei, în perete
        q = podea.outline_of(np.array(low)*(1-ease(0, 1, t))+_same(wall, len(low))*ease(0, 1, t))
        ring.append(np.c_[q[:, :2], np.full(len(q), z0+(z1-z0)*t)])
    back.append(K.loft(ring))
    assert len(n) == len(ring[0])
    caps = [cylinder([425, Y-4.4, 410], [425, Y+2, 410], 18, 16, 32)]
    inner, outer = (a, b) if a.bounding_box()[2] < podea.SEAM-50 else (b, a)
    out = {PVC: [inner, *back], PVCDARK: [outer], RUBBER: caps}
    return {m: [K.flip(s) for s in q] for m, q in out.items()} if right else out


def _same(path, n):
    p = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.c_[[np.interp(np.linspace(0, s[-1], n), s, p[:, k]) for k in range(3)]].T


# ---------------------------------------------------------------- traversa 61/015:35, câte o piesă pe fiecare parte
Z = np.array([0, 40, 70, 92, 145, 175, 212, 278, 315, 380, 415, 488, 526, 600, 655, 689], float)
TOP = np.array([399, 398, 396, 393, 385, 382, 378, 372, 370, 366, 363, 359, 357, 354, 344, 291], float)
LIP = np.array([394, 393, 385, 337, 342, 344, 350, 355, 360, 357, 354, 350, 348, 345, 335, 286], float)
BACK = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 5, 11, 26, 36, 32], float)   # capătul se curbează spre spate
WIDE = np.array([35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 36, 42, 54, 84], float)
OVALS = ((262, 66), (350, 70), (438, 66))
T = 1.7


def foot(z):
    """Marginea de jos a peretelui: pe spinarea tunelului, pe flancul lui, pe podea și pe prag."""
    k = squeeze(XT-22)
    flank = np.array([(0, 458), (60, 450), (100, 426), (112, 363), (125, 288), (191, 196)], float)
    y = np.interp(z, flank[:, 0], 190+(flank[:, 1]-190)*k)+1.4
    y = np.where(z > 185, 191.2, y)
    return np.where(z > 598, np.interp(z, [598, 613, 640, 689], [191.2, 237, 280, 288]), y)


def rail(z):
    f = lambda a: np.interp(z, Z, a)
    s = np.interp(z, np.linspace(0, 689, 200), np.convolve(np.pad(np.interp(np.linspace(0, 689, 200), Z, TOP), 6, 'edge'), np.ones(13)/13, 'valid'))
    s = np.where(z > 640, f(TOP), s)
    x0 = XT-22+f(BACK)
    x1 = x0+f(WIDE)
    lip = np.minimum(f(LIP), s-4)
    return x0, x1, s, lip


def member():
    """Tablă de 1,7 mm: perete în față, faldă sus, buză în spate cu margine răsfrântă; trei adâncituri ovale în perete."""
    z = np.unique(np.r_[np.arange(-14, 690, 4.), 92., 598., 613., 689.])
    a = np.abs(z)
    x0, x1, y, lip = rail(a)
    base = np.minimum(foot(a), y-5)
    rows = 28
    grid = []
    for k in range(rows):                                   # peretele, de jos în sus, cu ovalele împinse spre spate
        t = k/(rows-1)
        h = base+(y-4-base)*t
        dent = sum(5.5*ease(1.12, .82, np.hypot((z-c)/(w/2), (h-280)/58)) for c, w in OVALS)
        grid.append(np.c_[x0+dent, h, z])
    grid.append(np.c_[x0+1.2, y-1.2, z])
    grid.append(np.c_[x0+4, y, z])
    grid += [np.c_[x0+4+(x1-x0-8)*t, y, z] for t in (.33, .66, 1)]
    grid.append(np.c_[x1-1.2, y-1.2, z])
    grid.append(np.c_[x1, np.minimum(y-3, y), z])
    grid += [np.c_[x1+1.5*t, (y-3)*(1-t)+(lip+2)*t, z] for t in (.5, 1)]
    grid.append(np.c_[x1+5, lip, z])                        # răsfrângerea
    g = np.array(grid).transpose(1, 0, 2)
    s = thick(g, T)
    s -= cylinder((XT, 340, 316), (XT, 400, 316), 5, n=24)
    s -= cylinder((XT+6, 340, 224), (XT+6, 400, 224), 3, n=20)
    for c in (340, 366):
        s -= K.rbox((XT-11, 345, c-6), (XT+9, 385, c+6), 2, 1)
    s -= cylinder((400, 288, 300), (470, 288, 300), 9, n=28)
    return s


def thick(g, t):
    """Solid subțire dintr-o plasă de puncte (n, m, 3)."""
    du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1)
    n = np.cross(du, dv)
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    a, b = g-n*t/2, g+n*t/2
    r, c = g.shape[:2]
    i = np.arange(r*c).reshape(r, c)
    q = lambda i00, i10, i11, i01: np.vstack([np.c_[i00, i10, i11], np.c_[i00, i11, i01]])
    A, B, C, D = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    rim = np.r_[i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]
    nx, k = np.roll(rim, -1), r*c
    f = np.vstack([q(A, D, C, B), q(A+k, B+k, C+k, D+k), q(rim, nx, nx+k, rim+k)])
    s = Manifold(Mesh(np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)]).astype('f4'), f.astype('u4')))
    if s.volume() < 0:
        s = Manifold(Mesh(np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)]).astype('f4'), f[:, ::-1].astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, (s.status(), s.volume())
    return s


def bench():
    left = member()
    right = mirror(left).translate([0, 1.9, 0]) ^ K.rbox((300, 100, -800), (600, 500, 14), .01, 0)
    trim = lambda s: s
    grommet = cylinder((XT-24, 288, -300), (XT-14, 288, -300), 13, n=32)-cylinder((XT-30, 288, -300), (XT, 288, -300), 6, n=24)
    return {PVC: [trim(left), right], RUBBER: [grommet]}


def saddles():
    """Presările de pe spinarea tunelului, sub banchetă, și închiderea dintre tunel și perete."""
    path = K.curve([(868, 384, 0), (884, 402, 0), (898, 436, 0), (908, 471, 0)], 6, 8)
    return podea.panel(path, 0, 122), podea.panel(path, 0, 122)


def parts():
    return {958: bench()}


def patch(atlas):
    for i, right in ((960, False), (961, True)):
        keep = [p for p in atlas.parts(i) if p['material'] == 233]
        put(atlas, i, floor(right), keep)
    # aripile vechi ale tunelului, care dublau podeaua sub banchetă, ies; spinarea coboară
    for x, z in ((XT+20, 192), (575, 118)):
        clip(atlas, 1191, (x, -FAR, z), (FAR, FAR, FAR))
        clip(atlas, 1191, (x, -FAR, -FAR), (FAR, FAR, -z))
    warp(atlas, 1191, lambda p: p+0, ((500, 395, -70), (812, 470, 80)), 4.)
    warp(atlas, 1191, press_tunnel, ((200, 185, -200), (880, 470, 200)), 9.)
    warp(atlas, 1191, lambda p: np.c_[p[:, 0], np.where((np.abs(p[:, 0]-805) < 24) & (p[:, 1] < 374) & (((p[:, 2] > -39) & (p[:, 2] < -17)) | ((p[:, 2] > 57) & (p[:, 2] < 78))), 374-(374-p[:, 1])*.25, p[:, 1]), p[:, 2]])   # locașurile de deasupra cardanului
    a, b = saddles()
    atlas.parts(1191).append(prim(atlas, PVC, [a, mirror(b)]))


def press_tunnel(p):
    """Tunelul coborât, cu presările alungite de pe spinare."""
    q = tunnel(p)
    x, y, z = q.T
    up = (p[:, 1] > 400) & (x > 470)
    d = np.zeros(len(q))
    for (x0, z0, x1, z1), h in (((525, 45, 583, 52), -3), ((706, 33, 787, 36), 6), ((703, -17, 793, -30), -7)):
        a, e = np.array([x0, z0]), np.array([x1-x0, z1-z0], float)
        t = np.clip(((x-x0)*e[0]+(z-z0)*e[1])/(e@e), 0, 1)
        r = np.hypot(x-a[0]-e[0]*t, z-a[1]-e[1]*t)
        d += h*ease(20, 5, r)
    y = y+np.where(up, d, 0)
    under = (x > XT+15) & (np.abs(z) > 90)                 # flancul nu iese prin cupolă
    return np.c_[x, np.where(under, np.maximum(y, np.minimum(Y+top(x, z)-3, 330)), y), z]


def prim(atlas, m, solids, angle=34):
    from forms import merge, mesh
    return atlas.primitive(m, *merge(*[mesh(s, angle) for s in solids]))


def put(atlas, i, groups, keep=()):
    atlas.parts(i)[:] = [*keep, *[prim(atlas, m, q) for m, q in groups.items()]]
