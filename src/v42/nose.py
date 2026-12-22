"""Grila: lamele late înclinate, nervuri verticale, listelul interior al ramei și medalionul de sub stea.

Pasul de patru lamele între baghete, nervurile la circa 23 mm și listelul: fotografiile 190 D 1992 și 190 E 1991.
Diametrul și înălțimea medalionului: desenul cotat de fabrică, vedere din față. Adâncimile sunt estimate.
"""
import numpy as np
from manifold3d import CrossSection
from skin import write
from solid import cylinder, hull, loft, merge, mesh, sweep, circle

CHROME, SATIN, BACK = 52, 177, 99
GREY = dict(name='Plastic grilă (gri)', doubleSided=True,
            pbrMetallicRoughness=dict(baseColorFactor=[.155, .15, .143, 1], metallicFactor=0, roughnessFactor=.52))   # fotografia proprietarului
STRIPS = 619., 690.                                          # mijlocul baghetelor cromate 711 și 712
PITCH = (STRIPS[1]-STRIPS[0])/4
WIDTH = 324.
FINS = 23.


def face(y):
    """Planul frontal al grilei, citit din lamelele V41."""
    return -2136+(y-568)*.2725


def bow(z):
    return 3.6e-4*np.asarray(z, float)**2


def slats():
    items = []
    zs = np.linspace(-WIDTH, WIDTH, 29)
    fins = np.arange(-14, 14)*FINS+FINS/2
    blade = [(0, -1.2), (0, 1.3), (13, 12.6), (15, 11.4), (2.2, -1.2)]
    web = CrossSection([[(4, 17), (9, 8.5), (15, 11.5), (21, 21), (9, 22)]])
    for k in range(-7, 4):
        y0 = STRIPS[1]+k*PITCH
        x0 = face(y0)
        items.append(loft([[(x0+bow(z)+x, y0+y, z) for x, y in blade] for z in zs]))
        if y0 > 735:
            continue
        for z in fins:
            items.append(web.extrude(1.8).translate([x0+float(bow(z)), y0, z-.9]))
    return items


def back():
    """Fundal întunecat, curbat ca grila."""
    zs = np.linspace(-WIDTH-3, WIDTH+3, 19)
    p = [(27, 558), (30, 558), (30, 766), (27, 766)]
    return loft([[(face(y)+bow(z)+x, y, z) for x, y in p] for z in zs])


def bead():
    """Listelul cromat din interiorul ramei."""
    z = np.linspace(-318, 318, 41)
    y = np.linspace(566, 759, 9)
    lines = [np.c_[face(v)-4+bow(z), np.full(41, v), z] for v in (566, 759)]
    lines += [np.c_[face(y)-4+bow(s), y, np.full(9, s)] for s in (-318, 318)]
    return [sweep(q, circle(2.1, 10), up=(1, 0, 0)) for q in lines]


def medal():
    c, n = np.array([-2085.6, 782, 0]), np.array([-.972, .235, 0])
    b = np.array([.235, .972, 0])
    s = np.array([0, 0, 1.])
    disc = cylinder(c-n*5, c+n*1.2, 16.5, n=48)
    a = np.linspace(0, 2*np.pi, 49)[:, None]
    ring = loft([c+n*1.2+(b*np.cos(t)+s*np.sin(t))*(17.2+1.7*np.cos(q))+n*1.7*np.sin(q)
                 for t in a[:-1, 0] for q in [np.linspace(0, 2*np.pi, 12, endpoint=False)[:, None]]], closed=True)
    star = []
    for t in np.radians((0, 120, 240)):
        d, e = b*np.cos(t)+s*np.sin(t), s*np.cos(t)-b*np.sin(t)
        star.append(hull([c+n*.8+d*15, c+n*.8+e*2.6, c+n*.8-e*2.6, c+n*2.6, c-n*1+d*15, c-n*1+e*2.6, c-n*1-e*2.6]))
    return disc, [ring]+star


def update(atlas):
    disc, chrome = medal()
    atlas.g['materials'].append(GREY)
    grey = len(atlas.g['materials'])-1
    write(atlas, 709, {CHROME: bead()+chrome, SATIN: [disc]}, atlas.parts(709))
    write(atlas, 710, {grey: [merge(*[mesh(s, 34) for s in slats()])], BACK: [back()]})
    return {
        709: 'Rama primește listelul interior și medalionul de sub stea.',
        710: 'Lamele late înclinate, câte patru pași între baghete, cu nervuri verticale la 23 mm. Înlocuiesc plasa fină.',
    }
