"""Plafonul: traversa din față, parasolarele, plafonierele, oglinda și mânerele. Estimări în mm glTF.

Formele urmează piese demontate (docs/V36.md). Locul lor vine din căptușeala V8 și din mașini fotografiate.
Piesele perechi sunt construite pe stânga (+Z) și oglindite.
"""
import numpy as np
from manifold3d import CrossSection, JoinType, Manifold, Mesh, OpType
from doors import curve, inside, poly, round_poly, section, slab2, smooth
from solid import box, circle, cylinder, hull, loft, merge, mesh, ray_depth, rounded, smooth_path, sweep

VINYL, MATT, BLACK, CLOTH, LENS, GLASS, CHROME, STEEL, COPPER, WIRE, PLUG = 43, 35, 30, 130, 83, 131, 32, 18, 5, 41, 48
CLOTH_COLOR = (.44, .442, .44)       # gri neutru, confirmat de proprietar

LABELS = {
    899: 'Parasolar stânga din vinil moale, trapezoidal, cu oglindă pe fața ascunsă',
    900: 'Lagăr eliptic cu tijă îndoită și clemă, parasolar stânga',
    901: 'Parasolar dreapta din vinil moale, trapezoidal, cu oglindă pe fața ascunsă',
    902: 'Lagăr eliptic cu tijă îndoită și clemă, parasolar dreapta',
    903: 'Traversă turnată peste toată lățimea, cu locașuri pentru parasolare și plafonieră',
    904: 'Placă turnată cu fereastră, nervuri și trei șuruburi',
    905: 'Oglindă trapezoidală, picior curbat prin spate, talpă în pană și clapetă zi/noapte',
    906: 'Plafonieră neagră cu dispersor, lampă de citit, cursor cu patru poziții și grilă',
    907: 'Plafonieră spate cu dispersor striat, soclu, reflector, bec și contacte',
    908: 'Cablu pe deasupra căptușelii, cu fișă la contactele plafonierei spate',
    909: 'Trei mânere negre cu inserție deschisă, tălpi late și cârlige de haine în spate',
    910: 'Șuruburi hexagonale și cleme în tălpile mânerelor',
    938: 'Căptușeală fără trapă, cu trei benzi cusute la arcuri și fereastră pentru plafoniera spate',
    939: 'Primul arc mutat în spatele traversei din față',
    940: 'Clemele din față ridicate deasupra traversei',
}
FRONT, REAR = -289.5, -72.           # limitele traversei din față pe X
LAMP = -122.                        # mijlocul plafonierei față
SEAMS, BAND, REACH = (220., 560., 900.), 9., 478.   # benzile cusute la arcuri: X, jumătate de lățime, capăt pe Z
DOME = 940.                         # mijlocul plafonierei spate
PIVOT, DEPTH = -258., 130.          # axa și adâncimea parasolarului
HANDLES = [(51, -1, 232, False), (497, -1, 272, True), (497, 1, 272, True)]


class Liner:
    """Înălțimea căptușelii V8, citită din atlas și prelungită neted până la parbriz."""
    def __init__(self, triangles):
        self.x, self.z = np.arange(-265, 996, 15.), np.arange(0, 561, 10.)
        t = triangles[np.abs(np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])[:, 1]) > 1e-6]
        y = np.array([[ray_depth(t, 1, x+.13, z+.17, -1) for z in self.z] for x in self.x])
        for row in y:                                    # marginea laterală se prelungește cu panta ei
            ok = np.flatnonzero(np.isfinite(row))
            k = ok[-1]
            row[k+1:] = row[k]+(row[k]-row[k-2])/2*np.arange(1, len(row)-k)
        self.y = y

    def __call__(self, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.abs(np.asarray(z, float)))
        i = np.clip(np.searchsorted(self.x, x)-1, 0, len(self.x)-2)
        j = np.clip(np.searchsorted(self.z, z)-1, 0, len(self.z)-2)
        u, w = (x-self.x[i])/15, (z-self.z[j])/10
        return (1-u)*(1-w)*self.y[i, j]+u*(1-w)*self.y[i+1, j]+(1-u)*w*self.y[i, j+1]+u*w*self.y[i+1, j+1]

    def frame(self, x, z, d=9):
        """Origine, axa mașinii, laterala și normala spre habitaclu."""
        o = np.array([x, float(self(x, z)), z])
        a = np.array([2*d, float(self(x+d, z)-self(x-d, z)), 0])
        b = np.array([0, float(self(x, z+d)-self(x, z-d)), 2*d])
        a, n = a/np.linalg.norm(a), np.cross(a, b)
        n *= -np.sign(n[1])/np.linalg.norm(n)
        b = np.cross(n, a)
        return o, a, b*np.sign(b[2]), n


def place(solid, o, a, b, c):
    return solid.transform(np.c_[a, b, c, o].tolist())


