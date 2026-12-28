"""Spatele capacelor de roată: inelul cu nervuri, cele 18 nervuri radiale, cele șase cleme și sârmele elastice 328, 332, 336, 340.

Fotografiile capacului 201 401 03 24, scos de pe un W201 din 1990 (Classic Mercedes Parts 42879, vederile 9–12). Este varianta de 14 inch; pe 15 inch
construcția apare la fel în planșa EPC 40/015, reperul 30, deci razele au fost scalate după discul capacului din model.
În față, fantele dintre disc și margine sunt întunecate, iar în ele se văd numai punțile din dreptul nervurilor (vederile 0 și 5); inelul stă deci în afara lor.
Inelul real are 35–40 mm adâncime; în model janta lasă 18 mm până la umărul scaunului, deci este mai scurt.
Marginea capacului: în vederile 9 și 12, discul depășește inelul cu circa 9 %. Când inelul intră în jantă, discul se oprește la 4–5 mm de marginea ei.
Până acum acoperea marginea de tot, fiindcă janta era prea mică.
"""
import numpy as np
from kit import cylinder, hull, pipe

CAPS = {328: (327, -1456, -1, 797.7, -634.5, 723), 332: (331, -1456, 1, 797.1, 634.5, 728), 336: (335, 1208.8, -1, 786.1, -623.5, 733), 340: (339, 1208.9, 1, 786.1, 623.5, 738)}
VALVE = {328: 722, 332: 727, 336: 732, 340: 737}
BEIGE, STEEL, DARK = 'Plastic alb îngălbenit', 3, 2


def polar(c, side, base):
    """(rază, unghi în grade, adâncime spre roată) → mm în reperul mașinii."""
    return lambda r, t, d: np.array([c+r*np.cos(np.radians(t)), 305+r*np.sin(np.radians(t)), side*(base-d)])


def arc(p, r0, r1, a, b, d0, d1, step=5.):
    n = max(1, int(np.ceil((b-a)/step)))
    t = np.linspace(a, b, n+1)
    s = None
    for u, v in zip(t[:-1], t[1:]):
        h = hull([p(r, w, d) for r in (r0, r1) for w in (u, v+.02) for d in (d0, d1)])
        s = h if s is None else s+h
    return s


def frame(p, valve):
    s = arc(p, 184.2, 185.6, valve+8, valve+352, 1, 17)+arc(p, 180.8, 182, valve+8, valve+352, 1, 16)+arc(p, 181.5, 185.2, valve+8, valve+352, 1, 2.5)
    for k in range(18):
        t = valve+10+20*k
        w = .9
        rib = [(81, -18.6), (81, -13.4), (110, -11), (150, -6), (163, 1), (181.4, 11), (181.4, 3), (163, -3), (157, -13.5), (146, -18)]
        for a in (0, 4, 8):
            q = [rib[j] for j in ((0, 1, 2, 3, 8, 9) if a == 0 else (3, 4, 7, 8) if a == 4 else (4, 5, 6, 7))]
            s += hull([p(r, t+e*np.degrees(w/r), d) for r, d in q for e in (-1, 1)])
    for k in range(36):                                       # punțile dintre cei doi pereți ai inelului
        t = valve+10+10*k
        if 10 <= (t-valve) % 360 <= 350:
            s += hull([p(r, t+e*.3, d) for r in (181.5, 185) for e in (-1, 1) for d in (1.5, 13)])
    return s


def clips(p, valve):
    dark, wire = None, []
    at = [valve+30+60*k for k in range(6)]
    for t in at:
        b = arc(p, 184.8, 185.9, t-4, t+4, 2, 18.4, 2)+arc(p, 179, 185.9, t-4, t+4, 17.2, 18.4, 2)+arc(p, 179, 180.4, t-4, t+4, 8, 18.4, 2)
        dark = b if dark is None else dark+b
    for t in at:                                              # sârma: din clemă spre centru, pe lângă nervuri, apoi în clema următoare
        path = [p(179.7, t+3, 15), p(178, t+7.5, 15), p(166, t+9.5, 12), p(157, t+12, 9), *[p(157, t+q, 8) for q in (20, 30, 40)], p(157, t+48, 9), p(166, t+50.5, 12), p(178, t+52.5, 15), p(179.7, t+57, 15)]
        wire.append(pipe(path, 1.3, 10))
    return dark, wire


def parts():
    return {}


def _valve(atlas, i, c):
    q = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(VALVE[i])]).mean(0)
    return np.degrees(np.arctan2(q[1]-305, q[0]-c))


def edge(v, c, side, base):
    """Marginea capacului se oprește la raza de 202,8 mm și stă pe buza jantei."""
    d = v[:, :2]-[c, 305]
    r = np.hypot(*d.T)
    n = np.where(r > 187, np.interp(r, [187, 207.3], [187, 202.8]), r)
    out = v.copy()
    out[:, :2] = [c, 305]+d*(n/np.maximum(r, 1e-6))[:, None]
    low = np.interp(n, [190, 198, 203], [0, 2.9, 3.9])         # suprafața buzei, față de spatele capacului
    out[:, 2] = np.where(n > 190, side*np.maximum(side*v[:, 2]-np.interp(n, [198, 202], [0, 1.15]), base+low), v[:, 2])
    return out


def patch(atlas):
    from traversa import prim
    beige, = [k for k, m in enumerate(atlas.g['materials']) if m['name'] == BEIGE]
    for i, (cap, c, side, base, _, _) in CAPS.items():
        p, v = polar(c, side, base), _valve(atlas, i, c)
        lists = atlas.parts(cap)
        for k, q in enumerate(lists):
            lists[k] = atlas.place(q, edge(atlas.data_of(q)[0], c, side, base))
        atlas.parts(cap).append(prim(atlas, beige, [frame(p, v)]))
        dark, wire = clips(p, v)
        mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
        mesh['primitives'] = [prim(atlas, DARK, [dark]), prim(atlas, STEEL, wire)]
