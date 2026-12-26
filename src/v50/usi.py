"""Ușile sub linia geamului (punctele 34 și 35 din GRESELI.md): geamul, șina lui, tabla interioară și panoul.

Până la V49 geamul se oprea exact la chedere, așa că macaraua îl ajungea trecând deasupra lor: se vedea prin geam. Planșele EPC 72/060 și
73/060 arată geamul coborât în ușă, cu o clemă pe marginea de jos și două șine sub ea (față), respectiv o clemă cu un suport (spate).
Marginea de jos este citită din planșe și din poziția brațelor macaralei; adâncimea, 45–125 mm în față și 72 mm în spate, este estimată.
Geamul coborât trece prin locul tablei interioare din V46, deci tabla urcă acum pe partea lui dinspre habitaclu, până la chedere.
Panoul: fotografiile 0019, 0026 și 0027 ale unui 190 D din 1992 (Anglia Car Auctions) arată umărul urcat până la geam, paralel cu linia
lui, iar rama mânerului lipită de stofă. În V35 umărul era orizontal, la 25–70 mm sub geam: rămâneau goale tabla și locașul mânerului de afară.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d, map_coordinates, spline_filter
from scipy.sparse import coo_matrix, diags, vstack
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from manifold3d import Manifold, Mesh
from base import module
from shop import *
import clear
import doors

trim = module('trim', 'v46', 'trim_v50')                  # copie proprie: contururile și cota tablei se schimbă numai aici
regulator = module('regulator', 'v46', 'regulator_v50')

START, BUTTON = 822., {True: (110., 734.), False: (371., 733.)}          # de unde se schimbă panoul; locul butonului de blocare
GLASS = {True: 700, False: 706}
SEALS = {True: 701, False: 707}
SKIN = {True: 1201, False: 1203}
RIGHT = {700: 697, 706: 703, 701: 698, 707: 704, 1201: 1200, 1203: 1202, 881: 875, 885: 879, 893: 887, 896: 890, 256: 250, 266: 261, 753: 747, 766: 760}

# Marginea de jos a geamului vizibil, din nodurile 700 și 706: x, y, z.
EDGE = {True: [(-731, 884.4, 731.8), (-623, 887.1, 731.1), (-535, 890.1, 730.3), (-420, 893.9, 729.3), (-280, 898.1, 728.1), (-134.5, 902.2, 726.7), (-6, 905.8, 724.9), (84, 908.2, 723.5), (127, 910, 722.6)],
        False: [(275.8, 913.7, 721.3), (406.9, 917.4, 720.3), (532, 921, 719), (677.6, 925.2, 717), (827.5, 929.7, 714), (963.3, 933.8, 710.3), (1057, 936.9, 707.3), (1093, 938.4, 705.8)]}
EDGE = {k: np.array(v, float) for k, v in EDGE.items()}
THICK = 4.                                                 # geamul lateral
SLOPE, ROUND = .37, .0002                                  # panta și curbura geamului la chedere, măsurate pe partea vizibilă


def line(x, front, k):
    """Marginea vizibilă, prelungită drept la capete."""
    e = EDGE[front]
    x = np.asarray(x, float)
    y = np.interp(x, e[:, 0], e[:, k])
    for a, b, m in ((0, 1, x < e[0, 0]), (-1, -2, x > e[-1, 0])):
        y = np.where(m, e[a, k]+(x-e[a, 0])*(e[a, k]-e[b, k])/(e[a, 0]-e[b, 0]), y)
    return y


def belt(x, front):
    return line(x, front, 1)


def glass(x, y, front):
    """Fața dinspre stradă a geamului."""
    d = belt(x, front)-y
    return line(x, front, 2)+SLOPE*d-ROUND*np.clip(d, 0, None)**2


def low(x, front):
    """Marginea de jos a geamului."""
    x = np.asarray(x, float)
    return 815-.06*(x+347) if front else belt(x, False)-72


def lane(x, y, front):
    """Fața dinspre habitaclu a tablei interioare: la 5 mm de geam, ca să poată coborî."""
    return glass(x, y, front)-THICK-5-1.2


def flip_put(atlas, i, front_groups):
    for j, g in ((i, front_groups), (RIGHT[i], flipped(front_groups))):
        atlas.parts(j).extend(atlas.primitive(m, *merge(*[mesh(s, 34) for s in items])) for m, items in g.items())


# ---------------------------------------------------------------- geamul

def pane(front):
    """Partea din ușă a geamului: aceeași curbură, 4 mm grosime, colțurile de jos rotunjite."""
    x0, x1 = (-729., 123.4) if front else (276.4, 763.)
    top = lambda x: belt(x, front)-.2
    side = lambda y: x1-.203*np.clip(910-y, 0, None) if front else np.full_like(y, x1)
    n, m = 70, 14
    u, v = np.linspace(0, 1, n), np.linspace(0, 1, m)
    U, V = np.meshgrid(u, v, indexing='ij')
    X = x0+(x1-x0)*U
    r = 14.
    bottom = low(X, front)
    for c, sign in ((x0, 1), (float(side(np.array(low(x1, front)))), -1)):          # colțuri rotunjite
        d = np.clip(r-sign*(X-c), 0, r)
        bottom = bottom+r-np.sqrt(np.clip(r*r-d*d, 0, None))
    Y = top(X)*V+bottom*(1-V)
    X = np.where(X > (x0+x1)/2, X-(x1-side(Y))*np.clip((X-(x0+x1)/2)/((x1-x0)/2), 0, 1), X)
    Z = glass(X, Y, front)
    outer, inner_ = np.stack([X, Y, Z], -1), np.stack([X, Y, Z-THICK], -1)
    g = np.arange(n*m).reshape(n, m)
    a, b, c, d = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
    face = np.vstack([np.c_[a, b, c], np.c_[a, c, d]])
    rim = np.r_[g[:, 0], g[-1, 1:], g[-2::-1, -1], g[0, -2:0:-1]]
    nxt = np.roll(rim, -1)
    k = n*m
    f = np.vstack([face, face[:, ::-1]+k, np.c_[rim, rim+k, nxt+k], np.c_[rim, nxt+k, nxt]])
    s = Manifold(Mesh(np.vstack([outer.reshape(-1, 3), inner_.reshape(-1, 3)]).astype('f4'), f.astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, (s.status(), s.volume())
    return s


def along(front, x0, x1, u0, u1, w0, w1, step=40):
    """Bară care urmează marginea de jos: u în sus de la margine, w de la fața dinspre stradă spre afară."""
    s = box([x0, u0, w0], [x1, u1, w1]).refine_to_length(step)
    return s.warp_batch(lambda p: np.c_[p[:, 0], low(p[:, 0], front)+p[:, 1]-SLOPE*.9*p[:, 2], glass(p[:, 0], low(p[:, 0], front)+p[:, 1], front)+p[:, 2]])


def rail(x0, x1, y, z, tilt):
    """Șină C ca aceea de pe tablă (72/045:14), la scara macaralei, deschisă spre brațe. `y(x)` este axul, `z` fundul."""
    c = regulator.rail_profile(half=14.)
    a, b = np.array([x0, y(x0)]), np.array([x1, y(x1)])
    u = (b-a)/np.linalg.norm(b-a)
    return c.extrude(float(np.linalg.norm(b-a))).transform(np.array([[-u[1], 0, u[0], a[0]], [u[0], 0, u[1], a[1]], [0, 1, 0, z]]))


def carrier(front, axis, floor, spans, clip):
    """Clema de pe marginea geamului, șinele și tablele dintre ele."""
    c = along(front, *clip, -3.4, 9, -THICK-2.4, 2.2)-along(front, clip[0]-9, clip[1]+9, 0, 30, -THICK-.6, .6)
    c -= along(front, 6, 48, -.5, 30, .9, 9)               # buza de afară lasă loc locașului mânerului
    lining_ = along(front, clip[0]+1, clip[1]-1, -1.8, 8, -THICK-1, .8)-along(front, clip[0]-9, clip[1]+9, 0, 30, -THICK, 0)
    out = [c]
    for (x0, x1), y, z in zip(spans, axis, floor):
        r = rail(x0, x1, y, z, 0)
        web = []
        for x in (x0+4, x1-4):
            e, g = float(low(x, front))-2.4, float(glass(x, low(x, front), front))
            web += [box([x-4, e-1, g-1], [x+4, e+1, g+1]), box([x-4, y(x)+8, z+1.4], [x+4, y(x)+13, z+3.2])]
        out += [r, Manifold.batch_hull(web)]
    return union(out), lining_


# ---------------------------------------------------------------- macaraua din față

LIFT = 32-4*np.degrees(8.2/171)                            # brațul coborât cu patru dinți de sector
regulator.LIFT = LIFT
regulator.CROSS, regulator.SLIDE, regulator.BRACKET, regulator.FOOT = regulator.arm_points()


def front_regulator():
    """Ca în V46, cu brațele coborâte sub geam. Patina de sus intră în șina geamului, pe partea dinspre geam a brațului; cornierul
    pivotează pe ureche, deci talpa lui atârnă sub ea, prinsă în șina scurtă."""
    q = regulator
    steel, rubber, brown, nuts = q.studs()
    spring, post_ = q.clock_spring()
    black, zinc, sleeve = q.arms()
    foot_z, LEAN, HUB = 772., q.LEAN, q.HUB
    turn = float(np.degrees(np.arctan2(*(q.RAIL[1]-q.RAIL[0])[::-1])))
    top_z = q.ARM_A-LEAN*(q.SLIDE[1]-HUB[1])
    s1, knob1 = q.slider((0, 0), 0.)
    s1 = s1.scale([1, .7, 1]).rotate([0, 0, -3.4]).translate([*q.SLIDE, top_z-8.6])
    knob1 = knob1.translate([*q.SLIDE, top_z-8.6])
    s2, knob2 = q.slider((0, 0), 0., 0)
    s2 = s2.scale([1, .7, 1]).rotate([0, 0, turn]).translate([*q.FOOT, foot_z-2.4])
    link = pin(q.FOOT, foot_z+2, q.ARM_B-LEAN*(q.FOOT[1]-HUB[1])+2.6, 4)+dome([*q.FOOT, q.ARM_B-LEAN*(q.FOOT[1]-HUB[1])+1.6], [0, 0, 1], 5.6, 1.8)
    zb = q.ARM_B+1-LEAN*(q.BRACKET[1]-HUB[1])
    x, y = q.BRACKET
    ear = up(CrossSection.batch_hull([disc((x, y), 13.5), CrossSection.square([27, 10], True).translate([x, y-13])]), zb-4.4, zb-2)
    ear = ear+turned([(0, 10.5), (3, 8.6), (3.1, 0.01)], [x, y, zb-4.4], [0, 0, -1], 32)
    plate = up(shape([(x-13.5, y-42), (x+13.5, y-42), (x+13.5, y-12), (x-13.5, y-12)], 2), zb-8.4, zb-6)
    step = box([x-13.5, y-13.4, zb-8.4], [x+13.5, y-11, zb-2])
    oval = up(CrossSection.batch_hull([disc((x, y-24), 4), disc((x, y-31), 4)]), zb-14, zb+2)
    corner = union([ear, plate, step])-oval
    hold = bolt([x, y-27.5, zb-6], [0, 0, 1], 11, 5, 5.2, 3.4, 7)
    zinc = zinc+[link, knob1, knob2.translate([*q.FOOT, foot_z-2.4]), dome([x, y, zb+3], [0, 0, 1], 5, 1.4)+pin([x, y], zb-6, zb+3.4, 3.6), hold]
    clip = q.cab([(92, 612), (118, 608), (132, 642), (112, 664), (92, 652)])
    clip_z = q.PLATE+3
    red = [up(shape(clip, 2.5).offset(3), clip_z, clip_z+9)]
    red_screw = [screw([*clip.mean(0), clip_z+9], [0, 0, 1], 4, 2, 4, 2)]
    body = {CAST_ALU: [q.carrier(), q.sector()], STEEL: [*steel, *post_], RUBBER: rubber, YELLOW: [*brown, corner, *red_screw, *nuts], DARKGALV: zinc,
            BLACKST: [*black, *spring], BLACKPL: [*sleeve, s1, s2], q.ORANGE: red}
    slide, oval_at = q.seated(q.SLIDE, True), q.seated([x, y-27.5], True)
    return q.seat(body, True), slide, top_z-11.6, oval_at, zb-10.6


def rear_slider():
    """Patina albă din V46; etrierul se oprește la clema geamului, în loc să urce până peste chedere."""
    q = regulator
    ys0, hi, end = 800., 903., 746.5
    zs = float(q.bow(ys0))+10
    slab = CrossSection([rounded(40, 46, 4, 5)]).translate([q.AXIS, ys0])
    white = up(slab, zs, zs+8)-up(slab.offset(-3), zs+6.4, zs+9)-box([q.AXIS+13, ys0-13, zs-1], [q.AXIS+14.4, ys0+13, zs+9])
    white += up(CrossSection([rounded(16, 40, 2, 3)]).translate([q.AXIS, ys0]), zs-4, zs+1)
    button = dome([q.AXIS, ys0, zs+6.4], [0, 0, 1], 6.4, 1.8)
    tongue = bend(box([q.AXIS-13, ys0+21, zs+4.2], [q.AXIS+13, hi, zs+6.2]).refine(16), lambda x, y: -(zs+4.2-end)*ease(np.clip((y-ys0-24)/(hi-14-ys0-24), 0, 1)))
    lug = [box([q.AXIS-13, ys0+20, zs+1], [q.AXIS+13, ys0+22, zs+6.2]), tongue]
    return q.seat({q.AGED: [white], DARKGALV: [button, *lug]}, False), q.seated([q.AXIS, hi], False)


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


# ---------------------------------------------------------------- tabla interioară

_skin = trim.skin


def skin(x, y, front, room=True):
    a, b = _skin(x, y, front, room), lane(x, y, front)
    if front:                                              # loc șinei de sub geam
        a = a-6.4*ease((np.asarray(x, float)+470)/40)*ease((130-np.asarray(x, float))/40)*ease((np.asarray(y, float)-712)/25)*ease((840-np.asarray(y, float))/30)
    t = np.maximum(6-np.abs(a-b), 0)/6
    return np.minimum(a, b)-t*t*1.5


trim.skin = skin
T = lambda x, front, d: float(belt(x, front))-d
trim.OUTLINE = {
    True: ([(-832, 338, 30), (-838, 560, 60), (-838, 730, 30), (-823, 800, 12), (-816, 838, 12), (-776, T(-776, True, 9), 12), (-300, T(-300, True, 9)), (150, T(150, True, 9), 8), (152, 775, 10), *trim.OUTLINE[True][0][7:]],),
    False: ([*trim.OUTLINE[False][0][:4], (292, T(292, False, 9), 8), (700, T(700, False, 9)), (1112, T(1112, False, 9), 12), (1119, 800, 20), *trim.OUTLINE[False][0][6:]],)}
trim.EDGE = {
    True: [*trim.EDGE[True][:4], (-824, 844, 12), (-782, T(-782, True, 5), 12), (-300, T(-300, True, 5)), (166, T(166, True, 5), 8), (170, 820, 20), *trim.EDGE[True][6:]],
    False: [*trim.EDGE[False][:3], (236, 834, 8), (280, T(280, False, 5), 8), (700, T(700, False, 5)), (1124, T(1124, False, 5), 12), (1128, 820, 8), *trim.EDGE[False][5:]]}


def field(xs, ys, a, b):
    """Solid între două suprafețe z = a(x, y) și z = b(x, y)."""
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    m, n = X.shape
    g = np.arange(m*n).reshape(m, n)
    p, q, r, s = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
    top = np.vstack([np.c_[p, q, r], np.c_[p, r, s]])
    rim = np.r_[g[:, 0], g[-1, 1:], g[-2::-1, -1], g[0, -2:0:-1]]
    nxt, k = np.roll(rim, -1), m*n
    f = np.vstack([top, top[:, ::-1]+k, np.c_[rim, rim+k, nxt+k], np.c_[rim, nxt+k, nxt]])
    v = np.vstack([np.c_[X.ravel(), Y.ravel(), z(X, Y).ravel()*np.ones(m*n)] for z in (b, a)])
    out = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    assert out.status().name == 'NoError' and out.volume() > 0, (out.status(), out.volume())
    return out


def plate(front):
    """Tabla din V46, urcată până la chedere, fără buza care închidea drumul geamului."""
    mounts = regulator.front_mounts() if front else regulator.rear_mounts()
    s = trim.sheet(front, *mounts)
    wall = lambda x, y: skin(x, y, front)+1.25
    far = lambda x, y: 0*x+900
    spans = [(-860, 215, 836)] if front else [(200, 1190, 836)]
    if front:
        spans.append((-742, 140, 752))                    # drumul geamului și al șinelor
    for a, b, y0 in spans:
        s -= field(np.linspace(a, b, 120), np.linspace(y0, 960, 60), wall, far)
    if front:                                              # gol pentru cupa mânerului, care intră în tablă
        s -= up(CrossSection([rounded(84, 66, 14, 6)]).translate([78, 741]), 700, 800)
    x = BUTTON[front][0]
    return s-box([x-5, float(belt(x, front))-74, 690], [x+5, 960, 760])        # tija butonului trece peste marginea tablei


# ---------------------------------------------------------------- panoul

def raster(tris, X, Y):
    """Fața dinspre habitaclu, z minim, pe o grilă regulată; inf unde nu este material."""
    low_, dx, dy = np.full((len(X), len(Y)), np.inf), X[1]-X[0], Y[1]-Y[0]
    for a, b, c in tris:
        d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-6:
            continue
        q = np.array([a, b, c])
        i = np.arange(max(0, int(np.ceil((q[:, 0].min()-X[0])/dx))), min(len(X), int((q[:, 0].max()-X[0])/dx)+1))
        j = np.arange(max(0, int(np.ceil((q[:, 1].min()-Y[0])/dy))), min(len(Y), int((q[:, 1].max()-Y[0])/dy)+1))
        if len(i) and len(j):
            u, w = X[i][:, None]-a[0], Y[j][None]-a[1]
            m, k = (u*(c[1]-a[1])-w*(c[0]-a[0]))/d, (w*(b[0]-a[0])-u*(b[1]-a[1]))/d
            z = np.where((m > -1e-6) & (k > -1e-6) & (m+k < 1+1e-6), a[2]+m*(b[2]-a[2])+k*(c[2]-a[2]), np.inf)
            low_[np.ix_(i, j)] = np.minimum(low_[np.ix_(i, j)], z)
    return low_


# Colțul din spate al panoului: marginea lui, la 4 mm de garnitura 129/123, citită din poziția garniturii; sub 783 rămâne marginea veche.
CORNER = np.array([(1030, 764), (1046, 778), (1056, 783.5), (1066, 788.5), (1090, 799.5), (1104, 807), (1111, 816), (1116, 828), (1119, 840), (1124, 852), (1130.5, 864),
                   (1135, 876), (1136.5, 888), (1135.5, 900), (1130, 912), (1121.5, 924), (1119, 930)], float)


def corner(atlas, i, side):
    """Colțul de lângă broască al panoului din spate. V46 îl trăsese spre habitaclu cu o cută ca o ruptură și îl lăsase la 20–40 mm de
    garnitură, cu tabla goală la vedere; în fotografiile 0026 și 0027 panoul este neted și intră după spătar."""
    p = atlas.parts(i)[0]
    v, n, f, c, uv = atlas.data_of(p)
    assert c is None
    x0, y0, y1, h = 965., 783., 926., 2.
    X, Y = np.arange(x0, 1142, h), np.linspace(y0, y1, 73)
    t = (v*[1, 1, side])[f]
    z = raster(t[(t[:, :, 0].max(1) > x0-5) & (t[:, :, 1].max(1) > y0-5)], X, Y)
    solid = np.isfinite(z)
    rim = distance_transform_edt(np.pad(solid, ((1, 0), (1, 1)), constant_values=True))[1:, 1:-1]*h
    good = solid & (rim > 13)
    good[:, :2] = good[:, -2:] = False
    seam = np.zeros_like(solid)                            # la marginile tăieturii suprafața nouă trece exact prin cea veche
    seam[:3], seam[:, :3], seam[:, -3:] = True, True, True
    edge = solid & (rim > 8) & seam
    w = np.where(edge, 1e4, np.where(good, 1., 0.))
    N, k = z.size, np.arange(z.size).reshape(z.shape)
    rows = []
    for a, b, d, m in ((k[:-2], k[1:-1], k[2:], 1), (k[:, :-2], k[:, 1:-1], k[:, 2:], 1)):
        a, b, d = a.ravel(), b.ravel(), d.ravel()
        r = np.arange(len(a))
        rows.append(coo_matrix((np.r_[0*r+1., 0*r-2., 0*r+1.], (np.r_[r, r, r], np.r_[a, b, d])), (len(a), N)))
    a, b, d, e = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel()
    r = np.arange(len(a))
    rows.append(coo_matrix((np.r_[0*r+1., 0*r-1., 0*r-1., 0*r+1.]*2**.5, (np.r_[r, r, r, r], np.r_[a, b, d, e])), (len(a), N)))
    B = vstack(rows).tocsr()
    calm = spsolve((diags(w.ravel())+(9/h)**4*(B.T@B)).tocsc(), (w*np.where(solid, z, 0)).ravel()).reshape(z.shape)
    far = np.abs(calm-z)[edge].max()
    assert far < .15, far
    base_ = lambda x, y: map_coordinates(calm, [(x-x0)/h, (y-y0)/(Y[1]-Y[0])], order=1, mode='nearest')
    path = np.vstack([np.linspace(a, b, 24, endpoint=False) for a, b in zip(CORNER[:-1], CORNER[1:])])
    path = np.c_[gaussian_filter1d(path[:, 0], 9, mode='nearest'), gaussian_filter1d(path[:, 1], 9, mode='nearest')]
    away, reach = cKDTree(path), lambda y: np.interp(y, path[:, 1], path[:, 0])

    def front(x, y):
        d = np.clip(away.query(np.c_[x.ravel(), y.ravel()])[0].reshape(x.shape), 0, 7)
        return base_(x, y)+7-np.sqrt(np.clip(49-(7-d)**2, 0, None))

    u = np.r_[np.linspace(0, .9, 46), .9+.1*np.sin(np.linspace(0, np.pi/2, 13))[1:]]
    ys = np.linspace(y0, y1, 73)
    U, y = np.meshgrid(u, ys, indexing='ij')
    x = x0+U*(reach(y)-x0)
    F = front(x, y)
    g = np.stack([(front(x+.3, y)-front(x-.3, y))/.6, (front(x, y+.3)-front(x, y-.3))/.6, 0*x-1], -1)
    back = np.maximum(np.minimum(skin(x, y, False)-1.4, 731.5+30*ease((y-800)/20)), F+1)      # în fața rozetei broaștei panoul este mai subțire
    m, q = x.shape
    a, b, d, e = (k_.ravel() for k_ in (lambda k: (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]))(np.arange(m*q).reshape(m, q)))
    quads = np.vstack([np.c_[a, d, b], np.c_[a, e, d]])
    last = np.arange(q)
    wall = np.r_[(m-1)*q+last, (m-1)*q+last]
    V = np.vstack([np.c_[x.ravel(), y.ravel(), F.ravel()], np.c_[x.ravel(), y.ravel(), back.ravel()],
                   np.c_[x[-1], y[-1], F[-1]], np.c_[x[-1], y[-1], back[-1]]])
    slope = np.gradient(reach(ys), ys)
    out = np.c_[0*ys+1, -slope, 0*ys]
    NN = np.vstack([g.reshape(-1, 3), np.tile([0, 0, 1.], (m*q, 1)), out, out])
    s0 = 2*m*q
    r = np.arange(q-1)
    faces = np.vstack([quads, quads[:, ::-1]+m*q, np.c_[s0+r, s0+r+1, s0+q+r+1], np.c_[s0+r, s0+q+r+1, s0+q+r]])
    # latura fiecărui triunghi după normala lui
    G = np.cross(V[faces[:, 1]]-V[faces[:, 0]], V[faces[:, 2]]-V[faces[:, 0]])
    turn = (G*NN[faces].sum(1)).sum(1) < 0
    faces[turn] = faces[turn][:, ::-1]
    faces = faces[np.linalg.norm(G, axis=1) > 1e-4]
    NN /= np.linalg.norm(NN, axis=1)[:, None]
    old = atlas.parts(i)[1:]
    atlas.parts(i)[:] = [p]
    clear.carve(atlas, i, [frame(x0, y0, y1)], side)
    p, = atlas.parts(i)
    v, n, f, c, uv = atlas.data_of(p)
    V, NN = V*[1, 1, side], NN*[1, 1, side]
    if side < 0:
        faces = faces[:, ::-1]
    if uv is not None:
        A = np.c_[v, np.ones(len(v))]
        fit = np.linalg.lstsq(A, uv, rcond=None)[0]
        uv = np.vstack([uv, np.c_[V, np.ones(len(V))]@fit])
    atlas.parts(i)[:] = [atlas.primitive(p['material'], np.vstack([v, V]), np.vstack([n, NN]), np.vstack([f, faces+len(v)]), None, uv), *old]


def frame(x0, y0, y1):
    return clear.frame_box((x0, y0, 640), (1200, y1, 790))


class Shoulder:
    """Mută partea de sus a panoului: ce era orizontal la 866 ajunge la linia geamului, iar umărul se apropie de habitaclu."""
    def __init__(self, front, tris):
        self.front, self.card = front, doors.Card(front)
        # relieful panoului pe o grilă fină, fiindcă distanța la contur este lentă
        self.at = np.arange(-840., 200, 3) if front else np.arange(250., 1160, 3), np.arange(726., 872)
        self.table = spline_filter(np.stack([self.card.height(np.full(146, x), self.at[1])-trim.shift(np.full(146, x), self.at[1], front) for x in self.at[0]]), 3)
        if not front:                                      # V46 a tras panoul spre habitaclu lângă broască: acolo citim fața din model
            self.relief(tris)

    def relief(self, tris):
        """Fața dinspre habitaclu a panoului existent, pentru x > 985: cel mai mic z pe grila tabelului."""
        X, Y = self.at
        low_ = raster(tris[(tris[:, :, 0].max(1) > 975) & (tris[:, :, 1].max(1) > Y[0])], X, Y)
        hole = ~np.isfinite(low_)
        low_ = low_[tuple(distance_transform_edt(hole, sampling=(3, 1), return_distances=False, return_indices=True))]
        plain = map_coordinates(self.table, np.meshgrid(np.arange(len(X)), np.arange(len(Y)), indexing='ij'), order=3, prefilter=False, mode='nearest')
        k = ease((X-985)/15)[:, None]
        self.table = spline_filter(plain+k*(gaussian_filter(low_, (1, 2))-plain), 3)

    def top(self, x):
        # coboară la colțul din față, sub oglindă și bord, și la colțul din spate, sub garnitura ușii
        t = belt(x, self.front)+1.5
        return t-7*ease((-560-x)/50)-10*ease((-690-x)/45) if self.front else t-17*ease((x-1074)/30)

    def ledge(self, x):
        """Lățimea pervazului de lângă geam; în dreptul bordului rămâne îngust."""
        return 28-22*ease((-480-x)/110) if self.front else 28.-8*ease((x-1000)/90)

    def face(self, x, y):
        return map_coordinates(self.table, [(x-self.at[0][0])/3, y-self.at[1][0]], order=3, prefilter=False, mode='nearest')

    def back(self, x, y):
        return self.card.back(x, y)-trim.shift(x, y, self.front)

    def __call__(self, v):
        out, high = np.array(v, float), v[:, 1] > 727      # mai jos nu se schimbă nimic
        if high.any():
            out[high] = self.move(out[high])
        return out

    def move(self, v):
        x, y, z = v.T
        F = self.front
        c = np.clip(y, 300, 866)
        T_, G = self.top(x), glass(x, belt(x, F)+1.5, F)-THICK-4.2
        L = G-self.ledge(x)
        k = np.clip((self.ledge(x)-2)/9, 0, 1)            # pervazul îngust are racordul mai mic
        zf, zb = self.face(x, c), self.back(x, c)
        z0 = self.face(x, np.full_like(x, START))
        # față: dreaptă până la 11 mm sub pervaz, apoi racord
        ky = np.array([START-30, START, 848, 856, 861, 866.])
        ny = np.stack([0*x+START-30, 0*x+START, T_-11, T_-4.5, T_-1.5, T_])
        nz = np.stack([self.face(x, np.full_like(x, START-30)), z0, L, L+.8*k, L+3.4*k, L+9*k])
        t = np.clip(np.searchsorted(ky, c, 'right')-1, 0, 4)
        h = np.diff(ky)[:, None]

        def curve(val):
            s = np.diff(val, axis=0)/h
            m = np.vstack([s[:1], np.where(s[1:]*s[:-1] > 0, 2*s[1:]*s[:-1]/np.where(s[1:]+s[:-1] == 0, 1, s[1:]+s[:-1]), 0), s[-1:]])
            i = np.arange(len(x))
            u, H = (c-ky[t])/h[t, 0], h[t, 0]
            return (1+2*u)*(1-u)**2*val[t, i]+u*(1-u)**2*H*m[t, i]+u*u*(3-2*u)*val[t+1, i]+u*u*(u-1)*H*m[t+1, i]
        up_ = c > START
        Y = np.where(up_, curve(ny), y)+np.maximum(y-866, 0)
        # între rama mânerului și umăr: arc tangent la panta de jos și aproape drept sus, fără cută
        u, H = np.clip((Y-START)/(T_-11-START), 0, 1), T_-11-START
        s0 = (z0-self.face(x, np.full_like(x, START-6)))/6
        arc = (1+2*u)*(1-u)**2*z0+u*(1-u)**2*H*s0+u*u*(3-2*u)*L
        Zf = np.where(up_, np.where(c < 848, arc, curve(nz)), zf)
        Zb = np.minimum(zb, zb+(skin(x, Y, F)-1.4-zb)*ease((c-737)/25))
        Zb = np.maximum(np.minimum(Zb, skin(x, Y, F)-1.4+5*ease((736-c)/9)), Zf+2.5)
        r = np.clip((z-zf)/np.maximum(zb-zf, 1), 0, 1)
        Z = np.where(z <= zf, Zf+(z-zf), Zf+r*(Zb-Zf)+np.maximum(z-zb, 0))
        X = x if F else x+26*ease((c-800)/66)*ease((x-1030)/60)
        return np.c_[X, Y, Z]


def mirrored(move):
    return lambda v: move(v*[1, 1, -1])*[1, 1, -1]


def weather(front):
    """Cheder interior (72/060:14, 73/060:35): talpă pe pervazul panoului și buză lipită de geam."""
    x0, x1 = (-580., 122.) if front else (284., 1080.)
    xs = np.linspace(x0, x1, 60)
    rings = []
    for x in xs:
        t = float(belt(x, front))+1.5
        g = lambda y: float(glass(x, y, front))-THICK
        rings.append([(x, t-9, g(t-9)-3.6), (x, t-9, g(t-9)-1.2), (x, t+1, g(t+1)-1.4), (x, t+6.4, g(t+6.4)-.1), (x, t+7.4, g(t+7.4)-.5), (x, t+3.6, g(t+3.6)-4.4), (x, t+1.2, g(t+1.2)-6.5), (x, t+.2, g(t+.2)-6.5), (x, t-.4, g(t-.4)-3.6)])
    return regulator.loft_open([[(q[1], q[0], q[2]) for q in r] for r in rings]).transform([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0]])


def open_slot(atlas, i, front, side):
    """Taie tablele orizontale vechi care închideau ușa sub chedere: pe acolo coboară geamul."""
    out = []
    for p in list(atlas.parts(i)):
        v, _, f, *_ = atlas.data_of(p)
        atlas.parts(i)[:] = [p]
        if len(f) < 5000 and v[:, 1].max() > 900:
            for a in (np.arange(-726, 200, 30.) if front else np.arange(200, 1130, 30.)):
                x = a+15
                b = clear.frame_box((a, belt(x, front)-19, 688), (a+30, belt(x, front)-4.5, 737.2 if front else line(x, False, 2)+11.5))
                try:
                    clear.carve(atlas, i, [b], side)
                except AssertionError:                     # nimic de tăiat pe bucata asta
                    pass
        out += atlas.parts(i)
    atlas.parts(i)[:] = out


ROD = {True: ([775, 790, 808, 820, 832, 844, 856], [769, 767.3, 765, 763.5, 758, 749.5, 739], (793, 818)),
       False: ([775, 796, 808, 820, 832, 844, 856], [776, 776.3, 773.2, 770.5, 762, 752, 739], (806, 838))}


def tie(front, d):
    """Tija butonului: urcă între tablă și geam, pe lângă marginea lui, și trece peste tablă numai sub buton."""
    bx, bz = BUTTON[front]
    ys, zs, (a, b) = ROD[front]
    t = float(belt(bx, front))

    def fn(v):
        y = v[:, 1]+ease((v[:, 1]-742)/90)*d[1]
        old = np.interp(v[:, 1], ys, zs)
        new = np.interp(y, ys, zs)
        new = new+(glass(bx, y, front)-THICK-2.7-2.2*ease((y-t+66)/14)-new)*ease((y-a)/(b-a))
        new = new+(bz+d[2]-new)*ease((y-t+42)/22)
        return np.c_[v[:, 0], y, np.where(v[:, 1] > 775, v[:, 2]-old+new, v[:, 2])]
    return fn


def patch(atlas):
    body, slide, zs, oval, zo = front_regulator()
    slider, lug = rear_slider()
    for i, g in ((753, body), (766, slider)):
        put(atlas, i, g)
        put(atlas, RIGHT[i], flipped(g))
    line_ = lambda p, k: (lambda x: p[1]+k*(x-p[0]))
    front = carrier(True, [line_(oval, -.06), line_(slide, -.06)], [zo, zs], [(-425., -275.), (-225., 88.)], (-425., 88.))
    xr, yr = lug
    clip = along(False, xr-105, xr+105, -3.4, 13, -THICK-3.2, 3)-along(False, xr-120, xr+120, 0, 30, -THICK-.4, .4)
    soft = along(False, xr-104, xr+104, -1.8, 12, -THICK-1.6, 1.6)-along(False, xr-120, xr+120, 0, 30, -THICK, 0)
    e, g = float(low(xr, False)), float(glass(xr, low(xr, False), False))
    hang = [Manifold.batch_hull([box([xr-17, e-4, g-1], [xr+17, e-2, g+2]), box([xr-15, yr-13, 748.6], [xr+15, yr-11, 750.8])]),
            box([xr-15, yr-24, 748.6], [xr+15, yr-11, 750.8]), bolt([xr, yr-17.5, 750.8], [0, 0, 1], 9, 4.4, 3.4, 2.6, 5.6)]
    for F, (metal, rubber) in ((True, front), (False, (union([clip, *hang]), soft))):
        n = GLASS[F]
        material = atlas.parts(n)[0]['material']
        flip_put(atlas, n, {material: [pane(F)], DARKGALV: [metal], RUBBER: [rubber]})
        flip_put(atlas, SEALS[F], {atlas.parts(SEALS[F])[0]['material']: [weather(F)]})
        s = plate(F)
        for i, m in ((SKIN[F], s), (RIGHT[SKIN[F]], flip(s))):
            assert atlas.parts(i)[-1]['material'] == 15
            atlas.parts(i)[-1] = atlas.primitive(15, *mesh(m, 34))
            open_slot(atlas, i, F, 1 if i == SKIN[F] else -1)
        card, button, rod = (881, 885, 256) if F else (893, 896, 266)
        v, _, f, *_ = atlas.data_of(atlas.parts(card)[0])
        move = Shoulder(F, v[f])
        bx, bz = BUTTON[F]
        p = np.array([[bx, 866., bz-float(trim.shift(np.array(bx), np.array(866.), F))]])
        d = (move(p)-p)[0]
        lift = lambda v, d=d: v+d
        follow = tie(F, d)
        for i, fn in ((card, move), (button, lift), (rod, follow)):
            clear.warp(atlas, i, fn, .25)
            clear.warp(atlas, RIGHT[i], mirrored(fn), .25)
        if not F:
            corner(atlas, card, 1)
            corner(atlas, RIGHT[card], -1)
        t = float(belt(bx, F))
        for a, b, z in ((t-38, t-13, 700), (t-44, t-38, 703)):
            groove = [clear.frame_box((bx-3.4, a, z), (bx+3.4, b, 745))]
            clear.carve(atlas, card, groove)
            clear.carve(atlas, RIGHT[card], groove, -1)


def parts():
    return {}
