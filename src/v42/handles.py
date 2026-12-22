"""Mânerele exterioare și oglinzile.

Mânerul: bară plată cu capete mai înalte și bloc separat la capătul din spate, după fotografiile 190 D 1992 și 190 E 1991.
Oglinzile: conturul din vederea frontală a desenului cotat, volan pe stânga. Mânerele sunt din plastic negru, cu butuc metalic, după fotografia mașinii proprietarului.
"""
import numpy as np
from doors import poly
from forms import frame, soft
from skin import mirror, write
from solid import cylinder, hull

CHROME, BLACK, RUBBER, DARK = 124, 185, 14, 88
LENGTH, BLOCK = 235., 51.                                    # estimat din proporția fotografiei față de locașul ușii
SETS = (((836, 837, 838), -1, (-66, 831, 786.8), -.29, True), ((840, 841, 842), 1, (-66, 831, 786.8), -.29, True),
        ((844, 845, 846), -1, (853, 850, 781.6), -.37, False), ((848, 849, 850), 1, (853, 850, 781.6), -.37, False))
GRIP = [(0, 16), (50, 16), (95, 14.5), (LENGTH-BLOCK-34, 14.5), (LENGTH-BLOCK-14, 16), (LENGTH-BLOCK-1, 16), (LENGTH-BLOCK-1, -17),
        (LENGTH-BLOCK-14, -17), (LENGTH-BLOCK-36, -8.5), (63, -8.5), (48, -17), (0, -17)]


def rect(a, b, c=-17, d=16):
    return [(a, d), (b, d), (b, c), (a, c)]


def pad(a, b):
    return poly(rect(a, b, -15, 14), 3).offset(2.5).extrude(5).translate([0, 0, -3])


def handle(side, origin, slope, lock):
    m = frame(origin, (1, 0, 0), (0, 1, slope))
    put = (lambda s: s.transform(m)) if side > 0 else (lambda s: mirror(s.transform(m)))
    grip = soft(GRIP, 13, 28, 4)
    foot = soft(rect(5, 43, -14, 13), 0, 17, 3)
    start = LENGTH-BLOCK
    block = soft(rect(start, LENGTH), 0, 28, 4)
    out = [{BLACK: [put(grip)]}, {BLACK: [put(foot)], RUBBER: [put(pad(2, 46))]}, {BLACK: [block]}]
    if lock:
        c = np.array([start+BLOCK/2, -.5, 0.])
        k = np.array([0, 0, 1.])
        out[2][BLACK][0] = block-cylinder(c+k*25, c+k*30, 10.6, n=40)
        ring = cylinder(c+k*24.5, c+k*29, 10.1, 9.6, 40)-cylinder(c+k*27, c+k*30, 7.6, n=40)
        slot = hull([c+k*h+[x, y, 0] for h in (26, 30) for x in (-1, 1) for y in (-4.6, 4.6)])
        core = cylinder(c+k*24, c+k*28.4, 7.2, n=32)-slot
        out[2][CHROME] = [ring, core]
        out[2][DARK] = [cylinder(c+k*24.2, c+k*27.1, 7.7, n=32)]
    out[2] = {q: [put(s) for s in items] for q, items in out[2].items()}
    out[2][RUBBER] = [put(pad(start+1, LENGTH-1))]
    return out


# (id carcasă, id sticlă), Z vechi → nou, Y vechi → nou
MIRRORS = (((852, 853), (778, 938), (781, 891), (871, 1008), (898, 1024)), ((856, 857), (778, 986), (780, 929), (880, 998), (874, 984)))


def update(atlas):
    changed = {}
    for ids, side, origin, slope, lock in SETS:
        for i, solids in zip(ids, handle(side, origin, slope, lock)):
            write(atlas, i, solids)
        changed[ids[0]] = 'Bară neagră pe toată lungimea, cu capete mai înalte și degajare pentru mână.'
        changed[ids[1]] = 'Piciorul din față și garnitura lui, sub capătul barei.'
        changed[ids[2]] = 'Bloc separat la capătul din spate, cu garnitură' + (' și cilindrul yalei.' if lock else '.')
    for ids, z0, z1, y0, y1 in MIRRORS:
        kz, ky = (z1[1]-z1[0])/(z0[1]-z0[0]), (y1[1]-y1[0])/(y0[1]-y0[0])
        for i in ids:
            parts = []
            for p in atlas.parts(i):
                v, n, f, c, t = atlas.data_of(p)
                s = np.sign(v[:, 2].mean())
                v[:, 2] = s*(z1[0]+(abs(v[:, 2])-z0[0])*kz)
                v[:, 1] = y1[0]+(v[:, 1]-y0[0])*ky
                n = n/[1, ky, kz]
                parts.append(atlas.primitive(p['material'], v, n/np.linalg.norm(n, axis=1)[:, None], f, c, t))
            atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts
            side = 'dreapta, mai îngustă și mai înaltă' if i < 855 else 'stânga, lată și joasă'
            changed[i] = f'Oglinda {side}, adusă la conturul din vederea frontală a desenului.'
    return changed
