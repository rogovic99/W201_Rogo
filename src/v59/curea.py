"""Cureaua Poly-V 808, brațul întinzător cu rola 809, amortizorul 1343 și arcul 1344.

Traseul: manualul 602, 13.10-342/5 (P13-2075, 2076, 2077) și 13.10-342/6, configurația B (P13-0012-13), la fel ca AR13.22-P-3902-02HW. De la
alternator cureaua trece pe sub fulia pompei de apă, tot cu nervurile, apoi cu spatele peste rolă. În V45 trecea cu spatele pe deasupra fuliei și se
încrucișa cu ea însăși.
Brațul: secțiunea P13-0059-15 (13.10-343/6), la scara rolei reale de 80 × 25 mm: 49 mm de la articulație la rolă și 61 mm de la articulație la furca
amortizorului. Forma: fotografiile brațului 601 200 17 73 (febi 05072, Vaico V30-0351, Maxgear 54-0473). Unghiurile: P13-0060-35 și P13-2075-13.
De la capacul distribuției la mijlocul curelei sunt 31 mm în model și circa 74 mm în secțiune, deci brațul este mai subțire decât cel real.
Pe pozițiile fuliilor din V45 cureaua are 1.934 mm, față de 2.030 mm în catalog.
"""
import numpy as np
from base import module
from kit import cylinder, hull, nut, pipe, turned as solid

drive = module('drive', 'v45', 'drive_curea')
drive.ROUTE[:] = [('servo', 1), ('water', 1), ('alternator', 1), ('water', 1), ('idler', -1), ('crank', 1)]

RUBBER, BLACK, STEEL, ZINC, CAST = 14, 2, 3, 183, 232
IDLER = np.array([498.6, 66.3])                              # (y, z), în reperul mașinii, ca în engine.MOUNTED
PIVOT = IDLER+[40.6, -27.8]                                  # capacul 355 din P13-2075, la 49 mm de rolă
FORK = PIVOT+61*np.array([np.sin(np.radians(139)), np.cos(np.radians(139))])
PIN = PIVOT+50*np.array([np.sin(np.radians(-12)), np.cos(np.radians(-12))])     # știftul arcului
EYE = np.array([744.2, 26.6])                                # prezonul 372, citit în V45 din fotografiile mașinii
BOLT, HOOK = np.array([761.5, 44.8]), np.array([748., 71.])  # șurubul 375 în urechea chiulasei și cârligul de sus al arcului
VACUUM = np.array([551., 101.])                              # flanșa pompei de vacuum 967, în modelul din V56
OLD = np.array([472.2, 2.3])                                 # scaunul vechi al brațului pe capac
FACE = drive.FACE


def P(x, q):
    return np.array([x, q[0], q[1]])


def turned(profile, c, a, n):
    """Corp de rotație; `kit.turned` umple profilul până la ax, deci inelele primesc aici gaura lor."""
    s, r = solid(profile, c, a, n), min(q[1] for q in profile)
    if r < 2:
        return s
    a = np.asarray(a, float)
    x = [q[0] for q in profile]
    return s-cylinder(c+a*(min(x)-1), c+a*(max(x)+1), r, n=n)


def disc(q, r, x0, x1, n=40):
    return cylinder(P(x0, q), P(x1, q), r, n=n)


def belt():
    p, n, length = drive.belt_path()
    assert 1930 < length < 1940, length
    path = drive.belt_path
    drive.belt_path = lambda: (p, n, 2030.)                  # verificarea din V45 ține de traseul vechi
    try:
        return drive.tilted(drive.belt())
    finally:
        drive.belt_path = path


def pulley():
    c = P(FACE, IDLER)
    a = (1, 0, 0)
    rim = turned([(-12.5, 36.6), (-12.5, 39.8), (-11.7, 40.6), (11.7, 40.6), (12.5, 39.8), (12.5, 36.6)], c, a, 96)
    web = turned([(-1.6, 21.5), (-1.6, 37), (1.6, 37), (1.6, 21.5)], c, a, 72)+turned([(-11.6, 18.6), (-11.6, 22.4), (11.6, 22.4), (11.6, 18.6)], c, a, 72)
    for t in np.arange(16)*np.pi/8:                          # cele 16 spițe din P13-2075
        d = np.array([0, np.sin(t), np.cos(t)])
        s = np.cross(a, d)
        web += hull([c+(x, 0, 0)+d*r+s*w for x in (-10.4, 10.4) for r in (21.6, 37.2) for w in (-.9, .9)])
    bearing = turned([(-12.2, 6), (-12.2, 12), (12.4, 12), (12.4, 6)], c, a, 56)+turned([(-11.4, 14.2), (-11.4, 18.8), (11.4, 18.8), (11.4, 14.2)], c, a, 56)
    seal = turned([(-10.8, 11.8), (-10.8, 14.4), (10.8, 14.4), (10.8, 11.8)], c, a, 56)
    cap = turned([(-14.6, 0), (-14.6, 15), (-13.6, 18.4), (-12.6, 19.6), (-11.5, 19.6), (-11.5, 0)], c, a, 56)
    return rim+web, bearing, seal, cap