def flip(solid):
    return solid.mirror([0, 0, 1])


def union(items):
    return Manifold.batch_boolean(list(items), OpType.Add)


def pillow(outline, thick, r):
    """Corp plat cu muchia complet rotunjită, centrat pe w = 0."""
    core = outline.offset(-r, JoinType.Round, 2, 32).simplify(.05)
    h = max(thick-2*r, .2)
    return core.extrude(h).translate([0, 0, -h/2]).minkowski_sum(Manifold.sphere(r, 20))


def field(height, us, vs, back):
    """Placă închisă: suprafața w = height(u, v) pe o rețea și un spate plan sau o a doua suprafață."""
    U, V = np.meshgrid(us, vs, indexing='ij')
    W, B = height(U, V), back(U, V)
    n, m = U.shape
    v = np.vstack([np.c_[U.ravel(), V.ravel(), W.ravel()], np.c_[U.ravel(), V.ravel(), B.ravel()]])
    i, j = (k.ravel() for k in np.meshgrid(np.arange(n-1), np.arange(m-1), indexing='ij'))
    a, b, c, d = i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1
    f = [np.c_[a, b, c], np.c_[a, c, d], np.c_[a, c, b]+n*m, np.c_[a, d, c]+n*m]
    edge = np.r_[np.arange(n)*m, (n-1)*m+np.arange(1, m), np.arange(n-2, -1, -1)*m+m-1, np.arange(m-2, 0, -1)]
    e, g = edge, np.roll(edge, -1)
    f += [np.c_[g, e, e+n*m], np.c_[g, e+n*m, g+n*m]]
    f = np.vstack(f)
    p = v[f]
    if np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() < 0:
        f = f[:, ::-1]
    s = Manifold(Mesh(np.asarray(v, 'f4'), f.astype('u4')))
    assert s.status().name == 'NoError', s.status()
    return s


def waffle(u0, u1, v0, v1, base, pitch=2.2, rise=.45, back=0.):
    """Dispersor cu piramide mici, ca la 38838 și 53939."""
    nu, nv = round((u1-u0)/pitch)*2+1, round((v1-v0)/pitch)*2+1
    us, vs = np.linspace(u0, u1, nu), np.linspace(v0, v1, nv)
    bump = np.outer(np.arange(nu) % 2, np.arange(nv) % 2)
    return field(lambda u, v: base+rise*bump, us, vs, lambda u, v: back+0*u)


# --- traversa din față și parasolarele ---------------------------------------------------------------
def visor_outline():
    """Contur (z, x) pentru stânga: capăt oblic spre centru, decupaj de lagăr la capătul exterior."""
    a, b = PIVOT, PIVOT+DEPTH
    return [(88, a+1, 13), (112, a, 3), (113, a+9, 4), (143, a+9, 4), (144, a, 3), (428, a, 3), (431, a+19, 7), (458, a+19, 14), (470, a+34, 14),
            (467, b, 17), (136, b, 17)]


def header_drop(x, z):
    """Cât coboară traversa sub linia căptușelii."""
    d = curve(x, [FRONT, -279, -258, -140, -106, -88, -78, REAR], [7, 13, 15, 14, 11, 7, 3, -5])
    d = d*smooth((542-np.abs(z))/30)
    outline = round_poly([(p[0], p[1], p[2]+3) for p in [(75, -290, 8), (478, -290, 8), (476, PIVOT+DEPTH+6, 17), (121, PIVOT+DEPTH+6, 17)]], 8)
    pit = smooth(inside(outline, np.abs(z), x)/11+.35)
    return d*(1-pit)+np.minimum(d, 2)*pit


def header(liner):
    xs = np.unique(np.r_[np.arange(FRONT, REAR, 3.5), np.linspace(-90, REAR, 9), REAR])
    z = np.unique(np.r_[np.arange(0, 520, 5.), np.arange(74, 142, 2.5), np.arange(462, 492, 2.5), 521])
    zs = np.r_[-z[:0:-1], z]

    def low(x, z):
        y = liner(x, z)-header_drop(x, z)
        # Marginea din față coboară până la buza garniturii de parbriz, aflată la Y 1298.
        return y-smooth((-264-x)/24)*np.maximum(y-1297.5, 0)
    body = field(low, xs, zs, lambda x, z: low(x, z)+2.2)                    # (x, z, y)
    body = body.transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])
    o, a, b, n = lamp_frame(liner)
    body -= place(poly([(-83, -41), (83, -41), (83, 41), (-83, 41)], 4).extrude(60).translate([0, 0, -30]), o, b, a, n)
    body = body.simplify(.03)
    # Decupajul tălpii oglinzii este deschis spre parbriz.
    return body-box([-300, 1250, -33], [-239, 1330, 33])


