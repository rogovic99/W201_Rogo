"""Unelte comune pentru compartimentul motor. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii."""
import numpy as np
from ducting import *

ALU, BLACK, STEEL, CAST = 199, 4, 3, 0
ENAMEL, ZINC, MACHINED, GALV, SATIN, FITTING = 180, 183, 182, 17, 185, 200
RUBBER, PLASTIC, CABLE, CREAM, LABEL, WHITE, RED = 14, 96, 102, 155, 176, 152, 38


def rbox(lo, hi, r=3, axis=1):
    """Cutie cu muchiile paralele cu `axis` rotunjite și un mic teșit la capete."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    i, j = [k for k in range(3) if k != axis]
    c = (lo+hi)/2
    ring = rounded(hi[i]-lo[i], hi[j]-lo[j], r, 5)
    e = min(r*.45, (hi[axis]-lo[axis])/4)
    pts = []
    for h, inset in ((lo[axis], e), (lo[axis]+e, 0), (hi[axis]-e, 0), (hi[axis], e)):
        k = 1-2*inset/np.array([hi[i]-lo[i], hi[j]-lo[j]])
        q = np.zeros((len(ring), 3))
        q[:, i], q[:, j], q[:, axis] = c[i]+ring[:, 0]*k[0], c[j]+ring[:, 1]*k[1], h
        pts.append(q)
    return hull(np.vstack(pts))


def pipe(points, r, radius=22, n=12, step=5):
    return sweep(smooth_path(points, step, radius), circle(r, n))


def turned(profile, origin, axis, n=72):
    """Corp de rotație din perechi (cotă pe axă, rază)."""
    m = np.asarray(axis, float)/np.linalg.norm(axis)
    x = np.cross(m, [0, 1, 0] if abs(m[1]) < .9 else [1, 0, 0])
    x /= np.linalg.norm(x)
    y, c = np.cross(m, x), circle(1, n)
    return loft([np.asarray(origin, float)+m*h+(c[:, :1]*x+c[:, 1:]*y)*r for h, r in profile])


def union_nut(p, d, length=13, flat=11):
    """Piuliță de conductă hidraulică, cu guler rotund."""
    p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
    return nut(p, p+d*length*.7, flat)+cylinder(p+d*length*.65, p+d*length, flat*.42, flat*.3, 16)


def letters(text, matrix, size, depth=.8, width=.13):
    """Litere bastonașe; `matrix` este un reper 3×4 cu originea în stânga jos."""
    strokes = {
        'A': [[(0, 0), (.32, 1), (.64, 0)], [(.12, .34), (.52, .34)]],
        'B': [[(0, 0), (0, 1), (.42, 1), (.56, .87), (.56, .65), (.42, .53), (0, .53)], [(.42, .53), (.6, .4), (.6, .14), (.44, 0), (0, 0)]],
        'C': [[(.6, .84), (.44, 1), (.16, 1), (0, .84), (0, .16), (.16, 0), (.44, 0), (.6, .16)]],
        'G': [[(.6, .84), (.44, 1), (.16, 1), (0, .84), (0, .16), (.16, 0), (.44, 0), (.6, .16), (.6, .46), (.34, .46)]],
        'H': [[(0, 0), (0, 1)], [(.58, 0), (.58, 1)], [(0, .52), (.58, .52)]],
        'I': [[(.06, 0), (.06, 1)]],
        'L': [[(0, 1), (0, 0), (.5, 0)]],
        'N': [[(0, 0), (0, 1), (.58, 0), (.58, 1)]],
        'O': [[(.16, 0), (.44, 0), (.6, .16), (.6, .84), (.44, 1), (.16, 1), (0, .84), (0, .16), (.16, 0)]],
        'R': [[(0, 0), (0, 1), (.42, 1), (.57, .87), (.57, .6), (.42, .48), (0, .48)], [(.3, .48), (.6, 0)]],
        '0': [[(.16, 0), (.44, 0), (.6, .16), (.6, .84), (.44, 1), (.16, 1), (0, .84), (0, .16), (.16, 0)]],
        '1': [[(.12, .78), (.36, 1), (.36, 0)]],
        '2': [[(0, .82), (.16, 1), (.44, 1), (.58, .86), (.58, .64), (0, 0), (.6, 0)]],
        '3': [[(.02, .86), (.16, 1), (.42, 1), (.57, .87), (.57, .66), (.42, .54), (.2, .54)], [(.42, .54), (.6, .4), (.6, .14), (.44, 0), (.14, 0), (0, .14)]],
        '6': [[(.54, .88), (.42, 1), (.16, 1), (0, .82), (0, .16), (.16, 0), (.44, 0), (.6, .16), (.6, .42), (.44, .56), (.16, .56), (0, .42)]],
        '8': [[(.16, .54), (.02, .68), (.02, .86), (.16, 1), (.44, 1), (.58, .86), (.58, .68), (.44, .54), (.16, .54), (0, .4), (0, .14), (.16, 0), (.44, 0), (.6, .14), (.6, .4), (.44, .54)]],
        '9': [[(.06, .12), (.18, 0), (.44, 0), (.6, .18), (.6, .84), (.44, 1), (.16, 1), (0, .84), (0, .58), (.16, .44), (.44, .44), (.6, .58)]],
        '5': [[(.54, 1), (.06, 1), (.03, .56), (.38, .6), (.57, .44), (.57, .16), (.42, 0), (.12, 0), (0, .12)]],
        'S': [[(.58, .86), (.44, 1), (.14, 1), (0, .86), (0, .66), (.14, .54), (.44, .46), (.58, .34), (.58, .14), (.44, 0), (.14, 0), (0, .14)]]}
    out, x = [], 0
    for c in text:
        for line in strokes[c]:
            out.append(band([((x+a)*size, b*size) for a, b in line], width*size/2, -depth, depth))
        x += .82
    return union(out).transform(matrix)


def cut_start(atlas, i, keep):
    """Triunghiurile păstrate ale nodului i și inelele rămase deschise la tăietură nu contează: capătul intră în piesa nouă."""
    out = []
    for p in atlas.parts(i):
        t = atlas.read(p['indices']).reshape(-1, 3)
        v = atlas.read(p['attributes']['POSITION']).astype(float)*1000
        mask = keep(v[t].mean(1), p['material'])
        if mask.any():
            out.append(p if mask.all() else atlas.keep(p, mask))
    return out
