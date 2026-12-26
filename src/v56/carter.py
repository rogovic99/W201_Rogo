"""Blocul, baia de ulei, șuruburile ei și bușonul de golire, după desenele manualului.

Până la V51 îmbinarea dintre bloc și baie stătea la 94 mm sub axul cotit. Trei desene arată 62 mm: elevația distribuției (05.10-330/1), secțiunea
motorului (01.10-040/1) și capacul din spate, prins cu două șuruburi venite din baie (01.1014-222/1). Baia trece și pe sub capacul distribuției:
peretele ei din față este în planul capacului (01.10-315/5, scara din cota H a senzorului de nivel).
"""
import numpy as np
from manifold3d import Manifold, Mesh
from kit import *
from kit import A
from base import module
from engine import body, engine
from desen import JOINT, tilted

OLD = 287.
RISE = JOINT-OLD
SEAL = .8                                                   # garnitura 47
TOP = JOINT-SEAL
FRONT = -1808.
STEP = -1741.                                               # aici baia coboară, imediat în spatele barei stabilizatoare
SENSOR = A(-1590, 255, 0)                                   # z vine din peretele băii
DRAIN = A(-1618, 158, 0)
C15, S15 = np.cos(np.radians(15)), np.sin(np.radians(15))


def ease_(a, b, x):
    return np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)


def level(h, z):
    """Înălțimea în reperul motorului a unui plan orizontal în mașină (fundul băii și sorbul sunt drepte în mașină, nu în motor)."""
    return 384+(h-384-z*S15)/C15


def block(v):
    """Talpa blocului urcă; mantaua de deasupra ei se scurtează până la axul cotit."""
    p = engine(v)
    p[:, 1] += RISE*(1-ease_(300, 384, p[:, 1]))
    return body(p)


def move(atlas, i, f, which=None):
    for j, p in enumerate(atlas.parts(i)):
        if which is None or j in which:
            v, n, t, color, uv = atlas.data_of(p)
            atlas.parts(i)[j] = atlas.primitive(p['material'], f(v), n, t, color, uv)


def wall(atlas, i, p, axis=2):
    """Cota cea mai din afară (z motor) a piesei pe dreapta prin (x, y) din reperul motorului."""
    best = -1e9
    for q in atlas.parts(i):
        v, _, f, *_ = atlas.data_of(q)
        t = engine(v)[f]
        a, b, c = t[:, 0, :2], t[:, 1, :2], t[:, 2, :2]
        d = np.cross(b-a, c-a)
        with np.errstate(all='ignore'):
            u = np.cross(p[:2]-a, c-a)/d
            w = np.cross(b-a, p[:2]-a)/d
        m = (np.abs(d) > 1e-9) & (u >= 0) & (w >= 0) & (u+w <= 1)
        if m.any():
            best = max(best, (t[m, 0, 2]+u[m]*(t[m, 1, 2]-t[m, 0, 2])+w[m]*(t[m, 2, 2]-t[m, 0, 2])).max())
    return best


def parts():
    import noduri
    return {noduri.ID['garnitura_baie']: gasket(), noduri.ID['lateral_baie']: side_part()}


def cut(atlas, i, j, gone):
    """Scoate triunghiurile pentru care `gone` (pe centrele lor, în reperul motorului) e adevărat."""
    p = atlas.parts(i)[j]
    v, n, f, color, uv = atlas.data_of(p)
    atlas.parts(i)[j] = atlas.primitive(p['material'], v, n, f[~gone(engine(v)[f].mean(1))], color, uv)