def visor_frame(liner):
    pts = np.array([(x, z) for x in np.linspace(PIVOT, PIVOT+DEPTH, 6) for z in np.linspace(100, 465, 12)])
    y = liner(pts[:, 0], pts[:, 1])
    k = np.linalg.lstsq(np.c_[pts, np.ones(len(pts))], y, rcond=None)[0]
    k[2] = (y-pts@k[:2]).min()-6
    n = np.array([k[0], -1, k[1]])/np.sqrt(1+k[0]**2+k[1]**2)
    a = np.array([0, k[1], 1])/np.sqrt(1+k[1]**2)
    b = np.cross(a, n)
    b *= np.sign(b[0])
    o = np.array([0, k[2], 0])
    return o, a, b, n


def visor(liner):
    """Piesele pentru stânga: pernă, oglindă, tijă cu lagăr, clemă. Local: a pe Z, b pe X, w spre habitaclu."""
    m = visor_frame(liner)
    thick = 19
    pad = pillow(section(round_poly(visor_outline(), 3)), thick, 8.5).translate([0, 0, thick/2])
    # Cusătura perimetrală abia vizibilă la jumătatea grosimii.
    glass = poly([(228, PIVOT+38), (338, PIVOT+38), (338, PIVOT+88), (228, PIVOT+88)], 5)
    frame = slab2(glass.offset(3, JoinType.Round, 2, 32), -1.2, .6)
    pad -= slab2(glass.offset(3, JoinType.Round, 2, 32), -9, .5)
    frame -= slab2(glass, -5, -.3)
    pane = slab2(glass, -.6, .1)
    zb, xb, mid = 449, PIVOT+3, thick/2
    path = smooth_path([(zb, xb, 1), (zb, xb, mid), (418, PIVOT+7, mid), (400, PIVOT+7, mid)], 1.5, 7)
    rod = sweep(path, circle(3.6, 20), up=(0, 1, 0))
    # Placa eliptică cu două găuri și conul de fixare.
    disc = CrossSection.circle(1, 48).scale([20, 9.5])
    screws = [CrossSection.circle(2.6, 20).translate([s*13, 0]) for s in (1, -1)]
    plate = slab2(disc-screws[0]-screws[1], 0, 3, 1).translate([zb, xb, -2.4])
    cone = cylinder([zb, xb, -11], [zb, xb, -2], 4, 6.5, 28)+cylinder([zb, xb, .4], [zb, xb, 3], 7, 5, 28)
    heads = [cylinder([zb+s*13, xb, -9], [zb+s*13, xb, .4], 2.2, n=16)+cylinder([zb+s*13, xb, -.4], [zb+s*13, xb, 1], 3.9, 3.1, 20) for s in (1, -1)]
    pin = cylinder([108, PIVOT+5, mid], [148, PIVOT+5, mid], 2.6, n=18)
    # Clema: corp mic cu fălci care prind axul.
    shell = pillow(poly([(118, PIVOT-6), (138, PIVOT-6), (138, PIVOT+7), (118, PIVOT+7)], 3), 9, 2.5).translate([0, 0, mid])
    latch = shell+slab2(poly([(120, PIVOT-7), (136, PIVOT-7), (136, PIVOT+6), (120, PIVOT+6)], 2), -3, mid)
    latch -= cylinder([100, PIVOT+5, mid], [160, PIVOT+5, mid], 2.9, n=18)
    put = lambda s: place(s, *m)
    return {'pad': put(pad), 'frame': put(frame), 'pane': put(pane), 'rod': put(rod), 'plate': put(union([plate, cone])),
            'heads': [put(h) for h in heads], 'pin': put(pin), 'latch': put(latch)}


# --- plafoniere ------------------------------------------------------------------------------------
def lamp_frame(liner):
    """Plafoniera față stă pe fața traversei: a spre spate, b spre stânga, n spre habitaclu."""
    o, a, b, n = liner.frame(LAMP, 0, 30)
    o = o+n*(header_drop(np.array(LAMP), np.array(0.))-.5)
    return o, a, b, n


