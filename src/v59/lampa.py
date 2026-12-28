"""Lampa portbagajului 554 (82/165:17, 20, 21) și ramura ei 279 (54/555:92, 95).

Locul: marginea din spate a tablei interioare a capacului, lângă tamponul de cauciuc din stânga. Acolo au un decupaj dreptunghiular de circa 3 : 1
capacele 54186 (190 E din 1989) și 25230 (190 D), Classic Mercedes Parts; V46 îl tăiase deja în 324, la 84 × 24 mm. Lampa este cea din V58 (53924).
Becul stă acum între lamela lungă, cu gaură la capăt, și furca din spatele întrerupătorului, cum arată distanța lor în fotografiile 53924.
Traseul ramurii pe brațul balamalei este estimat: nicio fotografie nu îl arată.
"""
from base import module
import numpy as np
from bay import rbox, turned
from forms import rod
from manifold3d import Manifold, Mesh
from kit import A, cylinder, union
from tabla import *
from traversa import prim

el = module('electrice', 'v58')
DARK, WHITE, STEEL, COPPER = el.DARK, el.WHITE, el.STEEL, el.COPPER
V, W = unit(A(.5, 1, 0)), unit(A(-1, .5, 0))                 # de-a lungul marginii tablei; normala spre portbagaj
O = A(2112, 850, 342)+W*2.1                                 # mijlocul decupajului, cu placa așezată pe tablă
to = lambda s: s.transform(np.c_[(0, 0, 1), V, W, O])        # u spre stânga mașinii


def boot_lamp():
    m = lambda lo, hi, r=1., ax=2: rbox(lo, hi, r, ax)
    face = pad(poly([(-43, -14.5), (43, -14.5), (43, 14.5), (-43, 14.5)], 2.6), -1.6, 1.6, .9)
    face -= pad(poly([(-37, -11), (-15, -11), (-15, 11), (-37, 11)], 2), 1, 3, .3)
    face += m((-33, -8.6, -1), (-19, 8.6, 1.8), 1)
    u = -26.
    body = poly([(-11, 0), (11, 0), (9, 26), (4.6, 36), (-4.6, 36), (-9, 26)], 1).extrude(15).translate([0, 0, -7.5])
    body = body.transform(np.array([[1, 0, 0, u], [0, 0, 1, 0], [0, -1, 0, -1]], float))
    window = m((u-5, -12, -26), (u+5, 12, -8), 1)
    ribs = union([m((u+s*6.4-1, -8.6, -28), (u+s*6.4+1, 8.6, -2), .4) for s in (-1, 1)])
    collar = cylinder((u, 0, 1), (u, 0, 9.4), 3.9, n=28)+union([cylinder((u, 0, 2+k*1.6), (u, 0, 2.8+k*1.6), 4.5, n=28) for k in range(5)])
    key = cylinder((u, 0, 5), (u, 0, 20), 3.1, 2.7, 12)+cylinder((u, 0, -16), (u, 0, 6), 2.4, n=16)
    far = m((31, -10, -13), (39.6, 10, -1), .9)-m((33, -7, -15), (38, 7, -4), .5)
    bar = m((-15, -1, -4), (32, 1, -1), .4)
    # Lamela lungă, cu gaura în care intră vârful becului, și limba de 6,3 mm din capătul plăcii, pe care vine mufa.
    arm = fold([(35.4, -4), (35.4, -15), (24.2, -20), (24.2, -47)], .9, 6.4, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.4)-cylinder((20, 0, -41), (28, 0, -41), 1.5, n=16)
    tab = fold([(35.4, -8), (41.4, -9), (41.4, -26)], .9, 6.3, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.)-cylinder((39, 0, -22), (44, 0, -22), .9, n=14)
    fork = fold([(u+4.6, -30), (u+4.6, -38), (u+6.4, -41), (u+4.6, -52)], .9, 6, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1)-cylinder((u, 0, -41), (u+12, 0, -41), 1.5, n=16)
    c = (24.2+u+6.4)/2
    glass = turned([(-13, 1), (-12, 3.8), (-9, 5), (9, 5), (12, 3.8), (13, 1)], A(c, 0, -41), (1, 0, 0), 32)
    ends = [turned([(0, 1), (0, 3.9), (5, 3.9), (8.6, 2.2), (9.6, .1)], A(c+s*12, 0, -41), (s, 0, 0), 24) for s in (-1, 1)]
    return {82: [to(face)], DARK: [to(body-window+ribs+collar+far+bar)], 250: [to(key)], COPPER: [to(arm+tab), to(fork)], 92: [to(glass)], STEEL: [to(e) for e in ends]}


