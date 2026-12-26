"""Medalionul rotund de pe rama grilei (709): coroană de email albastru cu MERCEDES, BENZ și lauri, câmp cu mărgele, stea în relief.

Surse: planșa 88/135:41, 44 și 47; piesa demontată A 201 880 00 88 și grila unui W201 de serie, de aproape (docs/SURSE.md). Diametrul
de 38 mm este cel din listările emblemei W201/W124 și iese la fel din lățimea grilei. Reliefurile, mărgelele și frunzele sunt estimate.
"""
import numpy as np
from kit import A, circle, cylinder, loft
from manifold3d import Manifold

C, N, UP = A(-2085.6, 782, 0), A(-.972, .235, 0), A(.235, .972, 0)
N, UP = N/np.linalg.norm(N), UP/np.linalg.norm(UP)
SIDE = A(0, 0, 1)                                           # dreapta celui care privește mașina din față
R, IN, BAND = 19, 13.4, 1.3                                 # raza exterioară, raza discului cu stea, înălțimea coroanei
hull = Manifold.batch_hull
LETTERS = {                                                 # linii pe un caroiaj de 1 x 1
    'M': ['00 01 .5,.35 11 10'], 'E': ['10 00 01 11', '0,.5 .85,.5'], 'R': ['00 01 .75,1 1,.85 1,.62 .75,.48 0,.48', '.55,.48 10'],
    'C': ['1,.2 .75,0 .25,0 0,.25 0,.75 .25,1 .75,1 1,.8'], 'D': ['00 01 .6,1 1,.7 1,.3 .6,0 00'],
    'S': ['0,.15 .25,0 .75,0 1,.2 .9,.45 .1,.55 0,.8 .25,1 .75,1 1,.85'],
    'B': ['00 01 .7,1 .95,.85 .95,.65 .7,.52 1,.35 1,.15 .75,0 00', '0,.52 .7,.52'], 'N': ['00 01 10 11'], 'Z': ['01 11 00 10']}


def at(r, t, h=0):
    """Punct la raza `r`, unghiul `t` de la verticală spre dreapta privitorului și înălțimea `h` peste ramă."""
    return C+(UP*np.cos(t)+SIDE*np.sin(t))*r+N*h


def ring(r, w, h, base):
    """Margine rotunjită: raza mijlocului, jumătatea lățimii, înălțimea și baza ei."""
    q = np.linspace(0, np.pi, 9)
    p = [(r+w, -1.2), *[(r+w*np.cos(a), base+(h-base)*np.sin(a)) for a in q], (r-w, -1.2)]
    out = loft([np.array([at(a, t, b) for a, b in p]) for t in np.linspace(0, 2*np.pi, 96, endpoint=False)], closed=True)
    return out if out.volume() > 0 else loft([np.array([at(a, t, b) for a, b in p[::-1]]) for t in np.linspace(0, 2*np.pi, 96, endpoint=False)], closed=True)


def stroke(p, q, w, h0, h1):
    return hull([cylinder(x+N*h0, x+N*h1, w, n=8) for x in (p, q)])


def text(word, mid, step, below=False):
    """Text pe coroană, `mid` unghiul mijlocului; jos literele stau drepte, cu baza spre margine."""
    out, tall, wide = [], 2.85, 1.9
    for k, c in enumerate(word):
        t = mid+(k-(len(word)-1)/2)*step*(-1 if below else 1)
        o, u = at((R+IN)/2, t)-C, (UP*np.cos(t)+SIDE*np.sin(t))*(-1 if below else 1)
        s = (SIDE*np.cos(t)-UP*np.sin(t))*(-1 if below else 1)
        for line in LETTERS[c]:
            p = [tuple(map(float, x.split(','))) if ',' in x else (float(x[0]), float(x[1])) for x in line.split()]
            p = [C+o+s*(x-.5)*wide+u*(y-.5)*tall for x, y in p]
            out += [stroke(a, b, .3, BAND-.4, BAND+.12) for a, b in zip(p, p[1:])]
    return out


LEAF = [(-.2, .12), (.5, .4), (1, 1.15), (1.7, 1.7), (2.8, 1.82), (4.1, 1.3)]    # conturul frunzei: de-a lungul ramurii, în lateral
VEIN = [(1.1, .1), (1.7, .72), (2.7, .92), (4.1, 1.3)]


def laurel():
    """Câte o ramură pe fiecare parte, de la BENZ în sus: trei perechi de frunze conturate, boabe și frunza din vârf."""
    out, mid, step = [], (R+IN)/2+.05, np.radians(20.5)
    low, high = BAND-.4, BAND+.12
    for s in (-1, 1):
        put = lambda t, along, off: at(mid+off, s*(t-along/mid))
        for k in range(3):
            t = np.radians(134)-k*step
            for q in (-1, 1):
                for line in (LEAF, VEIN):
                    p = [put(t, a, q*b) for a, b in line]
                    out += [stroke(a, b, .17, low, high) for a, b in zip(p, p[1:])]
                p = put(t, 4.75, q*1.25)
                out.append(cylinder(p+N*low, p+N*high, .27, n=10))
            out.append(stroke(put(t, -1.2, 0), put(t, 5.6, 0), .15, low, high))
        t = np.radians(134)-3*step
        tip = [put(t, a, b) for a, b in ((.2, 0), (1.9, 1.05), (4, 0), (1.9, -1.05), (.2, 0))]
        out += [stroke(a, b, .17, low, high) for a, b in zip(tip, tip[1:])]
    return out


def beads():
    """Mărgelele câmpului argintiu, în rețea decalată."""
    out, p = [], 1.22
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, y = (j+(i % 2)/2)*p, i*p*.866
            if np.hypot(x, y) < IN-.95:
                o = C+UP*y+SIDE*x
                ring = lambda r, h: [o+N*h+(UP*np.cos(q)+SIDE*np.sin(q))*r for q in np.linspace(0, 2*np.pi, 8, endpoint=False)]
                out.append(Manifold.hull_points(np.array([*ring(.6, .4), *ring(.45, .85), o+N*1.02])))
    return out


def star():
    out = []
    for t in np.radians((0, 120, 240)):
        e = SIDE*np.cos(t)-UP*np.sin(t)
        wide, far = at(1.55, t), at(IN-.5, t)
        flat = [wide+e*2, wide-e*2, C, far+e*.3, far-e*.3]
        out.append(Manifold.hull_points(np.array([*[p+N*h for p in flat for h in (.3, 1.15)], C+N*2.5, far+N*1.6])))
    return out


def parts():
    """(crom, câmp argintiu, email albastru)"""
    marks = text('MERCEDES', 0, np.radians(12.6))+text('BENZ', np.pi, np.radians(13), True)+laurel()
    plate = cylinder(C-N*5, C+N*.5, R-.5, n=96)
    chrome = [plate, ring(R-.55, .55, 1.95, BAND-.3), ring(IN, .35, 1.6, BAND-.3), *marks]
    enamel = cylinder(C+N*.5, C+N*BAND, R-.6, n=96)-cylinder(C, C+N*4, IN, n=96)
    field = cylinder(C+N*.5, C+N*.6, IN, n=96)
    return chrome+star(), [field, *beads()], [enamel]
