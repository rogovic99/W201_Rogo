"""Montantul B sub linia geamului, retractorul și garnitura ușii din spate.

Forma urmează planșa 63/015:38 și :41, imaginile 16, 60, 61, 63, 66 și 67 (interior) ale unui 190 E 2.5-16 Evolution I de la
The MB Market, cu ușile deschise, și cantul ușii din spate 42972: flanșă subțire spre habitaclu, față pentru ochi, nas spre exterior
între uși, prag sub ochi. Balamalele din spate stau pe nas. Nu există cote; adâncimile sunt estimate din spațiul dintre uși.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shop import *
from regulator import loft_open

SEAM = 800.                                                # de aici în sus rămâne montantul din V45


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def line(*rows):
    y, v = np.array(rows, float).T
    return lambda q: np.mean([np.interp(q+d, y, v) for d in (-5, -2.5, 0, 2.5, 5)])      # racordare pe 10 mm


# Cote pe înălțime (Y, valoare), în mm. Literele sunt colțurile secțiunii, de la flanșa din față spre cea din spate.
BASE_X = line((430, 14), (560, 14), (598, 12), (629, 5), (722, 3), (736, 5), (800, 3))                 # cât ține flanșa din față
OBLIQUE_X = line((277, 189), (330, 190), (350, 189), (400, 182.5), (440, 181), (560, 181), (629, 181.2), (722, 181.2), (742, 184.4), (800, 188))
OBLIQUE_Z = line((277, 790), (440, 788), (560, 777), (600, 757), (632, 737), (720, 737), (740, 749), (762, 753), (790, 741), (800, 739.3))
NOSE_X = line((277, 193), (350, 192), (400, 186), (440, 184.6), (594, 183.6), (629, 181.2), (722, 181.2), (742, 185.4), (800, 190))
NOSE_Z = line((277, 811), (310, 806), (594, 806), (634, 800), (718, 797), (744, 795), (756, 794), (792, 740), (800, 739.3))
BACK_X = line((277, 206), (436, 206), (448, 187), (764, 187), (790, 194), (800, 194))
SHELF_Z = line((277, 768), (548, 768.4), (572, 763), (645, 763), (662, 768), (764, 768), (780, 744.5), (800, 738.8))
DROP_X = line((277, 236), (556, 236), (600, 234), (622, 232), (642, 206), (764, 206), (800, 210))
REAR_Z = line((277, 755), (588, 755), (608, 750), (650, 749.5), (668, 744), (764, 742.6), (780, 741), (800, 738.2))
LIP_X = line((277, 316), (300, 312), (320, 304), (340, 298.5), (400, 286), (440, 278), (480, 271), (520, 266), (560, 261), (620, 254), (660, 250), (700, 245.5), (740, 242.8), (800, 241))
LIP_Z = line((277, 762), (660, 762), (700, 758), (740, 753), (764, 749), (780, 744.5), (800, 738.8))


def rounded(q, r=3.2, n=4):
    """Colțuri racordate, cu același număr de puncte pe fiecare secțiune."""
    out = []
    for k in range(len(q)):
        a, p, b = q[k-1], q[k], q[(k+1) % len(q)]
        da, db = np.linalg.norm(a-p), np.linalg.norm(b-p)
        u, w = p+(a-p)*min(r, .42*da)/da, p+(b-p)*min(r, .42*db)/db
        for t in np.linspace(0, 1, n):
            out.append((1-t)**2*u+2*t*(1-t)*p+t*t*w)
    return np.array(out)


INWARD = 38.                                               # cu atât intră spre habitaclu flanșa din față în dreptul broaștei, față de V45
DEEP = PchipInterpolator([480, 540, 600, 636, 730, 775, 800], [0, .25, .74, 1, 1, .2, 0])


def deep(y):
    return DEEP(np.clip(y, 480, 800))


def edge(x, y, z):
    """Mutarea marginii ornamentului: liniară pe adâncime, ca pereții lui să rămână plani."""
    return INWARD*deep(y)*(x < 205)*np.clip((z-694)/58, 0, 1)


def recess(x, y, z):
    """Mutarea spre habitaclu a garniturii de pe flanșa din față."""
    return INWARD*deep(y)*(1-smooth((x-186)/46))*smooth((x-40)/60)*smooth((z-692)/54)


def section(y, old):
    x0, x1, z0, z1 = (np.interp(y, old[0], q) for q in old[1:])
    f1 = z1-INWARD*deep(y)
    s = np.array([[x0, z0], [x0, f1], [x0+BASE_X(y), f1], [OBLIQUE_X(y), OBLIQUE_Z(y)], [NOSE_X(y), NOSE_Z(y)], [BACK_X(y), NOSE_Z(y)-.6],
                  [BACK_X(y)+.6, SHELF_Z(y)], [DROP_X(y), SHELF_Z(y)-.3], [DROP_X(y)+4, REAR_Z(y)], [LIP_X(y)-1.5, REAR_Z(y)], [LIP_X(y), LIP_Z(y)],
                  [x1, LIP_Z(y)], [x1, z0]])
    # Spre îmbinare secțiunea trece în conturul teșit al montantului vechi: colțurile lui sunt la 1,5, 6,5 și 10 mm.
    top = np.array([[x0+2.1, z0], [x0, z1-10.1], [x0+1.5, z1-6.5], [x0+6.5, z1-1.5], [x0+10, z1], [x0+18, z1], [x0+26, z1], [x0+34, z1], [x0+44, z1],
                    [x1-10, z1], [x1-6.5, z1-1.5], [x1-1.5, z1-6.5], [x1, z1-10.1], [x1, z0]])
    s = np.insert(s, 12, [x1, LIP_Z(y)-8], 0)
    w = smooth((y-768)/32)
    return rounded(s*(1-w)+top*w, 3.2*(1-w)+.2*w)


def outward(v, n, f):
    """Întoarce spre exterior bucățile a căror suprafață privea spre axul montantului (moștenire din variantele vechi)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    same = np.unique(v.round(2), axis=0, return_inverse=True)[1].ravel()
    e = np.vstack([same[f[:, [0, 1]]], same[f[:, [1, 2]]]])
    group = connected_components(coo_matrix((np.ones(len(e)), e.T), (same.max()+1,)*2), directed=False)[1][same]
    fit = [np.polyfit(v[:, 1], v[:, a], 1) for a in (0, 2)]
    f, n = f.copy(), n.copy()
    for g in np.unique(group):
        m = group[f[:, 0]] == g
        q = v[f[m]]
        area = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
        away = q.mean(1)-np.c_[np.polyval(fit[0], q[:, :, 1].mean(1)), q[:, :, 1].mean(1), np.polyval(fit[1], q[:, :, 1].mean(1))]
        if (area*away).sum() < 0:
            f[m] = f[m][:, ::-1]
        turn = group == g
        q = v[f[m]]
        if (np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])*n[f[m]].mean(1)).sum() < 0:
            n[turn] = -n[turn]
    return f, n