def sole(atlas, prim):
    """Talpa blocului dinspre dreapta mașinii era ruptă încă dinainte de V45; se reface după cea din stânga."""
    cut(atlas, 793, 1, lambda c: (c[:, 1] < 336) & (c[:, 2] < -97))
    x0, x1 = -1764.5, -1217
    s = hull([(x, y, z) for x in (x0, x1) for y, z in ((JOINT, -103), (JOINT, -120), (JOINT+2.5, -122.7), (JOINT+9.5, -122.7), (JOINT+12, -120), (JOINT+12, -103), (JOINT+19, -103))])
    for x in BOLTX:
        s -= cylinder((x, JOINT-2, -116), (x, JOINT+20, -116), 3.2, n=16)
    # Flancul strivit în V45 lângă suportul alternatorului devine un perete drept, cu pragul de la care începe suportul.
    cut(atlas, 793, 1, lambda c: (c[:, 0] < -1628) & (c[:, 2] < -86) & (c[:, 1] > 333) & (c[:, 1] < 468))
    side = lambda xa, xb, za, zb: hull([(x, y, z) for x, z0 in ((xa, za), (xb, zb)) for y, z in ((331, z0), (464, z0), (494, min(z0+13, -91)), (494, -84), (331, -84))])
    s += side(-1764.5, -1650, -104.6, -104.6)+side(-1650.1, -1642, -104.6, -113.8)+side(-1642.1, -1622, -113.8, -113.8)
    atlas.parts(793).append(prim(atlas.parts(793)[1]['material'], tilted(s)))


BOLTX = (-1709.5, -1637, -1572.5, -1516, -1460, -1403.5, -1347, -1290.5, -1234)


def ring(x0, x1, z0, z1, y, r=20., n=7):
    """Punctele unui dreptunghi (x, z) cu colțurile rotunjite; y e număr sau funcție de z."""
    out = []
    for cx, cz, a in ((x1-r, z1-r, 0), (x0+r, z1-r, 90), (x0+r, z0+r, 180), (x1-r, z0+r, 270)):
        for t in np.radians(np.linspace(a, a+90, n)):
            z = cz+r*np.sin(t)
            out.append((cx+r*np.cos(t), y(z) if callable(y) else y, z))
    return out


def tub(d, top):
    """Volumul băii, retras cu d față de peretele din afară: treapta de peste bară, cuva adâncă și partea joasă de sub paliere."""
    L = lambda h: lambda z: level(h+d, z)
    r, e = (12, 1.5) if d else (20, 0)                      # în interior, colțul mai strâns și fundul mai subțire lasă loc lanțului pompei
    nose = hull(ring(FRONT+d, -1690, -112+d, 112-d, top, r)+ring(FRONT+d, -1690, -108+d, 108-d, L(240-e), r)+ring(FRONT+(0 if d else 1.5)+d, -1690, -102+d, 104-d, L(229-e), 14 if not d else 10))
    deep = hull(ring(STEP+d, -1513-d, -112+d, 112-d, 300)+ring(STEP+d, -1527-d, -105+d, 105-d, L(222))+ring(STEP+3+d, -1552-d, -97+d, 100-d, L(174))+ring(STEP+13+d, -1562-d, -86+d, 90-d, L(163), 16))           # peretele din spate lasă 4 mm până la traversa punții
    rear = hull(ring(-1640, -1212 if d else -1217, -112+d, 112-d, top)+ring(-1640, -1212 if d else -1217, -106+d, 106-d, 272+d)+ring(-1640, -1212 if d else -1217, -97+d, 97-d, 262+d, 16))
    if d:
        rear = rear ^ hull(ring(-1700, -1224, -200, 200, 200, 5)+ring(-1700, -1224, -200, 200, 400, 5))
    return nose+deep+rear+hull(ring(STEP+d, -1513-d, -112+d, 112-d, 299)+ring(STEP+d, -1513-d, -112+d, 112-d, top))


HATCH = (-1732., -1562.)                                    # deschiderea din dreapta, închisă de piesa laterală 11
HOLES = [(-1728, 283), (-1688, 290), (-1647, 290), (-1606, 290), (-1566, 283), (-1566, 222), (-1620, 208), (-1674, 208), (-1728, 222)]


