"""Punctele 13–16 din listă: capacul de sub bord 210, căptușelile consolei 486 și 488, canalele de aer 453 și 454, fusta barei din spate 153.

Formele rămân cele din V40, V42 și V43, făcute după fotografiile numite acolo. Atunci ele au fost scurtate sau turtite, fiindcă vecinii
vechi ocupau locul: bordul și coloana (mutate în V41 și V49), închizătoarele centurilor, mocheta și locașul roții de rezervă (V48). Aici
li se dă înapoi măsura notată în acele documente. Fotografiile nu mai pot fi deschise, deci adâncimea capacului rămâne estimată.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, grey_dilation, map_coordinates
from kit import *
from vecini import bend
import clear

COVER = (55., 30., 18.)                       # cu cât se adâncește capacul: piciorul dinspre tunel, mijlocul, piciorul dinspre ușă
FOAM = 211
TAIL = 95.                                     # cât le lipsea căptușelilor în spate
RISE = 8.                                      # de la 12 la 20 mm


def cover(v):
    x, z = v[:, 0], v[:, 2]
    d = np.interp(z, [208, 256, 338, 352, 518, 532], [0, COVER[0], COVER[0], COVER[1], COVER[1], COVER[2]])*np.clip((-790-x)/80, 0, 1)
    return np.c_[x-d, v[:, 1]-.17*d, v[:, 2]]


def skirt(v):
    """Fusta coboară înclinat spre față, ca în desen: 37 mm la mijloc, nimic la colțuri."""
    low = np.interp(v[:, 1], [300, 318, 333, 350, 366], [37, 24, 10, 4, 0])
    low = low*np.where(v[:, 1] < 257, np.clip((v[:, 0]-2059)/40, 0, 1), 1)      # buza de jos rămâne pe loc, deasupra evacuării
    return v-np.c_[low*(1-ease(520, 690, np.abs(v[:, 2])))*(v[:, 0] > 1990), np.zeros((len(v), 2))]


class Sheet:
    """Z-ul unei fețe de pe flancul tunelului, pe o parte, ca funcție de X și Y: fața dinspre habitaclu sau cea dinspre tunel."""
    def __init__(self, tris, outer):
        self.x, self.y = np.arange(-330., 21, 5), np.arange(224., 420, 4)
        z = np.full((len(self.x), len(self.y)), np.nan)
        pick = np.fmax if outer else np.fmin
        for q in tris:
            m = np.c_[q[:, :2], np.ones(3)]
            if abs(np.linalg.det(m)) < 1e-6:
                continue
            i = np.flatnonzero((self.x >= q[:, 0].min()) & (self.x <= q[:, 0].max()))
            j = np.flatnonzero((self.y >= q[:, 1].min()) & (self.y <= q[:, 1].max()))
            if len(i) and len(j):
                X, Y = np.meshgrid(self.x[i], self.y[j], indexing='ij')
                w = np.stack([X, Y, np.ones_like(X)], -1)@np.linalg.inv(m)
                z[np.ix_(i, j)] = pick(z[np.ix_(i, j)], np.where((w > -1e-6).all(-1), w@q[:, 2], np.nan))
        near = distance_transform_edt(np.isnan(z), sampling=(5, 4), return_distances=False, return_indices=True)
        self.z = z[tuple(near)]

    def __call__(self, x, y):
        return map_coordinates(self.z, [(x-self.x[0])/5, (y-self.y[0])/4], order=1, mode='nearest')


def lining(atlas, i, s):
    """Capătul din spate se întinde cu 95 mm și se lipește de mochetă, pe sub cureaua închizătoarei; în jurul șurubului ei rămâne o gaură."""
    def tris(k):
        t = np.vstack([v[f] for v, _, f, *_ in map(atlas.data_of, atlas.parts(k))])*[1, 1, s]
        return t[(t[:, :, 2].max(1) > 60) & (t[:, :, 2].max(1) < 260) & (t[:, :, 0].max(1) > -400) & (t[:, :, 0].min(1) < 80)]
    carpet, inner = Sheet(tris(771), True), Sheet(tris(i), False)

    def move(v):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]*s
        new = x+TAIL*np.clip((x+165)/(165-116), 0, 1)
        w = ease(-165, -122, new)
        return np.c_[new, y, s*(z+carpet(new, y)-carpet(x, y)-w*(inner(x, y)-carpet(x, y)-.9))]
    bend(atlas, i, move)
    # în față, spuma de pe dos ieșea prin mochetă în câteva locuri, încă din V48: se retrage cu 2,4 mm
    for j, p in enumerate(atlas.parts(i)):
        v, n, f, c, t = atlas.data_of(p)
        if p['material'] == FOAM:
            w = 2.4*(1-ease(-560, -500, v[:, 0]))
            atlas.parts(i)[j] = atlas.place(p, v-np.c_[0*w, .7*w, s*w])
    clear.carve(atlas, i, [clear.frame_box((-97.5, 325.5, 90), (-84.5, 338.5, 160))], s)


class Duct:
    """Înălțimea canalului plat pe o grilă X, Z: fața de sus, fața de jos și cu cât se ridică tavanul."""
    def __init__(self, atlas, i, s):
        self.x, self.z = np.arange(-1000., 30, 5), np.arange(90., 560, 5)
        top, low = np.full((len(self.x), len(self.z)), -1e3), np.full((len(self.x), len(self.z)), 1e3)
        for p in atlas.parts(i):
            v, _, f, *_ = atlas.data_of(p)
            for q in v[f]*[1, 1, s]:
                m = np.c_[q[:, [0, 2]], np.ones(3)]
                if abs(np.linalg.det(m)) < 1e-6:
                    continue
                a = np.flatnonzero((self.x >= q[:, 0].min()) & (self.x <= q[:, 0].max()))
                b = np.flatnonzero((self.z >= q[:, 2].min()) & (self.z <= q[:, 2].max()))
                if len(a) and len(b):
                    X, Z = np.meshgrid(self.x[a], self.z[b], indexing='ij')
                    w = np.stack([X, Z, np.ones_like(X)], -1)@np.linalg.inv(m)
                    y, ok, g = w@q[:, 1], (w > -1e-6).all(-1), np.ix_(a, b)
                    top[g] = np.maximum(top[g], np.where(ok, y, -1e3)); low[g] = np.minimum(low[g], np.where(ok, y, 1e3))
        flat = (low > 194) & (low < 206) & (top-low < 19)                # numai canalul de pe podea; partea înclinată are deja 14–17 mm
        self.up = RISE*np.clip(gaussian_filter(grey_dilation(flat.astype(float), size=(7, 7)), 1.8), 0, 1)
        self.s = s

    def move(self, v):
        at = [(v[:, 0]-self.x[0])/5, (v[:, 2]*self.s-self.z[0])/5]
        return map_coordinates(self.up, at, order=1, mode='constant')*ease(202, 207, v[:, 1])


def patch(atlas):
    bend(atlas, 210, cover)
    bend(atlas, 153, skirt)
    ducts = [Duct(atlas, i, s) for i, s in ((453, 1), (454, -1))]
    for i in (453, 454, 771, 774, 776):
        bend(atlas, i, lambda v: v+np.c_[np.zeros(len(v)), sum(d.move(v) for d in ducts), np.zeros(len(v))])
    lining(atlas, 486, 1)
    lining(atlas, 488, -1)


def parts():
    return {}