def branch():
    """Din cablajul 275, pe partea dinspre mijloc a brațului balamalei 97, prin canalul capacului, până în spatele tablei interioare."""
    way = [(1540, 602, 668), (1538, 640, 650), (1536, 700, 608), (1540, 742, 560), (1556, 762, 541), (1578, 778, 537), (1604, 812, 536), (1632, 856, 532), (1656, 893, 526), (1700, 913, 525), (1760, 914, 524),
           (1900, 904, 524), (2000, 892, 524), (2050, 878, 519), (2082, 871, 502), (2108, 874, 472), (2125, 877, 448), (2132, 868, 424), (2137, 853, 408), (2137, 844, 397)]
    plug = rbox((37.4, -7, -31), (45.8, 7, -11.5), 1.4, 1)-rbox((40.6, -3.4, -30), (42.2, 3.4, -10), .2, 1)
    q = O+43*A(0, 0, 1)-24*W
    boot = cylinder(q+A(0, 0, 2.4), q+A(0, 0, 13), 5, 3.8, 24)
    return {41: [rod([*way, tuple(q+A(0, 0, 10))], 3.4, 18, 16, 4)], WHITE: [to(plug), boot]}


def parts():
    return {554: boot_lamp(), 279: branch()}


OVALS = ((446, 33), (340, 54), (-396, 50))                   # mijlocul și jumătatea lungimii, pe Z; 25230 și 54186


def patch(atlas):
    """Ovalele din tabla interioară a capacului 324, lângă tampoane; prin cel mic din stânga trece ramura lămpii."""
    for k, p in enumerate(atlas.parts(324)):
        v, n, f, *_ = atlas.data_of(p)
        q, i = np.unique(np.round(v, 3), axis=0, return_inverse=True)
        i = i.ravel()
        root = np.arange(len(q))
        while True:                                          # corpurile separate din aceeași primitivă
            m = np.minimum.reduceat(root[i[f]].min(1).repeat(3)[np.argsort(i[f].ravel(), kind='stable')], np.r_[0, np.flatnonzero(np.diff(np.sort(i[f].ravel())))+1])
            new = root.copy()
            new[np.unique(i[f])] = m
            if (new == root).all():
                break
            root = new
        body = root[i[f[:, 0]]]
        for b in np.unique(body):
            w = f[body == b]
            lo, hi = v[w].min((0, 1)), v[w].max((0, 1))
            if not (lo[0] > 2080 and hi[0] < 2135 and hi[2] > 540 and lo[2] < -540 and lo[1] < 815):
                continue
            s = Manifold(Mesh(q.astype('f4'), i[w][(np.diff(np.sort(i[w], 1), axis=1) > 0).all(1)].astype('u4')))
            assert s.status().name == 'NoError', s.status()
            for z, half in OVALS:
                bar = strip(half, 11).extrude(60).transform([[0, 0, 1, 2090], [0, 1, 0, 877], [1, 0, 0, z]])
                s -= bar
            keep = f[body != b]
            atlas.parts(324)[k] = atlas.primitive(p['material'], *atlas.data_of(p)[:2], keep, *atlas.data_of(p)[3:])
            atlas.parts(324).append(prim(atlas, p['material'], [s]))
            return
    raise AssertionError('peretele din spate al capacului 324')


def strip(half, r):
    return poly([(-half, -r), (half, -r), (half, r), (-half, r)], r-.2)