def frame(d, z0, z1):
    """Conturul (x, y) al ramei laterale, cu colțurile de jos teșite ca în planșă."""
    x0, x1 = HATCH
    q = [(x0-9+d, 296-d), (x1+9-d, 296-d), (x1+9-d, 218+d*.6), (x1-14-d*.5, 199+d), (x0+14+d*.5, 199+d), (x0-9+d, 218+d*.6)]
    return hull([(x, y, z) for x, y in q for z in (z0, z1)])


def new_pan():
    """Baia 602 014 21 02: pereți drepți cu nervuri verticale, bordură subțire, rama piesei laterale."""
    shell = tub(0, TOP-1)
    wall_ = [shell]
    for x in np.arange(-1716, -1235, 27.):                  # nervurile verticale de pe laturi
        for g in (-1, 1):
            if abs(x-SENSOR[0]) < 44 and g > 0 or HATCH[0]-14 < x < HATCH[1]+14 and g < 0:
                continue
            foot = level(236, g*105) if x < STEP+8 else 176 if x < -1556 else 268
            ys = [TOP-9, *([222] if foot < 200 else []), foot]
            half = lambda y: np.interp(y, [174, 222, 300], [98.5, 105.4, 112]) if STEP+8 <= x < -1556 else np.interp(y, [240, 300], [108, 112]) if x < STEP+8 else np.interp(y, [272, 320], [106, 112])
            for y0, y1 in zip(ys, ys[1:]):
                wall_.append(hull([(x+u, y, g*(half(y)+w)) for y in (y0, y1) for u, w in ((-6, -3), (6, -3), (-2.2, 3.2), (2.2, 3.2))]))
    for z in np.arange(-84, 100, 24.):                      # și cele din față
        wall_.append(hull([(FRONT+4, y, z+w) for y in (TOP-14, level(238, z)) for w in (-4, 4)]+[(FRONT-1.8, y, z+w) for y in (TOP-18, level(243, z)) for w in (-1.8, 1.8)]))
    s = union(wall_)
    s += hull(ring(-1810.5, -1212, -123.5, 123.5, TOP-1, 26)+ring(-1810.5, -1212, -123.5, 123.5, TOP-8, 26)+ring(-1809.5, -1213, -122.5, 122.5, TOP-9, 25))
    s += hull(ring(-1809.5, -1213, -122.5, 122.5, TOP, 25)+ring(-1810.5, -1212, -123.5, 123.5, TOP-1, 26))
    s += frame(0, -121, -90)
    for x, z in PANBOLTS:                                   # urechile șuruburilor, îngroșate sub bordură
        s += cylinder((x, TOP-13, z), (x, TOP-8, z), 7.2, n=24)
    s -= tub(4, TOP+5)
    s -= frame(13, -130, -60)
    for x, y in HOLES:
        s += cylinder((x, y, -121), (x, y, -104), 6.4, n=20)
        s -= cylinder((x, y, -122), (x, y, -108), 2.5, n=14)
    for x, z in PANBOLTS:
        s -= cylinder((x, TOP-20, z), (x, TOP+2, z), 3.3, n=16)
    return s


PANBOLTS = [(x, g*116) for x in (-1781.5, -1744, -1709.5, -1673, -1637, -1572.5, -1516, -1460, -1403.5, -1347, -1290.5, -1234) for g in (-1, 1)]


def gasket():
    s = hull([(x, y, z) for x, _, z in ring(-1810.5, -1212, -123.5, 123.5, 0, 26) for y in (TOP, JOINT)])
    s -= hull([(x, y, z) for x, _, z in ring(-1803.5, -1224, -107, 107, 0, 16) for y in (TOP-1, JOINT+1)])
    for x, z in PANBOLTS:
        s -= cylinder((x, TOP-2, z), (x, JOINT+2, z), 3.4, n=16)
    return {111: [tilted(s)]}


