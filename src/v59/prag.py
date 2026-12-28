"""Pasajul față, partea din fața amortizorului (64 în stânga, 69 în dreapta): aceeași formă, într-o singură foaie continuă.

Până acum raftul de sub unitatea ABS avea triunghiuri rupte, o crăpătură în perete și o fantă de până la 13 mm la îmbinarea cu 65 și 70. Defectele
erau vechi: mutarea peretelui din V45 pliase tabla. Secțiunile de mai jos sunt citite din forma veche, la câțiva milimetri una de alta. Ultima
secțiune este chiar marginea lui 65, citită din model, deci raftul urcă de la 599 la 616 mm înainte de îmbinare.
Nicio fotografie nu arată locul fără unitatea ABS: forma rămâne estimată. Șuruburile de jos nu se schimbă.
"""
import numpy as np
from kit import ease, mesh
from manifold3d import Manifold, Mesh
from raza import Rays
from scipy.interpolate import PchipInterpolator
from tabla import rounded_path

PAINT = 235
T, X0, X1, LOW, HIGH = 1.8, -1845., -1699.5, 300., 690.
# x; sfârșitul peretelui de jos; începutul celui de sus și z-ul lui; de unde până unde se retrage, până la ce z; colțul de sus; marginea
SECTIONS = np.array([
    (-1845, 587, 606, 651, 715, 738, 654, 742, 753.5), (-1815, 588, 607, 651, 715, 738, 654, 744, 757.5), (-1795, 588, 605, 651, 712, 742, 658, 748, 760.5),
    (-1785, 589, 605, 651, 692, 735, 661.5, 751, 762), (-1775, 590, 605, 651, 668, 715, 663, 753, 763.3), (-1768, 591, 604, 651, 648, 698, 663, 753, 764.3),
    (-1760, 591, 602, 651, 625, 680, 663, 754, 765.3), (-1752, 591, 600, 651.5, 612, 655, 663, 754, 766.4), (-1740, 591, 598, 655, 606, 634, 663, 754, 768),
    (-1725, 592, 598.5, 657, 607, 627, 663, 754, 770), (-1710, 600, 609, 658, 616, 631, 663, 754, 772), (-1699.5, 606, 615, 658, 622, 634, 663, 754, 773)], float)


def even(p, n, m):
    """Aceleași puncte pe toate secțiunile: n până la mijlocul raftului (z 622), m de acolo în sus."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    half = np.interp(622, p[:, 0], s) if (np.diff(p[:, 0]) >= -1e-6).all() else s[np.argmax(p[:, 0] > 622)]
    # pereții drepți primesc pași mari, raftul și colțurile pași mici
    q = np.r_[np.linspace(0, half-70, n//3)[:-1], np.linspace(half-70, half, n-n//3+1), np.linspace(half, s[-1], m)[1:]]
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]


def edge(atlas):
    """Marginea lui 65 dinspre motor, ca linie (z, y)."""
    x = X1+.25
    side, top = Rays(atlas, (65,), 2), Rays(atlas, (65,), 1)
    p = [(side(x, y, False), y) for y in np.r_[LOW+.05, 400, 480:592:8, 592:606:3]]
    p += [(z, [y for y in top.all(x, z) if y < 660][-1]) for z in np.r_[602:612:2, 614:650:4, 650:660:2]]
    p += [(side(x, y, False), y) for y in np.r_[628:660:4, 670:750:16, 750:764:2]]
    p += [(z, top(x, z)) for z in np.r_[671:690:3, 689.9]]
    p = np.array(sorted(p, key=lambda q: q[0]+q[1]))
    return np.r_[[(p[0, 0], LOW)], p[1:-1], [(HIGH, p[-1, 1])]]


def surface(atlas):
    xs = np.linspace(X0, X1, 43)
    rows = []
    for x, a, b, w0, c0, c1, w1, e, f in np.c_[xs, PchipInterpolator(SECTIONS[:, 0], SECTIONS[:, 1:])(xs)]:
        # colțul de jos se lărgește spre îmbinare: lângă 69 stă rezervorul de spălare, care îi urmează curba
        half = (640, a+(b-a)*46/(w0-594))
        foot = rounded_path([(594, LOW), (594, a), half], 9+20*ease(-1778, -1750, x), 9)
        wall = rounded_path([half, (w0, b), (w0+.02, c0), (w1, c1), (w1+.02, e), (HIGH, f)], 13, 9)
        rows.append(even(np.vstack([foot, wall[1:]]), 40, 70))
    g = np.array(rows)
    for _ in range(3):                                       # trecerile dintre secțiuni se netezesc; capetele rămân
        g[1:-1] = (g[:-2]+2*g[1:-1]+g[2:])/4
    goal = even(edge(atlas), 40, 70)
    g += ease(-1752, X1, xs)[:, None, None]*(goal-g[-1])
    return np.dstack([np.repeat(xs[:, None], g.shape[1], 1), g[:, :, 1], g[:, :, 0]])


def solid(p):
    """Foaia de grosime T: fața dinspre motor este cea dată, spatele merge spre roată."""
    n = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    n[:, :, 0] = 0                                           # marginile rămân în planurile x și în planul aripii
    n /= np.linalg.norm(n, axis=2)[:, :, None]
    n *= np.sign(n[0, 0, 2])
    back = p+n*T
    back[:, 0, 1], back[:, -1, 2] = LOW, HIGH
    a, b = p.shape[:2]
    v, k = np.vstack([p.reshape(-1, 3), back.reshape(-1, 3)]), np.arange(a*b).reshape(a, b)
    q = lambda i, j, l, m: np.vstack([np.c_[i.ravel(), j.ravel(), l.ravel()], np.c_[i.ravel(), l.ravel(), m.ravel()]])
    o = a*b
    f = [q(k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]), q(k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1])+o]
    ring = np.r_[k[:, 0], k[-1, 1:], k[-2::-1, -1], k[0, -2:0:-1]]
    nxt = np.roll(ring, -1)
    f.append(q(nxt, ring, ring+o, nxt+o))
    f = np.vstack(f)
    s = Manifold(Mesh(v.astype(np.float32), f.astype(np.uint32)))
    if s.volume() < 0:
        s = Manifold(Mesh(v.astype(np.float32), f[:, ::-1].astype(np.uint32)))
    assert s.volume() > 0, s.status()
    return s


def parts():
    return {}


def patch(atlas):
    s = solid(surface(atlas))
    for i, body in ((64, s), (69, s.mirror((0, 0, 1)))):
        own = atlas.parts(i)
        assert own[0]['material'] == PAINT and len(own) == 2
        own[0] = atlas.primitive(PAINT, *mesh(body, 35))