def arm():
    """Corpul turnat, văzut din față: furca spre pompa de apă, articulația, apoi rola și știftul arcului."""
    x0, x1 = -1824.7, -1810.5
    u = (FORK-PIVOT)/61
    body = disc(PIVOT, 25.5, x0, -1812.6, 72)
    low = hull([P(x, q) for x in (x0+.4, x1-2.3) for q in _ring(IDLER, 9.5)+_ring(PIVOT, 14)])
    low += hull([P(x, q) for x in (-1822.3, -1820.2) for q in _ring(PIN, 7)+_ring(PIVOT, 18)+_ring(IDLER, 9)])
    fork = hull([P(x, q) for x in (x0, x1) for q in _ring(FORK, 9)+_ring(PIVOT+u*6, 19)])
    fork -= hull([P(x, q) for x in (-1822.1, -1813.1) for q in _ring(FORK+u*20, 15)+_ring(FORK-u*13, 9)])     # locul ochiului
    fork -= hull([P(x, q) for x in (-1826, -1821.6) for q in _ring(PIVOT+u*31, 3.4)+_ring(PIVOT+u*37, 2.4)])   # buzunarul dintre nervuri
    s = body+low+fork
    s -= disc(PIVOT, 20.5, -1830, -1822.6, 56)+disc(PIVOT, 10.2, -1830, -1800, 40)
    s -= disc(VACUUM, 44, -1820.1, -1800, 72)+disc((540, 62), 11, -1820.6, -1800)   # flanșa pompei de vacuum stă în spatele brațului
    return s-disc(PIN, 2.6, -1830, -1800, 24)


def _ring(q, r, n=28):
    t = np.arange(n)*2*np.pi/n
    return [tuple(np.asarray(q)+r*np.array([np.sin(k), np.cos(k)])) for k in t]


def tensioner():
    rim, bearing, seal, cap = pulley()
    bush = disc(PIVOT, 10, -1823.6, -1808, 40)-disc(PIVOT, 5, -1830, -1819, 24)
    ring = disc(PIVOT, 20.3, -1822.5, -1820.6, 56)-disc(PIVOT, 10.4, -1830, -1800, 40)
    lid = turned([(-1.7, 0), (-1.7, 17), (-.9, 20), (.6, 20), (.6, 0)], P(-1823.4, PIVOT), (1, 0, 0), 56)
    bolts = disc(IDLER, 5.8, -1850, -1811, 28)+disc(PIN, 2.5, -1825.1, -1820.2, 24)
    bolts += nut(P(-1824.7, FORK), P(-1829.3, FORK), 13, 1)+disc(FORK, 3.9, -1826, -1810.3, 24)
    return {CAST: [arm()], BLACK: [rim, cap, lid], STEEL: [bearing, bush, ring, bolts], RUBBER: [seal]}


def damper():
    """Amortizorul 370: ochi cu bucșă, tijă jos și cilindru sus, circa 170 mm între ochi (155 mm citit din desen)."""
    a, b = P(-1817.6, FORK), P(-1816.2, EYE)
    d = (b-a)/np.linalg.norm(b-a)
    eye = lambda c, w, h: turned([(-w, 9.4), (-w, 11.6), (w, 11.6), (w, 9.4)], c, (1, 0, 0), 48)-cylinder(c-(20, 0, 0), c+(20, 0, 0), h, n=24)
    rubber = lambda c, w, h: turned([(-w, h), (-w, 9.6), (w, 9.6), (w, h)], c, (1, 0, 0), 40)
    top = b-d*10.5
    tube = turned([(48, .5), (48, 7), (50, 8.4), (140, 8.4), (142, 7), (142, .5)], a, d, 48)
    neck = cylinder(a+d*140, top, 4.5, n=28)
    rod = cylinder(a+d*10.6, a+d*50, 3.6, n=28)
    return {BLACK: [eye(a, 3.8, 5), eye(b, 3.4, 9.3), tube, neck], STEEL: [rod], RUBBER: [rubber(a, 4.1, 4.1), rubber(b, 3.4, 8.2)]}