def front_lamp(liner):
    """Rama 170 × 85 după 53939, privită din scaun: cursorul în dreapta, banda întunecată spre parbriz."""
    m = lamp_frame(liner)
    m = (m[0], m[2], m[1], m[3])                    # u pe Z, v pe X, w spre habitaclu
    rect = lambda u0, v0, u1, v1, r=2: poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], r).translate([-85, -42.5])
    frame = slab2(rect(0, 0, 170, 85, 6), -11, 4.2, 2.2)
    frame -= slab2(rect(4, 4, 166, 81, 3), -20, -2)
    window = rect(10, 28.5, 136, 79, 2.5)
    frame -= slab2(window, -20, 9)
    # Banda întunecată din față: șanț cu fundul înclinat.
    v0, v1 = 4-42.5, 24-42.5
    frame += slab2(rect(6, 2, 137, 27, 2), -9, 0)
    frame -= hull([(u, v, w) for u in (10-85, 133-85) for v, w in ((v0, 9), (v1, 9), (v0+1, -6.5), (v1-7, -6.5), (v1, 1.5))])
    slots = union(slab2(rect(141, 6.3+k*2.75, 162, 7.8+k*2.75, .7), -1.6, 9) for k in range(7))
    frame -= slots
    lens = [waffle(10.4-85, 135.6-85, 28.9-42.5, 78.6-42.5, 1.7, 2.3, .4, -.6)]
    # Lampa de citit: geam pătrat cu piramide mari, în ramă proprie.
    spot = rect(39, 41, 65, 67, 2.5)
    border = slab2(spot, 1, 3, .6)-slab2(spot.offset(-1.6, JoinType.Round, 2, 24), 0, 9)
    cells = waffle(40.8-85, 63.2-85, 42.8-42.5, 65.2-42.5, 1.9, 3.2, .7, .5)
    track = slab2(rect(17.5, 34, 23.5, 73, 1.5), 1.6, 2.25)
    knob = slab2(rect(13.5, 36, 27.5, 48, 2.5), 2, 8, 1.6)
    knob -= union(slab2(rect(15.5, 39+3*k, 25.5, 40.2+3*k, .4), 7.3, 9) for k in range(3))
    # Marcajele: ușă, carte, oprit, lampă.
    line = lambda p, q, w=.45: hull([(*(np.array(c)+np.array(e)*w-[85, 42.5]), h) for c in (p, q) for e in ((1, 1), (1, -1), (-1, 1), (-1, -1)) for h in (1.5, 2.45)])
    marks = [line((31.5, 41), (31.5, 45)), line((31.5, 41), (34, 41.6)), line((34, 41.6), (34, 45))]
    marks += [line((31, 50), (31, 54)), line((33, 50.6), (33, 54.6)), line((35, 50), (35, 54)), line((31, 50), (33, 50.6)), line((33, 50.6), (35, 50)),
              line((31, 54), (33, 54.6)), line((33, 54.6), (35, 54))]
    ring = [(33+1.5*np.cos(t), 60+1.9*np.sin(t)) for t in np.linspace(0, 2*np.pi, 13)]
    marks += [line(p, q) for p, q in zip(ring, ring[1:])]
    marks += [line((31, 71), (35, 71))]+[line((33+2*np.cos(t), 69.5-2*np.sin(t)), (33+3.6*np.cos(t), 69.5-3.6*np.sin(t)), .3) for t in np.linspace(.2, 2.94, 5)]
    # Spatele: reflector cu două cupole și soclu, ascunse în traversă.
    mirror = slab2(rect(36, 29, 135, 78, 2), -9.5, -8.7)
    bowls = [place(Manifold.sphere(1, 40).scale([a, b, 7])-Manifold.sphere(1, 40).scale([a-1, b-1, 6])-box([-90, -90, 0], [90, 90, 90]),
                   [u-85, v-42.5, -8.8], [1, 0, 0], [0, 1, 0], [0, 0, 1]) for u, v, a, b in ((105, 54, 24, 20), (52, 54, 11, 11))]
    put = lambda s: place(s, *m)
    return {BLACK: [put(s) for s in (frame, knob, *marks)], LENS: [put(s) for s in (*lens, border, cells)],
            CHROME: [put(union([mirror, *bowls]))], 46: [put(track)]}


