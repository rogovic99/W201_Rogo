"""Căptușelile consolei 486–489, după 25261 și 25262 (190 D, albastre): plăci de carton cu mochetă, mulate pe tunel și pe canal."""
import numpy as np
from ducting import *
from ducts import drop

UV = 31482.                                    # mm pe unitate, ca la restul mochetei
CARPET, BOARD = 69, 211
TOP, LOW = 505, 228                            # marginea de sus și cea de jos, Y

LEFT = [(-801, 505, 5), (-546, 505, 8), (-515, 552, 14), (-448, 557, 10), (-433, 510, 40), (-364, 424, 60), (-140, 380, 6), (-116, 370, 8), (-116, 292, 5), (-162, 290, 5), (-166, 248, 6), (-302, 236, 5),
        (-306, 252, 4), (-318, 252, 4), (-320, 234, 5), (-446, 232, 4), (-448, 246, 4), (-458, 246, 4), (-461, 230, 5), (-640, 232, 40), (-690, 302, 40), (-762, 328, 25), (-806, 396, 14), (-812, 446, 10), (-768, 474, 8), (-766, 490, 6)]
RIGHT = [(-808, 505, 5), (-565, 507, 10), (-552, 552, 12), (-472, 556, 10), (-460, 505, 40), (-362, 418, 60), (-116, 374, 6), (-115, 300, 5), (-152, 296, 5), (-158, 250, 6), (-196, 238, 4), (-212, 238, 4), (-218, 254, 4), (-231, 254, 4), (-236, 237, 4),
         (-405, 234, 4), (-413, 250, 4), (-423, 250, 4), (-431, 233, 4), (-560, 230, 50), (-664, 292, 60), (-772, 420, 30)]
HOLE = (-735, 366)


class Surface:
    """Z-ul mochetei tunelului și al canalului, pe o grilă X, Y, pentru partea stângă sau dreaptă."""
    def __init__(self, atlas, s):
        self.x, self.y = np.arange(-840., 20, 6), np.arange(216., 572, 6)
        base = np.full((len(self.x), len(self.y)), 126.)       # flancul consolei, deasupra tunelului
        p = atlas.parts(771)[0]
        v, _, f, _, _ = atlas.data_of(p)
        t = v[f]*[1, 1, s]
        self.cast(base, t[t[:, :, 2].max(1) < 330])
        duct_ = np.full(base.shape, -1e3)
        _, solid = drop()
        v, _, f = mesh(solid, 30)
        self.cast(duct_, v[f])
        pad = duct_ > 0
        z = base+5.5
        z[pad] = np.maximum(z[pad], duct_[pad]+2.5)
        # Întinde relieful canalului și netezește-l fără să cobori sub el.
        low = z.copy()
        for _ in range(26):
            q = np.pad(z, 1, 'edge')
            z = np.maximum((q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:]+2*z)/6, low)
        self.z = z

    def cast(self, grid, tris):
        """Cel mai mare Z al triunghiurilor deasupra fiecărui nod din grilă."""
        for t in tris:
            if t[:, 2].max() < 100 or t[:, 1].max() < 212 or t[:, 1].min() > 560:
                continue
            i = np.flatnonzero((self.x >= t[:, 0].min()-1e-6) & (self.x <= t[:, 0].max()+1e-6))
            j = np.flatnonzero((self.y >= t[:, 1].min()-1e-6) & (self.y <= t[:, 1].max()+1e-6))
            d = np.linalg.det(np.c_[t[:, :2], np.ones(3)])
            if not len(i) or not len(j) or abs(d) < 1e-6:
                continue
            X, Y = np.meshgrid(self.x[i], self.y[j], indexing='ij')
            w = np.stack([X, Y, np.ones_like(X)], -1)@np.linalg.inv(np.c_[t[:, :2], np.ones(3)])
            ok = (w > -1e-6).all(-1)
            z = np.where(ok, w@t[:, 2], -1e4)
            grid[np.ix_(i, j)] = np.maximum(grid[np.ix_(i, j)], z)

    def __call__(self, x, y):
        a = np.clip((x-self.x[0])/6, 0, len(self.x)-1.001)
        b = np.clip((y-self.y[0])/6, 0, len(self.y)-1.001)
        i, j = a.astype(int), b.astype(int)
        u, w = a-i, b-j
        g = self.z
        return (g[i, j]*(1-u)+g[i+1, j]*u)*(1-w)+(g[i, j+1]*(1-u)+g[i+1, j+1]*u)*w


def panel(surface, contour, s, hole=None):
    """Mochetă de 3,5 mm pe carton de 1,5 mm."""
    c = poly(contour, 4)
    if hole:
        c -= CrossSection.circle(20, 32).translate(hole)
    c -= CrossSection.circle(2.2, 12).translate((-551, 352))
    def layer(shape, a, b):
        solid = shape.extrude(b-a).refine_to_length(15).warp_batch(lambda p: np.c_[p[:, :2], surface(p[:, 0], p[:, 1])+a+p[:, 2]])
        return solid if s > 0 else flip(solid)
    v, n, f = mesh(layer(c, 1.5, 5.), 34)
    uv = np.c_[v[:, 0]+1200, v[:, 1]*1.25]/UV
    return (v, n, f, uv), layer(c.offset(-5), 0, 1.5)


def update(atlas):
    for i, j, contour, s, hole in ((486, 487, LEFT, 1, HOLE), (488, 489, RIGHT, -1, None)):
        g = Surface(atlas, s)
        (v, n, f, uv), board = panel(g, contour, s, hole)
        put(atlas, i, {BOARD: [board]}, [atlas.primitive(CARPET, v, n, f, uv=uv)])
        points = []
        for x, y in ((-551, 352), (-498 if s > 0 else -512, 540)):
            z = float(g(np.array([x]), np.array([y]))[0])
            zx, zy = (float((g(np.array([x+a]), np.array([y+b]))-g(np.array([x-a]), np.array([y-b])))[0])/12 for a, b in ((6, 0), (0, 6)))
            d = np.array([-zx, -zy, 1])
            points.append(screw(np.array([x, y, z+5])+d/np.linalg.norm(d)*.2, d, 6, 2.2, 16, 2))
        put(atlas, j, {21: points if s > 0 else [flip(q) for q in points]})
    return {486: 'Placă mulată pe tunel și pe canal, cu contur decupat, gaură rotundă și dos de carton', 487: 'Două șuruburi cu cap bombat',
            488: 'Placă mulată pe tunel și pe canal, conturul din dreapta, cu dos de carton', 489: 'Două șuruburi cu cap bombat'}
