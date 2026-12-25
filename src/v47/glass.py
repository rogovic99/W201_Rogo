"""Reperul farului: puncte (z, y) pe sticlă și adâncimea `d` în spatele ei. Milimetri, partea stângă, oglindită pentru dreapta.

Formele se construiesc „drept”, cu X = adâncimea d, apoi `bent` le așază pe suprafața înclinată a sticlei.
Suprafața este cea citită din dispersorul V46 (potrivire pătratică). Conturul este refăcut după fotografia frontală
a unui 190 D din 1992 (Anglia Car Auctions): marginea dinspre grilă coboară spre mijlocul mașinii, paralelă cu rama grilei.
"""
from shop import *
from solid import shade

LOW, HIGH = 567., 741.                                     # marginile sticlei: garnitura de jos ajunge la 563,5, capota coboară la 747
OUTER = 687., 691.                                         # muchia dinspre semnalizare, jos și sus
INNER = 346.5, 363.5                                       # muchia dinspre grilă, jos și sus
WALL = 640.                                                # dincolo de z = WALL peretele din spate rămâne paralel cu sticla


# 1 pentru piesa din stânga; -1 cât se construiește cea care va fi oglindită, ca inscripțiile ei să rămână citibile
HAND = [1]
straight = letters
GLYPHS = {'F': [[(.56, 1), (0, 1), (0, 0)], [(0, .53), (.46, .53)]], 'T': [[(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]],
          'P': [[(0, 0), (0, 1), (.42, 1), (.57, .87), (.57, .6), (.42, .48), (0, .48)]],
          'W': [[(0, 1), (.15, 0), (.32, .7), (.49, 0), (.64, 1)]],
          'e': [[(.02, .36), (.52, .36), (.52, .5), (.4, .66), (.14, .66), (0, .5), (0, .16), (.14, 0), (.4, 0), (.5, .1)]],
          'a': [[(.5, .66), (.5, 0)], [(.5, .5), (.38, .66), (.12, .66), (0, .5), (0, .16), (.12, 0), (.38, 0), (.5, .16)]],
          '<': [[(1.7, .2), (0, .2)], [(.45, .5), (0, .2), (.45, -.1)]], '+': [[(0, .5), (1, .5)], [(.5, 0), (.5, 1)]],
          'd': [[(.5, 1), (.5, 0)], [(.5, .5), (.38, .66), (.12, .66), (0, .5), (0, .16), (.12, 0), (.38, 0), (.5, .16)]],
          'y': [[(0, .66), (.27, 0)], [(.54, .66), (.18, -.26), (0, -.26)]],
          'm': [[(0, 0), (0, .66)], [(0, .5), (.12, .66), (.24, .66), (.33, .52), (.33, 0)], [(.33, .5), (.45, .66), (.57, .66), (.66, .52), (.66, 0)]]}


def letters(text, matrix, size, depth=.8, width=.13):
    """Literele din bay.py; pe piesa oglindită textul este întors în jurul mijlocului său."""
    m = np.array(matrix, float)
    if HAND[0] < 0:
        span = sum(dict(i=.3, l=.4, r=.58, n=.7, g=.7).get(c, .82) for c in text)-.22
        m[:, 3] += m[:, 0]*span*size
        m[:, 0] *= -1
    return straight(text, m, size, depth, width)


def words(text, size, width=.13, step=.86):
    """Text drept, centrat, în planul (u, v), cu relief pe w."""
    out, x = [], 0
    for c in text:
        if c in GLYPHS:
            out += [band([((x+a)*size, b*size) for a, b in line], width*size/2, 0, .3) for line in GLYPHS[c]]
        elif c != ' ':
            out.append(straight(c, [[1, 0, 0, x*size], [0, 1, 0, 0], [0, 0, 1, 0]], size, .3, width))
        x += dict([('<', 2.), ('I', .4)]).get(c, step)
    return union(out).translate([-(x-step+.6)*size/2, 0, 0])


def slope(z, y):
    """Abaterea sticlei pe X față de punctul (z, 650)."""
    return .2622*(np.asarray(y, float)-650)


def ease3(t):
    return t*t*(3-2*t)


def lens(z, y):
    z = np.asarray(z, float)
    return -2028.45+.1922*(z-526)+1.536e-4*(z-526)**2+slope(z, y)


def bent(s, step=14, upright=True):
    """Aduce un volum construit drept pe suprafața farului. În spate, la capac, înclinarea sticlei se pierde treptat."""
    def warp(v):
        v = np.array(v, float)
        d, y, z = v.T
        x = lens(z, y)+d
        if upright:
            t = np.clip((d-45)/60, 0, 1)*ease3(np.clip((WALL+6-z)/80, 0, 1))
            x -= slope(z, y)*ease3(t)
        v[:, 0] = x
        return v
    return s.refine_to_length(step).warp_batch(warp) if step else s.warp_batch(warp)


def flat(c, d0, d1):
    """Contur în (z, y) extrudat între adâncimile d0 și d1."""
    d0, d1 = min(d0, d1), max(d0, d1)
    return c.extrude(d1-d0).transform([[0, 0, -1, d1], [0, 1, 0, 0], [1, 0, 0, 0]])


def inner(y):
    return np.interp(y, (LOW, HIGH), INNER)+(np.minimum(np.asarray(y, float)-LOW, 0)+np.maximum(np.asarray(y, float)-HIGH, 0))*.1


def outer(y):
    return np.interp(y, (LOW, HIGH), OUTER)


def spot(u, v):
    """u: 0 la grilă, 1 la semnalizare; v: 0 jos, 1 sus."""
    y = LOW+(HIGH-LOW)*np.asarray(v, float)
    return np.asarray(u)*(outer(y)-inner(y))+inner(y), y


def ring(corners, radii, n=5):
    """Contur cu număr fix de puncte: n pe fiecare colț, cu raza dată."""
    c, out = np.asarray(corners, float), []
    for k, r in enumerate(np.broadcast_to(radii, len(c))):
        p, a, b = c[k], c[k-1], c[(k+1) % len(c)]
        a, b = (a-p)/np.linalg.norm(a-p), (b-p)/np.linalg.norm(b-p)
        half = np.arccos(np.clip(a@b, -1, 1))/2
        reach = min(r/np.tan(half), .48*np.linalg.norm(c[k-1]-p), .48*np.linalg.norm(c[(k+1) % len(c)]-p))
        t = np.linspace(0, 1, n)[:, None]
        q0, q1 = p+a*reach, p+b*reach
        out.append((1-t)**2*q0+2*t*(1-t)*p+t**2*q1)
    return np.vstack(out)


def oct8(z0, z1, y0, y1, cut, low=0., high=0.):
    """Opt colțuri în ordine trigonometrică; `cut` = teșitura (z, y) a colțurilor jos-înăuntru, jos-afară, sus-afară, sus-înăuntru.
    `low`, `high`: cât se abate muchia dinspre grilă jos și sus față de z0."""
    (a, b, c, d) = cut
    return [(z0+low+a[0], y0), (z1-b[0], y0), (z1, y0+b[1]), (z1, y1-c[1]), (z1-c[0], y1), (z0+high+d[0], y1), (z0+high, y1-d[1]), (z0+low, y0+a[1])]


def outline(grow=0., r=10., n=5):
    """Conturul sticlei, mărit cu `grow`."""
    a, b, y0, y1 = grow, grow, LOW-grow, HIGH+grow
    c = 5
    return ring([(INNER[0]-a+c, y0), (OUTER[0]+b-c, y0), (OUTER[0]+b, y0+c), (OUTER[1]+b, y1-c), (OUTER[1]+b-c, y1), (INNER[1]-a+c, y1), (INNER[1]-a-.4, y1-c), (INNER[0]-a+.4, y0+c)], r, n)


def body(sections):
    """Volum din contururi (d, puncte (z, y))."""
    return loft([np.c_[np.full(len(p), d), p[:, 1], p[:, 0]] for d, p in sections])


def surface(grid, angle=40):
    """Foaie subțire dintr-o rețea m×k de puncte."""
    m, k = grid.shape[:2]
    i = np.arange(m*k).reshape(m, k)
    p, q, r, s = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    return shade(grid.reshape(-1, 3), np.vstack([np.c_[p, q, r], np.c_[p, r, s]]), angle)


PHASE = np.array([0, .14, .38, .62, .86])


def flutes(zone, pitch, depth, at, rows=2, lean=0.):
    """Prisme verticale pe fața din spate a sticlei. `zone`: (u0, u1, jos(u), sus(u)); `lean`: cât alunecă în u până jos.
    Întoarce (fețele bombate, șanțurile dintre ele), ca foi separate, fiindcă pe sticla reală șanțurile se văd întunecate."""
    u0, u1, low, high = zone
    n = max(1, round((u1-u0)*(OUTER[0]-INNER[0])/pitch))
    phase = np.append((np.arange(n)[:, None]+PHASE).ravel(), n)
    u, wave = u0+(u1-u0)*phase/n, depth*abs(np.sin(np.pi*phase))
    grid = []
    for t in np.linspace(0, 1, rows):
        z, y = spot(u+lean*(1-t), low(u)*(1-t)+high(u)*t)
        grid.append(np.c_[lens(z, y)+at-wave, y, z])
    v, m, f = surface(np.array(grid), 179)
    count = len(u)-1
    cell = np.tile(np.arange(count), (rows-1)*2)
    groove = np.isin(cell % len(PHASE), (0, len(PHASE)-1))
    return (v, m, f[~groove]), (v, m, f[groove])
