"""Circuitul de apă: robinetul 373 și furtunele 669–671, după 25196 (190 D), 36574 și planșele 83/045 și 83/180.

Robinetul cu vacuum stă pe furtun, în compartimentul motor. Returul ajunge la țeava din stânga carcasei.
"""
import numpy as np
from heater import LEFT_PIPE, RIGHT_PIPE
from ducting import *

RUBBER_HOSE, CLAMP = 14, 17
A, B = np.array([-1138., 700., -126.]), np.array([-1064., 700., -168.])   # capetele racordurilor robinetului


def hose(points, r, radius=30):
    path = smooth_path(points, 5, radius)
    return sweep(path, circle(r, 22))-sweep(np.vstack([path[0]-(path[1]-path[0])*.3, path[1:-1], path[-1]+(path[-1]-path[-2])*.3]), circle(r-3, 18))


def clamp(p, d, r):
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    c = cylinder(p-d*4.5, p+d*4.5, r+1.2, n=36)-cylinder(p-d*6, p+d*6, r-.1, n=32)
    side = np.cross(d, [0, 1, 0])
    side /= np.linalg.norm(side)
    q = p+np.array([0, r+4, 0])
    return c+cylinder(q-side*8, q+side*7, 3, n=14)+cylinder(q+side*7, q+side*11, 4, n=6)


def valve():
    d = (B-A)/np.linalg.norm(B-A)
    up = np.array([0, 1., 0])
    side = np.cross(d, up)
    m = (A+B)/2
    p = lambda a, b=0., c=0.: m+d*a+up*b+side*c
    disc = cylinder(p(-9), p(3), 24, n=56)+cylinder(p(3), p(6), 24, 21, 56)-cylinder(p(-10), p(-6), 21, n=48)
    wing = Manifold.batch_hull([cylinder(p(-9, 0), p(-5, 0), 23, n=40), hull([p(a, b, c) for a in (-9, -5) for b in (38, 44) for c in (-13, 13)])])
    shelf = hull([p(a, b, c) for a in (-9, 18) for b in (40, 44) for c in (-14, 14)])
    gusset = hull([p(a, b, 13) for a, b in ((-8, 18), (-8, 42), (16, 42))]+[p(a, b, 11) for a, b in ((-8, 18), (-8, 42), (16, 42))])
    beige = [disc+wing+shelf+gusset]
    inlet = cylinder(p(6), p(37), 9.5, n=32)+cylinder(p(35), p(38), 9.5, 8.6, 32)+cylinder(p(28), p(31), 10.4, n=32)
    inlet -= cylinder(p(7), p(45), 7, n=28)
    amber = [inlet]
    neck_ = cylinder(p(-24), p(-7), 20, 21, 48)+cylinder(p(-38), p(-24), 9.8, n=32)+cylinder(p(-34), p(-31), 10.6, n=32)-cylinder(p(-46), p(-20), 7, n=28)
    # Capsula de vacuum cu membrană, deasupra discului.
    can = cylinder(p(5, 44), p(5, 62), 13, 18, 44)+cylinder(p(5, 62), p(5, 68), 25, n=56)+cylinder(p(5, 68), p(5, 80), 24, 13, 48)
    can += cylinder(p(5, 80), p(5, 90), 2.6, n=16)
    can -= cylinder(p(5, 78), p(5, 82), 8, n=28)-cylinder(p(5, 76), p(5, 90), 2.6, n=16)
    rod_ = hull([p(a, b, c) for a in (-16, -13) for b in (4, 42) for c in (-19, -15)])
    crank = Manifold.batch_hull([cylinder(p(-18, 4, -17), p(-12, 4, -17), 5, n=20), cylinder(p(-18, 0, 0), p(-12, 0, 0), 6, n=20)])
    return {133: beige, 39: amber, BLACK: [neck_, can, rod_], 48: [crank]}


def hoses(atlas):
    d = (B-A)/np.linalg.norm(B-A)
    right, left = np.array(RIGHT_PIPE[-1], float), np.array(LEFT_PIPE[-1], float)
    # 669: capătul dinspre motor și conducta rigidă rămân; furtunul se întrerupe la robinet.
    feed = [hose([(-1217, 643, -87), (-1196, 664, -92), (-1166, 690, -108), A+d*12], 13), hose([B-d*12, (-1040, 698, -186), (-1022, 684, -218), right+[8, 0, 0]], 13)]
    bands = [clamp((-1205, 655, -89.5), (21, 21, -5), 13), clamp(A+d*5, d, 13), clamp(B-d*5, d, 13), clamp(right+[-3, 0, 0], (1, 0, 0), 13)]
    keep = [p for p in atlas.parts(669) if p['material'] in (202, 182)]
    put(atlas, 669, {RUBBER_HOSE: feed, CLAMP: bands}, keep)
    back = [(-1216, 604, -107), (-1190, 600, -100), (-1120, 574, -40), (-1062, 566, 60), (-1034, 582, 160), (-1026, 616, 206), left+[8, 0, 0]]
    put(atlas, 670, {RUBBER_HOSE: [hose(back, 12.5, 45)], CLAMP: [clamp((-1200, 601.7, -103), (26, -4, 7), 12.5), clamp(left+[-4, 0, 0], (1, 0, 0), 12.5)]})
    # Garniturile de trecere prin perete.
    out = []
    for c in (right, left):
        c = np.array([-972, c[1], c[2]])
        g = cylinder(c-[8, 0, 0], c-[1, 0, 0], 17, 22, 40)+cylinder(c-[1, 0, 0], c+[1, 0, 0], 18, n=40)+cylinder(c+[1, 0, 0], c+[5, 0, 0], 22, 20, 40)
        out.append(g-cylinder(c-[12, 0, 0], c+[12, 0, 0], 9.3, n=28))
    put(atlas, 671, {RUBBER_HOSE: out})


def update(atlas):
    put(atlas, 373, valve())
    hoses(atlas)
    return {
        373: 'Robinet cu vacuum pe furtunul de tur, în compartimentul motor: disc translucid, două racorduri și capsulă',
        669: 'Furtun întrerupt de robinet, cu patru coliere; conducta rigidă este neschimbată',
        670: 'Furtun pe sub melcul ventilatorului, până la țeava din stânga carcasei', 671: 'Două garnituri de trecere, câte una pe fiecare parte',
    }
