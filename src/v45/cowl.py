"""Chederul 933 și marginea peretelui central 925.

Pe mașina proprietarului, chederul trece neîntrerupt de la turnul din dreapta, peste mijlocul peretelui, până la turnul din stânga.
Planșa EPC 68/055 și cele două fotografii. Înălțimea vine din spațiul de sub izolația capotei.
"""
import bulkhead
import owncar
from bay import *

PAINT, SEAL = 15, 14
MID = -1141.                                               # linia de la mijloc, în fața măștii torpedoului


def path():
    """Puncte (x, y, z, jumătate de înălțime), de la turnul din dreapta la cel din stânga."""
    r, _, _ = owncar.track()
    r = r[r[:, 0] < -1188]
    half = np.where(r[:, 1] < -532, np.interp(r[:, 1], [-640, -532], [8.5, 14]), np.interp(r[:, 0], [-1515, -1426], [14, 16.5]))
    right = np.c_[r[:, 0], owncar.seal_height(r[:, 0], r[:, 1]), r[:, 1], half]
    right = right[np.argsort(right[:, 2])]
    left = bulkhead.track()
    left = left[left[:, 0] < -1186]
    left = left[np.argsort(left[:, 2])]
    end = left[-1]
    left = np.vstack([left, [[end[0], bulkhead.height(end[0], z), z] for z in (562, 568)]])
    left = np.c_[left, np.full(len(left), 16.5)]
    a, b = right[-1], left[0]
    c = smooth_path([(a[0], 0, a[2]), (MID, 0, a[2]+(MID-a[0])*(291-246)/120+4), (MID, 0, b[2]-(MID-b[0])*58/135), (b[0], 0, b[2])], 6, 60)[1:-1]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s /= s[-1]
    y = np.interp(s, [0, .2, .8, 1], [a[1], 865.5, 865.5, b[1]])
    h = np.interp(s, [0, .2, .8, 1], [a[3], 14, 14, b[3]])
    return np.vstack([right, np.c_[c[:, 0], y, c[:, 2], h], left]), c


def seal():
    p, _ = path()
    d = np.gradient(p[:, [0, 2]], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[-d[:, 1], d[:, 0]]
    t = np.linspace(0, 2*np.pi, 25)[:-1]
    bulb = loft([np.c_[c[0]+m[0]*10*np.cos(t)*(1+.12*np.sin(t)), c[1]+c[3]*np.sin(t), c[2]+m[1]*10*np.cos(t)*(1+.12*np.sin(t))] for c, m in zip(p, n)])
    foot = []
    for lo, hi in ((-586, -262), (416, 553)):                        # piciorul care îmbracă tabla; la mijloc chederul stă pe buza peretelui
        on = (p[:, 2] > lo) & (p[:, 2] < hi)
        foot.append(loft([np.array([[c[0]+m[0]*a, c[1]+b, c[2]+m[1]*a] for a, b in ((-4, -5), (-4, -24), (4, -24), (4, -5))]) for c, m in zip(p[on], n[on])]))
    return [bulb]+foot


def ledge():
    """Buza de tablă de sub cheder, întoarsă în spate până la izolația veche."""
    _, c = path()
    c = c[(c[:, 2] > -236) & (c[:, 2] < 392)]
    back = np.interp(np.abs(c[:, 2]), [0, 100, 200, 300, 400], [-1112, -1106, -1097, -1091, -1088])
    return [loft([np.array([[x-5, 846.4, z], [x-5, 849.8, z], [b, 849.8, z], [b, 848.4, z], [x-3.6, 848.4, z], [x-3.6, 846.4, z]]) for (x, _, z), b in zip(c, back)]),
            loft([np.array([[x-.8, 849, z], [x-.8, 858, z], [x+.8, 858, z], [x+.8, 849, z]]) for x, _, z in c])]


def update(atlas):
    put(atlas, 933, {SEAL: seal()}, [p for p in atlas.parts(933) if p['material'] != SEAL])
    put(atlas, 925, {PAINT: [union(ledge())]}, atlas.parts(925))
    return {
        925: 'Buză de tablă sub cheder, în fața măștii torpedoului; restul este neschimbat',
        933: 'Un singur cheder, de la turnul din dreapta peste mijlocul peretelui până la turnul din stânga; cablajul coboară la două conectoare albastre',
    }
