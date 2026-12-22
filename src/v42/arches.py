"""Carenajele din plastic ale pasajelor față. Conturul urmează deschiderea aripii din V41.

Forma: carenajele demontate 54218 (201 884 01 35, 190 E 1989) și 14716 (1991). Adâncimea și nervura sunt estimate.
"""
import numpy as np
from skin import mirror, ramp, write
from solid import cylinder, loft, smooth_path

LINING, FIXING = 135, 14
PATH = [(-1801, 235), (-1792, 300), (-1775, 380), (-1756, 450), (-1739, 510), (-1730, 532), (-1700, 582), (-1652, 627), (-1590, 652), (-1500, 665), (-1400, 668), (-1312, 654), (-1250, 620),
        (-1200, 562), (-1167, 500), (-1139, 440), (-1120, 385), (-1109, 335), (-1107.5, 262), (-1107, 215), (-1106, 172)]


def liner():
    p = smooth_path([(x, y, 0) for x, y in PATH], 14, 60)[:, :2]
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    out = np.c_[-t[:, 1], t[:, 0]]                                # spre exteriorul arcului
    rings = []
    for q, n in zip(p, out):
        if q[0] < -1690:                                         # în față se oprește sub marginea barei
            z1 = ramp(q[1], (235, 742), (300, 757), (380, 770), (440, 790), (505, 798), (532, 804), (600, 806))
        else:
            z1 = ramp(q[1], (505, 817), (535, 826))
        prof = [(600, 0), (690, 0), (698, 5), (772, 5), (780, 0), (z1, 0)]
        rings.append([(q[0]+n[0]*h, q[1]+n[1]*h, z) for z, h in prof]
                     + [(q[0]+n[0]*(h+2.5), q[1]+n[1]*(h+2.5), z) for z, h in prof[::-1]])
    clips = []
    for x, y in ((-1652, 627), (-1450, 667), (-1250, 620), (-1139, 440)):
        k = np.argmin(np.hypot(p[:, 0]-x, p[:, 1]-y))
        c = np.r_[p[k], 797]
        d = np.r_[-out[k], 0]
        clips.append(cylinder(c-d*2, c+d*2, 9, 8, 20)+cylinder(c, c+d*6, 4.6, n=6))
    return loft(rings), clips


def update(atlas):
    shell, clips = liner()
    write(atlas, 1098, {LINING: [shell, mirror(shell)], FIXING: clips+[mirror(c) for c in clips]})
    return {1098: 'Carenaje negre continue, de la bară la prag, cu nervură și prinderi. Dispar golurile din spatele roților față.'}
