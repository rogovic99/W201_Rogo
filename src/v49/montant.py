"""Montantul C (item 17) și brațul stâng al suportului de motor (item 8).

299 și 307: fotografia 0026 a unui 190 D din 1992 (Anglia Car Auctions), cu ușa din spate deschisă, arată fața lată pe care stă ochiul
broaștei, apoi o muchie rotunjită, un canal paralel cu marginea și buza dinspre aripă. Fața era plană. Adâncimea și lățimea canalului sunt
estimate din proporția cu ochiul de 61 mm. Pragul de sub ochi se vede în fotografiile de interior 123 și 152 ale mașinii Evolution I.
1116: piesa dieselului nu apare în nicio fotografie găsită; planșa 24/015 arată numai tampoanele. Am retezat doar marginea din spate a
brațului stâng, care trecea la 1,5 mm de electromotor. Restul formei rămâne estimată, din V45.
"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from base import module
from kit import *
from forms import mesh
from vecini import solid, bend

FINE = 2.5                                                # latura triunghiurilor în zona canalului
STEP = 3.                                                 # sub ochi fața iese cu un prag spre ușă
DEEP, MID, HALF = 10., 803., 15.                          # adâncimea, axul și jumătatea lățimii canalului (|z|)
CENTRE = np.array([700., 900.])


def channel(atlas, i):
    """Mută tabla veche; normalele ei netede urmează deplasarea."""
    s = 1 if i == 307 else -1
    lo, hi = np.array([880, 560, min(s*738, s*819)]), np.array([1130, 780, max(s*738, s*819)])
    p, = atlas.parts(i)
    v, _, f, *_ = atlas.data_of(p)
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    a, c = np.linalg.norm(n, axis=1), v[f].mean(1)
    wide = (a > 1) & (np.abs(n[:, 2]) < .2*a) & (c > lo-40).all(1) & (c < hi+40).all(1)
    c, n = c[wide][:, :2], n[wide][:, :2]                  # normala este ponderată cu aria
    n *= np.sign((n*(c-CENTRE)).sum(1))[:, None]           # dinspre ușă spre caroserie
    # direcția este media fațetelor de pe circa 60 mm, pe o grilă de 5 mm: din fațetă în fațetă, tabla ieșea șifonată
    x, y = np.arange(840, 1175, 5.), np.arange(520, 825, 5.)
    g = np.stack(np.meshgrid(x, y, indexing='ij'), -1)
    d = cdist(g.reshape(-1, 2), c, 'sqeuclidean')
    e = np.exp(-(d-d.min(1)[:, None])/(2*28.**2))@n
    e = RegularGridInterpolator((x, y), (e/np.linalg.norm(e, axis=1)[:, None]).reshape(g.shape), bounds_error=False, fill_value=0.)

    def move(q):
        t = np.clip(np.abs(np.abs(q[:, 2])-MID)/HALF, 0, 1)
        h = DEEP*(1-ease(.25, 1, t))*(1-ease(715, 752, q[:, 1]))*ease(900, 945, q[:, 0])
        z, r = np.abs(q[:, 2]), (q[:, 0]-1029)*.852+(q[:, 1]-684)*.523                      # de-a lungul marginii, de la pragul de sub ochi
        h -= STEP*(1-ease(-3, 0, r))*ease(-72, -22, r)*ease(739, 744, z)*(1-ease(786, 795, z))
        h = h*((q[:, 2]*s > 738) & (q[:, 2]*s < 819) & (q[:, 1] > 555))
        return q+np.c_[e(q[:, :2])*h[:, None], 0*h]
    m = solid(atlas, p)
    zone = box(lo, hi)
    m = union([(m ^ zone).refine_to_length(FINE).warp_batch(move), m-zone]).to_mesh()
    q, k = np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
    rest = q.copy()
    for _ in range(8):                                     # unde era fiecare vârf înainte de mutare
        rest = q-(move(rest)-rest)
    # normala fiecărui colț vine din suprafața netedă din V46 și urmează deplasarea (inversa transpusă a matricei Jacobi)
    face = lambda v, f: (lambda g: g/np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None])(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]))
    v, n, f, *_ = atlas.data_of(p)
    big = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1) > .02
    f = f[big]
    grid = [(i/8, j/8, 1-i/8-j/8) for i in range(9) for j in range(9-i)]
    at = np.vstack([w[0]*v[f[:, 0]]+w[1]*v[f[:, 1]]+w[2]*v[f[:, 2]] for w in grid])
    smooth = np.vstack([w[0]*n[f[:, 0]]+w[1]*n[f[:, 1]]+w[2]*n[f[:, 2]] for w in grid])
    side = np.tile(face(v, f), (len(grid), 1))
    tree = cKDTree(np.hstack([at, 20*side]))
    corner = rest[k].reshape(-1, 3)
    d, j = tree.query(np.hstack([corner, 20*np.repeat(face(rest, k), 3, axis=0)]), 6)
    w = 1/(d+.2)**2
    n0 = (smooth[j]*w[..., None]).sum(1)
    J = np.stack([(move(corner+o)-move(corner-o))/2 for o in np.eye(3)], axis=2)
    n1 = np.einsum('nij,nj->ni', np.linalg.inv(J).transpose(0, 2, 1), n0)
    n1 /= np.linalg.norm(n1, axis=1)[:, None]
    rows, index = np.unique(np.hstack([q[k].reshape(-1, 3), n1.round(3)]), axis=0, return_inverse=True)
    atlas.parts(i)[:] = [atlas.primitive(p['material'], rows[:, :3], rows[:, 3:]/np.linalg.norm(rows[:, 3:], axis=1)[:, None], index.reshape(-1, 3))]


def arm(atlas):
    """Brațul stâng se retează la 9 mm de electromotor, cu muchia teșită."""
    p = next(p for p in atlas.parts(1116) if p['material'] == 232)
    k = atlas.parts(1116).index(p)
    m = solid(atlas, p)
    cut = hull([(x, y, z) for x, y in ((-1420, 384), (-1420, 430), (-1441, 430), (-1441, 396)) for z in (100, 190)])
    atlas.parts(1116)[k] = atlas.primitive(232, *mesh(m-cut, 34))


def parts():
    return {}


def patch(atlas):
    for i in (304, 312, 299, 307):                         # flanșa și garnitura intrau în colțul de jos al ușii închise
        bend(atlas, i, lambda v: v+np.array([.69, -.72, 0])*(8.5*ease(896, 936, v[:, 0])*(1-ease(988, 1024, v[:, 0]))*(v[:, 1] < 760)*(v[:, 1] > 560))[:, None])
    for i in (299, 307):
        channel(atlas, i)
    arm(atlas)
