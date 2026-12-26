"""Exteriorul mărunt: steaua de pe grilă, steaua de pe capac, soclul antenei cu tubul ei, oglinzile, gura de alimentare.

Surse: planșele 88/135:53, 75/030:53, 82/345, 72/150, 72/175 și 63/075; fotografiile unui 190 D 2.5 din 1986 (docs/SURSE.md).
Diametrul stelei de pe capac (99,8 mm) este cel din listările piesei A 201 758 00 58. Restul cotelor sunt estimate din fotografii.
"""
import numpy as np
from croi import turned
from kit import A, circle, cylinder, frame, loft, nut, pipe, unit
from manifold3d import Manifold
from skin import mirror
from tailor import clip, outside

CHROME, RUBBER, BLACK, STEEL, PLASTIC, GRAIN, RIM, GLASS, PAINT, ZINC, MACHINED, ENAMEL = 52, 14, 2, 3, 4, 125, 88, 126, 15, 233, 182, 242
FAR = np.inf
hull = Manifold.batch_hull


def prism(points):
    return Manifold.hull_points(np.asarray(points, float))


def star(c, n, up, r, wire, hub, both=False, tip=1.1):
    """Inel rotund și trei brațe cu muchie: `r` raza exterioară, `wire` raza sârmei inelului, `hub` jumătatea lățimii la mijloc."""
    c, n, up = A(*c), unit(n), unit(up)
    side = np.cross(up, n)
    q = np.linspace(0, 2*np.pi, 96, endpoint=False)
    o = circle(wire, 16)
    out = loft([c+(up*np.cos(t)+side*np.sin(t))*(r-wire+o[:, :1])+n*o[:, 1:] for t in q], closed=True)
    if out.volume() < 0:
        out = loft([(c+(up*np.cos(t)+side*np.sin(t))*(r-wire+o[:, :1])+n*o[:, 1:])[::-1] for t in q], closed=True)
    for t in np.radians((0, 120, 240)):
        d, e = up*np.cos(t)+side*np.sin(t), side*np.cos(t)-up*np.sin(t)
        far, wide = c+d*(r-wire*1.2), c+d*hub*.58
        back = -n*wire*.8
        ridge = n*hub*.5
        a = [wide+e*hub, wide-e*hub, c, far+e*tip, far-e*tip]
        solid = [*a, c+ridge, far+n*wire*.5]
        solid += [c-ridge, far-n*wire*.5] if both else [p+back for p in a]
        out += prism(solid)
    return out


# ---------------------------------------------------------------- 714, steaua de pe grilă
def hood():
    """Inelul are 74 mm: 178 px din cei 1720 ai grilei (717 mm) în fotografia frontală; talpa și tija ies din piesa demontată."""
    foot, lean = A(-2051, 807.4, 0), unit((.07, 1, 0))
    at = lambda h: foot+lean*h
    n, side = np.cross(A(0, 0, 1), lean), A(0, 0, 1)
    rest = unit((-.2, 1, 0))                                # talpa și domul stau pe panta ramei, tija rămâne dreaptă
    s = turned([(-3.2, 0), (-3.2, 18.4), (.9, 18.8), (1.6, 18.9), (2.5, 18.4), (2.2, 13), (1.9, 10.4), (3.8, 10.1), (5.6, 9), (6.9, 6.8), (7.3, 4.8), (7.3, 0)], foot, rest, 64)
    s += turned([(4, 0), (4, 5), (7.6, 4.9), (9.4, 4.4), (11.4, 3.5), (13.5, 2.9), (15.5, 2.6), (17.5, 2.6), (19.2, 3.2), (20.6, 4.4), (21.9, 5.8), (22.6, 5.8), (22.6, 0)], foot, lean, 48)
    c, r = at(21.4+37), 37                                  # inelul este o bandă teșită: 2,9 mm din față, 4 mm din lateral
    q = np.linspace(0, 2*np.pi, 120, endpoint=False)
    p = [(r-2.9, -1.1), (r-2.3, -2), (r-.7, -2), (r, -1), (r, 1), (r-.7, 2), (r-2.3, 2), (r-2.9, 1.1)]
    band = loft([np.array([c+(lean*np.cos(t)+side*np.sin(t))*a+n*b for a, b in p]) for t in q], closed=True)
    if band.volume() < 0:
        band = loft([np.array([c+(lean*np.cos(t)+side*np.sin(t))*a+n*b for a, b in p[::-1]]) for t in q], closed=True)
    return {CHROME: [s+band+arms(c, n, lean, r-2.2, 5.4)]}


