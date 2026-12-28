"""Căptușeala portbagajului, planșa 69/045: reperul 20 (stânga) și 23 (dreapta), câte o singură piesă turnată.

Fotografii, toate cu piesa demontată: 33752 și 36559 (A 201 693 19 33, stânga; 190 E din 1988 și 1989), 53832 (A 201 693 14 33, dreapta;
190 E din 1989) și 25243 (A 201 693 24 33, dreapta; 190 D din 1991), Classic Mercedes Parts. Montajul: 190 D 2.5 din 1986, The MB Market.

Forma este descrisă ca volumul aflat în spatele căptușelii, iar suprafața se citește pe direcția din care fotografiile o arată întreagă (din
interior și de sus, 30°). Astfel pasajul roții, buzunarul, treapta, cutia și peretele rămân o singură suprafață continuă. 550/552 și 551/553
sunt două porțiuni ale aceleiași piese, despărțite pe marginea cutiei din spate; în realitate nu există o îmbinare acolo.

Cotele urmează caroseria din model (podeaua 1114, aripa 79, cablajul 275, antena 1186); proporțiile vin din fotografii. Toate sunt estimate.
"""
import numpy as np
from base import module
from kit import A, level, sheet, union
from manifold3d import JoinType, Manifold, Mesh
from skin import mirror
from bay import rbox, turned
from tabla import pad, poly
from traversa import prim

croi = module('croi', 'v57')
PP = 82
D, E = A(0, .5, -.75**.5), A(0, .75**.5, .5)                 # spre ochi; în sus pe imagine
T, STEP, DRAFT = 2.4, 2., 2.6                              # DRAFT: panta maximă a pereților față de direcția de citire, ca să nu iasă muchii în fierăstrău
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
line = lambda x, pts: np.interp(x, *zip(*pts))


def cut(*f, k=6.):
    """Intersecție rotunjită a unor semispații (max)."""
    r = f[0]
    for g in f[1:]:
        h = np.clip(.5+(r-g)/(2*k), 0, 1)
        r = g*(1-h)+r*h+k*h*(1-h)
    return r


def join(*f, k=6.):
    return -cut(*[-g for g in f], k=k)


def wall(x, y):
    """Fața peretelui: verticală în dreptul cablajului 275, apoi după aripă; fâșia de sus se întoarce sub buza caroseriei."""
    w = 655+.24*np.clip(y-606, 0, 216)*(1-sm(1905, 1985, x))
    return w-.6*np.clip(y-822, 0, None)


C, S = A(1592, 430, 684), A(166, 322, 212)                   # pasajul roții: sfert de elipsoid


def dome(x, y, z, grow=0.):
    q = np.stack([x-C[0], np.maximum(y-C[1], 0), np.minimum(z-C[2], 0)], -1)
    r = S+grow
    a, b = np.linalg.norm(q/r, axis=-1), np.linalg.norm(q/r**2, axis=-1)
    s = a*(a-1)/np.maximum(b, 1e-9)
    f = np.degrees(np.arctan2(-q[..., 2]/r[2], np.maximum(q[..., 0], 0)/r[0]))    # 0° la perete, 90° la buza din față
    # Nervura urcă în diagonală de la capătul arcului la buza din față; sub ea fața este plată și retrasă.
    t = (y-(520+f*1.02))*.9
    return s+11*(1-sm(-17, -5, t))*sm(16, 30, f)-6*np.exp(-(t/7)**2)*sm(8, 20, f)


def bulge(x, y, z):
    """Cutia ambutisată de lângă buza din față: iese cel mai mult sus și se pierde jos, la nervură; peretele din spate se vede din portbagaj (36559)."""
    face = 501+.3*(x-1592)
    rear = .95*(x-1640-.1*(y-600))-.2*(z-face)
    return cut(face-z, rear, y-694-.15*(z-face), k=8)


