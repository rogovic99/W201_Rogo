"""Ornamentul peretelui din spate al portbagajului (A 201 694 04 25, planșa 69/045, reperul 47).

Nodul 556 era pus cu susul în jos: partea lată urca în dreptul broaștei. În planșă fâșia lungă stă sus, îndoită peste prag, iar mijlocul coboară
în trapez spre podea. Fâșia are două ferestre dreptunghiulare și o crestătură la opritorul broaștei. Cotele sunt estimate din planșă și din
piesele vecine: opritorul 1224, garnitura 103 și capacele lămpilor 551 și 553.
"""
import numpy as np
from kit import *
from kit import A, curve
from centralizare import box, outline

PLASTIC = 82
KEEP = {556: {47: 47}}
SILL = [(2076.9, 519), (2076.9, 640), (2076.9, 752), (2079.6, 763), (2087, 767.4)]


def panel():
    line = np.array(curve([(*p, 0) for p in SILL], 3, 14))[:, :2]
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[-d[:, 1], d[:, 0]]
    t = 1.1
    s = outline(np.vstack([line+n*t, (line-n*t)[::-1]])).extrude(1196).translate([0, 0, -598])
    edge = [(-598, 800), (-598, 745), (-299.5, 745), (-293, 736), (-292, 700), (-292, 540), (-278, 523)]
    contour = edge+[(-z, y) for z, y in edge[::-1]]
    # extrudat pe X: (z, y) → (x, y, z)
    M = np.array([[0, 0, -1, 2140], [0, 1, 0, 0], [1, 0, 0, 0]], float)
    cut = outline(contour).offset(-4, JoinType.Round, 2, 24).offset(4, JoinType.Round, 2, 24)
    s ^= cut.extrude(90).transform(M)
    for z in (-262, 262):                                                                   # ferestrele din fața fâșiei
        s -= box((2060, 722, z-24), (2095, 742, z+24))
    s -= box((2060, 756, -26), (2130, 790, 26))                                             # crestătura opritorului
    s -= box((2060, 728, -19), (2130, 760, 19))
    for a, b in ((-495, -470), (539, 567)):                                                 # trecerea cablajului 275 spre lămpi
        s -= box((2060, 730, a), (2084, 757.5, b))
    return {PLASTIC: [s]}


def parts():
    return {556: panel()}


def patch(atlas):
    """Din fața veche rămâne doar butonul de cauciuc de la reperul 44."""
    keep = [p for p in atlas.parts(556) if p['material'] == 47]
    new = [p for p in atlas.parts(556) if p['material'] == PLASTIC]
    atlas.parts(556)[:] = [new[-1], *keep]
