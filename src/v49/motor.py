"""Servodirecția și filtrul de motorină: 383, 384, 395, 400, 1354, 1355, 1356, 651 și conducta de vacuum 968 de sub filtru (itemele 9 și 10).

Surse: fotografia 0030 a unui 190 D din 1992 (Anglia Car Auctions), cu camera refăcută din șuruburile traversei din față, piulița
amortizorului, bușonul vasului de expansiune și muchia aripii (abatere până la circa 45 mm pe dreapta mașinii);
planșa EPC 46/060 (racordul de retur 35 intră jos în rezervor); filtrul Mann WK 817/3 x: 86 mm diametru, 99 mm înălțime.
Corpul rezervorului are în fotografie circa 100 mm (±8), față de 82 în V48. Direcția ștuțului este estimată.
"""
import numpy as np
from base import module
from kit import *
from forms import mesh
from vecini import solid, swap

units = module('units', 'v45')
import bay
from bay import turned, rbox, union_nut
from ducting import *

BACK = np.array([10., 0, 0])                              # pompa, împreună cu rezervorul, stă cu 10 mm mai în spate
C = np.array([-1771., 0, 316])                            # axa rezervorului
UP = 6.                                                   # capacul, mai sus decât în V48
FILTER = (-1774., 206.)
X = (1, 0, 0)


def pump():
    """Pompa Vickers din V45, cu gâtul lungit de la 26 la 30 mm și flanșa mutată odată cu fulia."""
    y, z = units.PUMP
    g = {m: [s.translate(BACK.tolist()) for s in q] for m, q in units.pump().items()}
    m = next(k for k, q in g.items() if max(s.volume() for s in q) > 1e5)
    body = g[m][0]
    body += turned([(-1826, 10.2), (-1826, 15), (-1796, 21), (-1795, 21), (-1795, 10.2)], (0, y, z), X, 40)
    for k in range(6):
        a = k*np.pi/3+.3
        body += hull([(x, y+r*np.sin(a)+d*np.cos(a), z+r*np.cos(a)-d*np.sin(a)) for x, r in ((-1825, 13), (-1823, 16), (-1796, 38), (-1795, 12)) for d in (-1.8, 1.8)])
    body -= units.cyl(-1840, -1730, y, z, 10.2)
    g[m][0] = body
    shaft = units.cyl(-1834, -1743, y, z, 9.8)+turned([(-1830.6, .5), (-1830.6, 32), (-1827, 32), (-1827, .5)], (0, y, z), X, 60)
    for k in range(6):
        a = k*np.pi/3
        shaft -= cylinder((-1840, y+27*np.sin(a), z+27*np.cos(a)), (-1824, y+27*np.sin(a), z+27*np.cos(a)), 2.6, n=16)
    g[units.MACHINED] = [shaft]
    return g


def pulley():
    """Fulia 201 460 04 79: discul intră cu 6 mm mai adânc decât în V48."""
    y, z = units.PUMP
    rim = [(-1850, 62), (-1850, 71), (-1847.4, 71)]
    for k in range(6):
        x = -1847.4+3.3*k
        rim += [(x+.2, 70), (x+1.4, 66.6), (x+1.9, 66.6), (x+3.1, 70)]
    rim += [(-1827.4, 71), (-1826, 71), (-1826, 63.5), (-1845.6, 63.5), (-1845.6, 60), (-1833.2, 36.4), (-1830.8, 32.6), (-1830.8, 10), (-1833.4, 10), (-1833.4, 32), (-1835.6, 35), (-1848.4, 60)]
    disc_ = units.ringed(rim, (y, z), 120)
    bolts = Manifold()
    for k in range(3):
        a = np.pi/2+k*2*np.pi/3
        q = y+24*np.sin(a), z+24*np.cos(a)
        bolts += units.cyl(-1840.6, -1834.6, *q, 6.5, 6)+units.cyl(-1834.8, -1833.2, *q, 8, 24)
    return {units.ENAMEL: [disc_], units.STEEL: [bolts]}


