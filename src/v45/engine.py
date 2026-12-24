"""Reperul motorului: axul cotit este la y 384, z 0, iar motorul stă înclinat 15° spre dreapta mașinii.

Manualul de reparații, 18.10-005: „Because of the installation position tilted 15° to the right”. Modulele motorului lucrează cu
motorul drept și sunt rotite la sfârșit, în tilt.py. Cotele chiulasei: 01.10-418 (înălțime 143 mm), plan 01.10-415 și secțiunea
07.1.10-010/24. Poziția fuliilor: 13.10-342/6, desen la scară, verificat prin lungimea curelei de 2030 mm.
"""
import numpy as np

ANGLE = 15.
C15, S15 = np.cos(np.radians(ANGLE)), np.sin(np.radians(ANGLE))
TURN = np.array([[1, 0, 0], [0, C15, S15], [0, -S15, C15]])          # motor → caroserie
CRANK = np.array([0, 384., 0])
DECK, TOP = 621., 763.5                                              # planul blocului cu garnitura și planul capacului
BORES = [-1682., -1585., -1488., -1391., -1294.]
CAM = np.array([763.5, -8.5])                                        # (y, z): lagărul este centrat pe planul de sus al chiulasei
PUMP = np.array([511., 139.6])                                       # (y, z): 122 de zale pe roți de 19, 38 și 38 de dinți
PUMP_OLD, CAM_OLD = np.array([467., 155.]), np.array([740., 0.])


def body(p):
    """Punct din reperul motorului în reperul caroseriei."""
    return (np.asarray(p, float)-CRANK)@TURN.T+CRANK


def engine(p):
    """Punct din reperul caroseriei în reperul motorului."""
    return (np.asarray(p, float)-CRANK)@TURN+CRANK


# Fulii: (z, y, raza curelei). Desenul 13.10-342/6 arată motorul în poziția montată, deci cotele citite sunt în reperul caroseriei:
# numai așa rămâne fulia servodirecției ascunsă sub furtunul radiatorului, ca în ambele fotografii ale proprietarului.
MOUNTED = dict(servo=(289.2, 591.1, 67.7), water=(-71.8, 509.6, 67.7), alternator=(-193.3, 395., 32.4), idler=(66.3, 498.6, 42.8), crank=(0., 384., 57.3))
PULLEY = {k: (*engine([0, y, z])[:0:-1], r) for k, (z, y, r) in MOUNTED.items()}


def tilted(solid):
    """Corp desenat în reperul motorului, pus într-o piesă care se dă direct în reperul caroseriei."""
    return solid.transform(np.c_[TURN, CRANK-TURN@CRANK])


# Injectorul: camera de 38 mm deasupra blocului, axa înclinată cu 19° spre stânga, din secțiunea 07.1.10-010/24.
SEAT = np.array([615., 13.5])                                        # (y, z) la baza precamerei
LEAN = np.radians(19.)
AXIS = np.array([0, np.cos(LEAN), np.sin(LEAN)])


def injector(v):
    """Din poziția veche a injectorului (axă la 27,5°, prea lung) în poziția din secțiune; diametrele rămân."""
    old = np.array([0, 1, .52])/np.hypot(1, .52)
    x = np.asarray(v, float)-[0, 621, 24]
    s = x@old
    side = x-s[:, None]*old
    a = np.arctan(.52)-LEAN
    c, t = np.cos(a), np.sin(a)
    side = np.c_[side[:, 0], side[:, 1]*c+side[:, 2]*t, -side[:, 1]*t+side[:, 2]*c]
    return np.array([0, *SEAT])+s[:, None]*.7*AXIS+side
