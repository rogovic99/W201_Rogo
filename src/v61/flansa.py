"""Flanșa pe care stă lipită marginea de jos a parbrizului, adăugată la traversa 929.

Geamul W201 este lipit (67/015:8 este setul de lipire), dar în model marginea lui de jos stătea în aer, iar de la volan se vedeau printre bord și geam
clemele ornamentului și mecanismul ștergătorului. Flanșa urcă de pe traversă și se îndoaie paralel cu geamul, cu cordonul de adeziv între ele.
Cotele și forma sunt estimate; nu am avut o fotografie a flanșei.
"""
import numpy as np
from base import module
from forms import mesh
from kit import ease
from manifold3d import Manifold
from tabla import poly, ribbon

edge = module('parbriz', 'v60', 'parbriz_v60').edge
BLACK, END, FOOT = 210, 592, 850.4                          # cauciuc negru; capătul flanșei; fața de sus a traversei
SLOPE = np.radians(37)


def trace(section, a, b):
    """Secțiunea (u pe geam, v perpendicular) de-a lungul marginii; sub v = −20 coboară drept până la traversă."""
    c, s = np.cos(SLOPE), np.sin(SLOPE)

    def move(p):
        u, v, z = p[:, 0], p[:, 1], p[:, 2]+a
        u = u+3.5*ease(420, 455, np.abs(z))*(1-ease(505, 540, np.abs(z)))   # aici ajunge capătul grilei 342
        u = u+12.2*(1-ease(17, 36, np.abs(z+40)))           # ocolește lagărul axului ștergătorului
        g = np.array([edge(abs(k)) for k in z])
        x, y = g[:, 0]+u*c, g[:, 1]+u*s+v-3.4        # v se măsoară vertical
        y = y+(FOOT-y)*np.clip((-v-20)/20, 0, 1)
        d = 5.5*(1-ease(14, 30, np.abs(z+40)))*ease(891, 896, y)   # iar sus, și placa de montaj 830
        return np.c_[x+d, y+np.where(v > -10, d*np.tan(SLOPE), 0), z]
    return section.extrude(b-a, int((b-a)/6)).refine_to_length(4.5).warp_batch(move)


def solids():
    wall = ribbon([(3.6, -40), (3.6, -5.2), (19, -5.2)], 1.2, 0)
    bead = poly([(6, -4.7), (15, -4.7), (13.4, -.15), (7.4, -.15)])
    return trace(wall, -END, END), trace(bead, -END, END)


def parts():
    return {}


def patch(atlas):
    wall, glue = solids()
    for s in (-1, 1):                                       # ferestre pentru opritoarele geamului
        box = Manifold.cube((60, 120, 39), True).translate([-945, 890, s*330])
        wall, glue = wall-box, glue-box
    steel = atlas.parts(929)[0]['material']
    atlas.parts(929).extend([atlas.primitive(steel, *mesh(wall, 40)), atlas.primitive(BLACK, *mesh(glue, 40))])
