"""Articulația cotierei față: 503 capacul cu inel, 504 axul cu mecanism, 505 prinderea pe rama spătarului.

Piesele urmează fotografia 1 din instrucțiunile W201 e.V. și planșa 91/195.
"""
import numpy as np
from forms import *

X, Y = 175., 620.                             # axa din V28


def disc(z0, z1, r, n=56):
    return cylinder((X, Y, z0), (X, Y, z1), r, n=n)


def flat(section, z0, z1):
    return section.extrude(z1-z0).translate([0, 0, z0])


def bone(a, ra, b, rb, waist, bend=0.):
    """Pârghie plată cu două capete rotunde și mijloc îngust, ușor arcuit."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    m = np.array([-d[1], d[0]])/np.hypot(*d)
    t = np.linspace(0, 1, 25)
    w = waist+(ra-waist)*np.clip(1-t/.42, 0, 1)**1.6+(rb-waist)*np.clip((t-.72)/.28, 0, 1)**1.6
    c = a+t[:, None]*d+np.sin(np.pi*t)[:, None]*bend*m
    return CrossSection.batch_boolean([CrossSection.batch_hull([CrossSection.circle(float(r), 40).translate(p.tolist()) for r, p in zip(w[k:k+2], c[k:k+2])])
                                       for k in range(24)], OpType.Add)


def cover():
    """Inelul de ornament cu buză rotunjită și capacul din mijloc, retras."""
    profile = [(19.5, 34), (19.5, 19.8), (20.6, 17.4), (22.6, 16.2), (25, 16.2), (27, 17.2), (28, 19.2), (28, 21), (26.4, 22), (26.4, 34)]
    ring = CrossSection([profile if CrossSection([profile]).area() > 0 else profile[::-1]]).revolve(72)
    ring = ring.translate([X, Y, 0])
    cap = disc(18.6, 34, 19.4)+cylinder((X, Y, 17.9), (X, Y, 18.7), 18.2, 19.4, 56)
    # Rostul de demontare de pe marginea capacului.
    cap -= box((X-4, Y-21, 16), (X+4, Y-17.2, 19.6))
    return {MATTE: [ring, cap]}


def shaft():
    s = disc(36, 146, 9)+disc(146, 187, 8.8)
    s += union([disc(z, z+1, 9.5) for z in np.arange(171.5, 186.5, 2)])                 # filetul
    lever = (X-9, Y-27)
    plate_ = bone((X, Y), 24, lever, 13, 14)-CrossSection.batch_hull([CrossSection.circle(3.6, 20).translate([lever[0]+q, lever[1]+q*.4]) for q in (-4, 4)])
    s += flat(plate_, 141.8, 145.6)
    # În cotieră: tamburul, discul cu trepte, arcul central și știftul de blocare cu arcul lui.
    drum = disc(37, 53, 25)-disc(40, 60, 21)-union([box((X+q-4, Y+16, 44), (X+q+4, Y+30, 60)) for q in (-12, 12)])
    step = disc(55, 57, 26)-disc(50, 60, 10)-union([cylinder((X+18*np.cos(q), Y+18*np.sin(q), 50), (X+18*np.cos(q), Y+18*np.sin(q), 60), 3.2, n=16) for q in np.radians([20, 75, 130, 250])])
    collar = disc(60, 72, 14)-disc(59, 73, 9.4)
    pin = cylinder((X-15, Y-9, 58), (X-15, Y-9, 128), 3.2, n=18)+cylinder((X-15, Y-9, 84), (X-15, Y-9, 87), 5.4, n=18)
    return {STEEL: [s, drum, step, collar, pin], SPRING: [coil((X, Y, 74), (X, Y, 100), 12.6, 1.2, 5), coil((X-15, Y-9, 60), (X-15, Y-9, 83), 5, .8, 8)]}


def bracket():
    end = np.array([X-16, Y-86.5])
    spacer = disc(146, 166, 17)-disc(140, 170, 9.6)
    # Nervurile și aripile distanțierului turnat.
    for q in np.radians([25, 115, 205, 295]):
        d = np.array([np.cos(q), np.sin(q)])
        spacer += hull([(X+d[0]*r-d[1]*w, Y+d[1]*r+d[0]*w, z) for r in (14, 22) for w in (-2.2, 2.2) for z in (147, 165)])
    spacer += disc(161, 166, 20.5)-disc(140, 170, 9.6)
    lever = flat(bone((X, Y), 21, end, 11, 11, 7), 166.2, 171.2)-disc(160, 175, 9.8)-cylinder((*end, 160), (*end, 175), 3.4, n=20)
    lever += cylinder((X-7, Y-34, 171), (X-7, Y-34, 172.6), 6.5, 5.6, 24)                # nitul de la mijloc
    tooth = [(X+(15.2 if k % 2 else 18.6)*np.cos(q), Y+(15.2 if k % 2 else 18.6)*np.sin(q)) for k, q in enumerate(np.linspace(0, 2*np.pi, 28, endpoint=False))]
    star = CrossSection([tooth]).extrude(1.2).translate([0, 0, 171.3])-disc(170, 174, 10)
    big = nut((X, Y, 172.6), (X, Y, 184), 27, 9.6)
    # Șurubul de 10 vine din exterior, prin rama scaunului.
    e = lambda z: (*end, z)
    bolt = nut(e(150), e(155.6), 10)+cylinder(e(155.5), e(157.2), 8.6, n=28)+cylinder(e(157), e(180), 2.9, n=18)
    return {ALU: [spacer], DARK: [lever], STEEL: [star, big, bolt]}


def update(atlas):
    put(atlas, 503, cover())
    put(atlas, 504, shaft())
    put(atlas, 505, bracket())
    return {
        503: 'Inel cu buză rotunjită și capac rotund retras, pe fața dinspre pasager',
        504: 'Ax filetat cu flanșă, tambur, disc cu trepte, arc și știft de blocare',
        505: 'Distanțier turnat, pârghie plată din oțel, șaibă dințată, piuliță de 27 și șurub de 10',
    }
