"""Căptușelile pasajelor față (88/015:41), câte o piesă întreagă pe roată, cu garnitura, piulițele și șurubul lor (88/015:53, 56, 59, 65).

Forma vine din piesele demontate 54218 (201 884 01 35, stânga, 1989) și 54217 (201 884 02 35, dreapta) de la Classic Mercedes Parts: bandă cu
două nervuri lângă marginea dinspre motor, buză tăiată în segmente, urechi cu găuri pătrate, buzunar în spate sus, treaptă și limbă în față.
Reperul desfășurat: s = lungimea pe arc, din față spre spate; z = spre exteriorul mașinii; h = în afara roții. Toate cotele sunt estimate.
Marginea dinspre motor se așază pe tabla din model, iar cea din afară rămâne unde o punea V50, la 3 mm sub aripă. Părțile sunt oglindite, cu
excepția zonei de lângă locașul bateriei, unde tabla din dreapta este mai aproape de roată.
"""
import numpy as np
from bay import letters
from kit import A, cylinder, ease, nut, union
from manifold3d import CrossSection, Manifold, Mesh
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
from solid import smooth_path
from raza import Rays
from base import module

PLASTIC, RUBBER, HARD, STEEL, DUST = 135, 14, 4, 3, 235
T = 2.2
PATH = module('arches', 'v42', 'arches_v42').PATH
line = smooth_path([(x, y, 0) for x, y in PATH], 5, 60)[:, :2]
arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
_t = np.gradient(line, axis=0)
_t /= np.linalg.norm(_t, axis=1)[:, None]
_t = gaussian_filter1d(_t, 5, axis=0, mode='nearest')
_t /= np.linalg.norm(_t, axis=1)[:, None]
END = arc[-1]

# urechile: poziția pe arc, cât urcă gaura față de bandă, jumătatea lățimii
TABS = {'A': (418, 29, 40), 'B': (548, 32, 38), 'C': (648, 52, 36), 'D': (921, 24, 34), 'E': (1032, 15, 36)}
STEP, NECK = 163., 92.                                       # treapta de la spoiler și gâtul limbii
POCKET = (782., 893.)
SCREW = (1222., 784.)
HEX = (74., 652.)


def place(s, z, h):
    """Din reperul desfășurat în mașină."""
    s = np.asarray(s, float)
    p = np.stack([np.interp(s, arc, line[:, k]) for k in (0, 1)], -1)
    t = np.stack([np.interp(s, arc, _t[:, k]) for k in (0, 1)], -1)
    t /= np.linalg.norm(t, axis=-1, keepdims=True)
    h = np.asarray(h, float)
    return np.stack([p[..., 0]-t[..., 1]*h, p[..., 1]+t[..., 0]*h, np.broadcast_to(z, s.shape)], -1)


def bend(solid):
    """Îndoaie forma pe arc; fețele plane se împart întâi, ca banda să rămână rotundă."""
    # reperul (s, z, h) este de sens opus celui al mașinii; oglindirea ține fețele spre afară
    return solid.refine_to_length(9.).mirror((0, 1, 0)).warp_batch(lambda v: place(np.asarray(v)[:, 0], -np.asarray(v)[:, 1], np.asarray(v)[:, 2]))


def base(s, z):
    """Relieful benzii: ridicarea de deasupra amortizorului, buzunarul, cuta de după urechea C și blocul de pe piciorul din spate."""
    h = 13*ease(520, 600, s)*(1-ease(700, 775, s))
    h = h-6*ease(712, 740, s)*(1-ease(740, 752, s))*(1-ease(745, 805, z))
    a, b = POCKET                                            # intră lin din față și cade abrupt în spate
    edge = 772-60*np.sqrt(1-np.clip((s-a)/52, 0, 1)*(2-np.clip((s-a)/52, 0, 1)))
    h = h-42*ease(a-4, a+62, s)**.8*(1-ease(b-19, b, s))*(1-ease(edge-26, edge, z))
    h = h-13*ease(958, 976, s)*(1-ease(1062, 1082, s))*ease(640, 654, z)*(1-ease(728, 744, z))
    h = h-15*ease(262, 300, s)*(1-ease(330, 372, s))*ease(715, 745, z)                  # pe sub capătul barei
    return h+7*(1-ease(NECK-6, NECK+5, s))