def rear_lamp(liner):
    """Dispersor 138 × 42 direct pe căptușeală, cu soclul în spate, după 38838."""
    m = liner.frame(DOME, 0, 30)
    m = (m[0], m[2], m[1], m[3])
    rect = lambda a, b, r: poly([(-a, -b), (a, -b), (a, b), (-a, b)], r)
    outline = rect(69, 21, 4)
    rim = slab2(outline, .1, 3, 1)
    # Marginea zimțată a dispersorului.
    rim -= union(box([u-.3, s*21-.45, -1], [u+.3, s*21+.45, 4]) for u in np.arange(-64, 65, 2.) for s in (1, -1))
    rim -= union(box([s*69-.45, v-.3, -1], [s*69+.45, v+.3, 4]) for v in np.arange(-16, 17, 2.) for s in (1, -1))
    lens = waffle(-65.5, 65.5, -18, 18, 2.95, 2.2, .45, 1)
    tray = slab2(rect(57, 15.5, 2), -12, .3)-slab2(rect(55.6, 14.1, 1.2), -20, 9)
    tray -= box([-18, -17, -13], [24, -12, -7])
    # Reflector arcuit, bec sofit și contacte.
    a = [(-46, -3.5), (-30, -11), (0, -12.5), (30, -11), (46, -3.5)]
    top = smooth_path([(u, 0, w) for u, w in a], 2, 14)
    shield = sweep(top, [(-10, -.35), (10, -.35), (10, .35), (-10, .35)], up=(0, 0, 1))
    bulb = cylinder([-12, 0, -5], [12, 0, -5], 4.6, n=28)
    caps = [cylinder([s*11.5, 0, -5], [s*17, 0, -5], 4.3, n=28)+cylinder([s*16.5, 0, -5], [s*20, 0, -5], 4.3, .9, 28) for s in (1, -1)]
    strips = [box([18.5, -4, -8.5], [19.3, 4, -1.5])+box([18.5, 5, -3], [60, 9, -2.2])+box([18.5, -4, -3], [19.3, 9, -2.2]),
              box([-19.3, -4, -8.5], [-18.5, 4, -1.5])+box([-19.3, -9, -3], [60, -5, -2.2])+box([-19.3, -9, -3], [-18.5, 4, -2.2])]
    tabs = [box([56, s*7-2.4, -3], [68, s*7+2.4, -2.2])-cylinder([64, s*7, -9], [64, s*7, 0], .9, n=12) for s in (1, -1)]
    spring = hull([(-57.5, v, w) for v in (-5, 5) for w in (-9, -1)]+[(-60.5, v, -5) for v in (-5, 5)])
    put = lambda s: place(s, *m)
    return {LENS: [put(s) for s in (rim, lens, tray, bulb)], CHROME: [put(s) for s in (shield, *caps, spring)], COPPER: [put(s) for s in (*strips, *tabs)]}


def cable(liner):
    """Fișa stă pe contactele din capătul stâng. Cablul merge deasupra căptușelii, pe sub arcuri."""
    o, a, b, n = liner.frame(DOME, 0, 30)
    at = lambda u, v, w: o+b*u+a*v+n*w
    plug = union([place(poly([(65, -11.5), (80, -11.5), (80, 11.5), (65, 11.5)], 1.5).extrude(9).translate([0, 0, -8.2]), o, b, a, n)])
    points = [at(79, 3, -5), at(92, 0, -6)]+[(x, float(liner(x, 30))+3, 30) for x in (890, 700, 450, 200, -44)]+[(-68, float(liner(-68, 30))+11, 30), (-84, float(liner(-84, 30))+10, 32)]
    end = [(-100, float(liner(-100, 40))+3, 40)]
    wires = []
    for d in (-1.6, 1.6):
        p = smooth_path([np.array(q)+[0, 0, d] if k > 1 else np.array(q)+a*d for k, q in enumerate(points+end)], 9, 14)
        wires.append(sweep(p, circle(1.35, 10)))
    return {WIRE: wires, PLUG: [plug]}


# --- oglinda -----------------------------------------------------------------------------------------
def mirror(liner):
    """Oglinda 140 157: carcasă trapezoidală, picior care coboară prin spate, talpă în pană."""
    # Local: u spre stânga, v în sus, w spre spatele mașinii. Oglinda este rotită spre șofer.
    yaw, tilt = np.radians(12), np.radians(14)
    w = np.array([np.cos(tilt)*np.cos(yaw), -np.sin(tilt), np.cos(tilt)*np.sin(yaw)])
    u = np.array([-np.sin(yaw), 0, np.cos(yaw)])
    v = np.cross(w, u)
    v *= np.sign(v[1])
    o = np.array([-246., 1222, 2])
    shape = round_poly([(-117, -29, 12), (117, -29, 12), (107, 27, 24), (-107, 27, 24)], 12)
    rim = section(shape)
    # Spatele carcasei este bombat; inelele scad ca un capac turnat.
    grow = lambda d: rim.offset(-d, JoinType.Round, 2, 48)
    shell = [slab2(grow(0), -5, 1.2, 1.1)]
    center = np.array([0, -1.])
    rings = []
    ring = np.asarray(rim.to_polygons()[0])
    for k, depth in ((1, -4.5), (.992, -9), (.965, -13.5), (.91, -17.5), (.8, -20.5), (.55, -22), (.2, -22.4)):
        rings.append(np.c_[center+(ring-center)*k, np.full(len(ring), depth)])
    shell.append(loft(rings))
    shell = union(shell)-slab2(grow(4.2), -.6, 9)
    pane = slab2(grow(4.4), -1.2, -.1)
    tab = slab2(poly([(-7.5, -38), (7.5, -38), (7.5, -27), (-7.5, -27)], 2), -14, -5, 1.5)
    tab -= union(box([-6, -37+2*k, -5.6], [6, -36.2+2*k, 0]) for k in range(4))
    socket = cylinder([0, 2, -20], [0, 2, -24.5], 12.5, 11.5, 40)-cylinder([0, 2, -23], [0, 2, -30], 9.8, n=40)
    m = np.c_[u, v, w, o]
    lay = lambda s: s.transform(m.tolist())
    ball = m[:, :3]@[0, 2, -25]+o
    # Talpa în pană sub placa turnată, apoi piciorul care se subțiază spre articulație.
    s0 = foot_frame(liner)
    top = np.array([[x, y, z] for x, y, z in ((-23, -31, -2), (23, -31, -2), (23, 31, -2), (-23, 31, -2))])
    mid = top+[0, 0, 8]
    low = np.array([(-19, -27, 15), (15, -25, 13), (15, 25, 13), (-19, 27, 15)])
    foot = hull([s0[0]+q@np.array(s0[1:]) for q in np.vstack([top, mid, low])])
    neck = s0[0]+np.array([-3, 0, 9])@np.array(s0[1:])
    path = smooth_path([neck, neck+[-9, -16, 0], [ball[0]-17, ball[1]+24, (neck[2]+ball[2])/2], [ball[0]-13, ball[1]-3, ball[2]], ball+[-3, -4, 0]], 2.5, 18)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    q = np.linspace(0, 1, len(path))
    rings = []
    for p, d, e in zip(path, t, q):
        side = np.array([0, 0, 1.])-d*d[2]
        side /= np.linalg.norm(side)
        width, deep = np.interp(e, [0, .12, .3, 1], [44, 29, 23, 19]), np.interp(e, [0, .2, 1], [22, 13, 10])
        s = rounded(width, deep, 3.6, 6)
        rings.append(p+s[:, :1]*side+s[:, 1:]*np.cross(d, side))
    stem = loft(rings)
    joint = Manifold.sphere(9.2, 36).translate(ball.tolist())
    return {BLACK: [lay(shell), lay(tab), lay(socket), union([foot, stem])], GLASS: [lay(pane)], STEEL: [joint]}


