"""Partea din spate a cablului lunetei încălzite (82/075:42) cu conectorul 45, suportul 48, șurubul 51 și șaiba 57.

Planșa arată cablul din mănunchiul de pe podea până la conectorul de pe montantul din spate stânga. Porțiunea din față merge împreună cu 275, deci aici este
modelată numai ramura care iese din mănunchi. Nu am găsit fotografii; traseul este ales prin spațiul liber din spatele tapițeriei.
"""
from bay import rbox
from forms import rod, screw
from kit import A, cylinder, frame, unit
from noduri import ID
from tabla import fold

CABLE, BLACK, ZINC, STEEL = 102, 4, 233, 3
LOW = [(1338, 666, 676), (1362, 674, 677), (1400, 702, 674), (1438, 770, 662), (1458, 850, 642), (1464, 900, 627), (1466, 914, 621), (1466, 921, 620)]
HIGH = [(1466, 938, 620), (1466, 943, 619), (1478, 940, 616), (1505, 934, 612), (1524, 935, 611), (1541, 945, 609), (1550, 956.4, 607.6)]


def cable():
    bands = [cylinder(A(*p)-d*4, A(*p)+d*4, 3.4, n=20) for p, d in ((LOW[2], unit(A(38, 48, -6))), (LOW[4], unit(A(13, 65, -17))))]
    tab = rbox((1546, 954.6, 606), (1555, 960.4, 608), .8, 2)
    return {CABLE: [rod(LOW, 2.6, 22, 14, 4), rod(HIGH, 2.6, 8, 14, 3)], BLACK: bands, STEEL: [tab]}


def fittings():
    c = rbox((1455, 920, 613.5), (1477, 930, 626.5), 1.6, 1)+rbox((1456.4, 929.4, 614.6), (1475.6, 939, 625.4), 1.4, 1)
    c += rbox((1462, 926, 626), (1470, 936, 627.6), .6, 2)                     # limba de blocare
    n = unit(A(0, -.5, -.86))                                             # fața dinspre habitaclu a montantului
    q = A(1486, 950.4, 635.6)
    s = fold([(-36, -15.5), (-30, -14.2), (-24, 1.2), (12, 1.2)], 1.2, 15, q, A(1, 0, 0), n, 1.5)
    s -= cylinder(q-n*6, q+n*8, 2.3, n=16)
    ring = cylinder(q+n*1.9, q+n*3, 6, n=32)-cylinder(q, q+n*6, 2.4, n=20)
    return {BLACK: [c], ZINC: [s, ring, screw(q+n*3, n, 4.6, 2.6, 12, 2.1)]}


def parts():
    return {ID['cablu_luneta']: cable(), ID['conector_luneta']: fittings()}
