"""Mecanismul din spatele comenzilor 443–446: două regulatoare turnate ca în 25192 (190 D, 201 830 02 85),
cama distribuției cu două cabluri și bareta de prindere. Panoul și butoanele V37 rămân neschimbate."""
import numpy as np
from ducting import *
from heater import SOCKET

AXIS, SIDE = 703, 75                           # axele butoanelor V37
CAST = 132


def regulator():
    """Regulatorul din stânga: corp turnat cu ferestre, gât filetat, capac cu trei urechi, două racorduri, articulație și bară."""
    c = lambda x, y=0, z=0: (x, AXIS+y, SIDE+z)
    body = cylinder(c(-688), c(-656), 23, n=48)+cylinder(c(-656), c(-648), 23, 17, 48)
    body -= cylinder(c(-692), c(-653), 20.5, n=40)
    for a in (35, 145, 270):                   # ferestrele din peretele rotund
        t = np.radians(a)
        u, v = np.array([0, np.sin(t), np.cos(t)]), np.array([0, np.cos(t), -np.sin(t)])
        body -= hull([np.array(c(x))+u*r+v*w for x in (-680, -658) for r in (14, 30) for w in (-9, 9)])
    neck = cylinder(c(-650), c(-630), 9.2, n=36)
    neck += union([cylinder(c(x), c(x+.9), 10.2, n=36) for x in np.arange(-646, -631, 2.)])
    neck -= cylinder(c(-652), c(-620), 7, n=28)
    plate_ = Manifold.batch_hull([cylinder(c(-693, 27*np.sin(q), 27*np.cos(q)), c(-688, 27*np.sin(q), 27*np.cos(q)), 5, n=20) for q in np.radians((90, 210, 330))])
    plate_ += cylinder(c(-693), c(-688), 23.5, n=48)
    nipples = union([cylinder(c(-694, y, z), c(-694, y-26, z-6), 3.6, 3.2, 20)+cylinder(c(-694, y+5, z+1), c(-694, y-8, z-2), 5, n=20) for y, z in ((-9, -10), (-9, 5))])
    shaft = cylinder(c(-708), c(-650), 4, n=20)+cylinder(c(-700), c(-693), 6.5, n=24)
    end = np.array([-821., SOCKET[0], SOCKET[1]])
    p = np.array(c(-712), float)
    d = (end-p)/np.linalg.norm(end-p)
    fork = cylinder(p-d*7, p+d*9, 7.5, n=28)
    y = np.array([0, 1., 0])
    z = np.cross(d, y)
    bar = hull([p+d*6+y*a*5.5+z*b*5.5 for a in (-1, 1) for b in (-1, 1)]+[end+y*a*4.2+z*b*4.2 for a in (-1, 1) for b in (-1, 1)])
    groove = union([hull([p+d*q+y*s*e+z*w for q in (16, 92) for e in (4.2, 7) for w in (-1.6, 1.6)]) for s in (1, -1)])
    pin = cylinder(p-y*8.6, p+y*8.6, 2.2, n=16)
    heads = union([cylinder(c(-695.5, 27*np.sin(q), 27*np.cos(q)), c(-693, 27*np.sin(q), 27*np.cos(q)), 3.6, n=18)+cylinder(c(-688, 27*np.sin(q), 27*np.cos(q)), c(-674, 27*np.sin(q), 27*np.cos(q)), 2, n=14) for q in np.radians((90, 210, 330))])
    switch = box((-712, AXIS+4, SIDE+10), (-693, AXIS+20, SIDE+22))-box((-714, AXIS+7, SIDE+12.4), (-703, AXIS+17, SIDE+19.6))
    wires = [cylinder_path([(-706, AXIS+12, SIDE+q), (-722, AXIS+15, SIDE+q-3), (-722, AXIS+7, SIDE+2), (-704, AXIS+3, SIDE+4)], .9) for q in (13.5, 18)]
    bulb = cylinder(c(-642), c(-628.5), 2.4, 1.6, 16)
    return {CAST: [union([body, neck, plate_, nipples]), union([fork, bar])-groove], STEEL: [shaft+pin, heads], BLACK: [switch], WHITE: wires, 42: [bulb]}


def cylinder_path(points, r):
    return sweep(smooth_path(points, 3, 5), circle(r, 8))


