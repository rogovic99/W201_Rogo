"""Inscripțiile „190 D” și „2.5” de pe capacul portbagajului, clapetele de cric din praguri și suporții de cauciuc de sub ele.

Formele și pozițiile vin din fotografiile unui 190 D 2.5 din 1991 (Bilweb Auctions: spatele drept, trei sferturi și lateralul), la scara dată de
marginile capacului (1.170 mm). Dopurile rotunde 69/060:113 (A 201 899 00 08) sunt vândute numai pentru mașinile de dinainte de facelift;
pragurile acestea au clapete aproape pătrate. Grosimea literelor, tubul din spatele clapetei și înălțimea suporților sunt estimate.
"""
import numpy as np
from base import module
from bay import area, turned
from kit import A, cylinder, hull, union
from manifold3d import CrossSection, JoinType, Manifold
from skin import mirror

CHROME, CLADDING, BLACK, RUBBER, TIN = 177, 22, 2, 14, 180
BADGE = 805.5                                              # mijlocul barei
H = 25.5
JACK = (-740., 732.)
FLAP = (57., 55., 233.)                                    # lățime, înălțime, mijlocul pe Y


def stroke(path, half, closed=False, base=1.5, top=3.2):
    """Bandă cu muchii teșite: `half` dă jumătatea lățimii fiecărui segment, iar colțurile se îmbină exact."""
    p = np.array(path, float)
    n = len(p)
    m = n if closed else n-1
    half = np.broadcast_to(half, m).astype(float)
    d = np.array([(p[(k+1) % n]-p[k])/np.linalg.norm(p[(k+1) % n]-p[k]) for k in range(m)])
    nrm = np.c_[-d[:, 1], d[:, 0]]

    def corner(k, s, f):
        """Punctul de pe marginea `s` în nodul k, la fracțiunea f din lățime."""
        a, b = (k-1) % m, k % m
        if not closed and k == 0:
            return p[0]+nrm[0]*half[0]*s*f-d[0]*half[0]*(f-1)*.6
        if not closed and k == n-1:
            return p[-1]+nrm[-1]*half[-1]*s*f+d[-1]*half[-1]*(f-1)*.6
        M = np.array([nrm[a], nrm[b]])
        if abs(np.linalg.det(M)) < 1e-3:
            return p[k]+nrm[a]*half[a]*s*f
        return np.linalg.solve(M, [nrm[a]@p[k]+half[a]*s*f, nrm[b]@p[k]+half[b]*s*f])
    out = []
    for k in range(m):
        j = (k+1) % n
        low = [corner(q, s, 1.) for q in (k, j) for s in (-1, 1)]
        high = [corner(q, s, .42) for q in (k, j) for s in (-1, 1)]
        out.append(hull([(*q, z) for q in low for z in (-1.5, base)]+[(*q, top) for q in high]))
    return union(out)


V, W = 4.1, 2.6                                            # jumătățile traseelor verticale și orizontale


def bent(path, half, r=5.5, closed=False, n=5):
    """Traseu cu colțuri rotunjite; lățimea trece treptat de la un segment la altul."""
    p = np.array(path, float)
    m = len(p)
    pts, wide = [], []
    for k in range(m):
        if not closed and k in (0, m-1):
            pts.append(p[k])
            wide.append(half[min(k, m-2)])
            continue
        a, b = p[k-1]-p[k], p[(k+1) % m]-p[k]
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        q = min(r, la*.48, lb*.48)
        A0, B0 = p[k]+a/la*q, p[k]+b/lb*q
        h0, h1 = half[k-1], half[k % len(half)]
        for t in np.linspace(0, 1, n):
            c = p[k]*.75+(A0+B0)*.125                       # colț puțin mai plin decât un arc de parabolă
            pts.append((1-t)**2*A0+2*t*(1-t)*c+t*t*B0)
            wide.append(h0*(1-t)+h1*t)
    wide = np.array(wide)
    seg = (wide+np.roll(wide, -1))/2
    return stroke(pts, seg if closed else seg[:-1], closed)


def glyph(c):
    w = 35.
    if c == '0':
        return bent([(V, W), (w-V, W), (w-V, H-W), (V, H-W)], [W, V, W, V], 6.5, True)
    if c == '9':
        return bent([(2, W), (w-V, W), (w-V, H-W), (V, H-W), (V, 9.8), (w-5, 9.8)], [W, V, W, V, W], 6)
    if c == '1':
        return stroke([(16.6, 0), (16.6, H)], 4.2)+bent([(1.8, 15.2), (9, 21.4), (15, H-W)], [2.8, 2.6], 4)
    if c == 'D':
        w = 36.5
        return stroke([(V, 0), (V, H)], V)+bent([(V, H-W), (w-V, H-W), (w-V, W), (V, W)], [W, V, W], 7.5)
    if c == '2':
        return bent([(1.8, 18.4), (5.6, H-W), (w-V, H-W), (w-V, 14.2), (V+.4, 9.4), (V+.4, W)], [2.6, W, V, 2.8, V], 5.5)+stroke([(.4, W), (w, W)], W)
    if c == '5':
        w = 36.5
        return stroke([(3.6, H-W), (w-1, H-W)], W)+stroke([(V, H), (V, 12)], V)+bent([(V, 14.6), (w-V, 14.6), (w-V, W), (4.6, W), (1.4, 5.6)], [W, V, W, 2.4], 6)
    return turned([(-1.5, .1), (-1.5, 4), (1.2, 4), (2.6, 3), (3.4, 1.2), (3.5, .1)], (4, 4, 0), (0, 0, 1), 28)


