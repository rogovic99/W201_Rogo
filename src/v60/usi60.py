"""Foliile și plăcile amortizoare ale ușilor, burdufurile cablurilor.

Foliile (72/200:5, 73/075:5) și plăcile (72/200:8, 73/075:8) au conturul din planșe; nu am găsit fotografii, deci locul exact și grosimea sunt estimate.
Burduful din față, A 124 821 01 97: classicmercedesparts 54095, dintr-un 190 E din 1989 (oval, patru pliuri, flanșă lată cu inel de prindere). La mașina
reală trece pe deasupra opritorului ușii; aici stă la trecerea existentă, sub opritor, fiindcă balamalele modelului sunt mai apropiate. Burduful din
spate, A 126 821 02 97: rotund, cu șapte pliuri, numai după planșa 82/075: anunțul classicmercedesparts
53828 poartă codul lui, dar fotografiile arată burduful din față.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter, minimum_filter
from base import module
from bay import turned
from ducting import flip
from forms import rod
from kit import A, cylinder, sheet, unit
from materiale60 import FOIL
from noduri import ID
from raza import Rays
from solid import loft
from tabla import poly

routes = module('routes', 'v46')
RUBBER, BLACK, CABLE, FELT = 210, 4, 102, 104
FRONT = [(-770, 332), (-700, 326), (60, 326), (72, 352), (108, 372), (110, 470), (106, 560), (109, 640), (109, 688), (86, 700), (86, 786), (-120, 789), (-640, 792), (-768, 790), (-776, 700), (-764, 560), (-776, 420)]
REAR = [(322, 345), (330, 327), (800, 327), (818, 352), (838, 440), (846, 520), (866, 570), (894, 610), (948, 655), (985, 690), (1006, 716), (1006, 774), (330, 774), (318, 700), (326, 560), (316, 430)]
PANELS = {'folie_fs': (1201, 881, 1, FRONT), 'folie_fd': (1200, 875, -1, FRONT), 'folie_ss': (1203, 893, 1, REAR), 'folie_sd': (1202, 887, -1, REAR)}
_relief, _skin = {}, {}


def points(atlas, i, side, lo, hi, step=4.):
    """Puncte dese pe fețele piesei aflate în cutia dată."""
    t = np.concatenate([q[0][q[2]] for q in (atlas.data_of(p) for p in atlas.parts(i))]).astype(float)*[1, 1, side]
    t = t[((t.max(1) > lo) & (t.min(1) < hi)).all(1)]
    size = np.linalg.norm(t-np.roll(t, 1, axis=1), axis=2).max(1)
    n, out = np.clip(np.ceil(size/step), 1, 250).astype(int), []
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k+1), np.arange(k+1))
        m = a+b <= k
        a, b = a[m]/k, b[m]/k
        q = np.einsum('kj,ijl->ikl', np.c_[1-a-b, a, b], t[n == k]).reshape(-1, 3)
        out.append(q[((q > lo) & (q < hi)).all(1)])
    return np.vstack(out)


def grid_field(atlas, doors, trim, side, outline, step=5.):
    """Fața dinspre habitaclu a tablei interioare, umplută peste goluri, coborâtă cu 1 mm și ținută în spatele tapițeriei."""
    p = np.array(outline, float)
    lo, hi = p.min(0)-2*step, p.max(0)+2*step
    n = np.ceil((hi-lo)/step).astype(int)+1

    def cells(q, pick, empty):
        g = np.full(n, empty)
        k = np.round((q[:, :2]-lo)/step).astype(int)
        pick.at(g, tuple(np.clip(k, 0, n-1).T), q[:, 2])
        g[g == empty] = np.nan
        return g[tuple(distance_transform_edt(np.isnan(g), return_distances=False, return_indices=True))]
    z = cells(np.vstack([points(atlas, d, side, np.r_[lo, 738], np.r_[hi, 792]) for d in doors]), np.minimum, 1e9)
    w = cells(points(atlas, trim, side, np.r_[lo, 715], np.r_[hi, 792]), np.maximum, -1e9)
    z, w = minimum_filter(z, 3), maximum_filter(w, 3)
    h = gaussian_filter(minimum_filter(z, 9), 3.6, mode='nearest')-1                     # folia trece întinsă peste adâncituri
    h = np.minimum(np.maximum(h, np.minimum(w+.7, z-.8)), z-.8)
    return lambda u, v: map_coordinates(h, [(np.asarray(u)-lo[0])/step, (np.asarray(v)-lo[1])/step], order=1, mode='nearest')


def before(atlas):
    for key, (door, trim, side, outline) in PANELS.items():
        if side == 1:
            _relief[key] = grid_field(atlas, (door, *{1201: (753, 756), 1203: (765, 768, 1418)}[door]), trim, side, outline)
    for door, boxes in ((1201, [(-690, -120)]), (1203, [(420, 830)])):
        rays = Rays(atlas, (door,), 2)
        for a, b in boxes:
            q = np.array([[min([z for z in rays.all(x, y) if 812 < z < 842], default=np.nan) for y in np.linspace(500, 700, 6)] for x in np.linspace(a, b, 12)])
            assert np.isnan(q).mean() < .5
            _skin[door] = q[tuple(distance_transform_edt(np.isnan(q), return_distances=False, return_indices=True))]


def foil(key):
    c = poly(PANELS[key][3], 12)
    for x, y, r in ((-590, 742, 9), (-300, 742, 9)) if 'f' in key[-2:] else ((470, 740, 9), (760, 740, 9)):
        c -= poly([(x-r*2.2, y-r), (x+r*2.2, y-r), (x+r*2.2, y+r), (x-r*2.2, y+r)], 6)
    return sheet(c, _relief[key], .5, 6., .25)


def damping():
    """Plăci dreptunghiulare lipite pe dosul tablei exterioare, cu marginea de jos ușor crestată, ca în planșă."""
    out = []
    for door, a, b in ((1201, -690, -120), (1203, 420, 830)):
        q = _skin[door]
        c = poly([(a+4, 505), (a+120, 505), (a+124, 509), (a+150, 509), (a+154, 505), (b-160, 505), (b-156, 509), (b-126, 509), (b-122, 505), (b-4, 505), (b-4, 695), (a+4, 695)], 1.5)
        s = sheet(c, lambda u, v: map_coordinates(q, [(np.asarray(u)-a)/(b-a)*11, (np.asarray(v)-500)/200*5], order=1, mode='nearest')-2.2, 1.8, 24., .1)
        out += [s, flip(s)]
    return {FELT: out}


def oval(c, d, up, b, a, n=56, k=2.6):
    """Inel superoval cu semiaxele b (pe `up`) și a, în jurul lui c."""
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    w = unit(np.cross(up, d))
    f = lambda q: np.sign(q)*np.abs(q)**(2/k)
    return np.asarray(c, float)+np.outer(f(np.sin(t))*b, unit(up))+np.outer(f(np.cos(t))*a, w)


P0, P1 = A(-902.4, 515, 789), A(-850.2, 515, 778)


def front_boot():
    d, up = unit(P1-P0), A(0, 1, 0)
    end = unit(A(np.cos(np.radians(14)), 0, np.sin(np.radians(14))))                    # fața ușii, înclinată
    L = np.linalg.norm(P1-P0)
    steps = [(0, 28, 14.6), (2.6, 28, 14.6), (3, 25.6, 12.2), (7, 25, 11.6)]
    for k in range(4):
        x = 7+k*(L-14)/4
        w = (L-14)/4
        steps += [(x+w*.25, 27.6, 14.2), (x+w*.5, 28.4, 14.8), (x+w*.75, 27.6, 14.2), (x+w, 24, 11)]
    steps += [(L-3, 25.6, 11.8), (L-2.6, 28, 13.8), (L, 28, 13.8)]

    def body(shrink):
        rings = []
        for h, b, a in steps:
            t = np.clip((h-L+8)/8, 0, 1)
            rings.append(oval(P0+d*h, unit(d*(1-t)+end*t), up, b-shrink, a-shrink))
        if shrink:
            rings = [rings[0]-d*3, *rings[1:-1], rings[-1]+d*3]
        return loft(rings)
    s = body(0)-body(2)
    clip = lambda p, n, a: loft([oval(p, n, up, 29.4, a), oval(p+n*1.6, n, up, 29.4, a)])-loft([oval(p-n, n, up, 25.9, a-3.2), oval(p+n*3, n, up, 25.9, a-3.2)])
    rings = [clip(P0+d*2.8, d, 15.4), clip(P1-end*4.6, end, 14.6)]
    for p, n, a in ((P0+d*3.6, d, 15.4), (P1-end*3.8, end, 14.6)):                      # urechile inelului
        for y in (-1, 1):
            rings.append(cylinder(p+up*y*27.8-n*1.6, p+up*y*27.8+n*1.8, 2.2, n=16))
    out = {RUBBER: [s], BLACK: rings}
    return {m: q+[flip(e) for e in q] for m, q in out.items()}


R0, R1 = A(189.2, 562.4, 782), A(245, 562.4, 782)


def rear_boot():
    d = unit(R1-R0)
    L = np.linalg.norm(R1-R0)
    p = [(0, 15), (2.4, 15), (2.8, 12.4), (5, 12)]
    for k in range(7):
        x, w = 5+k*(L-10)/7, (L-10)/7
        p += [(x+w*.3, 14.6), (x+w*.6, 14.6), (x+w, 11.6)]
    p += [(L-2.8, 12.4), (L-2.4, 13.8), (L, 13.8)]
    s = turned(p, R0, d, 48)-turned([(h, r-1.8) for h, r in [(-2, 14), *p[1:-1], (L+2, 14)]], R0, d, 48)
    return {RUBBER: [s, flip(s)]}


def parts():
    out = {ID[k]: {FOIL: [foil(k)]} for k in ('folie_fs', 'folie_ss')}
    out[ID['folie_fd']], out[ID['folie_sd']] = {FOIL: [flip(foil('folie_fs'))]}, {FOIL: [flip(foil('folie_ss'))]}
    return {**out, ID['amortizoare']: damping(), ID['burduf_fata']: front_boot(), ID['burduf_spate']: rear_boot()}


# cablurile macaralelor electrice trec acum prin burdufuri până în stâlp
FRONT_CABLE = [(-811, 646, 781.5), (-822, 636, 778), (-829, 600, 773), (-834, 545, 772), (-842, 532, 775), (-852, 530.5, 777), (-880, 530.5, 783), (-903, 530, 787), (-922, 527, 786)]
REAR_OLD = [(290, 512, 797), (266, 524, 795.5), (244, 545, 794.5), (228, 558, 792), (216.5, 563.5, 790)]
REAR_CABLE = [(290, 512, 797), (273, 526, 792), (259, 548, 784), (243, 562, 781), (215, 562, 781), (186, 562, 781)]


def drop_small(atlas, i, boxes):
    """Scoate bucățile care stau în întregime într-o cutie (inelele mici ale trecerii din față)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    gone = 0
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        same = np.unique(v.round(2), axis=0, return_inverse=True)[1].ravel()
        e = np.vstack([same[f[:, [0, 1]]], same[f[:, [1, 2]]]])
        g = connected_components(coo_matrix((np.ones(len(e)), e.T), (same.max()+1,)*2), directed=False)[1][same]
        drop = np.zeros(g.max()+1, bool)
        for lo, hi in boxes:
            inside = ((v >= lo) & (v <= hi)).all(1)
            drop |= np.bincount(g, inside) == np.bincount(g)
        hit = drop[g[f[:, 0]]]
        gone += hit.sum()
        if hit.any():
            if hit.all():
                continue
            p = atlas.keep(p, ~hit)
        out.append(p)
    assert gone, i
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def patch(atlas):
    from forms import mesh, merge
    for i, path, side in ((757, FRONT_CABLE, 1), (751, FRONT_CABLE, -1)):
        s = rod(path, 3.2, 14, 14, 4)
        atlas.parts(i).append(atlas.primitive(CABLE, *merge(mesh(s if side == 1 else flip(s), 40))))
    for i, side in ((769, 1), (763, -1)):
        turn = lambda q: [(x, y, z*side) for x, y, z in q]
        routes.respan(atlas, i, atlas.parts(i)[0]['material'], turn(REAR_OLD), turn(REAR_CABLE), 4.6, 14, 14)
    drop_small(atlas, 1424, [(np.array([-912, 500, a]), np.array([-894, 534, b])) for a, b in ((770, 800), (-800, -770))]+[(np.array([-858, 497, a]), np.array([-838, 534, b])) for a, b in ((765, 800), (-800, -765))])