def pan_bolts():
    """Șuruburi M6 × 22 cu cap cilindric și locaș hexagonal (N000912006022), cu șaibă grower."""
    screws, rings = [], []
    for x, z in PANBOLTS:
        screws.append(cylinder((x, TOP-20.6, z), (x, TOP-14.6, z), 5, n=24)-cylinder((x, TOP-22, z), (x, TOP-17.6, z), 2.9, n=6)+cylinder((x, TOP-15, z), (x, TOP+7, z), 2.95, n=16))
        rings.append(cylinder((x, TOP-14.6, z), (x, TOP-13, z), 5.3, n=24)-cylinder((x, TOP-16, z), (x, TOP-12, z), 3.1, n=16))
    return [tilted(s) for s in screws], [tilted(s) for s in rings]


def side_part():
    """Piesa laterală 11 cu garnitura 17 și nouă șuruburi M6 × 20: cutie cu umeri tăiați și caneluri în dreptul șuruburilor."""
    x0, x1 = HATCH
    outer = lambda d: hull([(x, y, z) for x, y, z in (
        (x0-1+d, 288-d, -126), (x1+1-d, 288-d, -126), (x1+1-d, 222+d, -126), (x1-16-d, 207+d, -126), (x0+16+d, 207+d, -126), (x0-1+d, 222+d, -126),
        (x0+14+d, 281-d, -158+d), (x1-10-d, 281-d, -158+d), (x1-10-d, 240+d, -158+d), (x1-24-d, 222+d, -150+d), (x0+30+d, 222+d, -150+d), (x0+14+d, 240+d, -158+d))])
    s = outer(0)+frame(0, -129, -122.2)
    for x, y in HOLES:                                      # canelurile care lasă loc capetelor
        way = np.array([0, 1. if y > 250 else -1.]) if abs(x+1647) < 60 else np.array([np.sign(x+1647), 0])
        s -= hull([(x+w[0]+way[0]*g, y+w[1]+way[1]*g, z) for w in (7.6*np.array([np.cos(t), np.sin(t)]) for t in np.linspace(0, 2*np.pi, 20, endpoint=False)) for g in (0, 20) for z in (-129, -200)])
    s -= (outer(4)+frame(13, -131, -110)) ^ hull([(x, y, z) for x in (-1800, -1500) for y in (100, 400) for z in (-200, -100)])
    bosses = [cylinder((x, y, -129), (x, y, -122.2), 7, n=24) for x, y in HOLES]
    s += union(bosses)
    seal = frame(0, -122.2, -121)-frame(13, -123, -120)+union([cylinder((x, y, -122.2), (x, y, -121), 7, n=24) for x, y in HOLES])
    screws, rings = [], []
    for x, y in HOLES:
        s -= cylinder((x, y, -140), (x, y, -100), 3.3, n=16)
        seal -= cylinder((x, y, -140), (x, y, -100), 3.3, n=16)
        rings.append(tilted(cylinder((x, y, -130.6), (x, y, -129), 5.6, n=24)-cylinder((x, y, -132), (x, y, -128), 3.1, n=16)))
        screws.append(tilted(nut((x, y, -134.6), (x, y, -130.6), 10)+cylinder((x, y, -131), (x, y, -111), 2.4, n=16)))
    return {0: [tilted(s)], 111: [tilted(seal)], 3: screws, 183: rings}


def plug(z):
    """Bușonul M14 × 1,5 × 22, orizontal în mașină, în bosajul din colțul de jos (01.10-315/2)."""
    c = DRAIN+[0, 0, z]
    out = A(0, S15, C15)
    boss = cylinder(c-out*18, c+out*4, 13.5, n=40)
    screw = cylinder(c-out*17, c+out*5.5, 6.9, n=28)+cylinder(c+out*5.7, c+out*7.5, 11.5, n=36)+nut(c+out*7.5, c+out*15.5, 19)
    washer = cylinder(c+out*4, c+out*5.7, 11, n=36)-cylinder(c, c+out*6.5, 7, n=28)
    return boss, cylinder(c-out*30, c+out*9, 7, n=28), {3: [tilted(screw)], 5: [tilted(washer)]}