def pillar(atlas, i, side):
    """Partea de jos a tablei, refăcută; partea de sus, cu fanta centurii, rămâne."""
    p, *rest = atlas.parts(i)
    v, n, f, c, t = atlas.data_of(p)
    w = v*[1, 1, side]
    rows = []
    for y in np.unique(w[:, 1].round(1)):
        q = w[abs(w[:, 1]-y) < .06]
        if len(q) >= 10 and y < SEAM+1:
            rows.append([y, q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()])
    old = np.array(rows).T
    ys = np.unique(np.r_[277, np.arange(283, 612, 6), np.arange(612, 640, 3), np.arange(640, 712, 6), np.arange(712, 733, 3), np.arange(738, 798, 6), SEAM+.4])
    s = loft_open([[(x, y, z) for x, z in section(y, old)] for y in ys])
    keep = f[(v[f, 1] > SEAM-.5).all(1)]
    used, k = np.unique(keep, return_inverse=True)
    c = c.copy()
    fade = (1-smooth((v[:, 1]-880)/220))[:, None]          # umbra veche se stinge spre îmbinare, ca tabla să fie una singură
    c[:, :3] = c[:, :3]*(1-fade)+fade
    k, m = outward(v[used], n[used], k.reshape(-1, 3))
    top = atlas.primitive(p['material'], v[used], m, k, c[used], None if t is None else t[used])
    nv, nn, nf, *more = merge(mesh(s if side > 0 else flip(s), 34))
    nf = nf[(nv[nf, 1] < SEAM+.3).any(1)]                   # fără capac la îmbinare: pe acolo urcă chinga
    edge = nv[:, 1] > SEAM-.1
    ring = np.nonzero(abs(v[used][:, 1]-SEAM) < .6)[0]
    near = np.linalg.norm(nv[edge][:, None]-v[used][ring][None], axis=2).argmin(1)
    nn[edge] = m[ring][near]                               # aceeași lumină de o parte și de alta a îmbinării
    new = atlas.primitive(p['material'], nv, nn, nf, *more)
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = [top, new, *rest]


