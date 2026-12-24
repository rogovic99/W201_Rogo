"""Podeaua din față: tabla, tunelul, șaua lui, izolația, mochetele cu burete, covorașele, canalele de aer și căptușelile consolei.

Surse: planșele EPC 62/045 (8, 11, 23), 68/085 (38, 41, 47), 68/480 (5, 8), 68/300 (140) și 83/165 (8, 11, 14, 17); mochetele albastre
43022 și 43023, căptușelile 42646 și 42647, canalele 53854 și 53856 (Classic Mercedes Parts); fotografiile 190 E Evolution I (The MB
Market) pentru poziții. În dreapta aceleași puncte se văd din trei până la cinci unghiuri: covorașul stă la Y ≈ 272, îndoitura la
X ≈ −877, panta urcă până la (−1100, 515), marginea dinspre tunel trece prin Z ≈ 128–171. Partea stângă se vede dintr-un singur
unghi. Grosimile, tabla tunelului și racordul cu podeaua din spate sunt estimate.
"""
import importlib.util
from pathlib import Path

import numpy as np
from manifold3d import Mesh
from dash import ease
from scipy.interpolate import PchipInterpolator
from shop import *

spec = importlib.util.spec_from_file_location('ducts_v43', Path(__file__).resolve().parent.parent/'v43/ducts.py')
JOIN = -400.                                   # de aici spre spate rămân straturile din V45
PAINT_IN, PAD, PILE, HEEL, BOARD, DUCT_MAT = 163, 104, 69, 47, 211, 57
UV = 31482.


# --- mici unelte -----------------------------------------------------------------------------------------
def solid(top, low):
    """Placă închisă între două grile de puncte (n × m × 3)."""
    top, low = np.asarray(top, float), np.asarray(low, float)
    n, m = top.shape[:2]
    v = np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)])
    k = np.arange(n*m).reshape(n, m)
    a, b, c, d = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel(), k[:-1, 1:].ravel()
    f = [np.c_[a, b, c], np.c_[a, c, d], np.c_[a, c, b]+n*m, np.c_[a, d, c]+n*m]
    rim = np.r_[k[0, :-1], k[:-1, -1], k[-1, :0:-1], k[:0:-1, 0]]
    nxt = np.roll(rim, -1)
    f += [np.c_[rim, nxt, nxt+n*m], np.c_[rim, nxt+n*m, rim+n*m]]
    f = np.vstack(f)
    p = v[f]
    if np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() < 0:
        f = f[:, ::-1]
    s = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    assert s.status().name == 'NoError', s.status()
    return s


def inside(p, contour):
    """Care puncte (X, Z) cad în contur."""
    a, b = contour, np.roll(contour, -1, 0)
    x, y = p[:, :1], p[:, 1:]
    cross = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide='ignore', invalid='ignore'):
        t = a[:, 0]+(y-a[:, 1])*(b[:, 0]-a[:, 0])/(b[:, 1]-a[:, 1])
    return (cross & (x < t)).sum(1) % 2 == 1


def drape(area, top, low, step=12, grow=0.):
    """Placă tăiată după un contur în plan (X, Z) și așezată între două suprafețe Y(X, Z)."""
    s = area.extrude(1).refine_to_length(step)

    def lay(v):
        x, z, h = v.T
        a, b = low(x, z), top(x, z)
        return np.c_[x, a+(np.maximum(b, a+.4)-a)*np.clip(h, 0, 1), z]
    s = s.warp_batch(lay)
    return s


def cut(atlas, i, drop):
    """Taie nodul pe planele cerute și scoate triunghiurile al căror centru îndeplinește `drop(x, y, z)`; `planes` = [(axă, valoare)]."""
    planes, test = drop
    out, removed = [], 0
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        table = np.hstack([q for q in (v, n, c, t) if q is not None])
        for axis, value in planes:
            d = table[:, axis]-value
            side = d[f]
            cross = (side.min(1) < -1e-6) & (side.max(1) > 1e-6)
            keep, extra = [f[~cross]], []
            for tri in f[cross]:
                ring = [table[k] for k in tri]
                halves = ([], [])
                for a in range(3):
                    q, r = ring[a], ring[(a+1) % 3]
                    x, y = q[axis]-value, r[axis]-value
                    if x <= 1e-6:
                        halves[0].append(q)
                    if x >= -1e-6:
                        halves[1].append(q)
                    if (x < -1e-6 and y > 1e-6) or (x > 1e-6 and y < -1e-6):
                        m = q+(r-q)*x/(x-y)
                        halves[0].append(m)
                        halves[1].append(m)
                for h in halves:
                    for a in range(1, len(h)-1):
                        extra.append(np.array([h[0], h[a], h[a+1]]))
            if extra:
                extra = np.array(extra)
                keep.append(np.arange(len(extra)*3).reshape(-1, 3)+len(table))
                table = np.vstack([table, extra.reshape(-1, table.shape[1])])
            f = np.vstack(keep)
        m = table[f][:, :, :3].mean(1)
        gone = test(*m.T)
        removed += gone.sum()
        f = f[~gone]
        if not len(f):
            continue
        used, f = np.unique(f, return_inverse=True)
        table, f = table[used], f.reshape(-1, 3)
        k = 6+(0 if c is None else c.shape[1])
        nn = table[:, 3:6]/np.maximum(np.linalg.norm(table[:, 3:6], axis=1), 1e-9)[:, None]
        out.append(atlas.primitive(p['material'], table[:, :3], nn, f, None if c is None else table[:, 6:k], None if t is None else table[:, k:]))
    assert removed, i
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def swap(atlas, i, solids, keep=True, uv=None):
    """Adaugă solidele noi la ce a rămas din nodul vechi."""
    old = list(atlas.parts(i)) if keep else []
    for m, items in solids.items():
        for s in items:
            v, n, f = mesh(s, 34)
            old.append(atlas.primitive(m, v, n, f, uv=None if uv is None else uv(v)) if uv and m == PILE else atlas.primitive(m, v, n, f))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = old


