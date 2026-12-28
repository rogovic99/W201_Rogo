"""Baia de ulei 794: fundul din spatele cuvei urcă spre volantă.

Desenele din lucrarea 01.10-315 (paginile 4 și 5, băi de 602 și 603) arată partea joasă din spate înclinată: la 603.971 are circa 62 mm sub flanșă
lângă cuvă și circa 40 mm la peretele din spate. În V56 era dreaptă, iar bara centrală a direcției, adusă la loc de parghii.py, o atingea la bracaj.
Flanșa, șuruburile, cuva și carterul volantei nu se mută. Cotele sunt citite din desen, deci estimate.
"""
import numpy as np
from croi import warp

AXIS, FLANGE = 384., 62.                                     # axul cotit; îmbinarea, la 62 mm sub el
UP = np.array([0, np.cos(np.radians(15)), -np.sin(np.radians(15))])
START, END, RISE = -1513., -1217., 22.


def lift(v):
    depth = -(v-[0, AXIS, 0])@UP-FLANGE
    t = np.clip((v[:, 0]-START)/(END-START), 0, 1)
    return v+UP*(RISE*t*np.clip((depth-16)/38, 0, 1))[:, None]


def parts():
    return {}


def patch(atlas):
    warp(atlas, 794, lift, only=(0,))                        # a doua primitivă este carterul volantei
