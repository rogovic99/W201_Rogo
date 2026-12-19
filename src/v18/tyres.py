"""Anvelopele 13–16: contur rotund și talon închis pe jantă.

V16 avea 32 de laturi pe circumferință și talonul la raza de 215 mm, deși umărul jantei 720 are 202 mm, deci
se vedea prin roată. Profilul, diametrul de 610 mm și texturile V16 rămân; se rafinează doar unghiul, iar talonul
se prelungește până în spatele umărului jantei.
"""
import numpy as np

from solid import shade

IDS = (13, 14, 15, 16)
TURN = 160                          # laturi pe circumferință
SIDE = 13                           # materialul flancului, cu inscripția 185/65 R15 88T
BEAD = ((215., 0.), (210.5, 2.6), (206.5, 5.6), (203.2, 8.4), (199.5, 11.))   # rază și retragere față de talonul V16


def split(poly, t):
    low, high = [], []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        da, db = a[0]-t, b[0]-t
        if da <= 0:
            low.append(a)
        if da >= 0:
            high.append(a)
        if da*db < 0:
            q = a+(b-a)*(da/(da-db))
            low.append(q)
            high.append(q)
    return low, high


def refine(v, n, f, color, uv, c):
    """Împarte triunghiurile pe unghi, cu raza interpolată liniar în unghi."""
    step = 2*np.pi/TURN
    d = v[:, :2]-c
    r, th = np.hypot(*d.T), np.arctan2(d[:, 1], d[:, 0])
    radial, tangent = np.c_[np.cos(th), np.sin(th)], np.c_[-np.sin(th), np.cos(th)]
    local = np.c_[th, r, v[:, 2], (n[:, :2]*radial).sum(1), (n[:, :2]*tangent).sum(1), n[:, 2], color, uv]
    out = []
    for t in f:
        p = local[t].copy()
        p[:, 0] = p[0, 0]+(p[:, 0]-p[0, 0]+np.pi) % (2*np.pi)-np.pi
        poly = list(p)
        for k in range(int(np.ceil(p[:, 0].min()/step-1e-6)), int(np.floor(p[:, 0].max()/step+1e-6))+1):
            low, poly = split(poly, k*step)
            out += [(low[0], low[j], low[j+1]) for j in range(1, len(low)-1)]
            if len(poly) < 3:
                break
        out += [(poly[0], poly[j], poly[j+1]) for j in range(1, len(poly)-1)]
    q = np.array(out).reshape(-1, local.shape[1])
    q[:, 0] %= 2*np.pi
    q, index = np.unique(np.round(q, 6), axis=0, return_inverse=True)
    index = index.reshape(-1, 3)
    cos, sin = np.cos(q[:, 0]), np.sin(q[:, 0])
    v = np.c_[c[0]+q[:, 1]*cos, c[1]+q[:, 1]*sin, q[:, 2]]
    n = np.c_[q[:, 3]*cos-q[:, 4]*sin, q[:, 3]*sin+q[:, 4]*cos, q[:, 5]]
    k = color.shape[1]
    return v, n/np.linalg.norm(n, axis=1)[:, None], index, q[:, 6:6+k], q[:, 6+k:]


def bead(v, uv, color, c, sign, middle):
    """Talonul: de la marginea flancului V16 până în spatele umărului jantei."""
    r = np.hypot(*(v[:, :2]-c).T)
    edge = (r < 215.6) & ((v[:, 2]-middle)*sign > 0)
    z, w = v[edge, 2].mean(), uv[edge].mean(0)
    th = np.linspace(0, 2*np.pi, TURN, endpoint=False)
    rings = np.array([np.c_[c[0]+q*np.cos(th), c[1]+q*np.sin(th), np.full(TURN, z-sign*dz)] for q, dz in BEAD])
    f = []
    for i in range(len(BEAD)-1):
        for j in range(TURN):
            a, b = i*TURN+j, i*TURN+(j+1) % TURN
            f += [(a, b, a+TURN), (b, b+TURN, a+TURN)]
    f = np.array(f) if sign < 0 else np.array(f)[:, ::-1]
    p, n, f = shade(rings.reshape(-1, 3), f, 60)
    return p, n, f, np.tile(np.r_[color[edge].mean(0)], (len(p), 1)), np.tile(w, (len(p), 1))


def update(atlas):
    for i in IDS:
        parts, out = atlas.parts(i), []
        allv = np.vstack([atlas.data_of(p)[0] for p in parts])
        middle = (allv[:, 2].min()+allv[:, 2].max())/2
        c = np.array([allv[:, 0].min()+allv[:, 0].max(), allv[:, 1].min()+allv[:, 1].max()])/2
        for p in parts:
            data = atlas.data_of(p)
            out.append(atlas.primitive(p['material'], *[(q) for q in refine(*data, c)[:3]], *refine(*data, c)[3:]))
            if p['material'] == SIDE:
                for sign in (-1, 1):
                    q = bead(data[0], data[4], data[3], c, sign, middle)
                    out.append(atlas.primitive(SIDE, *q))
        parts[:] = out
    return {i: 'Contur rotund cu 160 de laturi și talon închis pe umărul jantei' for i in IDS}