def foot_frame(liner):
    """Reperul plăcii oglinzii: a spre spate, b spre stânga, n spre habitaclu."""
    o, a, b, n = liner.frame(-264, 0, 6)
    return o+n*10, a, b, n


def mirror_plate(liner):
    """Placa 201 810 00 11: fereastră, câmpuri adâncite, trei urechi și cleme."""
    s0 = foot_frame(liner)
    body = slab2(poly([(-22, -30), (22, -30), (22, 30), (-22, 30)], 3), -9, -2.2, .7)
    body -= slab2(poly([(-13, -19), (4, -19), (4, 19), (-13, 19)], 2), -20, 9)
    for s in (1, -1):
        body -= slab2(poly([(7, s*3), (19.5, s*3), (19.5, s*27), (7, s*27)], 1.5), -4, 9)
    holes = [(13, 0), (-17.5, 24), (-17.5, -24)]
    body -= union(cylinder([x, z, -20], [x, z, 9], 2.6, n=20) for x, z in holes)
    clips = [slab2(poly([(-9, s*20), (-1, s*20), (-1, s*30.4), (-9, s*30.4)], 1), -9.4, -1.9) for s in (1, -1)]
    screws = [cylinder([x, z, -20], [x, z, -3], 2, n=16)+cylinder([x, z, -3.4], [x, z, -1.6], 2.4, 4.2, 24)-box([x-3, z-.5, -2.4], [x+3, z+.5, 0]) for x, z in holes]
    return {STEEL: [place(s, *s0) for s in (body, *clips, *screws)]}


