"""Ornamentul de sub parbriz (67/015:38), șnurul 41, benzile 44, clemele 47, opritoarele 14 și colțarele 11.

Partea de jos a nodului 914 era o rampă inventată, urcată de la geam până deasupra capotei; codurile lui sunt numai ale ornamentului de sus și se scoate.
Piesa reală: două jumătăți gri închis, classicmercedesparts 25164 (190 D din 1991, stânga) și 14620 (perechea): lamă lată, al doilea picior sub ea, care prinde marginea
grilei, și o talpă de prindere între ele. Montajul: 190 D din 1986, fotografia 55. Cotele sunt estimate; marginea geamului este măsurată în model.
"""
import numpy as np
from ducting import flip
from kit import A, both, cylinder, frame, unit
from materiale60 import TRIM
from noduri import ID
from profil import ring2, swept
from tabla import flange_bolt, flange_nut, fold, poly, ribbon

RUBBER, ZINC, STEEL = 210, 233, 20
EDGE = np.array([(0, -981, 920), (60, -980, 919.8), (139, -975.6, 918), (220, -969.6, 916), (291, -962, 914), (380, -948, 911), (467, -929, 908), (557, -910, 904), (632, -884, 903), (668, -873, 901)], float)
TILT = np.array([(0, 8), (300, 8), (400, 5), (450, 3), (520, 8), (600, 20), (640, 27), (668, 28)], float)


def edge(z):
    return A(np.interp(z, EDGE[:, 0], EDGE[:, 1]), np.interp(z, EDGE[:, 0], EDGE[:, 2]), z)


def up(z):
    a = np.radians(np.interp(z, TILT[:, 0], TILT[:, 1]))
    return A(-np.sin(a), np.cos(a), 0)


def track(a, b, n=45):
    z = np.linspace(a, b, n)
    return [edge(k)+A(-1.6, -1, 0) for k in z], [up(k) for k in z]


def blade():
    """u merge spre geam: 0 la marginea geamului, -29 deasupra grilei."""
    top = ribbon([(-3.4, -.6), (-6, 0), (-27.4, 0), (-29, -1)], 1.6, 1.5)
    leg = ribbon([(-14.2, 0), (-14.2, -4.3), (-28, -4.6)], 1.3, .8)
    foot = ribbon([(-14.2, -3.8), (-14.2, -6.4), (-12.2, -6.4)], 1.2)
    lip = ribbon([(-7.4, -.4), (-7.4, -2.2)], 1.1)
    return lambda a: swept(top+leg+foot+lip, *track(a, 664), step=12)


# carcasa angrenajului ștergătorului trece peste marginea geamului: fiecare jumătate începe lângă ea
START = {1: 26., -1: 106.}


def cord():
    s = [swept(ring2(-1.6, -.9, 1.7, 20)+ribbon([(-1.8, .4), (1.4, 1.9)], .9), *track(.8, 664), step=12)]
    band = lambda a: swept(poly([(-11.6, -4.1), (-5.4, -4.1), (-5.4, -1.1), (-6.4, -1.1), (-6.4, -2.9), (-8.4, -2.9), (-8.4, -1.1), (-11.6, -1.1)]), *track(a+4, 640), step=14)
    return {RUBBER: [*s, *map(flip, s), band(START[1]), flip(band(START[-1]))]}


def local(z):
    """Reperul profilului la cota z: axele u, v și direcția."""
    p, v = edge(z)+A(-1.6, -1, 0), up(z)
    d = unit(edge(z+4)-edge(z-4))
    u = unit(np.cross(v, d))
    return p, u, unit(np.cross(d, u)), d


def clamps():
    clips, rivets = [], []
    for side, z in ((1, 62), (1, 190), (1, 312), (-1, 124), (-1, 214), (-1, 312)):
        turn = flip if side < 0 else (lambda q: q)
        p, u, v, d = local(z)
        path = [(-15.6, -7.7), (-10.8, -7.7), (-10.8, -5), (-4.6, -5.4), (-4.6, -25)]
        c = fold(path, 1, 20, p, u, v, .8)
        q = p+u*-4.6-v*17
        c -= cylinder(q-u*4, q+u*4, 2.1, n=16)
        clips.append(turn(c))
        rivets.append(turn(cylinder(q-u*3, q+u*.4, 1.9, n=16)+cylinder(q+u*.5, q+u*1.6, 3.6, 2.6, 24)))
    return {ZINC: clips, 182: rivets}


def stops():
    """Opritoarele stau pe traversa 929 și țin marginea de jos a geamului; colțarele stau sub rama plafonului, la marginea de sus."""
    metal, soft = [], []
    z = 330
    g = edge(z)
    base = A(-957, 851.1, z)
    seat = g+A(6, 1.6, 0)
    metal.append(fold([(20, .9), (-3, .9), (seat[0]-base[0]+1, seat[1]-base[1]-4)], 1.8, 34, base, A(1, 0, 0), A(0, 1, 0), 3))
    for k in (-14, 14):                                        # nervurile laterale
        rib = poly([(-3, 1), (15, 1), (seat[0]-base[0]+1.6, seat[1]-base[1]-14), (seat[0]-base[0]+.6, seat[1]-base[1]-14)]).extrude(1.4).translate([0, 0, k-.7])
        metal.append(rib.transform(frame(base, A(1, 0, 0), A(0, 1, 0))))
    bolt = A(-943, 852.9, z)
    metal = [metal[0]+metal[1]+metal[2]-cylinder(bolt-A(0, 9, 0), bolt+A(0, 9, 0), 3.3, n=20)]
    slope = unit(A(np.cos(np.radians(37)), np.sin(np.radians(37)), 0))
    n = A(-slope[1], slope[0], 0)
    c = g+slope*3-n*.6
    pad = poly([(-5.6, -8), (9, -8), (9, -.2), (-1.4, -.2), (-1.4, 1.6), (-5.6, 1.6)], .8).extrude(30).translate([0, 0, -15]).transform(frame(c, slope, n))
    soft.append(pad-metal[0])
    fix = [flange_bolt(bolt, A(0, 1, 0), 10, 11, 3), flange_nut(A(-943, 849.4, z), A(0, -1, 0), 10, 2.9, 5)]
    return both({STEEL: metal, RUBBER: soft, ZINC: fix+roof()})


def roof():
    """Colțarul de sus: talpă pe rama plafonului și un braț scurt spre marginea geamului."""
    p = A(-322, 1297, 420)
    return [fold([(26, 11), (6, 6.5), (-6, 6), (-13, 1)], 1.4, 26, p, A(1, 0, 0), A(0, 1, 0), 2)]


def parts():
    s = blade()
    return {ID['orn_st']: {TRIM: [s(START[1])]}, ID['orn_dr']: {TRIM: [flip(s(START[-1]))]}, ID['snur']: cord(), ID['cleme_orn']: clamps(), ID['opritoare']: stops()}


def patch(atlas):
    """914 păstrează ornamentul de sus și pe cele laterale."""
    out, gone = [], 0
    for p in atlas.parts(914):
        v, n, f, c, t = atlas.data_of(p)
        q = v[f]
        drop = (q[:, :, 1].max(1) < 950) & (np.abs(q[:, :, 2]).max(1) < 676) & (q[:, :, 0].max(1) < -840)
        gone += drop.sum()
        if drop.any():
            p = atlas.keep(p, ~drop)
        out.append(p)
    assert gone > 5000, gone
    atlas.g['meshes'][atlas.g['nodes'][914]['mesh']]['primitives'] = out
