"""Cadrele șezutului de la scaunele din față, 91/030:8 (nodurile 1018 și 1030).

Forma vine din fotografiile de dedesubt classicmercedesparts 33706 și 54056: tavă de tablă cu margine răsfrântă, deschidere mare în spate, arcuri
plate în zigzag, bandă maro sub saltea și relief trapezoidal în față. Gabaritul de 400 mm lățime rămâne cel din V12, cu eroare de ±5%.
"""
import numpy as np
from kit import A, bead, flip, level, pipe, raised, sheet, trail
from tabla import *

BLACK, SPRING, STRIP = 2, 10, 282
FRONT, REAR, Y = -351., 108., 336.                          # marginea din față și din spate; planul tăvii


def pan(c=375., half=200.):
    """Reper: u spre spate, v spre stânga, h în sus; scaunul stâng."""
    f, r = FRONT, REAR
    out = poly([(f, c-half+14), (f, c+half-14), (f+70, c+half), (r, c+half-8), (r, c-half+8), (f+70, c-half)], 34)
    win = poly([(r-232, c-140), (r-232, c+140), (r-22, c+146), (r-22, c-146)], 24)
    body = out-win
    outer = raised(out, 1., 15, 0, 2.)
    lip = raised(win.offset(16), 1., 14, 0, 2.)
    trap = raised(poly([(f+34, c-120), (f+34, c+120), (f+92, c+82), (f+92, c-82)], 10), 15, 12)
    seat = raised(poly([(f+100, c-52), (f+100, c+52), (f+150, c+40), (f+150, c-40)], 18), 8, 9)
    beads = [bead([(f+112, c+s*92), (f+112, c+s*168)], 5, 5) for s in (-1, 1)]+[bead([(f+214, c+s*172), (r-40, c+s*172)], 7, -7) for s in (-1, 1)]
    beads += [bead([(f+150, c-170), (f+150, c-120)], 5, -5), bead([(f+150, c+120), (f+150, c+170)], 5, -5)]

    def relief(u, v):
        h = -26*(1-outer(u, v))-15*lip(u, v)+trap(u, v)-seat(u, v)
        h = h-16*np.clip((f+190-np.asarray(u))/190, 0, 1)
        return h+sum(b(u, v) for b in beads)
    s = level(sheet(body, relief, 1.4, 2.8, .07)).translate([0, Y, 0])
    cut = []
    for q in (-1, 1):
        cut += [hole((f+72, Y, c+q*46), (0, 1, 0), 5, 60), hole((f+215, Y, c+q*178), (0, 1, 0), 6, 60), hole((r-60, Y, c+q*178), (0, 1, 0), 6, 60)]
        for k in (0, 26):
            cut.append((cylinder((f+118+k, Y-60, c+q*140), (f+118+k, Y+60, c+q*140), 4, n=16)+cylinder((f+118+k, Y-60, c+q*166), (f+118+k, Y+60, c+q*166), 4, n=16)).hull())
    for k in range(4):
        u = r-52-k*46
        for q in (-1, 1):
            cut.append((cylinder((u-7, Y-60, c+q*184), (u-7, Y+60, c+q*184), 4, n=14)+cylinder((u+7, Y-60, c+q*184), (u+7, Y+60, c+q*184), 4, n=14)).hull())
    for s2 in cut:
        s -= s2
    return s


def zigzag(c=375.):
    """Arcurile plate: patru rânduri de sârmă în meandre, prinse în marginile deschiderii."""
    wire, y = [], Y-6.
    for k, x in enumerate((-90., -34., 22., 70.)):
        w, d = 148, 34 if k % 2 else -34
        q = [(x-13, y, c-w), (x-13, y, c-92), (x+13, y, c-92), (x+13, y, c-52), (x+d*.4, y, c-52), (x+d*.4, y, c+52), (x+13, y, c+52), (x+13, y, c+92), (x-13, y, c+92), (x-13, y, c+w)]
        wire.append(pipe(q, 2, 10, 4, 10))
        for s in (-1, 1):                                   # ochiul de la capăt
            wire.append(pipe([(x-13, y, c+s*(w-4)), (x-17, y, c+s*(w+10)), (x-10, y+3, c+s*(w+13)), (x-6, y+3, c+s*(w+4))], 2, 10, 3, 5))
    return wire


def parts():
    strip = fold([(-144, 0), (144, 0)], 1.6, 20, A(REAR-34, Y-10.5, 375), (0, 0, 1), (0, 1, 0))
    left = {BLACK: [pan()], SPRING: zigzag(), STRIP: [strip]}
    return {1030: left, 1018: {m: [flip(s) for s in q] for m, q in left.items()}}
