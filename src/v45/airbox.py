"""653–655 și 658: filtrul de aer la lungimea din fotografiile proprietarului, cu colțul din spate tăiat oblic.

Capetele tuburilor converg spre filtru, ca pe galeria demontată 25388 (imaginile 03 și 04): pasul lor este circa 0,9 din pasul
cilindrilor. Manșoanele, colierele și șuruburile din 653 își păstrează forma și se mută odată cu tuburile. Cote estimate.
"""
from bay import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

OLD = np.array([-1708., -1609, -1514, -1405, -1305])
BOOT = np.array([-1640., -1560, -1480, -1401, -1322])     # axele manșoanelor, triangulate
BOOT_Z = 256.
X0, X1, CUT_X, CUT_Z = -1683., -1310., 80., 342.          # capetele și colțul tăiat
CLIPS = (-1636., -1482., -1355.)
DOWN = np.array([0, -10., -8.])                         # filtrul stă mai jos și mai spre motor decât în prima variantă; triangulat
CASE = 96


def plan(grow=0., x0=X0, x1=X1, z0=299., z1=441., r=9.):
    s = CrossSection([[(x0, z0), (x1, z0), (x1, CUT_Z), (x1-CUT_X, z1), (x0, z1)]])
    s = s if s.area() > 1 else CrossSection([[(x0, z0), (x0, z1), (x1-CUT_X, z1), (x1, CUT_Z), (x1, z0)]])
    return s.offset(grow-r).offset(r)


def level(section, y0, y1):
    return section.extrude(y1-y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def split(atlas, p):
    """Corpurile separate ale unei primitive: (mască pe triunghiuri, minim, maxim)."""
    v, _, f, *_ = atlas.data_of(p)
    w = np.unique(v.round(2), axis=0, return_inverse=True)[1].ravel()[f]
    n = w.max()+1
    g = coo_matrix((np.ones(len(w)*2), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (n, n))
    lab = connected_components(g, False)[1][w[:, 0]]
    for k in np.unique(lab):
        t = v[f[lab == k]].reshape(-1, 3)
        yield lab == k, t.min(0), t.max(0)


def housing():
    outer = Manifold.batch_hull([level(plan(-6, x0=X0+2), 626, 629), level(plan(-2, x0=X0+2), 741, 744)])+level(plan(2), 741, 750)
    inner = Manifold.batch_hull([level(plan(-9), 630, 632), level(plan(-5), 748, 752)])
    solid = outer-inner
    solid += rbox((-1718, 641, 434), (-1630, 739, 449), 3, axis=2)
    for x in (-1570, -1503, -1437):
        solid += box((x-4, 634, 432), (x+4, 738, 440))
    for x in (-1678, -1524, -1370):
        solid += rbox((x-5, 621, 330), (x+5, 628, 400), 2)
    return {CASE: [solid-inner]}


def clips():
    """Clemele de sârmă dinspre motor: arcul care pleacă de sub buză, ochiurile și mânerul trapezoidal care trage de pintenul capacului."""
    wire, block = [], []
    r = 1.25
    for x in CLIPS:
        block.append(hull([(x+s*a, y, z) for s in (1, -1) for a, y, z in ((14, 781, 288.6), (14, 787, 289.4), (14, 786, 316), (13, 781, 319))]))
        arm = lambda s: [(x+s*16, 741, 284.6), (x+s*18, 760, 281), (x+s*19, 783, 282), (x+s*19, 795, 294), (x+s*18, 795, 312), (x+s*16, 786.5, 329)]
        wire.append(pipe(arm(-1)[::-1]+[(x-14, 737, 285.4), (x+14, 737, 285.4)]+arm(1), r, 7, 10, 3))
        for s in (1, -1):
            eye = [np.array([x+s*16+s*.9*np.sin(t), 783.4+3.2*np.sin(t), 331.5-3.2*np.cos(t)]) for t in np.linspace(0, 2*np.pi, 22)]
            wire.append(sweep(np.array(eye), circle(r, 10)))
        handle = [(x-6, 784.5, 321), (x-10, 784.5, 323), (x-14.6, 783.4, 331), (x-14, 785, 340), (x-13, 787, 352), (x-7, 788, 361), (x+7, 788, 361), (x+13, 787, 352), (x+14, 785, 340), (x+14.6, 783.4, 331), (x+10, 784.5, 323), (x+6, 784.5, 321)]
        wire.append(pipe(handle, r, 4, 10, 3))
        wire.append(cylinder((x-6.5, 784.5, 320.6), (x+6.5, 784.5, 320.6), r, n=10))
    return {CASE: block, WIRE: wire}


WIRE = 17


def element(atlas):
    out = []
    for p in atlas.parts(654):
        v = atlas.data_of(p)[0]
        v[:, 0] = np.interp(v[:, 0], [v[:, 0].min(), v[:, 0].max()], [-1730, X1-20])
        limit = CUT_Z+(X1-20-v[:, 0])*(441-CUT_Z)/CUT_X-16
        v[:, 2] = np.minimum(v[:, 2], limit)
        out.append(atlas.place(p, v))
    return out


def update(atlas):
    keep = []
    for p in atlas.parts(653):
        if p['material'] == CASE:
            continue
        v, _, f, *_ = atlas.data_of(p)
        k = abs(v[:, :1]-OLD).argmin(1)
        keep.append(atlas.place(p, v+np.c_[(BOOT-OLD)[k], 0*v[:, 0], 0*v[:, 0]]))
    put(atlas, 653, housing(), keep)
    atlas.g['meshes'][atlas.g['nodes'][654]['mesh']]['primitives'] = element(atlas)
    return {
        653: 'Carcasă nouă, de circa 440 mm, cu colțul din spate tăiat oblic; manșoanele galeriei au forma veche și urmează capetele tuburilor',
        654: 'Element filtrant scurtat odată cu carcasa',
        658: 'Suportul din spate mutat sub carcasa scurtată',
    }