def spring():
    """Arcul 376 cu cârlige lungi și manșon, plus pârghia 374 cu șurubul 375 și piulița 378."""
    a, b = P(-1820.7, PIN), P(-1818.1, HOOK)
    d = (b-a)/np.linalg.norm(b-a)
    far = np.linalg.norm(b-a)
    s = np.cross(d, (1, 0, 0))
    q = lambda t, w=0, x=0: a+d*t+s*w+np.array([x, 0, 0])
    curl = lambda c, way, side: [c+way*-4.3*np.cos(t)+s*side*4.3*np.sin(t) for t in np.linspace(-1.9, 1.7, 14)]
    low = [q(80), q(72, 0, -.8), q(62, 0, -1.7), q(50, 0, -1.9), q(28, -1.5, -2.1), q(9, -4, -2.9)]+curl(a-(2.9, 0, 0), d*-1, -1)[::-1]
    high = [q(far-60), q(far-40), q(far-20, 1.5), q(far-9, 4)]+curl(b, d, 1)[::-1]
    sleeve = turned([(74, 1.3), (74, 5), (77, 6.2), (far-59, 6.2), (far-56, 5), (far-56, 1.3)], a, d, 40)
    cheeks = None
    for x in (-1823.2, -1791.):
        c = hull([P(k, e) for k in (x, x+2.4) for e in _ring(BOLT, 8.6)+_ring(HOOK, 7)])
        cheeks = c if cheeks is None else cheeks+c
    cheeks += hull([P(x, e+np.array([k, 0])) for x in (-1823.2, -1788.6) for e in (BOLT*.55+HOOK*.45+[7.4, 0], HOOK+[7, 0]) for k in (0, 2)])
    pin = disc(HOOK, 2.6, -1823.6, -1788.4, 24)
    bolt = disc(BOLT, 4.9, -1830, -1786.5, 28)+nut(P(-1823.2, BOLT), P(-1829.4, BOLT), 15, 1)
    return {STEEL: [pipe(low, 1.4, 12), pipe(high, 1.4, 12)], BLACK: [sleeve], ZINC: [cheeks, pin, bolt]}


def seat():
    """Scaunul brațului pe capacul 801, la noua articulație."""
    return cylinder(P(-1812.4, PIVOT), P(-1806, PIVOT), 15, 17, 40)


def flat(p):
    """Scaunul vechi este turtit până la 0,1 mm, nu de tot, ca normalele să rămână valide."""
    r = np.hypot(p[:, 1]-OLD[0], p[:, 2]-OLD[1])
    k = (r < 18.5) & (p[:, 0] < -1807.2)
    return np.c_[np.where(k, -1807+(p[:, 0]+1807)*.02, p[:, 0]), p[:, 1:]]


def forward(p):
    """Suportul 373, piulița și ochiul de sârmă vin cu 4,6 mm în față: adâncimea lor era triangulată, iar ochiul amortizorului stă în spatele lor."""
    x = p[:, 0]
    return np.c_[np.where(x < -1819.45, -1824+(x+1819.4)*.7, np.where(x < -1810, x-4.6, x)), p[:, 1:]]


def low_head(p):
    """967: capul șurubului de lângă articulație este mai scund, ca să treacă pe sub braț."""
    k = (p[:, 0] < -1817) & (np.hypot(p[:, 1]-539.3, p[:, 2]-59.6) < 7.5)
    return np.c_[np.where(k, -1817+(p[:, 0]+1817)*.42, p[:, 0]), p[:, 1:]]


def parts():
    return {808: {RUBBER: [belt()]}, 809: tensioner(), 1343: damper(), 1344: spring()}


def patch(atlas):
    from croi import warp
    from traversa import prim
    for k in range(len(atlas.parts(967))):
        q = atlas.data_of(atlas.parts(967)[k])[0]
        if np.abs(low_head(q)-q).max() > 1e-3:
            warp(atlas, 967, low_head, only=(k,))
    warp(atlas, 801, forward, only=(0, 1, 2))
    warp(atlas, 801, flat, only=(3,))
    atlas.parts(801).append(prim(atlas, CAST, [seat()]))