def arms(c, n, up, r, hub):
    """Cele trei brațe cu muchie pe ambele fețe."""
    side, out = np.cross(up, n), Manifold()
    for t in np.radians((0, 120, 240)):
        d, e = up*np.cos(t)+side*np.sin(t), side*np.cos(t)-up*np.sin(t)
        wide, far = c+d*hub*.58, c+d*r
        out += prism([wide+e*hub, wide-e*hub, c, far+e*1.1, far-e*1.1, c+n*3.4, c-n*3.4, far+n*1.2, far-n*1.2])
    return out


# ---------------------------------------------------------------- 322, steaua de pe capac
def lid():
    up = unit((-34, 64, 0))
    n = A(up[1], -up[0], 0)
    c = A(2166.4, 841, 0)+up*49.9+n*4.6
    s = star(c, n, up, 49.9, 2.9, 7.4)
    for t in np.radians((60, 180, 300)):                    # știfturile din spate, în dopurile de plastic 75/030:56
        p = c+(up*np.cos(t)+A(0, 0, 1)*np.sin(t))*47
        s += cylinder(p-n*9, p, 1.7, n=16)
    return {CHROME: [s]}


# ---------------------------------------------------------------- 1185–1188, 12, antena
D = unit((67.2, 271.6, 0))                                  # axa tubului și a antenei
E0 = A(1700.2, 912, 668)                                    # unde iese din aripă
NS = unit((.165, 1, .535))                                  # normala aripii în locul acela


def on(s):
    return E0+D*s


def socket():
    solid = turned([(-16, 0), (-16, 13), (15, 12.6), (17.6, 12.2), (19, 10.6), (19, 0)], E0, D, 48)
    lip = turned([(-22, 0), (-22, 16), (22, 16), (22, 0)], E0, D, 48)
    u = unit(np.cross(NS, (0, 0, 1)))
    slab = lambda lo, hi: Manifold.cube([80, 80, hi-lo], True).translate([0, 0, (hi+lo)/2]).transform(frame(E0, u, np.cross(NS, u)))
    lip = lip ^ slab(-.4, 2.6)
    body = (solid ^ slab(-.4, 90))+lip
    bore = cylinder(on(-40), on(40), 8.4, n=32)
    top = nut(on(19), on(27), 17, 7.6)+cylinder(on(18.4), on(19.4), 11, n=40)-cylinder(on(10), on(18.6), 7.6, n=32)
    top += turned([(26, 0), (26, 6.4), (31, 6.2), (33.4, 4.6), (33.4, 0)], E0, D, 32)-cylinder(on(20), on(36), 3.5, n=24)
    under = turned([(-17, 8.6), (-17, 14), (-14.6, 14), (-14.6, 8.6)], E0, D, 40)+nut(on(-24), on(-17), 22, 8.6)
    return {RUBBER: [body-bore], CHROME: [top], STEEL: [under]}


def tube():
    s = turned([(-286, 0), (-286, 8.6), (-284, 9.6), (-54, 9.6), (-52, 8.2), (18, 8.2), (18, 4), (-280, 4), (-280, 0)], E0, D, 40)
    s += turned([(-101, 9), (-101, 11.6), (-88, 11.6), (-88, 9)], E0, D, 40)     # brida firului de masă
    a, b = A(1633, 641, 668), A(1645, 617, 668)                                 # racordul cablului spre radio
    return {BLACK: [s, cylinder(a+(b-a)*.3, b, 5, n=24)+cylinder(a+(b-a)*.62, b+(b-a)*.12, 6, n=24)]}


def bracket():
    c = on(-256)                                            # lângă capătul de jos al tubului
    w = 11.
    path = [(677.4, 0), (690, 0), (727, -9), (764, -9), (775.4, -2), (775.4, 16)]
    side = unit(np.cross(D, (0, 0, 1)))
    s = None
    for (z0, h0), (z1, h1) in zip(path, path[1:]):
        ends = [A(c[0], c[1]+h, z)+side*k*w*.8+A(0, e, 0) for z, h in ((z0, h0), (z1, h1)) for k in (-1, 1) for e in (-1.1, 1.1)]
        if z0 == z1:
            ends = [A(c[0], c[1]+h, z0+e)+side*k*w*.8 for h in (h0, h1) for k in (-1, 1) for e in (-1.1, 1.1)]
        q = prism(ends)
        s = q if s is None else s+q
    clamp = turned([(-263, 9.6), (-263, 11.2), (-249, 11.2), (-249, 9.6)], E0, D, 40)
    screw = nut(A(c[0], c[1]+7, 770), A(c[0], c[1]+7, 774.4), 10)+cylinder((c[0], c[1]+7, 769), (c[0], c[1]+7, 782), 2.6, n=16)
    p = A(c[0], c[1], 684.6)
    screw += nut(p-(0, 5.2, 0), p-(0, 1.2, 0), 8)+cylinder(p-(0, 5, 0), p+(0, 6, 0), 2, n=16)
    return {ZINC: [s], STEEL: [clamp, screw]}