# --- mânere -------------------------------------------------------------------------------------------
def grab(liner, x, side, length, hook):
    """Mâner cu bară nervurată neagră, inserție pe fața bombată și două tălpi, după 25252–25254."""
    o, a, b, n = liner.frame(x, side*511, 8)
    o = o+n*.4
    half, foot = length/2, 42
    q = half-foot
    if hook:
        line = [(-half+4, 10.6), (-q-2, 10.6), (-q+27, 33), (-q+48, 38), (q-48, 38), (q-27, 33), (q+2, 10.6), (half-4, 10.6)]
        bend = 26
    else:
        line = [(-half+4, 10.6), (-q-1, 10.6), (-q+30, 32), (-q+52, 39), (q-52, 39), (q-30, 32), (q+1, 10.6), (half-4, 10.6)]
        bend = 40
    path = smooth_path([(s, 0, h) for s, h in line], 2.5, bend)
    inner = path[(np.abs(path[:, 0]) < q+9)]
    # Local (s, t, h): bara este neagră, cu trei nervuri pe spate. Inserția iese cu 0,7 mm.
    bar = [(-8.5, -.5), (-7.5, .3), (7.5, .3), (8.5, -.5), (8.5, -6), (6.5, -8), (4, -8), (3.6, -7), (1.6, -7), (1.2, -8), (-1.2, -8),
           (-1.6, -7), (-3.6, -7), (-4, -8), (-6.5, -8), (-8.5, -6)]
    strap = [(-6.3, -.6), (-6.3, .5), (-5.6, 1), (5.6, 1), (6.3, .5), (6.3, -.6)]
    body = [sweep(inner, orient(inner, bar), up=(0, 1, 0))]
    insert = sweep(path, orient(path, strap), up=(0, 1, 0))
    fast = []
    for s in (1, -1):
        c = s*(half-foot/2)
        base = pillow(poly([(-foot/2, -12.5), (foot/2, -12.5), (foot/2, 12.5), (-foot/2, 12.5)], 6), 12, 3).translate([c, 0, 5.2])
        base ^= box([-300, -50, 0], [300, 50, 50])
        base -= slab2(poly([(-foot/2+3, -9.5), (foot/2-3, -9.5), (foot/2-3, 9.5), (-foot/2+3, 9.5)], 4), -5, 8.2).translate([c, 0, 0])
        # Placa din talpă cu gaura șurubului și știftul conic.
        pad = slab2(poly([(-14, -7.5), (14, -7.5), (14, 7.5), (-14, 7.5)], 1.5), 1, 3).translate([c, 0, 0])
        pad += cylinder([c+s*9, 0, 1.2], [c+s*9, 0, -5], 3, .8, 20)
        pad -= cylinder([c-s*3, 0, -9], [c-s*3, 0, 9], 2.9, n=20)
        body += [base, pad]
        hexagon = cylinder([c-s*3, 0, 3], [c-s*3, 0, 6.6], 5, n=6)+cylinder([c-s*3, 0, 3], [c-s*3, 0, 3.7], 6.4, n=28)
        clip = slab2(poly([(-7, -7), (7, -7), (7, 7), (-7, 7)], 1), -2.4, -1.4).translate([c-s*3, 0, 0])
        fast += [hexagon+cylinder([c-s*3, 0, -11], [c-s*3, 0, 3.2], 2.5, n=20), clip]
    if hook:
        # Cârligul de haine îmbracă bara la o treime de capătul din față.
        c = -.13*length
        band = slab2(poly([(-10.3, -10), (10.3, -10), (10.3, 2.6), (-10.3, 2.6)], 2.5)-poly([(-8.6, -8.2), (8.6, -8.2), (8.6, 1.1), (-8.6, 1.1)], 1.5), -4.5, 4.5)
        body.append(place(band, [c, 0, 38], [0, 1, 0], [0, 0, 1], [1, 0, 0]))
        j = smooth_path([(c, -9.3, 34), (c, -13, 30), (c, -13.5, 20), (c, -19, 17), (c, -23, 23)], 1.4, 5)
        body.append(sweep(j, rounded(2.6, 7, 1.2, 4), up=(1, 0, 0)))
    side_axis = b*side                                # t pozitiv spre ușă pe ambele părți
    put = lambda s: place(s, o, a, side_axis, n)
    return [put(s) for s in body], put(insert), [put(s) for s in fast]


def orient(path, profile):
    """Trece profilul (t, h) în reperul lui `sweep`, unde prima axă este −h."""
    return np.array([(-h, t) for t, h in np.asarray(profile, float)])


# --- căptușeala ----------------------------------------------------------------------------------------
def cut(rows, normal, d):
    """Separă triunghiuri cu atribute după planul normal·p = d. Întoarce (≥ d, < d)."""
    out = ([], [])
    for tri in rows:
        h = tri[:, :3]@normal-d
        for keep, sign in ((0, 1), (1, -1)):
            g, points = h*sign, []
            for i in range(3):
                j = (i+1) % 3
                if g[i] >= 0:
                    points.append(tri[i])
                if g[i]*g[j] < 0:
                    points.append(tri[i]+(tri[j]-tri[i])*g[i]/(g[i]-g[j]))
            out[keep].extend(np.array([points[0], points[k], points[k+1]]) for k in range(1, len(points)-1))
    return out