def solid(x, y, z):
    """Negativ în spatele căptușelii, pozitiv în portbagaj."""
    crease = 493
    up = cut(wall(x, y)-z, crease-y, k=2)
    # Panoul retras de sub cută, apoi treapta și peretele buzunarului; marginea din spate a panoului este înclinată.
    back = 1938-.36*(crease-y)
    inside = cut(x-back, 392-y, k=5)                         # negativ în panoul retras
    face = 639+20*(1-sm(-5, 5, inside))-4.5*np.exp(-((inside-5)/4)**2)
    low = cut(face-z, y-(crease+9*sm(-4, 4, x-back)), k=4)
    knob = cut(np.abs(x-1941-.1*(y-440))-22, np.abs(y-441)-24, 622-z, k=9)
    floor = y-(308+21*sm(1804, 1842, x))
    rear = cut(1964-.12*(z-556)-x, y-499, 551-z, k=4)          # nu trece de marginea podelei 1114
    # Panoul din față (stânga: în fața antenei 1186), cu marginea în două trepte.
    edge = line(y, [(290, 1792), (490, 1764), (590, 1766), (830, 1868), (900, 1897)])
    front = join(cut(x-edge-.6*(z-655), 661-z), cut(x-edge+30-.6*(z-650), 640-z), k=3)
    rim = cut(dome(x, y, z, 15), 628-z, k=5)
    return join(join(up, low, k=2), knob, join(floor, rear, k=9), front, rim, join(dome(x, y, z), bulge(x, y, z), k=6), k=7)


def height(u, v, level):
    """Primul punct de pe rază unde `solid` ajunge la `level`."""
    at = lambda h: solid(u, v*E[1]+h*D[1], v*E[2]+h*D[2])-level
    hs = np.arange(-120., -640., -4)
    lo, hi, done = np.full(u.shape, hs[-1]), np.full(u.shape, hs[0]), np.zeros(u.shape, bool)
    for a in hs[1:]:
        new = ~done & (at(np.full(u.shape, a)) < 0)
        lo[new], hi[new] = a, a+4
        done |= new
    for _ in range(14):
        m = (lo+hi)/2
        s = at(m) < 0
        lo, hi = np.where(s, m, lo), np.where(s, hi, m)
    return (lo+hi)/2


def drafted(h, r=6):
    """Pereții aproape paraleli cu direcția de citire primesc panta DRAFT, trasă spre caroserie, ca să nu intre în podea."""
    g = np.pad(h, r, mode='edge')
    down = h.copy()
    n, m = h.shape
    for i in range(-r, r+1):
        for j in range(-r, r+1):
            q = g[r+i:r+i+n, r+j:r+j+m]
            down = np.minimum(down, q+DRAFT*STEP*np.hypot(i, j))
    s = np.pad(down, 1, mode='edge')                  # treptele rămase din grilă
    return (4*s[1:-1, 1:-1]+2*(s[:-2, 1:-1]+s[2:, 1:-1]+s[1:-1, :-2]+s[1:-1, 2:])+s[:-2, :-2]+s[:-2, 2:]+s[2:, :-2]+s[2:, 2:])/16


def shell(x0, x1, v0, v1):
    n, m = round((x1-x0)/STEP), round((v1-v0)/STEP)
    u, v = np.meshgrid(np.linspace(x0, x1, n+1), np.linspace(v0, v1, m+1), indexing='ij')
    top, bottom = height(u, v, 0.), height(u, v, -T)
    top, bottom = drafted(top), drafted(bottom)
    bottom = np.minimum(bottom, top-T)
    k = u.size
    p = np.vstack([np.c_[u.ravel(), v.ravel(), h.ravel()] for h in (bottom, top)])
    i = np.arange(k).reshape(u.shape)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = [np.c_[a, c, b], np.c_[a, d, c], np.c_[a, b, c]+k, np.c_[a, c, d]+k]
    edge = np.r_[i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]
    q = np.roll(edge, -1)
    f += [np.c_[edge, q, q+k], np.c_[edge, q+k, edge+k]]
    s = Manifold(Mesh(p.astype('f4'), np.vstack(f).astype('u4')))
    assert s.status().name == 'NoError', s.status()
    return s