def seat(z):
    """Bosajul senzorului de nivel: ghiveci oval cu două urechi filetate."""
    c = SENSOR+[0, 0, z]
    out = A(0, 0, 1)
    s = Manifold.batch_hull([cylinder(c-out*7, c+out*3, 26.5, n=56), *[cylinder(c-out*7+[g*32, 0, 0], c+out*3+[g*32, 0, 0], 8, n=28) for g in (-1, 1)]])
    return s, cylinder(c-out*30, c+out*9, 20.6, n=56)


def patch(atlas):
    from forms import mesh
    flansa = module('bloc', 'v48', 'bloc_v48')
    prim = lambda m, s: atlas.primitive(m, *mesh(s, 34))
    bell = {793: atlas.parts(793)[-1]['material'], 794: atlas.parts(794)[-1]['material']}
    del atlas.parts(793)[-1], atlas.parts(794)[-1]          # clopotul din V48, tăiat la linia veche
    move(atlas, 793, block)
    sole(atlas, prim)
    b = flansa.lean(flansa.bowl())
    level_ = JOINT-384
    atlas.parts(793).append(prim(bell[793], b-flansa.slab(-400, level_)))
    s = new_pan()
    zs, zd = side_z(s, SENSOR), side_z(s, DRAIN)
    boss, bore, screw = plug(zd)
    cup, hole = seat(zs)
    SENSOR[2] = zs
    s = s+((boss+cup)-tub(4, TOP+5))-bore-hole
    atlas.parts(794)[:] = [prim(bell[794], tilted(s)), prim(bell[794], b ^ flansa.slab(-400, level_-SEAL))]
    atlas.parts(795)[:] = [prim(m, q) for m, g in screw.items() for q in g]
    seats(atlas)
    mounts(atlas)
    screws, rings = pan_bolts()
    from forms import merge
    atlas.parts(1271)[:] = [atlas.primitive(3, *merge(*[mesh(q, 34) for q in screws])), atlas.primitive(183, *merge(*[mesh(q, 34) for q in rings]))]
    move(atlas, 473, lambda v: v-np.c_[17*(1-ease_(150, 290, np.abs(v[:, 2])))*(v[:, 0] < -1700)*ease_(620, 420, v[:, 1]), np.zeros((len(v), 2))])
    print('baie: senzor z', round(zs, 1), 'bușon z', round(zd, 1), 'volum', round(s.volume()/1e3), 'cm³', len(s.decompose()))


def seats(atlas):
    """Locașul semiinelelor axiale la palierul 3 și brațele suporților de motor, scurtate până la talpa blocului."""
    for i in (793, 1239, 1240):
        for j in range(len(atlas.parts(i))):
            p = atlas.parts(i)[j]
            v, n, f, color, uv = atlas.data_of(p)
            w = engine(v)
            r = np.hypot(w[:, 1]-384, w[:, 2])
            m = (r < 41.6) & (np.abs(w[:, 0]+1536.5) < 14)
            if m.any():
                w[m, 0] = np.clip(w[m, 0], -1545.6, -1527.4)
                atlas.parts(i)[j] = atlas.primitive(p['material'], body(w), n, f, color, uv)


def mounts(atlas):
    """Brațele suporților de motor (1116) se scurtează deasupra tălpii blocului, unde treceau prin ea."""
    from forms import mesh
    p = atlas.parts(1116)[0]
    v, n, f, color, uv = atlas.data_of(p)
    u, back = np.unique(v.round(2), axis=0, return_inverse=True)
    g = back.ravel()[f]
    g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    s = Manifold(Mesh(u.astype('f4'), g.astype('u4')))-tilted(Manifold.cube([140, 45, 252]).translate([-1546, 286, -126]))
    atlas.parts(1116)[0] = atlas.primitive(p['material'], *mesh(s, 34))


def side_z(s, p):
    """z-ul peretelui din stânga (fața din afară) în dreptul punctului p."""
    probe = cylinder((p[0], p[1], 40), (p[0], p[1], 160), .6, n=8) ^ s
    return float(probe.bounding_box()[5])