def height(s):
    """Cât urcă buza dinspre motor peste bandă."""
    h = 21-7*ease(700, 780, s)+0*s
    for c, up, w in TABS.values():
        h = np.maximum(h, h+(up+13-h)*np.clip((w+12-np.abs(s-c))/12, 0, 1))
    return h


class Side:
    """Tabla și marginea din afară, măsurate pe o parte a modelului."""

    def __init__(self, atlas, side):
        self.side = side
        rays = Rays(atlas, (64, 65, 66, 1197) if side > 0 else (69, 70, 71), 2)      # 1197, cablul de masă, iese prin tablă în stânga
        s = np.arange(0, END, 8.)
        floor = np.where(s < 380, 595.4, 664.4)*(1-ease(728, 786, s))+594.6*ease(728, 786, s)
        low = np.array([np.asarray(floor)]*1)[0].copy()
        for k, q in enumerate(s):
            h0 = float(base(q, 640.))
            for h in np.linspace(h0-4, h0+float(height(q))+3, 9):
                x, y, _ = place(q, 0., h)
                z = side*rays.all(x+.137, y+.119)
                z = z[(z > 420) & (z < 720)]
                if len(z):
                    low[k] = max(low[k], z.max())
        self.s, self.z = s, gaussian_filter1d(maximum_filter1d(low, 7), 1.2, mode='nearest')
        v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1098)])*[1, 1, side]
        v = v[v[:, 2] > 700]
        k = cKDTree(line).query(v[:, :2])[1]
        rim = np.array([v[np.abs(arc[k]-q) < 14, 2].max() for q in s])
        self.rim = gaussian_filter1d(-maximum_filter1d(-rim, 5), 1.2, mode='nearest')

    def inner(self, s):
        return np.interp(s, self.s, self.z)

    def outer(self, s):
        """Marginea tablei; lângă C banda se lățește cu vreo 8 mm, ca în fotografie."""
        return np.interp(s, self.s, self.rim)-8-7*(1-ease(590, 625, s))


def tubes(points, r=1.):
    return union([Manifold.batch_hull([Manifold.sphere(r, 8).translate(tuple(p)), Manifold.sphere(r, 8).translate(tuple(q))]) for p, q in zip(points, points[1:])])


def shell(q):
    """Placa subțire în reperul desfășurat, cu tăieturile ei; o îndoaie `bend`."""
    s = np.arange(0, END+.1, 2.6)
    zi, zo, H = q.inner(s)+3.8, q.outer(s), height(s)
    n = len(s)
    z, h = [], []

    def add(a, b):
        z.append(np.broadcast_to(a, n))
        h.append(np.broadcast_to(b, n))
    add(zi-2.6, H+7.)                                        # buza care apasă pe tablă
    add(zi-.6, H+1.)
    add(zi, H-1.)
    for k in np.linspace(.86, .2, 6):
        add(zi, 4+(H-4)*k)
    add(zi+.4, 2.6)
    add(zi+1.6, .8)
    add(zi+4, 0.)
    for c in (11., 21.):                                     # cele două nervuri de lângă muchie
        for d, r in ((-3.4, 0), (-1.6, 1.8), (0, 2.6), (1.6, 1.8), (3.4, 0)):
            add(zi+c+d, r)
    a, b = zi+27, zo-17
    for k in np.linspace(0, 1, 34):
        add(a+(b-a)*k, 0.)
    add(zo-14.5, .6)                                         # treapta buzei din afară și jgheabul garniturii
    add(zo-12.5, 3.4)
    add(zo-10, 4.)
    add(zo-5, 4.)
    add(zo-3, 3.4)
    add(zo-1.4, .8)
    add(zo, .4)
    z, h = np.array(z).T, np.array(h).T
    S = np.broadcast_to(s[:, None], z.shape)
    h = h+base(S, z)
    p = np.stack([S, z, h], -1)
    d = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0))
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    d *= np.sign(d[:, 30:31, 2:3])                           # grosimea merge în afara roții
    m = z.shape[1]
    v = np.vstack([p.reshape(-1, 3), (p+d*T).reshape(-1, 3)])
    k = np.arange(n*m).reshape(n, m)
    f = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)
    f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    r = np.r_[k[0, :-1], k[:-1, -1], k[-1, :0:-1], k[:0:-1, 0]]
    w, N = np.roll(r, -1), n*m
    f = np.vstack([f, f[:, ::-1]+N, np.c_[w, r, r+N], np.c_[w, r+N, w+N]])
    solid = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    if solid.volume() < 0:
        solid = Manifold(Mesh(v.astype('f4'), f[:, ::-1].astype('u4')))
    assert solid.status().name == 'NoError' and solid.volume() > 0, solid.status()
    return solid-union(cuts(q))


