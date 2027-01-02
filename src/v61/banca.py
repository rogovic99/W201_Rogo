"""Perna banchetei ajunge sub spătar și pe mijloc, între închizătoare.

Din V29 perna avea două scobituri la închizătoare, iar V57 a mutat-o în față cu 100 mm și spătarul numai cu 78. Între ele rămânea un gol de până la 65 mm,
prin care se vedeau podeaua și cadrul. Pe planșa 92/015 marginea din spate a pernei este continuă. Chingile ies acum prin rostul dintre pernă și spătar.
Cât intră perna sub spătar este estimat.
"""
import numpy as np
from croi import ease, warp

START = 700.                                                # de aici spre spate perna se întinde
Z = np.array([*range(0, 231, 10), 700.])
KNOTS = [0, 30, 58, 74, 84, 100, 130, 150, 170, 185, 200, 215, 230]   # z, cu ținta marginii (x), plafonul sub spătar (y) și cât urcă buza
TARGET = np.interp(Z, KNOTS, [915, 918, 925, 932, 930, 921, 918, 916, 913, 908, 893, 872, 866])
CAP = np.interp(Z, KNOTS, [527, 527, 527, 528, 528, 527, 527, 526, 523, 518, 530, 570, 600])
LIFT = np.interp(Z, KNOTS, [6.5, 6.5, 8, 13, 14, 11, 10.5, 10.5, 9, 6, 2, 0, 0])
_edge = {}


def rear(atlas):
    """Marginea din spate a pernei, pe fâșii de z."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(131)])
    a = np.abs(v[:, 2])
    return np.array([v[np.abs(a-z) < 7, 0].max() for z in Z[:-1]]+[866.])


def stretch(p):
    x, y, z = p.T
    a = np.abs(z)
    e, t = np.interp(a, Z, _edge['x']), np.interp(a, Z, TARGET)
    u = np.clip((x-START)/(e-START), 0, None)
    w = u*u*(3-2*np.minimum(u, 1))
    q = x+(t-e)*w
    cap = np.interp(a, Z, CAP)
    k = ease(848, 890, q)*(a < 215)
    y = np.where((y > cap-14) & (k > 0), y+(np.minimum(y, cap-14+(y-cap+14)*.45)-y)*k, y)
    lift = np.interp(a, Z, LIFT)   # buza din spate urcă până sub spătar
    return np.c_[q, y+lift*ease(835, 900, q)*ease(470, 510, y), z]


def frame(p):
    """Vergeaua din spate a cadrului coboară cu 15 mm și vine în față cu 10, ca să rămână în burete."""
    x, y, z = p.T
    k = ease(790, 850, x)*(1-ease(200, 240, np.abs(z)))
    return np.c_[x-10*k, y-15*k, z]


def parts():
    return {}


def patch(atlas):
    _edge['x'] = rear(atlas)
    warp(atlas, 131, stretch)
    warp(atlas, 132, frame)