def shifted(atlas, i, move):
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        out.append(atlas.primitive(p['material'], move(v), n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def belt(atlas, reel, strap):
    """Retractorul trece cu 12 mm spre față, în partea adâncă a montantului; chinga din montant îl urmează."""
    shifted(atlas, reel, lambda v: v-np.c_[12-16*smooth((v[:, 1]-548)/34), np.zeros((len(v), 2))])      # partea de sus rămâne în spatele flanșei retrase

    def follow(v):
        hidden = np.abs(v[:, 2]) > 690
        return v-np.c_[12*smooth((775-v[:, 1])/190)*(hidden | (v[:, 1] > 760)), np.zeros((len(v), 2))]
    shifted(atlas, strap, follow)


SEAL_Y = [340, 380, 420, 460, 500, 540, 580, 620, 660, 700, 740, 780, 820, 860]
SEAL_X = [249.5, 242.5, 235.5, 228.5, 223, 222, 223, 224, 225, 227.5, 230.5, 234, 236, 234]
SEAL_Z = [783, 782.5, 784.5, 786.5, 789.5, 792.5, 793.5, 793.5, 792.5, 789, 780, 764, 745.5, 724.5]
NEW_X = [258, 253, 250.5, 250.5, 250.5, 250.5, 248, 243.5, 237, 233, 231.5, 232.5, 235, 234]
NEW_Z = [763, 763, 763, 763, 763, 763, 759.5, 757, 751.5, 750.8, 750.3, 749, 742, 724.5]


def seal(atlas, i, side):
    """Garnitura ușii din spate stă pe treapta din fața balamalelor, spre habitaclu, ca în 42972."""
    def move(v):
        x, y = v[:, 0], v[:, 1]
        run = x < 440
        low = np.maximum(smooth((y-322)/23), smooth((302-x)/50))
        a = (np.interp(y, SEAL_Y, NEW_X)-np.interp(y, SEAL_Y, SEAL_X))*np.where(y < 345, smooth((420-x)/160), 1)*run
        b = (np.interp(y, SEAL_Y, NEW_Z)-np.interp(y, SEAL_Y, SEAL_Z))*low*run
        return v+np.c_[a, 0*a, side*b]
    shifted(atlas, i, move)


def update(atlas):
    for pillar_, reel, strap, seal_, side in ((308, 403, 404, 129, 1), (300, 411, 412, 123, -1)):
        pillar(atlas, pillar_, side)
        belt(atlas, reel, strap)
        seal(atlas, seal_, side)