# --- suprafețele zonei ------------------------------------------------------------------------------------
def pan(x):
    """Tabla podelei: panoul din față 956 și cel principal 960/961."""
    return np.interp(x, [-940, -812, -801, -400, 0], [166.5, 177.7, 177.7, 190.5, 195])


FLAT = {1: 226., -1: 264.}                     # fața mochetei: șofer, pasager
FOLD = {1: -945., -1: -872.}                   # îndoitura spre perete
RISE = 1.09
INNER = [(-1130, 186), (-985, 184), (-947, 183), (-900, 181), (-830, 175), (-740, 168), (-650, 160), (-560, 147), (-480, 158), (-400, 186)]


def carpet(old, s, bump):
    """Fața mochetei din față, Y(X, |Z|)."""
    zi = PchipInterpolator(*np.array(INNER, float).T)

    def top(x, z):
        base = FLAT[s]
        near = np.interp(x, [-900, -830, -760, -620, -540, -440], [16, 24, 300-base, 300-base, 294-base, 0])
        reach = 190 if s > 0 else 90
        y = base+near*(1-ease((z-zi(x))/reach))
        back = ease((x+520)/112)
        y = y+(old(z)-y)*back
        k = np.clip((FOLD[s]+34-x)/68, 0, 1)                     # raza îndoiturii
        toe = np.where(x < FOLD[s]-34, (FOLD[s]-x)*RISE, RISE*34*k*k)
        y = y+toe
        b = bump(x, z)
        return np.logaddexp(y/3, b/3)*3                          # mocheta trece peste canal
    return top


# Conturul din plan: 43022 și 43023. X, |Z|, rază.
def outline(s):
    zi = PchipInterpolator(*np.array(INNER, float).T)
    edge = [(x, float(zi(x)), 6) for x in (-400.3, -440, -480, -520, -560, -600, -650, -700, -740, -790, -830, -870, -900, -947, -985)]
    if s > 0:
        front = [(-1050, 186, 6), (-1095, 190, 34), (-1120, 232, 34), (-1122, 520, 30), (-1104, 560, 40), (-975, 573, 10), (-942, 577, 8), (-938, 728, 16)]
    else:
        front = [(-1060, 190, 6), (-1101, 206, 40), (-1104, 470, 20), (-1075, 520, 24), (-1062, 580, 20), (-1010, 588, 30), (-984, 600, 10), (-982, 728, 16)]
    return edge+front+[(-830, 728, 20), (-806, 688, 10), (-400.3, 688, 4)]


def across_y(contour, y0, y1):
    return shape_of(contour).extrude(y1-y0).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def cover(body, lift=6., slope=.75, step=5.):
    """Cea mai joasă suprafață care acoperă un corp, cu pante line: Y(X, Z)."""
    v, _, f = mesh(body.refine_to_length(step*.8), 30)
    x0, z0 = v[:, 0].min()-120, v[:, 2].min()-120
    n = np.array([(np.ptp(v[:, 0])+240)/step, (np.ptp(v[:, 2])+240)/step]).astype(int)+2
    h = np.full(n, -500.)
    k = np.round(np.c_[v[:, 0]-x0, v[:, 2]-z0]/step).astype(int)
    np.maximum.at(h, (k[:, 0], k[:, 1]), v[:, 1]+lift)
    for _ in range(24):
        q = np.pad(h, 1, 'edge')
        h = np.maximum.reduce([h, q[:-2, 1:-1]-slope*step, q[2:, 1:-1]-slope*step, q[1:-1, :-2]-slope*step, q[1:-1, 2:]-slope*step])

    def at(x, z):
        a, b = np.clip((x-x0)/step, 0, n[0]-1.001), np.clip((z-z0)/step, 0, n[1]-1.001)
        i, j = a.astype(int), b.astype(int)
        u, w = a-i, b-j
        out = (h[i, j]*(1-u)+h[i+1, j]*u)*(1-w)+(h[i, j+1]*(1-u)+h[i+1, j+1]*u)*w
        return np.where((x < x0) | (x > x0+step*(n[0]-1)) | (z < z0) | (z > z0+step*(n[1]-1)), -500, out)
    return at