uv = lambda x, y, z: (x, y*E[1]+z*E[2])
OUTLINE = [uv(*p) for p in (
    (2058, 868, 628), (1899, 880, 662), (1896, 818, 694), (1884, 806, 690), (1866, 808, 661), (1862, 846, 661), (1838, 856, 640), (1716, 862, 640), (1702, 872, 640), (1632, 874, 640),
    (1620, 864, 640), (1592, 862, 640), (1592, 503, 474), (1650, 503, 484), (1700, 503, 530), (1714, 500, 548), (1722, 470, 556), (1728, 308, 556), (1804, 308, 556), (1842, 329, 556), (1969.4, 329, 556),
    (1960.4, 499, 639), (1952, 503, 655), (1950, 520, 655), (1958, 570, 655), (1974, 628, 655), (1992, 700, 655), (2006, 750, 655), (2026, 772, 655), (2058, 784, 655))]
# Linia care desparte 551 de 550: marginea înclinată a panoului retras, apoi treapta podelei.
SPLIT = [uv(*p) for p in ((1953, 512, 655), (1940, 503, 655), (1927, 489, 640), (1894, 392, 640), (1866, 372, 640), (1842, 324, 640), (1842, 200, 556), (2100, 200, 556), (2100, 512, 655))]
_done = {}


def section(points, r=0.):
    c = poly(points)
    if c.area() < 0:
        c = poly(points[::-1])
    return c.offset(-r, JoinType.Round, 2, 48).offset(r, JoinType.Round, 2, 48) if r else c


def lining():
    """Întoarce cele două porțiuni din stânga, în mm."""
    if _done:
        return _done['s']
    c = section(OUTLINE, 3)
    x0, y0, x1, y1 = c.bounds()
    s = shell(x0-2, x1+2, y0-2, y1+2)
    tall = lambda q: q.extrude(900).translate([0, 0, -800])
    s = s ^ tall(c)
    # Clapeta în D din cutia mică, tăiată pe trei laturi (în 53832 și 36559 este încă la locul ei).
    a, b = uv(1941, 441, 622)
    flap = [(-9, -9), (9, -9), (9, 3)]+[(9*np.cos(t), 3+7*np.sin(t)) for t in np.linspace(0, np.pi, 14)[1:]]
    outer, inner = [poly([(a+x*k, b+y*k) for x, y in flap]) for k in (1.08, .94)]
    s -= tall((outer-inner)-poly([(a-7, b-14), (a+7, b-14), (a+7, b-6), (a-7, b-6)]))
    # Capacul decupat de lângă buza din față, cu butonul rotund.
    door = section([(1602, uv(0, 846, 640)[1]), (1682, uv(0, 850, 640)[1]), (1690, uv(0, 790, 640)[1]), (1602, uv(0, 762, 640)[1])], 3)
    a, b = uv(1672, 812, 640)
    ring = section([(a+9*np.cos(t), b+9*np.sin(t)) for t in np.linspace(0, 2*np.pi, 40)[:-1]])
    s -= tall(door.offset(.6, JoinType.Round, 2, 24)-door.offset(-.6, JoinType.Round, 2, 24)-poly([(1610, 0), (1640, 0), (1640, 2000), (1610, 2000)])) ^ tall(section([(1592, uv(0, 742, 640)[1]), (1700, uv(0, 742, 640)[1]), (1700, 1200), (1592, 1200)]))
    groove = tall(ring.offset(.7, JoinType.Round, 2, 48)-ring.offset(-.7, JoinType.Round, 2, 48))
    s -= groove ^ (s-s.translate([0, 0, -1.2]))
    cutter = section(SPLIT)
    parts = [s-tall(cutter.offset(.15, JoinType.Miter)), s ^ tall(cutter.offset(-.15, JoinType.Miter))]
    _done['s'] = [q.transform(np.c_[(1, 0, 0), E, D, (0, 0, 0)]).simplify(.08) for q in parts]
    return _done['s']


def clips():
    """Cele trei nituri din plastic de pe buza din față (reperele 29 și 32); capul lor este în 36559 pe marginea pasajului."""
    out = []
    for y in (742, 640, 535):
        x = np.array(1601.)
        v0 = 600.
        for _ in range(40):                                  # punctul de la înălțimea y
            h = float(height(x, np.array(v0), 0.))
            v0 += (y-(v0*E[1]+h*D[1]))*.7
        p = A(1601, v0*E[1]+h*D[1], v0*E[2]+h*D[2])
        e = .5
        n = A(*[(solid(*[np.array(c) for c in p+k])-solid(*[np.array(c) for c in p-k])) for k in np.eye(3)*e])
        n /= np.linalg.norm(n)
        out.append(turned([(-10, .3), (-10, 2), (-6, 3.2), (0, 3), (.2, 7.5), (1.6, 7), (3, 4.6), (3.4, 1.6), (2.6, 1.4), (2.6, .1)], p, n, 28))
    return out


