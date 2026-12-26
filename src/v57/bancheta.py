"""Bancheta spate la locul ei: perna mai în față cu 100 mm și mai jos cu 65 mm, cu fustă până deasupra podelei; spătarul o urmează.

Reperele vin din fotografia 02-01 a unui 190 D 2.5 din 1986 (The MB Market), cu camera reconstituită după 9 puncte ale caroseriei: buza din față
a pernei iese la X 385–415 și Y 487–513, colțul fustei la X 447, Y 320, spătarul la X 898 pentru Y 680. Eroare estimată: ±25 mm.
Forma pernei și a spătarului rămâne cea din V29 și V50.
"""
import numpy as np
from croi import ease, warp
from skin import mirror                                     # noqa: F401
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from traversa import TOP, Z, prim, rail, thick

DX, DY = -100., -65.
PIPING = 192


def move(p):
    q = p+[DX, DY, 0]
    # buza de jos din față se strânge deasupra traversei; fusta acoperă locul
    low = (q[:, 0] < 520) & (np.abs(q[:, 2]) > 95)
    floor = 406-ease(300, 520, np.abs(q[:, 2]))*10
    q[:, 1] = np.where(low & (q[:, 1] < floor+20), floor+(np.maximum(q[:, 1], floor-28)-floor+28)*20/48, q[:, 1])
    return q


def back(p):
    """Spătarul: fața vine înainte cu 78 mm, marginea de sus dinspre poliță rămâne; jos coboară până la pernă și la prag."""
    x, y, z = p.T
    front = np.interp(y, [560, 600, 700, 950], [935, 935, 985, 1130])
    u = np.clip((x-front)/135, 0, 1)
    side = 1-ease(640, 745, np.abs(z))
    dx = -78*(1-ease(720, 960, y)*u)*side
    dx = np.where(y > 965, dx*(1-ease(1140, 1250, x)), dx)
    dy = (-58*(1-ease(585, 760, y))-42*(1-ease(400, 570, y)))*(1-ease(690, 760, np.abs(z)))
    dx = dx-48*(1-ease(410, 640, y))*ease(560, 610, np.abs(z))*side
    a = np.abs(z)
    dx = dx-2.5*(1-ease(600, 700, y))*side-20*ease(640, 700, a)*(1-ease(715, 750, a))*(1-ease(560, 720, y))-11*ease(430, 480, a)*(1-ease(620, 700, y))   # nu atinge peretele și cablul din spatele lui
    dy = dy+10*ease(430, 480, a)*(1-ease(580, 640, a))*(1-ease(620, 700, y))
    return np.c_[x+dx, y+dy, z]


def buckles(p):
    x, y, z = p.T
    w = np.maximum(ease(556, 612, y), 1-ease(885, 935, x))
    return np.c_[x-92*w, y-62*w, z]


def outline(atlas):
    """Conturul pernei în plan, sub linia tivului, de la o latură la alta prin față."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(131)])
    v = v[(v[:, 1] > 478) & (v[:, 1] < 548)]
    w, v = v[:, 1], v[:, [0, 2]]
    c = np.array([700., 0])
    a = np.arctan2(v[:, 1], c[0]-v[:, 0])
    r = np.hypot(*(v-c).T)
    t = np.linspace(-1.68, 1.68, 169)
    out, high = [], []
    for q in t:
        d = np.array([-np.cos(q), np.sin(q)])
        near = np.abs(a-q) < .035
        k = np.flatnonzero(near)
        high.append(w[k[r[k] > r[k].max()-3]].mean())
        out.append(np.percentile((v[near]-c)@d/np.cos(a[near]-q), 97))
    out = np.array(out)
    out = (out+out[::-1])/2
    out = np.convolve(np.pad(out, 3, 'edge'), np.ones(7)/7, 'valid')
    high = gaussian_filter1d((np.array(high)+np.array(high)[::-1])/2, 5)
    return np.c_[c[0]-out*np.cos(t), out*np.sin(t)], high


def skirt(atlas):
    q, high = outline(atlas)
    d = np.gradient(q, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[d[:, 1], -d[:, 0]]
    n *= np.sign((n*(q-[700, 0])).sum(1))[:, None]          # în afară
    x, z = q[:, 0], np.abs(q[:, 1])
    bottom = np.where(x < 520+0*z, 424-(424-304)*ease(104, 150, z), 292.)
    over = np.interp(z, Z, TOP)+15                          # colțurile trec peste capetele traversei
    x0, x1 = rail(np.minimum(z, 689))[:2]
    hit = ((x > x0-13) & (x < x1+22) & (z > 300)).astype(float)
    corner = np.maximum(gaussian_filter1d(maximum_filter1d(hit, 7), 2.2), hit)
    bottom = np.maximum(bottom, bottom+(over-bottom)*corner)
    rows = []
    for y, e in ((9, -6), (3, -1), (-6, 1.6), (-22, 1.8), (-60, 1)):
        rows.append(np.c_[q[:, 0]+n[:, 0]*e, high+y, q[:, 1]+n[:, 1]*e])
    for k in np.linspace(.2, 1, 6):
        y = high-60+(bottom-high+60)*k
        rows.append(np.c_[q[:, 0]-n[:, 0]*3*k, y, q[:, 1]-n[:, 1]*3*k])
    rows.append(np.c_[q[:, 0]-n[:, 0]*7, bottom+1, q[:, 1]-n[:, 1]*7])
    return thick(np.array(rows).transpose(1, 0, 2), 3.)


def parts():
    return {}


def patch(atlas):
    for i in (131,):
        warp(atlas, i, move)
    for i in (132, 133):
        warp(atlas, i, lambda p: p+[DX, DY, 0])
    # capetele din față ale arcurilor se sprijină pe mocheta traversei, nu trec prin ea
    warp(atlas, 133, lambda p: np.c_[p[:, 0], np.where((p[:, 0] < 500) & (p[:, 1] < 404), 383+(np.maximum(p[:, 1], 350)-350)*21/54, p[:, 1]), p[:, 2]])
    atlas.parts(131).append(prim(atlas, PIPING, [skirt(atlas)], 40))
    for i in (134, 410, 418):
        warp(atlas, i, back)
    for i in (420, 421):
        warp(atlas, i, buckles)
