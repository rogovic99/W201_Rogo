"""Desenul frontal al distribuției (manualul 602, 05.10-330/1, P05-0182-37), adus la scară.

Axul cotit și axul cu came din desen se suprapun peste cele din model; de aici ies scara (0,681 mm pe punct) și rotirea foii. Verificare: cu
pinioanele de 19, 38 și 38 de dinți și cu lanțul curbat peste șină ies 126 de zale, cât are lanțul din catalog.
"""
import numpy as np
from engine import CAM, CRANK, tilted
from bay import across, area

JOINT = 322.3                                               # îmbinarea bloc–baie: linia groasă a garniturii, la 62 mm sub axul cotit
_M = complex(CAM[1]-0, CAM[0]-CRANK[1])/complex(491-507, 849-292)


def mm(u, v=None):
    """Punct din desen → (z, y) în reperul motorului."""
    p = np.atleast_2d(np.asarray(u if v is None else (u, v), float))
    q = _M*((p[:, 0]-507)+1j*(849-p[:, 1]))
    out = np.c_[q.real, q.imag+CRANK[1]]
    return out[0] if v is not None or np.ndim(u) == 1 else out


PUMP = mm(705, 643)                                         # pinionul pompei de injecție
OIL = mm(566, 1004)                                         # pinionul pompei de ulei
CRANK_, CAM_ = np.array([0., 384.]), np.array([CAM[1], CAM[0]])


def side(points, x0, x1, holes=()):
    """Contur (z, y) extrudat pe lungimea motorului."""
    return across(area([tuple(p) for p in points], holes), x0, x1)