def trim_liner(atlas, liner):
    """Taie căptușeala sub traversă și lasă o fereastră pentru soclul plafonierei spate."""
    p, = atlas.parts(938)
    v, n, f, c, uv = atlas.data_of(p)
    k = c.shape[1]
    rows = np.c_[v, n, c][f]
    rows = cut(rows, np.array([1., 0, 0]), REAR-3)[0]
    kept, rest = [], rows
    for normal, d in (((-1, 0, 0), -(DOME-17)), ((1, 0, 0), DOME+17), ((0, 0, -1), 60), ((0, 0, 1), 72)):
        a, rest = cut(rest, np.array(normal, float), d)
        kept += a
    # Benzile cusute: tăieturi dese numai în jurul fiecărui arc.
    band = []
    for x in SEAMS:
        a, rest = cut(kept, np.array([1., 0, 0]), x+BAND)
        strip, b = cut(rest, np.array([1., 0, 0]), x-BAND)
        kept = a+b
        for axis, at in ((0, x+np.arange(-6, 7, 3.)), (2, (-REACH, 8-REACH, REACH-8, REACH))):
            for d in at:
                strip = sum(cut(strip, np.eye(3)[axis], d), [])
        band += strip
    band = np.array(band)
    band = band[np.linalg.norm(np.cross(band[:, 1, :3]-band[:, 0, :3], band[:, 2, :3]-band[:, 0, :3]), axis=1) > 1e-4]
    center = band[:, :, :3].mean(1)
    x0 = np.array(SEAMS)[np.abs(center[:, :1]-np.array(SEAMS)).argmin(1)][:, None]
    s, end = (band[:, :, 0]-x0)/BAND, np.clip((REACH-np.abs(band[:, :, 2]))/8, 0, 1)
    band[:, :, 1] -= 2.1*(1-s**4)*end
    # Normala urmează bombarea; muchiile benzii rămân vii.
    sign = np.sign(band[:, :, 4])
    band[:, :, 3] -= 2.1*4*s**3/BAND*end*sign
    rows = np.vstack([np.array(kept), band])
    area = np.linalg.norm(np.cross(rows[:, 1, :3]-rows[:, 0, :3], rows[:, 2, :3]-rows[:, 0, :3]), axis=1)
    rows = rows[area > 1e-4]
    data, index = np.unique(rows.reshape(-1, 6+k).round(4), axis=0, return_inverse=True)
    normals = data[:, 3:6]/np.linalg.norm(data[:, 3:6], axis=1)[:, None]
    atlas.parts(938)[:] = [atlas.primitive(p['material'], data[:, :3], normals, index.reshape(-1, 3), color=data[:, 6:])]
    # Tighelul de pe muchia din față a fiecărei benzi.
    thread = [box([x-BAND-.8, float(liner(x-BAND, z))-.45, z-1.4], [x-BAND+.1, float(liner(x-BAND, z))+.15, z+1.4])
              for x in SEAMS for z in np.arange(-REACH+10, REACH-9, 5.)]
    v, n, f = merge(*[mesh(s, 38) for s in thread])[:3]
    shade = np.tile([.8, .8, .8, 1.], (len(v), 1))[:, :k]
    atlas.parts(938).append(atlas.primitive(p['material'], v, n, f, color=shade))


def shift(atlas, i, choose, move):
    """Mută componentele separate alese după centrul lor."""
    count = 0
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, uv = atlas.data_of(p)
        _, w = np.unique(v.round(3), axis=0, return_inverse=True)
        w = w.ravel()
        label = np.arange(w.max()+1)
        while True:
            low = label[w[f]].min(1)
            new = label.copy()
            np.minimum.at(new, w[f].ravel(), np.repeat(low, 3))
            new = new[new]
            if (new == label).all():
                break
            label = new
        v = np.array(v, float)
        for g in np.unique(label):
            at = label[w] == g
            center = (v[at].min(0)+v[at].max(0))/2
            if choose(center):
                v[at] += move
                count += 1
        atlas.parts(i)[k] = atlas.primitive(p['material'], v, n, f, color=c, uv=uv)
    return count


def update(atlas):
    triangles = np.concatenate([atlas.data_of(p)[0][atlas.data_of(p)[2]] for p in atlas.parts(938)]).astype(float)
    liner = Liner(triangles)

    def put(i, groups):
        atlas.parts(i)[:] = [atlas.primitive(m, *merge(*[s if isinstance(s, tuple) else mesh(s, 12 if m == LENS else 38) for s in items]))
                             for m, items in groups.items()]
    put(903, {VINYL: [header(liner)]})
    left = visor(liner)
    for pad, base, side in ((899, 900, lambda s: s), (901, 902, flip)):
        put(pad, {VINYL: [side(left['pad'])], MATT: [side(left['frame']), side(left['pin'])], GLASS: [side(left['pane'])]})
        put(base, {MATT: [side(left['plate']), side(left['latch'])], BLACK: [side(left['rod'])], STEEL: [side(h) for h in left['heads']]})
    put(904, mirror_plate(liner))
    put(905, mirror(liner))
    put(906, front_lamp(liner))
    put(907, rear_lamp(liner))
    put(908, cable(liner))
    body, inserts, fast = [], [], []
    for args in HANDLES:
        a, b, c = grab(liner, *args)
        body += a
        inserts.append(b)
        fast += c
    put(909, {BLACK: body, CLOTH: inserts})
    put(910, {STEEL: fast})
    trim_liner(atlas, liner)
    assert shift(atlas, 939, lambda c: c[0] < 0, [95, 4.5, 0]) == 1
    assert shift(atlas, 940, lambda c: c[0] < -200, [0, 13, 0]) == 2
    slot = atlas.g['materials'][CLOTH]
    assert slot['name'] == 'Plafon textil'
    slot['pbrMetallicRoughness']['baseColorFactor'] = [*CLOTH_COLOR, 1]
    return LABELS