def box(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return Manifold.cube(tuple(b-a)).translate(tuple(a))


def outline(points):
    """Decupaj văzut dinspre roată, prin toată grosimea."""
    c = CrossSection([points])
    return (c if c.area() > 0 else CrossSection([points[::-1]])).extrude(260).translate([0, 0, -120])


def cuts(q):
    out = []
    zi = lambda s: float(q.inner(s))+3.8
    level = lambda s: float(base(np.float64(s), 640.))
    for c, up, w in TABS.values():
        h = level(c)+up
        out.append(box((c-7, zi(c)-16, h-7), (c+7, zi(c)+9, h+7)))                          # gaura pătrată
        for e in (-1, 1):                                                                   # crestăturile din colțurile urechii
            x = c+e*(w+1)
            out.append(box((x-1.1, zi(x)-14, level(x)+float(height(x))-6), (x+1.1, zi(x)+5, level(x)+90)))
    free = lambda s: all(abs(s-c) > w+16 for c, _, w in TABS.values())
    for s in (125, 180, 235, 290, 340, 487, 742, 850, 1105):
        if free(s):                                                                         # tăieturile buzei
            out.append(box((s-1.1, zi(s)-14, level(s)+4.5), (s+1.1, zi(s)+3, level(s)+60)))
    top = 900.
    z0 = 596.
    out.append(outline([(-20, 690), (18, 690), (46, 668), (NECK, 694), (NECK+3, 716), (STEP, 716), (STEP, top), (-20, top)]))       # treapta, gâtul și limba
    out.append(outline([(-20, z0-60), (NECK-4, z0-60), (NECK-4, zi(NECK)+6), (52, zi(60)+27), (-20, zi(20)+27)]))
    out.append(outline([(1086, z0-60), (1086, zi(1086)+4), (1112, zi(1100)+34), (1168, 668), (1190, 690), (END-20, 790), (END+20, 800), (END+20, z0-60)]))   # coada ascuțită
    out.append(outline([(END-20, 790), (END-70, top), (END+20, top), (END+20, 790)]))
    out.append(cylinder((SCREW[0], SCREW[1], -20), (SCREW[0], SCREW[1], 20), 4.2, n=24))
    out.append(cylinder((HEX[0], HEX[1], -20), (HEX[0], HEX[1], 30), 4.4, n=24))
    return out


def code(q, text):
    """Codul în relief și steaua în cerc, pe fața dinspre tablă, din față spre spate: în stânga cu marginea dinspre motor în sus, în dreapta cu cea din afară."""
    k = q.side
    s0, z0 = 450, 740.+4*k
    m = np.array([[1, 0, 0, s0], [0, -k, 0, z0], [0, 0, 1, T]], float)
    c = (s0-11, 740.)
    ring = [(c[0]+6*np.cos(a), c[1]+6*np.sin(a), T) for a in np.linspace(0, 2*np.pi, 25)]
    star = [[(*c, T), (c[0]+6*np.cos(a), c[1]-k*6*np.sin(a), T)] for a in np.radians((90, 210, 330))]
    return [letters(text, m, 8., .7, .11)]+[tubes(p, .45) for p in [ring, *star]]


def fasteners(q):
    """Garnitura 53, șase piulițe de plastic 56, șurubul 59 și piulița-clemă 65."""
    seal, nuts, bolt, clip = [], [], [], []
    s = np.arange(STEP+2, 1180, 6.)                      # sub 1180 începe pragul 1099
    zo = q.outer(s)
    lim = np.interp(s, q.s, q.rim)-1.8
    ring = [(-9.5, 7.6), (-9.5, 10.4), (-4, 11.4), (0, 10.6), (2, 8), (2, -2), (.6, -2), (.4, 3.2), (-.6, 6.4), (-4, 7.4)]
    prof = np.array([[(x, zo[k]+(u if u < 0 else u*(lim[k]-zo[k])/2), h+float(base(x, 800.))) for u, h in ring] for k, x in enumerate(s)])
    from solid import loft
    seal.append(bend(loft(list(prof))))
    for key, (c, up, w) in TABS.items():
        h = float(base(np.float64(c), 640.))+up
        z = float(q.inner(c))+3.8
        o = place(c, z, h)
        out = A(0, 0, 1)
        # flanșa are 26 mm; hexagonul și gâtul sunt turnate cu ea, iar prezonul vine din tablă
        # fața dinspre roată a urechii este chiar planul z
        nuts.append(cylinder(o+out*.3, o+out*2.6, 13, 12.4, n=40)+nut(o+out*2.5, o+out*11.5, 13)+cylinder(o+out*11.4, o+out*14, 4.6, 3.8, n=24)+box((-6.4,)*3, (6.4,)*3).translate((0, 0, 0)).scale((1, 1, .28)).translate(tuple(o+out*-.9))
                    -cylinder(o-out*4, o+out*12, 2.6, n=16))
        nuts.append(cylinder(o-out*5.2, o+out*10, 2.5, n=16))
    s0, z0 = HEX                                             # a șasea stă pe limba din față, cu fața spre roată
    o = place(s0, z0, float(base(np.float64(s0), z0)))
    d = -(place(s0, z0, 10.)-place(s0, z0, 0.))/10
    nuts.append(cylinder(o+d*.2, o+d*2.4, 13, 12.4, n=40)+nut(o+d*2.3, o+d*12, 13)+cylinder(o+d*11.9, o+d*14.5, 4.6, 3.8, n=24)+cylinder(o-d*2.6, o+d*1, 4.2, n=24)-cylinder(o-d*3, o+d*12, 2.6, n=16))
    s0, z0 = SCREW
    o = place(s0, z0, float(base(np.float64(s0), z0)))
    d = (place(s0, z0, 0.)-place(s0, z0, 10.))/10
    slot = Manifold.cube((20, 1.4, 6), True).rotate([0, 0, 0])+Manifold.cube((1.4, 20, 6), True)
    from forms import frame
    head = cylinder(o+d*.1, o+d*1.6, 9, n=36)+cylinder(o+d*1.5, o+d*4.4, 5.6, 4.2, n=30)
    x = np.cross(d, A(0, 0, 1))
    bolt.append(head-(slot ^ Manifold.cube((6.4, 6.4, 6), True)).transform(frame(o+d*4.6, x, A(0, 0, 1)))+cylinder(o-d*9.6, o+d*.5, 2.4, n=18))
    u = np.array([x, A(0, 0, 1), d]).T
    leaf = box((-9, -8, -4.6), (9, 14, -3.4))+box((-9, -8, -7.6), (9, 14, -6.4))+box((-9, -8, -7.6), (9, -6.8, -3.4))     # calcă pe marginea pragului
    clip.append((leaf-cylinder((0, 0, -9), (0, 0, 0), 2.6, n=18)).transform(np.c_[u, o]))
    return {RUBBER: seal, HARD: nuts, STEEL: bolt+clip}


_done = {}


def before(atlas):
    _done['q'] = {side: Side(atlas, side) for side in (1, -1)}


def parts():
    from ducting import flip
    out = {}
    for i, j, side, text in ((563, 564, 1, '2018840135'), (558, 559, -1, '2018840235')):
        q = _done['q'][side]
        body = bend(shell(q))
        groups = fasteners(q)
        fix = lambda s: s if side > 0 else flip(s)
        assert body.volume() > 0
        out[i] = {PLASTIC: [fix(body)]+[fix(bend(t)) for t in code(q, text)]}
        out[j] = {m: [fix(s) for s in g] for m, g in groups.items()}
    return out
