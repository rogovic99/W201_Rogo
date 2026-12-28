"""Punctul 56 din docs/GRESELI.md: toba centrală (1146) urcă în cupola podelei, cu țeava de ieșire (1236), suspensia (1147) și capătul țevii finale (1141).

În fotografiile 4 și 30 ale unui 190 E 2.5-16 Evolution I (The MB Market), fundul tobei este cam la nivelul podelei, iar cochilia de jos este
mai adâncă decât cea de sus, cu țevile intrate sus, lângă îmbinare. Evolution I are două țevi înaintea tobei, iar 190 D una singură, deci de acolo
vin numai locul și împărțirea tobei. Cotele sunt estimate.
"""
import numpy as np
from base import module

croi = module('croi', 'v57')
ease, warp = croi.ease, croi.warp

LIFT, SEAM = 76., 20.                                        # toată toba; îmbinarea cochiliilor și țevile, în plus
LOW, MID, HIGH = 98., 160., 222.

pipe = lambda x: (LIFT+SEAM)*ease(235, 655, x)*(1-ease(950, 1240, x))


def body(p):
    x, y, z = p.T
    return np.c_[x, y+LIFT+SEAM*np.interp(y, [LOW, MID, HIGH], [0, 1, 0]), z]


def tube(p):
    return p+np.c_[0*p[:, 0], pipe(p[:, 0]), 0*p[:, 0]]


def hanger(p):
    """Suspensia: jos merge cu toba, sus rămâne prinsă de cadru."""
    return p+(tube(p)-p)*(1-ease(240, 395, p[:, 1]))[:, None]


def cable(p):
    """Cablul din dreapta al frânei de mână trece peste țeavă."""
    x, y, z = p.T
    return np.c_[x, y+43*ease(965, 1050, x)*(1-ease(230, 430, np.abs(z))), z]


def parts():
    return {}


def patch(atlas):
    for k, p in enumerate(list(atlas.parts(1146))):
        warp(atlas, 1146, body if p['material'] == 276 else tube, only=(k,))
    warp(atlas, 1236, tube, ((900, 100, -300), (1100, 300, 0)), 12.)
    warp(atlas, 1141, tube, ((1050, 100, -260), (1250, 400, 0)), 12.)
    warp(atlas, 1147, hanger, ((900, 100, -300), (1100, 420, 0)), 8.)
    warp(atlas, 1142, tube)
    warp(atlas, 667, cable, ((950, 200, -450), (1180, 330, -60)), 6.)