def cam():
    """Cama distribuției din mijloc, pârghiile ei și bareta în U."""
    c = lambda x, y=0, z=0: (x, AXIS+y, z)
    drum = cylinder(c(-676), c(-650), 22, n=48)+cylinder(c(-650), c(-630), 8.5, n=32)+cylinder(c(-681), c(-676), 24, n=48)
    drum -= union([cylinder(c(-684, 16*np.sin(q), 16*np.cos(q)), c(-678, 16*np.sin(q), 16*np.cos(q)), 2.2, n=14) for q in np.radians((45, 135, 225, 315))])
    arms = [Manifold.batch_hull([cylinder(c(-688, 0, 0), c(-684.5, 0, 0), 7, n=24), cylinder(c(-688, -8, s*17), c(-684.5, -8, s*17), 4, n=18)]) for s in (1, -1)]
    pins = [cylinder(c(-692, -8, s*17), c(-684, -8, s*17), 1.8, n=14) for s in (1, -1)]+[cylinder(c(-690, 0, 0), c(-680, 0, 0), 3, n=18)]
    strap = box((-672, 733, -103), (-658, 735, 103))+union([box((-672, 690, s*102-1), (-658, 735, s*102+1)) for s in (1, -1)])
    feet = union([box(*np.sort([(-668, AXIS+24, s*18), (-662, 733, s*22)], axis=0)) for s in (1, -1)])
    nuts = []
    for s in (1, -1):
        nuts += [nut((-665, AXIS, s*103), (-665, AXIS, s*107), 7), cylinder((-665, AXIS, s*94), (-665, AXIS, s*108.5), 2, n=14)]
    nuts.append(screw((-665, 735, 0), (0, 1, 0), 4, 2, 6, 1.6))
    return {30: [drum, *arms], 18: [strap+feet], 21: [*nuts, *pins]}


CABLES = {1: [(-690, 695, 17), (-712, 690, 24), (-742, 688, 56), (-796, 690, 128), (-838, 695, 176), (-866, 698, 192.5)],
          -1: [(-690, 695, -17), (-712, 690, -24), (-742, 688, -56), (-796, 690, -128), (-836, 695, -172), (-864, 698, -185.5)]}


def cables():
    """Cele două cabluri de la camă la pârghiile clapetelor, cu cleme la capete."""
    sleeve, ends = [], []
    for s, p in CABLES.items():
        p = np.asarray(p, float)
        path = smooth_path(p, 5, 26)
        sleeve.append(sweep(path[4:-4], circle(2.6, 12)))
        ends.append(sweep(path, circle(1, 8)))
        for q, d in ((path[5], path[6]-path[5]), (path[-6], path[-5]-path[-6])):
            d /= np.linalg.norm(d)
            ends.append(cylinder(q-d*4, q+d*4, 4, n=18))
    return sleeve, ends


def update(atlas):
    put(atlas, 443, cam())
    left = regulator()
    sleeve, ends = cables()
    groups = {m: items+[flip(s) for s in items] for m, items in left.items()}
    groups[BLACK] = groups[BLACK]+sleeve
    groups[STEEL] = groups[STEEL]+ends
    put(atlas, 444, groups)
    plug = box((-706, 712, -13), (-692, 727, 13))-union([box((-708, 716, z-3.2), (-701, 723, z+3.2)) for z in (-8, 0, 8)])
    put(atlas, 445, {41: [plug], 117: [box((-705, 718.6, z-2), (-699, 719.6, z+2)) for z in (-8, 0, 8)], 48: [cylinder((-694, 719, 0), (-676, 712, 0), 5, n=20)]})
    shell = box((-658, 738, 22), (-640, 752, 48))-union([box((-660, 741, z-2), (-650, 749, z+2)) for z in (26, 32, 38, 44)])
    put(atlas, 446, {48: [shell], 117: [box((-658, 744.4, z-1.4), (-648, 745.2, z+1.4)) for z in (26, 32, 38, 44)]})
    return {
        443: 'Camă centrală cu două brațe, baretă în U și piulițe', 444: 'Două regulatoare turnate cu articulație și bară pătrată până la carcasă; două cabluri spre clapete',
        445: 'Fișă cu trei contacte pe camă', 446: 'Conector alb cu patru contacte la cursorul ventilatorului',
    }
