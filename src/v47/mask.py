"""Masca radiatorului: rama 709, inserția 710, baghetele 711–713, prinderile 716. Planșa EPC 88/135.

Fotografii: 190 D 1992 văzut din față (Anglia Car Auctions) și setul de baghete 54563 (Classic Mercedes Parts).
Din prima se citesc: laturile care se apropie în jos, cele trei câmpuri egale cu câte patru lamele, nervurile la circa 23 mm,
baghetele de circa 5 mm și cea verticală de circa 8 mm. Planul și curbura rămân cele din V42; adâncimile sunt estimate.
"""
from scipy.interpolate import PchipInterpolator

from materials import *
from glass import *

CHROME, SATIN, BACK, GRILLE = 52, 177, 99, 223
BOTTOM, TOP = 566., 759.                                   # deschiderea ramei
STRIPS = BOTTOM+(TOP-BOTTOM)/3, BOTTOM+(TOP-BOTTOM)*2/3
PITCH = (TOP-BOTTOM)/12
FINS = 23.3
OUT = PchipInterpolator([552, 567, 739, 755, 765, 775, 812], [340.5, 341.5, 358.5, 356.5, 353.4, 352.6, 353])   # față de 353 în V46
IN = PchipInterpolator([552, 575, 745, 762, 775, 812], [316.5, 318, 329, 329, 326, 322])                       # față de 322 în V46


def face(y):
    return -2136+(np.asarray(y, float)-568)*.2725


def bow(z):
    return 3.6e-4*np.asarray(z, float)**2


def narrowed(v, n):
    """Rama V46 cu laturile înclinate: 322 → IN, 353 → OUT, liniar între ele."""
    def to(p):
        a, y = np.abs(p[:, 2]), np.clip(p[:, 1], 552, 812)
        i, o = IN(y), OUT(y)
        return np.sign(p[:, 2])*np.where(a < 322, a*i/322, np.where(a < 353, i+(a-322)*(o-i)/31, o+a-353))
    z, h = to(v), .05
    dy = (to(v+[0, h, 0])-to(v-[0, h, 0]))/(2*h)
    dz = np.maximum((to(v+[0, 0, h])-to(v-[0, 0, h]))/(2*h), .2)
    m = np.c_[n[:, 0], n[:, 1]-dy*n[:, 2]/dz, n[:, 2]/dz]
    return np.c_[v[:, :2], z], m/np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]


def slats():
    items = []
    k_ = PITCH/17.75
    blade = [(0, -1.1), (0, 1.2), (13*k_, 12.6*k_), (15*k_, 11.4*k_), (2.2, -1.1)]
    web = CrossSection([[(4, 17*k_), (9, 8.5*k_), (15, 11.5*k_), (21, 21*k_), (9, 22*k_)]])
    for k in range(12):
        y0 = BOTTOM+k*PITCH+.4
        wide = float(IN(y0))+1
        items.append(loft([[(face(y0)+bow(z)+x, y0+y, z) for x, y in blade] for z in np.linspace(-wide, wide, 29)]))
        if k == 11:
            continue
        for z in (np.arange(-14, 14)+.5)*FINS:
            items.append(web.extrude(1.8).translate([float(face(y0)+bow(z)), y0, z-.9]))
    return items


def back():
    p = [(27, 558), (30, 558), (30, 766), (27, 766)]
    return loft([[(face(y)+bow(s*IN(y))+x, y, s*(IN(y)+2)) for x, y in p] for s in np.linspace(-1, 1, 19)])


def bead():
    """Listelul subțire de pe muchia deschiderii, cu colțurile rotunjite."""
    lo, hi = BOTTOM+.5, TOP-.5
    p = ring([(-IN(lo)+1.5, lo), (IN(lo)-1.5, lo), (IN(hi)-1.5, hi), (-IN(hi)+1.5, hi)], 9, 7)
    q = np.vstack([np.linspace(a, b, max(int(np.linalg.norm(b-a)/16), 1), endpoint=False) for a, b in zip(p, np.roll(p, -1, 0))])
    path = np.c_[face(q[:, 1])-3.4+bow(q[:, 0]), q[:, 1], q[:, 0]]
    t = np.roll(path, -1, 0)-np.roll(path, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t, [1., 0, 0])
    u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(u, t)
    a = np.linspace(0, 2*np.pi, 10, endpoint=False)
    return loft([c+1.9*(np.cos(a)[:, None]*i+np.sin(a)[:, None]*j) for c, i, j in zip(path, u, w)], closed=True)


CROWN = np.array([(-5, -.7), (-5, .7), (-4.2, 1.9), (-2.4, 2.6), (5, 2.6), (5, -2.6), (-2.4, -2.6), (-4.2, -1.9)])


def strip(y, side):
    z = np.linspace(4.2, float(IN(y))-1.2, 25)*side
    return loft([[(face(y)+bow(q)+a, y+b, q) for a, b in CROWN] for q in z])


def post():
    return loft([[(face(y)-2.2+a*1.1, y, b*1.55) for a, b in CROWN] for y in np.linspace(563, 762, 9)])


def update(atlas):
    parts = atlas.g['meshes'][atlas.g['nodes'][709]['mesh']]['primitives']
    out = []
    for p in parts:
        v, n, f, *_ = atlas.data_of(p)
        if p['material'] == CHROME and np.ptp(v[:, 1]) > 200 and v[:, 1].max() > 795 and abs(v[:, 2]).max() < 325:   # listelul vechi și medalionul
            p = atlas.keep(p, (abs(v[f][:, :, 2]).max(1) < 25) & (v[f][:, :, 1].min(1) > 764))
            out.append(p)
            continue
        if p['material'] == CHROME:
            v, n = narrowed(v, n)
            p = atlas.primitive(p['material'], v, n, f, *atlas.data_of(p)[3:])
        out.append(p)
    put(atlas, 709, {CHROME: [bead()]}, out)
    put(atlas, 710, {GRILLE: [merge(*[mesh(s, 34) for s in slats()])], BACK: [back()]})
    put(atlas, 711, {CHROME: [strip(y, 1) for y in STRIPS]})
    put(atlas, 712, {CHROME: [strip(y, -1) for y in STRIPS]})
    put(atlas, 713, {CHROME: [post()]})
    node = atlas.g['meshes'][atlas.g['nodes'][716]['mesh']]
    for j, p in enumerate(node['primitives']):
        v, n, f, *rest = atlas.data_of(p)
        w = narrowed(v, n)[0]
        for s in (1, -1):                                  # clemele se mută întregi
            k = v[:, 2]*s > 300
            if k.any():
                v = np.where(k[:, None], v+[0, 0, (w[k]-v[k])[:, 2].mean()], v)
        node['primitives'][j] = atlas.primitive(p['material'], v, n, f, *rest)