def shape_of(points):
    return poly([tuple(p) for p in points], 4)


# --- tunelul ---------------------------------------------------------------------------------------------
LEVEL = ('top', 'a', 'b', 440, 400, 349, 300, 262, 225, 'foot', 'flange')
TUNNEL = {                                     # X: semilățimea la fiecare nivel
    -972: (0, 55, 92, 108, 119, 140, 149, 156, 163, 170, 200),
    -860: (0, 57, 97, 112, 121, 139, 149, 156, 163, 170, 200),
    -760: (0, 53, 88, 108.5, 118.5, 127, 138, 150, 160, 168, 198),
    -735: (0, 52, 86, 109, 121, 126, 134.5, 146, 156, 165, 195),
    -700: (0, 50, 80, 96, 104.5, 114, 126, 138, 148, 158, 188),
    -640: (0, 47, 75, 89, 97, 111, 124, 134, 143, 155, 186),
    -560: (0, 44, 68, 80, 87, 103, 118, 131, 145, 160, 190),
    -480: (0, 42, 64, 73, 74, 100, 122, 142, 160, 178, 206),
    -400: (0, 41, 57, 66, 75, 108, 128, 146, 172, 189, 215),
}


def tunnel(roof, grow=0., floor=0., n=9, seam=None):
    """Grila tunelului: stații pe X, contur de la un capăt la celălalt; `grow` mută fața în afară."""
    xs = np.r_[np.arange(-971, JOIN-4, 11.), JOIN+4]
    keys = np.array(sorted(TUNNEL))
    wide = PchipInterpolator(keys, np.array([TUNNEL[k] for k in keys], float))
    out = []
    for x in xs:
        w, t, f = wide(min(x, -400.)), roof(x), pan(x)
        y = np.array([t, t-3, t-19, min(440, t-26), min(400, t-50), 349, 300, 262, 225, f+9+floor, f+1.4+floor])
        half = np.concatenate([np.linspace([a, b], [c, d], n, endpoint=False) for a, b, c, d in zip(w, y, w[1:], y[1:])]+[[[w[-1], y[-1]]]])
        k = np.pad(half, ((4, 4), (0, 0)), mode='reflect', reflect_type='odd')
        k[:4, 0], k[:4, 1] = -half[4:0:-1, 0], half[4:0:-1, 1]                     # oglindit peste creastă
        half = np.stack([np.convolve(k[:, j], np.ones(9)/9, 'valid') for j in (0, 1)], 1)
        full = np.vstack([half[:0:-1]*[-1, 1], half])
        d = np.gradient(full, axis=0)
        m = np.c_[-d[:, 1], d[:, 0]]/np.hypot(*d.T)[:, None]
        m *= np.sign(m[len(m)//2, 1])
        full = full+m*grow
        out.append(np.c_[np.full(len(full), x), full[:, 1], full[:, 0]])
    out = np.array(out)
    if seam is not None:                                         # ultimii 80 mm trec în secțiunea veche, punct cu punct
        q = np.c_[out[-1, :, 1], np.abs(out[-1, :, 2])]
        a, b = seam[:-1], seam[1:]
        t = np.clip(np.einsum('ijk,jk->ij', q[:, None]-a, b-a)/np.maximum(((b-a)**2).sum(1), 1e-9), 0, 1)
        near = a+t[..., None]*(b-a)
        near = near[np.arange(len(q)), np.linalg.norm(near-q[:, None], axis=2).argmin(1)]
        e = near-q
        e[:, 1] *= np.sign(out[-1, :, 2])
        k = ease((out[:, 0, 0]+484)/76)[:, None]
        for axis, d in ((1, e[:, 0]), (2, e[:, 1])):
            out[:, :, axis] += k*d
    return out


def section_of(tri, x):
    """Jumătatea dreaptă a unei secțiuni la X dat, de sus în jos (Y, |Z|)."""
    s = tri[:, :, 0]-x
    out = []
    for a, e in zip(tri, s):
        if e.min() < 0 <= e.max():
            for j in range(3):
                k = (j+1) % 3
                if (e[j] < 0) != (e[k] < 0):
                    out.append(a[j]+(a[k]-a[j])*e[j]/(e[j]-e[k]))
    q = np.array(out)[:, 1:]
    q = np.unique(q[(q[:, 1] >= 0) & (q[:, 0] > 193.5)].round(2), axis=0)
    return q[np.argsort(-q[:, 0])]


# --- canalele de pe tunel, după 53856 ---------------------------------------------------------------------
# Centru (X, Y, |Z|), grosime, lățime, normala în planul Y–Z.
DROP = [((-911, 561, 144), None, 58, 66), ((-910, 540, 152), None, 50, 66), ((-898, 512, 146), (.25, .97), 38, 72), ((-856, 478, 129.5), (.2, .98), 25, 82), ((-800, 428, 131), (.16, .985), 17, 90),
        ((-746, 374, 135), (.2, .98), 15, 92), ((-700, 324, 143), (.38, .92), 16, 100), ((-664, 280, 170), (.72, .7), 15, 106), ((-634, 248, 222), (.9, .43), 13, 110), ((-613, 228, 282), (.965, .26), 12, 114), ((-600, 216, 329), (.975, .2), 11, 116)]


def drop(ducts):
    c = np.array([q[0] for q in DROP], float)
    d = np.gradient(c, axis=0)
    st = []
    for k, (p, n, th, w) in enumerate(DROP):
        u = np.array([1., 0, 0]) if n is None else np.cross(d[k], [0, *n])
        st.append((p, u*np.sign(u[0]), w, th, 8 if n is None else min(8, th/2.6)))
    body = ducts.duct(st, 5, 1.8).trim_by_plane([0, 1, 0], 211)
    full = ducts.duct(st, 5, solid=True)
    at = lambda k, a=0.: (np.array(DROP[k][0], float)+np.array([0, *DROP[k][1]])*(DROP[k][2]/2+a), np.array([0, *DROP[k][1]]))
    # Nervura lungă și scobitura cu șurub din fotografie.
    (p, n), (q, m) = at(5, .8), at(7, .8)
    body -= hull([a+e*2.4+f*3 for a, g in ((p, n), (q, m)) for e in np.eye(3) for f in (g, -g*.4)])
    p, n = at(4, 1)
    body -= cylinder(p-n*8, p+n*6, 9, 12, 28)
    cup = cylinder(p-n*9.5, p-n*7.5, 10, n=28)
    head = cylinder(p-n*7.6, p-n*5, 5, 4, 20)
    ear = box((-956, 530, 150), (-944, 532, 170))
    felt = hull([(x, y, z) for x in (-946.5, -875.5) for y in (557, 565) for z in (112.5, 175.5)])-hull([(x, y, z) for x in (-943, -879) for y in (550, 570) for z in (116, 172)])
    return {DUCT_MAT: [body, cup, ear], 104: [felt], STEEL: [head]}, full


# --- căptușelile consolei, după 42646, 42647 și 68/300:140 -------------------------------------------------
LEFT = [(-970, 505, 10), (-722, 505, 8), (-706, 468, 6), (-436, 468, 30), (-364, 424, 60), (-140, 380, 6), (-116, 370, 8), (-116, 292, 5), (-162, 290, 5), (-166, 248, 6), (-302, 236, 5),
        (-306, 252, 4), (-318, 252, 4), (-320, 234, 5), (-446, 232, 4), (-448, 246, 4), (-458, 246, 4), (-461, 232, 5), (-520, 240, 10), (-566, 286, 20), (-660, 293, 10), (-790, 290, 30), (-850, 244, 30), (-930, 230, 14), (-970, 258, 6)]
RIGHT = [(-970, 505, 10), (-722, 505, 8), (-706, 468, 6), (-462, 468, 30), (-362, 418, 60), (-116, 374, 6), (-115, 300, 5), (-152, 296, 5), (-158, 250, 6), (-196, 238, 4), (-212, 238, 4), (-218, 254, 4), (-231, 254, 4), (-236, 237, 4),
         (-405, 234, 4), (-413, 250, 4), (-423, 250, 4), (-431, 233, 4), (-520, 240, 10), (-566, 286, 20), (-660, 293, 10), (-800, 293, 30), (-880, 280, 20), (-970, 366, 6)]
SEAM = {1: [(-664, 296), (-752, 330), (-800, 398), (-806, 502)], -1: [(-664, 296), (-770, 420), (-806, 502)]}     # marginea plăcii de carton
HOLE = (-735, 366)


class Flank:
    """|Z| al feței căptușelii: în față din fotografii, în spate pe fosta mochetă, strânsă sub consolă."""
    def __init__(self, atlas, s, body, felt):
        self.x, self.y = np.arange(-990., -90, 6), np.arange(216., 580, 6)
        X, Y = np.meshgrid(self.x, self.y, indexing='ij')
        w = np.interp(X, [-985, -950, -900, -870, -800, -740, -650, -560, -480], [164, 158, 151, 146, 143, 138, 127, 108, 100])
        photo = w+.24*(400-np.clip(Y, 300, 400))
        # Spre spate rămâne fața din V43, strânsă sub consolă în V46; la fel limba de sus, care intră sub ramă.
        from scipy.interpolate import NearestNDInterpolator
        old = np.full(X.shape, -1e3)
        self.cast(old, self.tris(atlas, 486 if s > 0 else 488, s), 330)
        near = NearestNDInterpolator(np.stack([X[old > 0], Y[old > 0]], 1), old[old > 0])
        back = np.where(old > 0, old, near(X, Y))
        on = ease((X+520)/100)
        keep = np.where(old > 0, on, 0)
        under = np.full(X.shape, -1e3)                          # izolația tunelului
        self.cast(under, felt*[1, 1, s], 1e3)
        under = np.where(X < -420, under+5.8-3.4*ease((Y-392)/12), -1e3)
        photo = np.maximum(photo, under)
        z = photo+(back-photo)*on
        full = np.full(X.shape, -1e3)
        v, _, f = mesh(body, 30)
        self.cast(full, v[f], 1e3)
        z = np.where((full > 0) & (Y > 285), np.maximum(z, full+2.6), z)
        shell = np.full(X.shape, -1e3)                          # consola: căptușeala intră sub marginea ei
        self.cast(shell, self.tris(atlas, 481, s)*[1, 1, -1], 1e3, low=-1e3)
        cap = np.where((shell > -900) & ((Y < 490) | (X < -704)), -shell-2.9, 1e3)
        q = np.pad(cap, 1, 'edge')                               # și o celulă pe lângă margine
        cap = np.minimum(cap, q[1:-1, 2:])
        cone = cap.copy()
        for _ in range(6):
            q = np.pad(cone, 1, 'edge')
            cone = np.minimum.reduce([cone, q[:-2, 1:-1]+7, q[2:, 1:-1]+7, q[1:-1, :-2]+7, q[1:-1, 2:]+7])
        for _ in range(8):
            q = np.pad(z, 1, 'edge')
            z = (q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:]+2*z)/6
            z = np.where((full > 0) & (Y > 285), np.maximum(np.minimum(z, cone), full+5.4), np.minimum(z, cone))
            z = np.minimum(np.maximum(z, under), cap)
        self.z = np.minimum(z+(back-z)*keep, cone)

    @staticmethod
    def tris(atlas, i, s):
        t = np.vstack([(lambda q: q[0][q[2]])(atlas.data_of(p)) for p in atlas.parts(i)])*[1, 1, s]
        return t[t[:, :, 2].min(1) > 20]

    def cast(self, grid, tris, far, low=0.):
        for t in tris:
            if t[:, 2].max() < low or t[:, 2].max() > far:
                continue
            i = np.flatnonzero((self.x >= t[:, 0].min()-1e-6) & (self.x <= t[:, 0].max()+1e-6))
            j = np.flatnonzero((self.y >= t[:, 1].min()-1e-6) & (self.y <= t[:, 1].max()+1e-6))
            q = np.c_[t[:, :2], np.ones(3)]
            if not len(i) or not len(j) or abs(np.linalg.det(q)) < 1e-6:
                continue
            X, Y = np.meshgrid(self.x[i], self.y[j], indexing='ij')
            w = np.stack([X, Y, np.ones_like(X)], -1)@np.linalg.inv(q)
            z = np.where((w > -1e-6).all(-1), w@t[:, 2], -1e4)
            grid[np.ix_(i, j)] = np.maximum(grid[np.ix_(i, j)], z)

    def __call__(self, x, y):
        a, b = np.clip((x-self.x[0])/6, 0, len(self.x)-1.001), np.clip((y-self.y[0])/6, 0, len(self.y)-1.001)
        i, j = a.astype(int), b.astype(int)
        u, w, g = a-i, b-j, self.z
        return (g[i, j]*(1-u)+g[i+1, j]*u)*(1-w)+(g[i, j+1]*(1-u)+g[i+1, j+1]*u)*w


def hit(tris, x, y):
    """Cel mai mare |Z| al unor triunghiuri pe dreapta X, Y."""
    best = -1e3
    for t in tris:
        q = np.c_[t[:, :2], np.ones(3)]
        if abs(np.linalg.det(q)) > 1e-6:
            w = np.array([x, y, 1.])@np.linalg.inv(q)
            if (w > -1e-6).all():
                best = max(best, w@t[:, 2])
    assert best > 0, (x, y)
    return best


def lining(face, contour, s):
    c = shape_of(contour)
    if s > 0:
        c -= CrossSection.circle(20, 32).translate(HOLE)
    c -= CrossSection.circle(2.2, 12).translate((-551, 352))

    def layer(q, a, b):
        # Sub marginea consolei rămâne numai mocheta, strânsă.
        thin = lambda y: 1-.45*ease((y-392)/12)
        return q.extrude(1).refine_to_length(60).refine_to_length(13).warp_batch(lambda p: np.c_[p[:, :2], face(p[:, 0], p[:, 1])+(a+(b-a)*np.clip(p[:, 2], 0, 1))*thin(p[:, 1])])
    seam = SEAM[s]
    board = c.offset(-5) ^ shape_of([(p[0], p[1], 0) for p in seam]+[(-800, 700, 0), (-706, 700, 0), (-706, 390, 0), (0, 390, 0), (0, 100, 0), (-600, 100, 0)])
    q = smooth_path(np.array([(x, y, 0.) for x, y in seam]), 6, 30)
    q[:, 2] = face(q[:, 0], q[:, 1])
    piping = sweep(q, circle(1.5, 8))                             # treapta cartonului se citește prin mochetă
    return layer(c, -3.5, 0.), layer(board, -5., -3.5), piping


# --- covorașele, după fotografiile 171, 170 și 207 -----------------------------------------------------------
MATS = {1: [(-408, 640, 60), (-650, 648, 200), (-895, 642, 60), (-949, 628, 20), (-960, 575, 10), (-1010, 562, 20), (-1066, 552, 26), (-1059, 470, 200), (-1047, 353, 200), (-1034, 266, 8), (-938, 275, 6), (-936, 194, 26), (-854, 214, 120),
            (-763, 216, 120), (-673, 204, 100), (-560, 208, 60), (-480, 232, 60), (-408, 266, 40)],
        -1: [(-408, 640, 50), (-650, 648, 200), (-895, 642, 60), (-949, 628, 20), (-962, 580, 14), (-1034, 566, 26), (-1036, 480, 100), (-1032, 222, 26), (-1008, 210, 60), (-945, 190, 60), (-867, 193, 100), (-802, 189, 100), (-680, 187, 100), (-560, 190, 60), (-480, 224, 60), (-408, 266, 40)]}


def mat(top, s):
    """Covoraș pe fața mochetei: velur, bandă surfilată și nasturele din spate."""
    import floor
    keep = floor.ground, floor.round_poly
    # Pe partea șoferului covorașul trece peste placa de cauciuc.
    over = lambda x, z: 2.6*ease((x+990)/20)*ease((-720-x)/20)*ease((z-174)/20)*ease((570-z)/20) if s > 0 else 0.
    floor.ground = lambda x, z: (lambda a, b: top(a, b)+(2.6 if s > 0 else 4.5)+over(a, b))(np.asarray(x, float), np.asarray(z, float))
    floor.round_poly = lambda c, n: np.asarray(max(shape_of(c).to_polygons(), key=len))
    try:
        return floor.mat(MATS[s], s, (-436, 470))
    finally:
        floor.ground, floor.round_poly = keep


def heel(top):
    """Placa de cauciuc cu șanțuri din mocheta șoferului (43023), sub covoraș, cu decupajul pentru talpa accelerației."""
    plate = shape_of([(-968, 196, 12), (-968, 548, 12), (-742, 548, 16), (-742, 214, 16)])-shape_of([(-985, 206, 4), (-985, 268, 4), (-936, 268, 6), (-936, 206, 6)])
    lines = plate.offset(-9) ^ CrossSection.batch_boolean([CrossSection.square([4, 400]).translate([x, 180]) for x in np.arange(-960, -745, 11)], OpType.Add)
    f = lambda a: lambda x, z: top(x, z)+a
    return union([drape(plate, f(1.2), f(-1.5), 16), drape(lines, f(2.6), f(0), 16)])


def footrest(atlas):
    """Suportul din 68/300:167: placă lungă și îngustă, cu nervuri în lung, urechi și trei șuruburi, pe peretele din stânga al șoferului."""
    a, b = np.array([-964., 256, 637]), np.array([-1060., 397.5, 641.8])
    d = (b-a)/np.linalg.norm(b-a)
    w = np.array([0, 0, -1.])+d*d[2]
    w /= np.linalg.norm(w)
    n = np.cross(w, d)
    size, wide = np.linalg.norm(b-a), 58
    m = np.c_[w, d, n, a]
    assert n[0] > 0 and np.linalg.det(m[:, :3]) > 0
    plan = shape_of([(0, 0, 8), (wide, 0, 8), (wide-6, size, 10), (4, size, 10)])
    body = hull([*[(x, y, -8) for x, y in plan.to_polygons()[0]], *[(x, y, 1) for x, y in plan.to_polygons()[0]], *[(x, y, 3) for x, y in plan.offset(-2).to_polygons()[0]]])
    body -= hull([*[(x, y, -9) for x, y in plan.offset(-2.4).to_polygons()[0]], *[(x, y, -.4) for x, y in plan.offset(-2.4).to_polygons()[0]]])
    ribs = [hull([(x+e, y, z) for e, z in ((-1.5, 2.6), (1.5, 2.6), (-.8, 5), (.8, 5)) for y in (9, size-9)]) for x in np.linspace(8, wide-9, 9)]
    ears = [plate for plate in (rounded_ear(wide/2, -5), rounded_ear(14, size+5), rounded_ear(wide-16, size+5))]
    cup = [cylinder([x, y, -8.2], [x, y, -5], 5, 4, 20) for x, y in ((wide/2, -7), (14, size+7), (wide-16, size+7))]
    t = lambda q: q.transform(m.tolist())
    put(atlas, 490, {HEEL: [t(union([body, *ribs, *ears]))], STEEL: [t(q) for q in cup]})


def rounded_ear(x, y):
    s = 1 if y > 0 else -1
    return shape_of([(x-10, y-s*14, 1), (x+10, y-s*14, 1), (x+10, y+s*10, 8), (x-10, y+s*10, 8)]).extrude(2).translate([0, 0, -8])


SHIFT = across_y([(-550, -20, 12), (-520, -27, 16), (-462, -27, 16), (-462, 27, 16), (-520, 27, 16), (-550, 20, 12)], 440, 520)     # deschiderea pentru pârghie


def speedo(atlas):
    """Axul vitezometrului: capătul de la cutie, rupt în V43, se reface; piulița se strânge pe racord."""
    import post
    from routes import material_of, respan
    cut(atlas, 80, ([], lambda x, y, z: (x > -668) & (x < -656) & (z < -96)))
    respan(atlas, 80, material_of(atlas, 80, 'Oțel vopsit'), [(-710, 480.4, -27.3), (-690, 477, -44.7), (-670, 473.7, -60.7), (-650, 469, -72.5), (-643.7, 468.4, -75.3), (-620, 447, -85), (-606.5, 429, -83.4), (-600, 416, -78)],
           [(-710, 480.4, -27.3), (-690, 474, -42), (-668, 464, -56), (-645, 449, -68), (-622, 430, -76), (-603, 413, -78)], 3.8, 24)


def update(atlas, text):
    """Întoarce înălțimea tunelului pe X, pentru peretele despărțitor."""
    ducts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ducts)
    tri = np.vstack([(lambda q: q[0][q[2]])(atlas.data_of(p)) for p in atlas.parts(1191)])
    xs = np.arange(-950., -390, 10)
    peak = [tri[(tri[:, :, 0].min(1) <= x) & (tri[:, :, 0].max(1) >= x)][:, :, 1].max() for x in xs]
    peak = np.convolve(np.pad(peak, 3, 'edge'), np.ones(7)/7, 'valid')
    peak[-3:] = 458
    seam = section_of(tri, JOIN+.5)
    roof = lambda x: np.interp(x, xs, peak)

    # Canalele: bucata de pe tunel se reface, canalul plat de sub mochetă rămâne cel din V43.
    d, full = drop(ducts)
    m = {k: [flip(q) for q in v] for k, v in d.items()}
    put(atlas, 453, {DUCT_MAT: d[DUCT_MAT]+ducts.floor(1), 104: d[104], STEEL: d[STEEL]})
    put(atlas, 454, {DUCT_MAT: m[DUCT_MAT]+ducts.floor(-1), 104: m[104], STEEL: m[STEEL]})

    old = {}
    for s in (1, -1):                                            # mocheta veche la îmbinare
        t = np.vstack([(lambda q: q[0][q[2]])(atlas.data_of(p)) for p in atlas.parts(771)])*[1, 1, s]
        z = np.arange(180, 700, 4.)
        y = np.full(len(z), 205.)
        p = JOIN+2
        for a in t[(t[:, :, 0].min(1) <= p) & (t[:, :, 0].max(1) >= p) & (t[:, :, 1].max(1) < 240)]:
            q = np.c_[a[:, [0, 2]], np.ones(3)]
            if abs(np.linalg.det(q)) > 1e-6:
                w = np.c_[np.full(len(z), p), z, np.ones(len(z))]@np.linalg.inv(q)
                k = (w > -1e-6).all(1)
                y[k] = np.maximum(y[k], (w@a[:, 1])[k])
        old[s] = lambda q, z=z, y=y: np.interp(q, z, y)

    # Tabla.
    cut(atlas, 1191, ([(0, JOIN)], lambda x, y, z: x < JOIN))
    outer, inner = tunnel(roof, seam=seam), tunnel(roof, -1.6, seam=seam)
    swap(atlas, 1191, {atlas.parts(1191)[0]['material']: [solid(outer, inner)-SHIFT]})
    # Izolația: cămașa tunelului, apoi plăcile podelei sub mochete.
    cut(atlas, 773, ([(0, JOIN)], lambda x, y, z: x < JOIN))
    felt = [solid(tunnel(roof, 4.4, seam=seam), tunnel(roof, 1.2, seam=seam)).trim_by_plane([0, 1, 0], 214)-SHIFT]
    v, _, f = mesh(felt[0], 34)
    face = {s: Flank(atlas, s, full, v[f]) for s in (1, -1)}
    speedo(atlas)
    # Mochetele.
    cut(atlas, 771, ([(0, JOIN), (2, 689), (2, -689), (0, -808)], lambda x, y, z: (x < JOIN) & ((np.abs(z) < 689) | (x < -808))))
    atlas.g['meshes'][atlas.g['nodes'][771]['mesh']]['primitives'] = [p for p in atlas.parts(771) if atlas.g['materials'][p['material']]['name'] != 'Cauciuc.001']
    pile, tops = [], {}
    bump = cover(full.trim_by_plane([0, 1, 0], 211).trim_by_plane([0, -1, 0], -296).trim_by_plane([0, 0, 1], 176))
    for s in (1, -1):
        top = carpet(old[s], s, bump)
        tops[s] = top
        plan = outline(s)
        prints = [np.asarray(q) for q in ducts.footprint(s, 5.).to_polygons()]

        def under(x, z, top=top, prints=prints, s=s):
            f = pan(x)+np.interp(x, [-440, -404], [8.4, 8.6])
            for q in prints:
                f = np.where(inside(np.c_[x, z], q), np.maximum(f, 212.8), f)
            t = top(x, z)
            toe = ease((FOLD[s]+45-x)/50)
            return np.minimum(f+(t-19-f)*toe, t-3.2)
        s1 = drape(shape_of(plan), top, under)
        s1 -= hollow(full)
        if s < 0:
            s1 = s1.trim_by_plane([0, -1, 0], -462)              # până sub umărul cutiei
        pile.append(s1 if s > 0 else flip(s1))
        pad = shape_of([(-400.3, 214, 4), (-560, 186, 20), (-700, 186, 20), (-920, 196, 10), (-920, 700, 10), (-400.3, 690, 4)])
        pad -= ducts.footprint(s, 6.)
        felt.append((lambda q: q if s > 0 else flip(q))(drape(pad, lambda x, z: pan(x)+7.6, lambda x, z: pan(x)+1.6, 40)))
    swap(atlas, 773, {PAD: felt})
    uv = lambda v: np.c_[v[:, 0]+1200, v[:, 2]]/UV
    k, up_ = np.array([-.735, -.678, 0.]), np.array([-.678, .735, 0])
    pile[0] -= cylinder([0, 0, -60], [0, 0, 60], 15, n=32).transform(np.c_[np.cross(up_, k), up_, k, [-1040., 322., 212.]].tolist())
    swap(atlas, 771, {PILE: pile, HEEL: [heel(tops[1])]}, uv=uv)
    for i, s in ((774, 1), (776, -1)):
        put(atlas, i, mat(tops[s], s))
    footrest(atlas)

    # Căptușelile consolei.
    for i, j, contour, s in ((486, 487, LEFT, 1), (488, 489, RIGHT, -1)):
        g = face[s]
        cloth, board, piping = lining(g, contour, s)
        side = (lambda q: q) if s > 0 else flip
        v, n, f = mesh(side(cloth), 34)
        put(atlas, i, {BOARD: [side(board)], PILE: [side(piping)]}, [atlas.primitive(PILE, v, n, f, uv=np.c_[v[:, 0]+1200, v[:, 1]*1.25]/UV)])
        points = []
        for x, y in ((-551, 352),):
            z = float(g(np.array([x]), np.array([y]))[0])
            zx, zy = (float((g(np.array([x+a]), np.array([y+b]))-g(np.array([x-a]), np.array([y-b])))[0])/12 for a, b in ((6, 0), (0, 6)))
            e = np.array([-zx, -zy, 1])
            points.append(screw(np.array([x, y, z])+e/np.linalg.norm(e)*.2, e, 6, 2.2, 16, 2))
        # Al doilea șurub prinde limba căptușelii de rama consolei; limba însăși rămâne ascunsă și nu este modelată.
        frame = np.vstack([Flank.tris(atlas, k, s) for k in (480, 495)])
        x, y = -498. if s > 0 else -512., 532.
        near = frame[(np.abs(frame[:, :, 0]-x).min(1) < 60) & (np.abs(frame[:, :, 1]-y).min(1) < 60)]
        points.append(screw(np.array([x, y, hit(near, x, y)+.2]), np.array([0, 0, 1.]), 6, 2.2, 10, 2))
        put(atlas, j, {21: points if s > 0 else [flip(q) for q in points]})
    text.update({453: 'Canal nou de pe flancul tunelului spre podea, cu gură de pâslă și treaptă în colțul mochetei; canalul plat de sub mochetă este cel din V43', 454: 'Oglinda canalului din stânga, până la canalul plat de sub mochetă',
                 486: 'Conturul din 42647, prelungit până la perete, pe flancul drept al tunelului', 488: 'Conturul din 42646, prelungit până la perete, pe flancul drept al tunelului', 487: 'Urmează căptușeala', 489: 'Urmează căptușeala',
                 771: 'Mochetele din față refăcute după 43022 și 43023: cu burete gros, îndoitură și pantă spre perete', 773: 'Cămașă nouă pe tunel și plăci sub mochetele din față', 1191: 'Partea din față refăcută, cu flancurile aproape drepte din fotografii',
                 774: 'Contur nou, citit din fotografii pe mocheta refăcută', 776: 'Contur nou, citit din fotografii pe mocheta refăcută', 80: 'Capătul de la cutia de viteze refăcut', 490: 'Placă lungă cu nervuri, după 68/300:167, pe peretele din stânga al șoferului'})
    return roof


def hollow(full):
    """Golul lăsat de canal în buretele mochetei."""
    return Manifold.batch_boolean([full.translate(d) for d in ((0, 0, 0), (0, 3, 0), (3, 0, 0), (-3, 0, 0), (0, -2, 0))], OpType.Add)