def earth():
    a = on(-94)+A(0, 0, 11.4)
    wire = pipe([a, a+(-2, -4, 9), (1668, 806, 720), (1664, 792, 752), (1661, 783, 766)], 1.7, 12, radius=14)
    lug = lambda p: cylinder(A(*p)-(0, 0, 1), A(*p)+(0, 0, .6), 5.2, n=28)
    end = (1660, 776, 767.6)
    screw = nut(A(*end)-(0, 0, 4), A(*end)-(0, 0, .8), 8)+cylinder(A(*end)-(0, 0, 4), A(*end)+(0, 0, 9), 2.4, n=16)
    return {162: [wire], STEEL: [lug(end), screw, cylinder(a-(0, 0, 1.4), a+(0, 0, 2.6), 4.6, n=24)]}


# ---------------------------------------------------------------- 852–858, oglinzile
def smooth_poly(points, radii, n=9):
    """Poligon cu colțuri rotunjite, fiecare cu raza lui."""
    p = np.asarray(points, float)
    out = []
    for i, r in enumerate(radii):
        a, b, c = p[i-1], p[i], p[(i+1) % len(p)]
        u, v = (a-b)/np.linalg.norm(a-b), (c-b)/np.linalg.norm(c-b)
        half = np.arccos(np.clip(u@v, -1, 1))/2
        d = r/np.tan(half)
        m = b+unit(u+v)*r/np.sin(half)
        s, e = b+u*d-m, b+v*d-m
        t = np.arctan2(s[0]*e[1]-s[1]*e[0], s@e)
        for k in np.linspace(0, t, n):
            out.append(m+[s[0]*np.cos(k)-s[1]*np.sin(k), s[0]*np.sin(k)+s[1]*np.cos(k)])
    return np.array(out)


def outline(z0, z1, y0, y1, inner, top=0., bottom=0., out=0.):
    """Conturul carcasei văzut din față: sus lat, latura dinspre ușă înclinată, colțurile exterioare rotunjite."""
    w, h = z1-z0, y1-y0
    p = [(z0, y1-top), (z1-out, y1-.02*h-top), (z1-.075*w-out*.6, y0+bottom), (z0+inner*w, y0+.09*h+bottom)]
    return smooth_poly(p, (3.5, 17, 19, 3.5))


def housing(z0, z1, y0, y1, yaw):
    """Carcasă, ramă și geam. Adâncimea crește spre față; sticla stă la 4 mm sub buză."""
    q = np.radians(yaw)
    ref = A(-601, 0, (z0+z1)/2)

    def place(o, depth):                                    # planul sticlei, rotit spre șofer
        z = o[:, 0]-ref[2]
        return np.c_[ref[0]+z*np.tan(q)-depth*np.cos(q), o[:, 1], ref[2]+z+depth*np.sin(q)*.35]

    def body(rings):
        s = loft([place(o, d) for d, o in rings])
        return s if s.volume() > 0 else loft([place(o, d)[::-1] for d, o in rings])
    h = y1-y0
    full = lambda k=0.: outline(z0+k, z1-k, y0+k, y1-k, .17)
    steps = [(0, full(1.2)), (1.2, full()), (5.4, full()), (6.6, full(1.6)), (12, full(1.8))]
    for d, t in ((22, .12), (32, .42), (41, .78), (46, .95), (49, 1.)):
        steps.append((d, outline(z0+1.8+t*3, z1-1.8, y0+1.8, y1-1.8, .17, top=t*.2*h, bottom=t*.055*h, out=t*.085*(z1-z0))))
    shell = body(steps)-body([(-2, full(5)), (4.2, full(5)), (14, full(9)), (20, full(12))])
    ring = body([(1.6, full(4.4)), (6.4, full(4.4))])-body([(0, full(7.4)), (9, full(7.4))])
    glass = body([(3.4, full(6.6)), (5.6, full(6.6))])
    edge = place(outline(z0+1.6, z1, y0+1.8, y1-1.8, .17), 14)
    front = place(outline(z0+4.8, z1-1.8, y0+1.8, y1-1.8, .17, top=.2*h, bottom=.055*h), 47)
    inner = lambda r: r[np.argsort(r[:, 2]-(r[:, 1]-y1)*-.17*(z1-z0)/h)[:18]]
    return shell, ring, glass, np.vstack([inner(edge), inner(front)])


