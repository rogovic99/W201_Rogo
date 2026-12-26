"""Lateralele spătarului din spate (punctul 36 din GRESELI.md), puse în nodul banchetei, 134, câte una pe fiecare parte.

Fotografiile 0026 și 0027 ale unui 190 D din 1992 (Anglia Car Auctions) arată, în afara paspoalului, o fâșie lată de stofă simplă care se
întoarce de pe fața spătarului spre garnitura ușii și coboară pe lângă perna de șezut, până la prag. Ea acoperă pasajul roții. În model
locul era gol. Marginile urmează bancheta și garnitura 312 din V49; bombarea și grosimea sunt estimate din fotografii.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from manifold3d import Manifold, Mesh
from shop import *
import clear

# y; marginea ascunsă în spătar (z, x); marginea de lângă buza garniturii (z, x)
ROWS = np.array([
    (400, 606, 853, 742, 842), (440, 606, 868, 744, 851), (470, 606, 885, 748, 858), (500, 604, 905, 752, 864), (520, 598, 910, 757, 867), (540, 590, 926, 762, 877), (560, 560, 947, 766, 890), (580, 515, 969, 768, 905), (600, 543, 984, 768, 922), (620, 562, 994, 767, 946),
    (640, 573, 1009, 758, 982), (660, 580, 1012, 736, 1010), (680, 587, 1014, 716, 1034), (700, 592, 1014, 711, 1054), (720, 595, 1020, 708, 1084),
    (750, 597, 1035, 703, 1114), (780, 597, 1049, 708, 1129), (810, 596, 1068, 719, 1145), (840, 594, 1089, 718, 1163), (870, 592, 1109, 704, 1173),
    (890, 583, 1132, 694, 1175), (905, 577, 1143, 685, 1175), (915, 575, 1147, 679, 1173), (925, 573, 1152, 672, 1169), (935, 570, 1158, 665, 1164), (945, 566, 1165, 658, 1160)], float)
TOP = [(951, 5), (956, 14), (959, 28), (960.5, 60), (961, 110)]      # sus se întoarce peste umăr, spre polița lunetei
BACK = 7.                                                  # grosimea căptușelii


def ease(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def surface(m=26):
    ys = np.arange(400, 946, 6.)
    e = np.stack([PchipInterpolator(ROWS[:, 0], ROWS[:, k])(ys) for k in range(1, 5)])
    k = np.array([1, 4, 6, 4, 1])/16
    for _ in range(4):                                     # o pânză întinsă nu are cute de la rând la rând
        q = np.pad(e, ((0, 0), (2, 2)), mode='reflect', reflect_type='odd')
        e = sum(w*q[:, j:j+e.shape[1]] for j, w in enumerate(k))
    ys = np.r_[ys, [y for y, _ in TOP]]
    e = np.hstack([e, np.stack([[e[0, -1]-1, e[1, -1]+d, e[2, -1]-3, e[3, -1]+d] for _, d in TOP], 1)])
    z0, x0, z1, x1 = e[:, :, None]
    t = np.linspace(0, 1, m)[None]
    zc = z0+.74*(z1-z0)
    low = 1-ease(590, 640, ys)[:, None]                    # jos este întinsă, în fața cablajului; sus se bombează
    xc = x0+(low*.84+(1-low)*(.1+.35*ease(0, 60, x0-x1)))*(x1-x0)
    P = np.stack([(1-t)**2*x0+2*t*(1-t)*xc+t*t*x1, np.broadcast_to(ys[:, None], (len(ys), m)), (1-t)**2*z0+2*t*(1-t)*zc+t*t*z1], -1)
    return P


def bolster():
    P = surface()
    a, b = np.gradient(P, axis=0), np.gradient(P, axis=1)
    n = np.cross(a, b)
    n /= np.linalg.norm(n, axis=-1)[..., None]
    n *= np.sign((n@[1., -.6, 0]).sum())                   # spre caroserie: în spate și în jos
    r, m = P.shape[:2]
    g = np.arange(r*m).reshape(r, m)
    p, q, s, t = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
    face = np.vstack([np.c_[p, q, s], np.c_[p, s, t]])
    rim = np.r_[g[:, 0], g[-1, 1:], g[-2::-1, -1], g[0, -2:0:-1]]
    nxt, k = np.roll(rim, -1), r*m
    f = np.vstack([face, face[:, ::-1]+k, np.c_[rim, rim+k, nxt+k], np.c_[rim, nxt+k, nxt]])
    v = np.vstack([P.reshape(-1, 3), (P+BACK*n).reshape(-1, 3)])
    out = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    if out.volume() < 0:
        out = Manifold(Mesh(v.astype('f4'), f[:, ::-1].astype('u4')))
    assert out.status().name == 'NoError' and out.volume() > 0, (out.status(), out.volume())
    return out


def loom(v):
    """Cablajul lămpilor (275) trece pe sub laterală, lipit de pasajul roții: 7 mm mai în spate."""
    y = v[:, 1]
    w = ease(340, 430, y)*(1-ease(480, 535, y))*(v[:, 2] > 600)*(v[:, 0] > 780)*(v[:, 0] < 1120)
    return v+np.c_[7*w, 0*w, 0*w]


def patch(atlas):
    clear.warp(atlas, 275, loom)
    s = bolster()
    k = next(j for j, p in enumerate(atlas.parts(134)) if atlas.g['materials'][p['material']]['name'].startswith('Tiv'))
    atlas.parts(134).append(atlas.primitive(atlas.parts(134)[k]['material'], *merge(mesh(s, 50), mesh(flip(s), 50))))


def parts():
    return {}