def surface(atlas):
    """x-ul feței capacului (874) în punctul (y, z)."""
    t = []
    for p in atlas.parts(874):
        v, n, f, color, uv = atlas.data_of(p)
        q = v[f]
        t.append(q[(q[:, :, 0].min(1) > 2100) & (q[:, :, 1].max(1) > 795) & (q[:, :, 1].min(1) < 850)])
    t = np.concatenate(t)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    d = (b[:, 1]-a[:, 1])*(c[:, 2]-a[:, 2])-(b[:, 2]-a[:, 2])*(c[:, 1]-a[:, 1])
    ok = np.abs(d) > 1e-6
    a, b, c, d = a[ok], b[ok], c[ok], d[ok]

    def at(y, z):
        u = ((y-a[:, 1])*(c[:, 2]-a[:, 2])-(z-a[:, 2])*(c[:, 1]-a[:, 1]))/d
        w = ((b[:, 1]-a[:, 1])*(z-a[:, 2])-(b[:, 2]-a[:, 2])*(y-a[:, 1]))/d
        m = (u >= -1e-6) & (w >= -1e-6) & (u+w <= 1+1e-6)
        return (a[m, 0]+u[m]*(b[m, 0]-a[m, 0])+w[m]*(c[m, 0]-a[m, 0])).max()
    return at


def badge(at, text, width, z0):
    """Literele pe bară; marginea din stânga (văzută din spate) stă la z0."""
    s = stroke([(0, 0), (width, 0)], 2.7, base=1.4, top=2.9)
    for c, u in text:
        s += glyph(c).translate([u, 2.4, 0])
    ys, zs = np.array([800.5, 812., 836.]), np.linspace(z0+1, z0-width-1, 5)
    grid = np.array([[at(y, z) for z in zs] for y in ys])
    zs, grid = zs[::-1], grid[:, ::-1]

    def place(p):
        y, z = p[:, 1]+BADGE, z0-p[:, 0]
        col = np.array([np.interp(z, zs, g) for g in grid])
        i = np.clip(np.searchsorted(ys, y)-1, 0, 1)
        k = np.arange(len(y))
        w = (y-ys[i])/(ys[i+1]-ys[i])
        return np.c_[col[i, k]*(1-w)+col[i+1, k]*w+p[:, 2], y, z]
    return s.refine_to_length(12).warp_batch(place)


def rounded(w, h, r):
    return CrossSection.square([w-2*r, h-2*r], True).offset(r, JoinType.Round, 2., 32)


def sills():
    """Pragul fără conturul vechi, cu goluri pentru clapete, clapetele și tuburile cricului."""
    sides = module('sides', 'v42')
    full = sides.loft(sides.rings())
    sides.JACK = ()
    shell = sides.sill()
    skin = lambda a, b: full.translate([0, 0, a])-full.translate([0, 0, b])
    flaps, tubes, rests = [], [], []
    for x in JACK:
        w, h, y = FLAP
        hole = rounded(w, h, 5).extrude(90).translate([x, y, 770])
        lid = rounded(w-1.4, h-1.4, 4.4)-rounded(13, 5, 1.2).translate([-6, -h/2+1.6])
        shell -= hole ^ skin(2, -9)
        flaps.append((lid.extrude(90).translate([x, y, 770]) ^ skin(0, -2.2))+(rounded(w-12, h-14, 3)-rounded(w-16, h-18, 2)).extrude(90).translate([x, y, 770]) ^ skin(-2., -7))
        tubes.append(cylinder((x, y, 762), (x, y, 812), 17, n=40)-cylinder((x, y, 760), (x, y, 815), 14.6, n=40)+(cylinder((x, y, 762), (x, y, 764), 27, n=40)-cylinder((x, y, 760), (x, y, 766), 14.6, n=40)))
    return shell, flaps, tubes


def rest(x, y):
    """Suport de cauciuc 68/030:56: corp rotund, umăr și ciupercă prinsă în gaura podelei."""
    return turned([(-19, .1), (-19, 24), (-16, 28.5), (-8, 31), (-1, 30), (0, 27), (0, 13), (4, 13), (5, 16.5), (8, 16.5), (13, 11), (13, .1)], (x, y, 748), (0, 1, 0), 40)


RESTS = {-740: 173., 732: 184.}                             # talpa podelei în dreptul fiecărui suport


def parts():
    import noduri
    shell, flaps, tubes = sills()
    rear, front = shell.trim_by_plane([1, 0, 0], -802.), shell.trim_by_plane([-1, 0, 0], 802.)
    both = lambda q: [*q, *[mirror(s) for s in q]]
    return {
        1099: {CLADDING: both([front])}, 1408: {CLADDING: [rear], BLACK: tubes}, 1407: {CLADDING: [mirror(rear)], BLACK: [mirror(s) for s in tubes]},
        noduri.ID['clapete_cric']: {CLADDING: both(flaps)},
        noduri.ID['suporti_cric']: {RUBBER: both([rest(x, y) for x, y in RESTS.items()])},
    }


def patch(atlas):
    from forms import mesh
    import noduri
    at = surface(atlas)
    for key, text, width, z0 in (('sigla190', [('1', 4.3), ('9', 36.5), ('0', 82.8), ('D', 140)], 182, 559.), ('sigla25', [('2', 3.3), ('.', 47), ('5', 64)], 104.5, -451.5)):
        atlas.parts(noduri.ID[key])[:] = [atlas.primitive(CHROME, *mesh(badge(at, text, width, z0), 24))]