def base(join):
    """Piciorul triunghiular: vârf în față jos, muchie de la vârf la carcasă, fața de sus teșită."""
    return prism(np.vstack([TRI, TRI+(0, 1.4, 7), [(-616, 986, 776), (-616, 893, 776)], join]))


TRI = np.array([(-765, 891, 746), (-668, 988, 707.4), (-650, 996, 706), (-616, 1000, 708), (-616, 889.5, 744.5)], float)


def gasket():
    """Garnitura dintre picior și ușă, cu 2 mm mai lată decât piciorul, și cele două șuruburi ale lui."""
    c = TRI.mean(0)
    grow = TRI+[unit(p-c)*2.2 for p in TRI]
    s = prism(np.vstack([grow+(0, -.5, -2.6), grow+(0, .1, .4)]))
    bolts = [cylinder((-632, y, z-1), (-632, y, z+12), 3, n=16)+nut(A(-632, y, z+3), A(-632, y, z+8), 10) for y, z in ((912, 737), (968, 717))]
    return s, bolts


# ---------------------------------------------------------------- 424, 1003, 1004 și lăcașul din aripa 78
MID, C = A(1500, 848), A(1505, 848)             # mijlocul clapetei și axa gâtului, puțin mai în spate, lângă balama


def well():
    """Lăcașul gurii de alimentare: pereți rotunjiți, fund cu gulerul gâtului."""
    o = smooth_poly([(1553, 895), (1553, 801), (1447, 801), (1447, 895)], (20,)*4)
    z = lambda p: np.interp(p[:, 1], (798, 850, 900), (-787.4, -765.6, -741.3))+(p[:, 0]-1500)*np.where(p[:, 0] > 1500, .113, .075)
    ring = lambda k, w: np.c_[MID+(o-MID)*k, w]
    wide = MID+(o-MID)*1.055
    flat = lambda k, w: ring(k, np.full(len(o), w))
    out = [np.c_[wide, z(wide)+1.6], np.c_[wide, z(wide)+3], ring(1.004, z(o)+3.4), flat(1.004, -738.), flat(1.004, -712.)]
    inn = [ring(.99, z(o)-6), ring(.99, z(o)+3), flat(.99, -738.), flat(.99, -713.4)]
    a, b = loft(out), loft(inn)
    a = a if a.volume() > 0 else loft([r[::-1] for r in out])
    b = b if b.volume() > 0 else loft([r[::-1] for r in inn])
    return a-b-cylinder((*C, -760), (*C, -700), 36.9, n=64)


def neck():
    n = lambda pts: turned(pts, (*C, 0), (0, 0, -1), 72)
    funnel = n([(709, 25.6), (709, 36.6), (729, 36.6), (729.2, 37.8), (735, 38.6), (740.6, 37.4), (742, 35.4), (739.4, 33.4), (733.6, 31), (731, 28), (729, 25.6)])
    cap = n([(728, 0), (728, 25), (733, 27.4), (742, 27.6), (744.2, 26.4), (744.6, 24), (743.6, 22.8), (743.6, 0)])
    k = np.radians(20)
    d, e = A(np.sin(k), np.cos(k), 0), A(np.cos(k), -np.sin(k), 0)
    grip = hull([cylinder(A(*C, -743)+d*s*18-(0, 0, 0), A(*C, -752.4)+d*s*16.4, 4.6, 3.2, 28) for s in (-1, 1)])
    small = star(A(*C, -743.8)-e*13, (0, 0, -1), (0, 1, 0), 4.6, .45, .9)
    return {1003: {RUBBER: [funnel]}, 1004: {ZINC: [cap+grip+small], RUBBER: [n([(724, 20), (724, 26.6), (728.2, 26.6), (728.2, 20)])]}}


