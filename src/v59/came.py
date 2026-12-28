"""Axul cu came 1272, supapele și arcurile 1276–1295: fazele din manual, ordinea supapelor și contactul cu tacheții.

Fazele: manualul 602/603, lucrarea 05.10-215/1, la cursa de 2 mm: admisia se deschide la 11° după PMS și se închide la 17° după PMI, evacuarea se
deschide la 28° înainte de PMI și se închide la 15° înainte de PMS (tabelul scrie „BDC” și la ultima, o greșeală de tipar).
Ordinea: figura P05-2268-13 din aceeași lucrare arată comparatorul pe supapa de admisie a cilindrului 1, la al doilea tachet de la lanț. Canalele
din V45 erau deja așa; supapele și camele aveau admisia în față.
Cama este un cerc de bază și unul de vârf, unite prin tangente. Raza de bază vine din distanța ax–tachet din model, iar cele 2 mm din manual dau
restul. Cursa maximă de 6,7 mm a rămas cea estimată în V13; manualul nu o dă.
"""
import numpy as np
from base import module
from kit import cylinder, hull

engine = module('engine', 'v45', 'engine_came')
BORES = (-1682, -1585, -1488, -1391, -1294)
ORDER = (1, 2, 4, 5, 3)
REST, BASE_R, LIFT, WIDTH = 17., 15.3, 6.7, 17.              # unghiul arborelui cotit în model, ca în src/v13/geometry.py; mm
SIDE = {'admisie': 20, 'evacuare': -20}                      # x față de axa cilindrului; lanțul este în față, la x mic
OPEN = {'admisie': (360+11, 540+17), 'evacuare': (180-28, 360-15)}               # grade de arbore după aprindere, la 2 mm
PEAK = {k: (a+b)/2 for k, (a, b) in OPEN.items()}
FAR = {k: (LIFT-2)/(1-np.cos(np.radians((b-a)/4))) for k, (a, b) in OPEN.items()}               # ax–vârf
NOSE = {k: BASE_R+LIFT-d for k, d in FAR.items()}
VALVES = {(k, kind): 1276+4*k+2*n for k in range(5) for n, kind in enumerate(('admisie', 'evacuare'))}
UP = np.array([0, np.cos(np.radians(15)), -np.sin(np.radians(15))])


def angle(k, kind, crank=REST):
    """Unghiul vârfului camei față de axa cilindrilor, spre stânga mașinii; la 180° apasă tachetul."""
    return 180+(crank-144*ORDER.index(k+1)-PEAK[kind])/2


def lift(k, kind, crank=REST):
    return max(0., -FAR[kind]*np.cos(np.radians(angle(k, kind, crank)))+NOSE[kind]-BASE_R)


def lobes():
    out = []
    for (k, kind), _ in VALVES.items():
        a, x = np.radians(angle(k, kind)), BORES[k]+SIDE[kind]
        c = engine.CAM
        tip = c+FAR[kind]*np.array([np.cos(a), np.sin(a)])
        ring = lambda q, r, n: [(x+s*WIDTH/2, q[0]+r*np.cos(t), q[1]+r*np.sin(t)) for s in (-1, 1) for t in np.arange(n)*2*np.pi/n]
        out.append(engine.tilted(hull(ring(c, BASE_R-.03, 96)+ring(tip, NOSE[kind]-.03, 72))))
    return out


def share(v, x):
    """Cât din cursa supapei urmează fiecare punct al arcului: tachetul și talerul tot, capătul de jos deloc. La fel ca în motor.js."""
    e = np.array([engine.engine(q) for q in v])
    r = np.hypot(e[:, 0]-x, e[:, 2]-engine.CAM[1])
    return np.where(r > 16, 1., np.clip((e[:, 1]-720.5)/(742.9-720.5), 0, 1))


def parts():
    return {}


def patch(atlas):
    from traversa import prim
    lists = atlas.parts(1272)
    k, = [k for k, p in enumerate(lists) if p['material'] == 76]
    lists[k] = prim(atlas, 76, lobes())
    for (c, kind), i in VALVES.items():
        h, old, new = lift(c, kind), BORES[c]-SIDE[kind], BORES[c]+SIDE[kind]
        for node, part in ((i, lambda v: np.ones(len(v))), (i+1, lambda v: share(v, old))):
            lists = atlas.parts(node)
            for k, p in enumerate(lists):
                v = atlas.data_of(p)[0]
                lists[k] = atlas.place(p, v+[new-old, 0, 0]-np.outer(part(v)*h, UP))
