"""Raftul pasajului față din dreptul amortizorului (65 în stânga, 70 în dreapta) și cablul de masă al unității ABS (1197).

Căptușelile demontate 54218 și 54217 au a treia ureche între ridicarea de deasupra amortizorului și cută. În spatele ei trebuie să existe perete
vertical, iar raftul urca până la 735 mm, chiar peste piuliță. Coboară cu cel mult 22 mm. Nicio fotografie nu arată tabla goală: valoarea este dedusă
din locul urechii. Turnul, brida lui și marginea de sus nu se mișcă.
1197 trecea prin raft spre roată. Se prinde acum pe fața peretelui dinspre motor, sub motorul pompei; punctul de prindere rămâne estimat.
"""
import numpy as np
from croi import warp
from kit import A, cylinder, ease, nut, pipe

BLACK, STEEL, ZINC = 2, 3, 183
DOWN = 22.


def lower(p):
    x, y, z = p[:, 0], p[:, 1], np.abs(p[:, 2])
    k = ease(-1500, -1425, x)*(1-ease(-1345, -1290, x))*ease(588, 628, z)*(1-ease(742, 792, y))*ease(640, 690, y)
    return p-np.c_[0*k, DOWN*k, 0*k]


def parts():
    a, b = A(-1740, 618, 630.5), A(-1708, 646, 660.8)          # borna de pe motorul pompei; peretele este la z 663
    d = A(0, 0, 1)
    cable = pipe([a+(3, 5, 2), a+(9, 13, 9), (-1722, 629, 649), b+(-9, -8, -2), b+(-3, -3, .4)], 3, 16, 2, 9)
    lugs = cylinder(b, b+d*2, 7, n=28)+cylinder(a, a+d*2, 6.5, n=28)
    return {1197: {BLACK: [cable], STEEL: [lugs], ZINC: [nut(b-d*5, b, 10)+cylinder(b-d*7, b-d*4.8, 2.9, n=18)]}}


def patch(atlas):
    for i in (65, 70):
        for k, p in enumerate(atlas.parts(i)):
            q = atlas.data_of(p)[0]
            if np.abs(lower(q)-q).max() > 1e-3:
                warp(atlas, i, lower, [(-1510, 630, -700), (-1280, 800, 700)], 14., [k])