def springs():
    """Două arcuri de sârmă pe balama, tamponul de cauciuc și șuruburile plăcii."""
    out = []
    for y, s in ((866, 1), (830, -1)):
        q = [(1452, y, -742), (1455, y, -747), (1460, y-3*s, -748.6), (1463, y-9*s, -747), (1460, y-14*s, -744.6), (1455, y-14.6*s, -743), (1452, y-14.6*s, -740)]
        out.append(pipe(q, 1.05, 12, radius=3, step=1.2))
    buffer = turned([(0, 0), (0, 6), (4, 6), (6, 4.4), (12, 4), (14, 2.6), (14, 0)], (1545, 880, -714.6), (0, 0, -1), 28)
    buffer -= cylinder((1545, 880, -731), (1545, 880, -724), 1.6, n=16)
    screws = None
    for y in (838, 858):
        s = nut(A(1451.4, y, -733), A(1455, y, -733), 8)+cylinder((1450.4, y, -733), (1451.6, y, -733), 6, n=28)
        screws = s if screws is None else screws+s
    return {10: out, RUBBER: [buffer], STEEL: [screws]}


SIDES = {'st': (782, 931, 874, 984, 19.), 'dr': (783, 892, 898, 1024, 19.)}


def parts():
    out = {714: hood(), 322: lid(), 1185: socket(), 1186: tube(), 1187: bracket(), 1188: earth(), 424: springs(), **neck()}
    for (a, b, c), side, m in (((856, 857, 858), 'st', lambda s: s), ((852, 853, 854), 'dr', mirror)):
        shell, ring, glass, join = housing(*SIDES[side])
        out[a] = {GRAIN: [m(shell)], RIM: [m(ring)]}
        out[b] = {GLASS: [m(glass)]}
        rubber, bolts = gasket()
        out[c] = {GRAIN: [m(base(join)-shell.hull())], RUBBER: [m(rubber)], STEEL: [m(q) for q in bolts]}
    return out


def leftovers(atlas, i):
    """Resturile piciorului vechi al oglinzii, rămase în tabla ușii în afara planului pe care stă piciorul nou."""
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, uv = atlas.data_of(p)
        x, y, z = v[:, 0], v[:, 1], np.abs(v[:, 2])
        out = ((y > 893) & (x > -745) & (x < -585) & (z > 746-(y-891)*.4+3))[f].all(1)
        if out.any():
            used, g = np.unique(f[~out], return_inverse=True)
            pick = lambda a: None if a is None else a[used]
            atlas.parts(i)[k] = atlas.primitive(p['material'], v[used], n[used], g.reshape(-1, 3), pick(c), pick(uv))


def patch(atlas):
    for i in (1200, 1201):
        leftovers(atlas, i)
    import medalion
    from traversa import prim
    r = atlas.parts(709)                                    # medalionul V42: un disc satinat, un inel subțire și o stea mică
    old = [p for p in r if np.abs((v := atlas.data_of(p)[0])[:, 2]).max() < 20 and np.ptp(v[:, 1]) < 45 and v[:, 1].min() > 755]
    assert sorted(p['material'] for p in old) == [CHROME, 177], [p['material'] for p in old]
    for p in old:
        r.remove(p)
    r += [prim(atlas, m, q) for m, q in zip((CHROME, 177, ENAMEL), medalion.parts())]
    for p in [p for p in atlas.parts(12) if p['material'] == RUBBER]:
        atlas.parts(12).remove(p)                           # clopotul de cauciuc din V18
    skin = [p for p in atlas.parts(874) if p['material'] == PAINT][0]    # tabla din spate a capacului era trecută la panoul spate
    atlas.parts(324).append(outside(atlas, skin, (-FAR,)*3, (FAR, 789, FAR)))
    k = atlas.parts(874).index(skin)
    atlas.parts(874)[k] = outside(atlas, skin, (-FAR, 789, -FAR), (FAR,)*3)
    p = [p for p in atlas.parts(874) if p['material'] == 11][0]          # jumătatea de jos a stelei vechi
    atlas.parts(874)[atlas.parts(874).index(p)] = outside(atlas, p, (-FAR, 827, -60), (FAR, FAR, 60))
    for x0, x1, y0, y1 in ((1449, 1551, 822, 876), (1455, 1545, 812, 886), (1465, 1535, 805, 892)):
        clip(atlas, 78, (x0, y0, -FAR), (x1, y1, -700))
    atlas.parts(78).append(prim(atlas, PAINT, [well()]))