def reservoir():
    """384: corp sudat cu fund rotunjit, capac cu bordură, buton conic cu cinci fețe și ștuț conic la bază."""
    r = lambda rows: turned(rows, C, (0, 1, 0), 72)
    lid0 = 718+UP
    can = r([(636, .5), (636, 38), (638.5, 43), (643, 45.6), (648, 46.2), (lid0+4, 46.2), (lid0+4, 44.6), (648, 44.6), (644.5, 43.6), (641, 41.4), (638.4, 37), (638.4, .5)])
    can += cylinder(C+[-2, 618, -11], C+[-2, 638, -11], 11, n=28)
    seam = rbox(C+[-48, 652, -2.2], C+[-45.4, lid0, 2.2], .4, 0)                          # cusătura verticală
    d = unit([.45, 0, .89])
    p = C+[0, 652, 0]
    spout = cylinder(p+d*38, p+d*62, 14, 10, 36)-cylinder(p+d*30, p+d*70, 7, n=24)
    can = can+seam+(spout-r([(630, .5), (630, 45), (740, 45), (740, .5)]))
    lid = r([(lid0, .5), (lid0, 48.5), (lid0+8, 48.5), (lid0+10, 47), (lid0+10, 45), (lid0+7.6, 43), (lid0+7.6, 41), (lid0+11.4, 18), (lid0+11.4, .5)])
    lid -= r([(lid0-1, .5), (lid0-1, 46.4), (lid0+5.6, 46.4), (lid0+5.6, 41), (lid0+9.4, 18), (lid0+9.4, .5)])
    five = lambda k, y: [tuple(C+[k*np.cos(a), y, k*np.sin(a)]) for a in np.arange(5)*2*np.pi/5+.3]
    top = lid0+11
    knob = hull(five(17, top)+five(17.4, top+2)+five(13, top+20)+five(11.5, top+21.5))
    for a in np.arange(5)*2*np.pi/5+.3+np.pi/5:                                          # fețele sunt scobite
        u = np.array([np.cos(a), 0, np.sin(a)])
        knob -= cylinder(C+u*27+[0, top+4, 0], C+u*24+[0, top+30, 0], 14, n=32)
    rod = cylinder(C+[0, 639, 0], C+[0, top+1, 0], 3.5, n=20)
    return {units.ENAMEL: [can], 5: [lid], units.MACHINED: [rod], 6: [knob]}, p+d*62, d


def canister(atlas):
    """651: recipientul filtrului la mărimea lui reală, cu inelul fălțuit sus; capul, racordurile și brațul rămân."""
    x, z = FILTER
    out, m = [], None
    for p in atlas.parts(651):
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        k = (np.hypot(c[:, 0]+1768, c[:, 2]-203) < 40.5) & (c[:, 1] < 741.4)              # recipientul vechi, cu inelele lui
        if k.any():
            m = p['material'] if m is None else m
            if (~k).any():
                out.append(atlas.keep(p, ~k))
        else:
            out.append(p)
    assert m is not None
    s = turned([(643, .5), (643, 33), (644.5, 38), (648, 41), (653, 41.8), (727, 41.8), (729, 43), (735, 43), (736.5, 41), (738.5, 41), (741.8, 38), (741.8, .5)], (x, 0, z), (0, 1, 0), 80)
    out.append(atlas.primitive(m, *mesh(s, 34)))
    atlas.parts(651)[:] = out


def patch(atlas):
    _, end, d = reservoir()
    swap(atlas, 1355, lambda v: v+BACK)
    swap(atlas, 1356, lambda v: v+[10, 0, -4])
    # furtunul de presiune și cel de retur urmează pompa; capetele dinspre casetă rămân
    swap(atlas, 395, lambda v: v+BACK*ease(450, 530, v[:, 1])[:, None])
    old = max((p for p in atlas.parts(400)), key=lambda p: len(atlas.data_of(p)[0]))['material']
    keep = [atlas.keep(p, k) for p in atlas.parts(400) for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)] for k in [(k[:, 1] < 456) & (p['material'] != old)] if k.any()]
    e = end+d*19
    last = [(-1756, 540, 374), (-1737, 450, 341), (-1735, 429, 341.5)]                  # capătul de jos rămâne în colierul vechi
    new = [(units.FITTING, union_nut(end+d*.4, d, 11, 19)),
           (units.MACHINED, bay.pipe([end-d*3, e, e+[-1, -30, .5]], 7, 9, 20, 3)),
           (old, bay.pipe([e+[-.7, -19, .3], e+[-2, -46, 1], *last], 9.8, 30, 24, 4)),
           (units.GALV, cylinder(e+[-.8, -22, .4], e+[-1, -30, .5], 11.2, n=32))]
    atlas.parts(400)[:] = keep+[atlas.primitive(m, *mesh(s, 34)) for m, s in new]
    canister(atlas)
    under = lambda x: (ease(-1808, -1788, x)*(1-ease(-1722, -1704, x)))[:, None]
    swap(atlas, 968, lambda v: v+[0, -16, 2]*under(v[:, 0]))                              # trece pe sub filtrul mai înalt


def parts():
    return {383: pump(), 1354: pulley(), 384: reservoir()[0]}