# ---------------------------------------------------------------- capacul 14 și covorul 11
def half_width(x):
    """Marginea covorului: ocolește pasajul roții, apoi merge drept și lasă descoperit buzunarul lateral (190 D 2.5 din 1986)."""
    return line(x, [(1592, 482), (1616, 484), (1640, 492), (1664, 505), (1690, 528), (1706, 545), (1722, 547), (1738, 547), (1800, 547), (2076, 549)])


def carpet(edge=0., n=60):
    x = np.r_[np.linspace(1593, 1738, n), 1800, 1900, 2000, 2075.5]
    a = [(q, half_width(q)) for q in x]
    c = poly([(q, -w) for q, w in a]+[(q, w) for q, w in a[::-1]])
    return c.offset(-edge-14, JoinType.Round, 2, 48).offset(14, JoinType.Round, 2, 48)


# Marginea platformei de tablă din stânga (1114), ondulată în dreptul cricului; capacul 14 stă pe ea cu 8 mm.
EDGE = [(1530, 303), (1600, 304), (1640, 312), (1680, 328), (1720, 346), (1760, 355), (1810, 357), (1860, 350), (1910, 340), (1950, 335), (2100, 334)]


def floor_cover():
    """Capacul 14 are nervuri în raze și un disc la mijloc (38787, A 201 693 16 33); acoperă numai locașul roții și cricul. Covorul ține toată lățimea."""
    cx, cz = 1786., -125.

    def relief(u, v):
        q = np.hypot(u-cx, v-cz)
        t = np.degrees(np.arctan2(v-cz, u-cx))
        s = np.abs((t+10) % 20-10)*np.radians(1)*q            # distanța până la cea mai apropiată rază, la fiecare 20°
        far = sm(150, 165, q)*(1-sm(np.minimum(560, 220+0*q+np.abs(v-cz)*.9), np.minimum(590, 250+np.abs(v-cz)*.9), q))
        far = far*(1-sm(-16, -6, v-line(u, EDGE)))*sm(-498, -488, v)   # nervurile se opresc înainte de tabla pe care stă capacul
        near = sm(30, 40, q)*(1-sm(96, 106, q))
        t2 = np.abs((t+18) % 36-18)*np.radians(1)*q
        return 503-7*(1-sm(4, 9, s))*far-7*(1-sm(4, 9, t2))*near-7*sm(112, 118, q)*(1-sm(126, 132, q))
    x = np.linspace(1560, 2110, 60)
    left = poly([(1560, -600), *((q, line(q, EDGE)+8) for q in x), (2110, -600)])
    shell_ = level(sheet(carpet(3) ^ left, relief, 2.2, 5, .06))
    c = carpet(2)
    felt = level(c.extrude(8.4).translate([0, 0, 506.6]))
    ring = carpet(.2)-carpet(6)
    edge = level(pad(ring, 505.8, 517.6, 1.6))
    return {79: [shell_], 72: [felt-edge], 80: [edge]}


def parts():
    a, b = lining()
    a = a+union(clips())
    return {550: {PP: [a]}, 551: {PP: [b]}, 552: {PP: [mirror(a)]}, 553: {PP: [mirror(b)]}}


def patch(atlas):
    old = {p['material']: p for p in atlas.parts(549)}
    new = [prim(atlas, m, q) for m, q in floor_cover().items()]
    v, n, f, c, _ = atlas.data_of(new[1])                    # textura mochetei, la scara veche
    new[1] = atlas.primitive(72, v, n, f, c, np.c_[.0146-2.32e-5*v[:, 2], 7.9e-5*v[:, 0]-.0727])
    atlas.parts(549)[:] = new+[old[m] for m in (20, 81)]     # mânerul rămâne
