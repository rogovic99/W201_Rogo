"""Locașul semnalizatorului din aripile din față: 76 (dreapta) și 77 (stânga).

În V46 marginea de sus era orizontală, cu un colț teșit. În fotografii (190 E Evolution I, The MB Market; 190 D 1992, Anglia Car
Auctions; lampa 33678) marginea coboară aproape drept, circa 35 mm pe lungimea lămpii. Tabla alunecă pe propria suprafață.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator

X = np.array([-1954., -1930, -1900, -1880, -1860, -1845])
EDGE = np.array([746., 746, 741, 732.5, 720.5, 711])       # marginea V46, citită din secțiuni
# secțiuni (y, z) prin tabla V46; între 575 și margine, forma continuă spre curba dispersorului vechi
SKIN = {-1954: [(555, 749), (600, 752), (650, 745), (700, 730), (745, 703), (752, 700), (760, 696)],
        -1930: [(555, 763.5), (600, 764), (650, 760), (700, 751), (746, 735.6), (751, 729.5), (756.5, 717.6), (761, 703.6)],
        -1900: [(556, 775), (600, 773), (650, 770), (700, 765), (741.5, 752.6), (749, 747.3), (759.5, 738.8), (764.3, 727.9), (770.9, 704.4)],
        -1880: [(556, 776.4), (600, 776.3), (650, 775), (700, 771), (732.6, 761.9), (741, 757.5), (751, 751), (759.7, 744), (767.5, 732.8), (775.7, 704.9)],
        -1860: [(574, 779), (610, 778), (656, 777.5), (700, 774.5), (720.8, 769.9), (729.7, 766), (744.4, 758.4), (757.8, 749.7), (767, 742), (779.5, 709)],
        -1845: [(574, 781), (610, 780), (656, 779), (695, 776.8), (712, 775), (731.5, 766.6), (750.9, 756.2), (764, 747.7), (774.9, 735), (783.8, 705)]}


def edge(x):
    """Marginea nouă de sus a tablei: aproape dreaptă, foarte puțin bombată."""
    t = np.clip((np.asarray(x, float)+1954)/106, 0, 1)
    return 746-37*t+6*t*(1-t)


def rear(y):
    """Marginea din spate a tablei."""
    return -1853-(700-np.asarray(y, float))*.284


def skin(x, y):
    """z al tablei aripii la (x, y)."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    rows = np.array([PchipInterpolator(*np.array(SKIN[int(k)]).T, extrapolate=True)(np.clip(y, 556, 783)) for k in X])
    k = np.clip(np.searchsorted(X, x)-1, 0, len(X)-2)
    t = np.clip((x-X[k])/(X[k+1]-X[k]), 0, 1)
    pick = lambda j: np.take_along_axis(rows, j[None], 0)[0]
    return pick(k)*(1-t)+pick(k+1)*t


def soft(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def slid(v):
    """Pozițiile mutate, pentru partea stângă."""
    x, y, z = v.T
    top = np.interp(x, X, EDGE)
    drop = np.maximum(top-edge(x), 0)*soft((x+1956)/14)*soft((-1836-x)/12)
    w = drop*(1-soft((y-top-1)/44))*soft((z-697)/26)*(y > 703)
    out = v.copy()
    out[:, 1] = y-w
    out[:, 2] = z+skin(x, np.minimum(np.maximum(y, top), 783)-w)-skin(x, np.minimum(np.maximum(y, top), 783))
    return np.where((w > .02)[:, None], out, v)


def welded(v, n, f):
    """Normale medii pe grupuri de vârfuri cu aceeași poziție și normală apropiată."""
    _, k = np.unique(np.c_[np.round(v, 2), np.round(n*2)], axis=0, return_inverse=True)
    k = k.ravel()
    c = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    m = np.zeros((k.max()+1, 3))
    for j in range(3):
        np.add.at(m, k[f[:, j]], c)
    return k, m


def update(atlas):
    for i, side in ((77, 1), (76, -1)):
        node = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
        for j, p in enumerate(node['primitives']):
            v, n, f, *_ = atlas.data_of(p)
            flip = np.array([1, 1, side])
            w = slid(v*flip)*flip
            hit = abs(w-v).max(1) > .01
            if not hit.any():
                continue
            k, before = welded(v, n, f)
            after = np.zeros_like(before)
            c = np.cross(w[f[:, 1]]-w[f[:, 0]], w[f[:, 2]]-w[f[:, 0]])
            for q in range(3):
                np.add.at(after, k[f[:, q]], c)
            unit = lambda a: a/np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]
            near = np.isin(k, np.unique(k[f[hit[f].any(1)]]))
            m = n.copy()
            m[near] = unit(n+unit(after)[k]-unit(before)[k])[near]
            node['primitives'][j] = atlas.primitive(p['material'], w, m, f, *atlas.data_of(p)[3:])
