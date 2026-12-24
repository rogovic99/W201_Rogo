"""Agregatele din fața motorului, după piese demontate de W201 (Classic Mercedes Parts) și planșele EPC.

0–5, 827, 1350, 1353: alternatorul Bosch 0120489323 cu fulia diesel 601 155 01 15 (piesele 54198 și 42738; planșa 54/030).
383, 1354, 395, 400: pompa Vickers de servodirecție (42720), fulia 201 460 04 79 de la un 190 D (25372) și planșa 46/060.
Proporțiile vin din fotografii. Cotele și suportul alternatorului sunt estimate. Alternatorul este
desenat pe axa veche și mutat în drive.py.
"""
from bay import *
from engine import body
from manifold3d import Mesh

Y, Z = 500., -225.                       # axa alternatorului
EYES = ((570., -184.), (430., -184.))    # prinderile lui, spre motor
PUMP = (591.1, 289.2)                    # axa pompei de servodirecție, în reperul caroseriei (13.10-342/6); pompa stă dreaptă
PUMP_SHIFT = np.array([0, 7.7, 29.2])
ALTERNATOR = np.array([0, 444.65-500, -183.87+225])       # din locul vechi în cel din desenul curelei, reperul motorului
X = (1, 0, 0)


def at(x, r, a, c=(Y, Z)):
    return np.array([x, c[0]+r*np.sin(a), c[1]+r*np.cos(a)])


def cyl(x0, x1, y, z, r, n=48):
    return cylinder((x0, y, z), (x1, y, z), r, n=n)


def slot(x0, x1, r, a0, a1, w):
    """Fantă în arc de cerc, în jurul axei alternatorului."""
    out, t = Manifold(), np.linspace(a0, a1, 7)
    for a, b in zip(t, t[1:]):
        out += hull([at(x, k, q) for x in (x0, x1) for k in (r-w/2, r+w/2) for q in (a, b)])
    return out


def ringed(profile, c, n=72):
    """Corp de rotație inelar în jurul unei axe X: contur închis din perechi (cotă pe axă, rază)."""
    p = np.array(profile, float)
    t = np.arange(n)*2*np.pi/n
    v = np.stack([np.repeat(p[:, 0][:, None], n, 1), c[0]+p[:, 1][:, None]*np.sin(t), c[1]+p[:, 1][:, None]*np.cos(t)], -1).reshape(-1, 3)
    k, j = np.meshgrid(np.arange(len(p)), np.arange(n), indexing='ij')
    a, b = k*n+j, k*n+(j+1) % n
    d, e = (k+1) % len(p)*n+j, (k+1) % len(p)*n+(j+1) % n
    f = np.concatenate([np.stack([a, b, e], -1).reshape(-1, 3), np.stack([a, e, d], -1).reshape(-1, 3)])
    if np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0:
        f = f[:, ::-1]
    out = Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    assert out.volume() > 0 and 'No error' in str(out.status()), out.status()
    return out


def alternator():
    front = cyl(-1800, -1756, Y, Z, 63.5, 96)+cyl(-1800, -1795, Y, Z, 66, 96)
    rear = turned([(-1738, .5), (-1738, 64.8), (-1734, 65.6), (-1664, 64.6), (-1658, 61), (-1656, 55), (-1656, .5)], (0, Y, Z), X, 96)
    rear += turned([(-1658, .5), (-1658, 22), (-1648, 20.5), (-1645.5, 17.5), (-1645.5, .5)], (0, Y, Z), X, 48)
    for x0, x1, end in ((-1797, -1784, -1797), (-1748.5, -1737, -1737)):       # urechile din față și din spate ale celor două picioare
        for y, z in EYES:
            s = np.sign(y-Y)
            front += hull([(x, *q) for x in (x0, x1) for q in ((Y+s*62, Z+6), (Y+s*30, Z+54), (y+s*8, z-9), (y-s*8, z+8))])
            front += cyl(x0-.8, x1+.8, y, z, 15.5, 40)
    for y, z in EYES:
        s = np.sign(y-Y)
        front += hull([(x, y+s*a, z+b) for x in (-1797, -1737) for a, b in ((13.6, 1), (16.5, 1), (9, -13), (11, -15))])   # puntea dintre urechi
    front -= cyl(-1795.5, -1755, Y, Z, 60.4, 96)+cyl(-1810, -1790, Y, Z, 10.5)
    rear -= cyl(-1740, -1660.5, Y, Z, 60.4, 96)+cyl(-1665, -1648.5, Y, Z, 16.7)
    body = cyl(-1757, -1737, Y, Z, 62.8, 96)
    front -= body
    front -= hull([(x, y, z) for x in (-1756, -1748.5) for y in (Y-58, Y+58) for z in (Z-90, Z+20)])
    for k in range(4):                                                          # ferestrele capacului din față, în spatele ventilatorului
        front -= slot(-1805, -1794, 46, k*np.pi/2+.25, k*np.pi/2+1.3, 17)
    for r, w, spans in ((55, 4.6, 9), (45, 5.5, 7)):                            # fantele în arc din capacul din spate
        for k in range(spans):
            rear -= slot(-1662, -1650, r, 2*np.pi*k/spans+.08, 2*np.pi*(k+1)/spans-.12, w)
    screws = Manifold()
    for k in range(4):
        a = k*np.pi/2+.62
        front += cylinder(at(-1799, 60, a), at(-1757, 60, a), 6, n=20)-cyl(-1795.5, -1755, Y, Z, 60.4, 96)
        rear += cylinder(at(-1738, 63.5, a), at(-1657.5, 63.5, a), 6, n=20)-cyl(-1740, -1660.5, Y, Z, 60.4, 96)
        screws += cylinder(at(-1657.6, 63.5, a), at(-1655, 63.5, a), 4, n=16)
        screws += cylinder(at(-1802, 60, a), at(-1799.8, 60, a), 4.4, n=16)
    for y, z in EYES:
        front -= cyl(-1810, -1730, y, z, 5.3)
    return {ALU: [front, rear], STEEL: [screws]}


def fan():
    out = ringed([(-1811, 12), (-1811, 33), (-1809, 33), (-1809, 12)], (Y, Z), 60)
    for k in range(12):
        a = 2*np.pi*k/12
        lead, mid, tail = a+.37, a+.17, a-.13
        front, back = -1822, -1811
        out += hull([at(x+d, r, t) for d in (0, 1.6) for x, r, t in ((front+4, 30, lead), (front, 57, lead-.05), (back+2, 30, mid), (back-1, 55, mid))])
        out += hull([at(x+d, r, t) for d in (0, 1.6) for x, r, t in ((back+2, 30, mid), (back-1, 55, mid), (back+.4, 28, tail), (back+.4, 46, tail))])
    hub = ringed([(-1849, 21.5), (-1849, 25), (-1824, 25), (-1824, 17), (-1811, 16), (-1811, 8.6), (-1829, 8.6), (-1829, 18), (-1833, 21.5)], (Y, Z), 60)
    bolt = ringed([(-1831, 8.7), (-1831, 13), (-1829, 13), (-1829, 8.7)], (Y, Z), 32)+(cyl(-1840, -1831, Y, Z, 12, 6)-cyl(-1845, -1825, Y, Z, 8.6))
    return {GALV: [out, hub, bolt]}


def regulator():
    """Regulatorul rotund Bosch pe placa gălbuie, cu două șuruburi, și condensatorul."""
    a, b, c = (475.5, -274.), (449.5, -207.), (459., -243.)
    plate = hull([(x, *q) for x in (-1655.8, -1652) for q in [(a[0]+6*np.cos(t), a[1]+6*np.sin(t)) for t in np.linspace(0, 6.28, 14)]+[(c[0]+d, c[1]+e) for d in (-13, 13) for e in (-8, 8)]])
    plate += hull([(x, *q) for x in (-1655.8, -1652) for q in [(b[0]+6*np.cos(t), b[1]+6*np.sin(t)) for t in np.linspace(0, 6.28, 14)]+[(c[0]+d, c[1]+e) for d in (-13, 13) for e in (-8, 8)]])
    cap = turned([(-1652, .5), (-1652, 17), (-1645, 17), (-1642, 15), (-1641, 11), (-1641, .5)], (0, *c), X, 40)
    cond = rbox((-1655.6, 472, -203), (-1645, 486, -178), 2, 0)
    heads = Manifold()
    for y, z in (a, b, (491, -190)):
        heads += turned([(-1655, .5), (-1655, 4.6), (-1649.5, 4.6), (-1648.5, 3), (-1648.5, .5)], (0, y, z), X, 20)-box((-1649.6, y-3, z-.6), (-1640, y+3, z+.6))-box((-1649.6, y-.6, z-3), (-1640, y+.6, z+3))
    tab = rbox((-1655.8, 484, -195), (-1654, 496, -185), 2, 0)
    return {CREAM: [plate], BLACK: [cap, cond], STEEL: [heads, tab]}


PLUG_AT, STUD = (523., -250.), (528., -209.)


def terminals():
    y, z = STUD
    stud = cyl(-1657, -1638, y, z, 3)
    nuts = cyl(-1650, -1645, y, z, 6, 6)-cyl(-1660, -1630, y, z, 3)
    ring = cyl(-1652, -1650.2, y, z, 8, 28)-cyl(-1660, -1630, y, z, 3)
    y, z = PLUG_AT
    shell = rbox((-1656, y-12, z-14), (-1636, y+12, z+14), 2.5, 0)
    shell -= rbox((-1639, y-9.5, z-11.5), (-1630, y+9.5, z+11.5), 1.5, 0)
    shell += box((-1640, y-9.8, z-1), (-1636.6, y+9.8, z+1))+box((-1649, y+12, z-5), (-1640, y+15, z+5))
    return {5: [stud], STEEL: [nuts, ring]}, {6: [shell]}


def away(atlas, p):
    """Capătul din dreapta trece prin spatele turnului lățit, cu tot cu fișa lui."""
    v = atlas.data_of(p)[0].copy()
    t = np.clip((-428-v[:, 2])/42, 0, 1)
    v[:, 0] += 46*t*t*(3-2*t)*(v[:, 1] > 440)
    return atlas.place(p, v)


def cable(atlas):
    keep = []
    for p in atlas.parts(5):
        v, _, f, *_ = atlas.data_of(p)
        m = v[f].mean(1)[:, 0] > -1600
        if m.any():
            keep.append(atlas.keep(p, m))
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(5)])
    keep = [away(atlas, p) for p in keep]
    start = v[(v[:, 0] > -1604) & (v[:, 0] < -1592)].mean(0)
    plug, stud = body(np.array([-1637, *PLUG_AT])+ALTERNATOR), body(np.array([-1647, *STUD])+ALTERNATOR)
    out = pipe([start+[4, 0, 0], start+[-10, 6, 2], plug+[18, -14, -4], plug+[8, -2, 0], plug+[1, 0, 0]], 5, 10, 16, 3)
    out += pipe([start+[2, 2, 2], start+[-8, 18, 14], stud+[18, 6, 6], stud+[4, 13, 3], stud+[-1.5, 8, 1]], 3, 9, 14, 3)
    out += pipe([start+[-13, 2, 1], start+[2, 0, 0], start+[24, 0, 0]], 9, 9, 20, 3)          # manșonul peste ramificație
    return keep, {CABLE: [out]}


def bracket():
    """Suport turnat, estimat: limbile intră între urechile alternatorului și se prind de bloc printr-o talpă cu patru șuruburi."""
    cast = rbox((-1771, Y-92, -112), (-1692, Y+92, -104.4), 7, 2)-rbox((-1748, Y-48, -130), (-1710, Y+48, -100), 10, 2)
    bolts = Manifold()
    for y, z in EYES:
        s = np.sign(y-Y)
        cast += hull([(x, y+13*np.sin(t), z+13*np.cos(t)) for x in (-1771, -1751) for t in np.linspace(0, 6.28, 28)]+[(x, y+a, -106) for x in (-1771, -1751) for a in (-20, 16)])
        cast += hull([(-1752, y-s*4, z+16), (-1752, y+s*8, z+16), (-1752, y-s*4, -106), (-1752, y+s*8, -106), (-1700, y-s*4, -108), (-1700, y+s*8, -108)])
        cast -= cyl(-1780, -1745, y, z, 5.4)
        bolts += cyl(-1801, -1733, y, z, 5)+cyl(-1808, -1800.5, y, z, 8.5, 6)+cyl(-1733.8, -1726, y, z, 8.5, 6)+cyl(-1800.2, -1798.2, y, z, 10.5, 28)
    for y in (Y-76, Y+76):
        bolts += cylinder((-1702, y, -112.5), (-1702, y, -118), 7, n=6)+cylinder((-1702, y, -111.5), (-1702, y, -113), 9, n=28)
    return {ALU: [cast], STEEL: [bolts]}


def stator():
    ring = ringed([(-1756.8, 60.6), (-1756.8, 62.6), (-1737.2, 62.6), (-1737.2, 60.6)], (Y, Z), 96)
    for x in np.arange(-1754, -1738, 2.6):
        ring -= ringed([(x, 62.2), (x, 64), (x+.7, 64), (x+.7, 62.2)], (Y, Z), 96)
    return ring


def pump():
    y, z = PUMP
    def block(x0, x1, h, r):
        q = rounded(2*h, 2*h, r, 8)
        return hull([(x, y+a*k, z+b*k) for x, k in ((x0, 1-1.2/h), (x0+1.2, 1), (x1-1.2, 1), (x1, 1-1.2/h)) for a, b in q])
    body = block(-1794, -1752, 41.5, 26)+block(-1806, -1796.5, 44, 24)+block(-1797, -1793, 41, 25)
    body += turned([(-1832, .5), (-1832, 15), (-1806, 21), (-1805, 21), (-1805, .5)], (0, y, z), X, 40)
    for k in range(6):                                                           # nervurile gâtului conic
        a = k*np.pi/3+.3
        body += hull([(x, y+r*np.sin(a)+d*np.cos(a), z+r*np.cos(a)-d*np.sin(a)) for x, r in ((-1830, 13), (-1828, 16), (-1806, 38), (-1805, 12)) for d in (-1.8, 1.8)])
    body += hull([(x, *q) for x in (-1800, -1766) for q in ((y+20, z+20), (y+20, z+42), (y+34, z+10), (y+34, z+52))])          # scaunul rezervorului
    body += cylinder((-1764, y-31.4, z+32), (-1764, y-31.4, z+53), 13, 14, 36)            # ieșirea de presiune, spre exterior
    body += cylinder((-1786, y-27.4, z+32), (-1786, y-27.4, z+47), 7, n=24)
    body += cyl(-1754, -1750, y, z, 24)
    for q in (y-35, y+29):                                                        # urechile spre bloc
        body += hull([(x, q+a, z+b) for x in (-1800, -1784) for a in (-8, 8) for b in (-36, -54)])
    body -= cyl(-1803.4, -1767.6, y, z, 36.6, 72)+cyl(-1840, -1740, y, z, 10.2)
    bolts = Manifold()
    for a in (-31.5, 31.5):
        for b in (-31.5, 31.5):
            bolts += cyl(-1812, -1806, y+a, z+b, 7, 6)+cyl(-1807, -1805.8, y+a, z+b, 8.4, 24)
    for q in (y-35, y+29):
        bolts += cylinder((-1792, q, z-53.5), (-1792, q, z-60), 4.8, n=20)
    shaft = cyl(-1840, -1753, y, z, 9.8)+turned([(-1836, .5), (-1836, 32), (-1832.4, 32), (-1832.4, .5)], (0, y, z), X, 60)
    for k in range(6):
        a = k*np.pi/3
        shaft -= cylinder((-1840, y+27*np.sin(a), z+27*np.cos(a)), (-1830, y+27*np.sin(a), z+27*np.cos(a)), 2.6, n=16)
    plate = rbox((-1790, y-17.4, z+41.8), (-1760, y-.4, z+43), 2, 2)
    marks = [box((-1787, y+q-583.4, z+43), (-1787+w, y+q-582.4, z+43.3)) for q, w in ((578.5, 22), (574.5, 14), (570, 24))]
    return {ALU: [body], STEEL: [bolts], MACHINED: [shaft], BLACK: [plate], WHITE: marks}


def pulley():
    """Disc ambutisat, închis, cu trei găuri și gaură centrală, fără ferestre."""
    y, z = PUMP
    rim = [(-1850, 62), (-1850, 71), (-1847.4, 71)]
    for k in range(6):
        x = -1847.4+3.3*k
        rim += [(x+.2, 70), (x+1.4, 66.6), (x+1.9, 66.6), (x+3.1, 70)]
    rim += [(-1827.4, 71), (-1826, 71), (-1826, 63.5), (-1846, 63.5), (-1846, 60), (-1838.6, 34), (-1836.2, 30), (-1836.2, 12.5), (-1838.6, 12.5), (-1838.6, 31), (-1841, 33), (-1848.6, 60)]
    disc = ringed(rim, (y, z), 120)
    bolts = Manifold()
    for k in range(3):
        a = np.pi/2+k*2*np.pi/3
        q = y+24*np.sin(a), z+24*np.cos(a)
        bolts += cyl(-1846, -1840, *q, 6.5, 6)+cyl(-1840.2, -1838.5, *q, 8, 24)
    return {ENAMEL: [disc], STEEL: [bolts]}


def hoses(atlas):
    """14: presiune, cu racord și mufă sertizată; 35, 26 și 23: capăt metalic, colier și furtun de retur."""
    a = np.array([-1764, 552, 313])+PUMP_SHIFT
    pressure = {MACHINED: [pipe([a+[0, 0, 1], a+[0, 0, 11], a+[2, -12, 15], a+[4, -26, 14]], 5, 9, 18, 3)],
                FITTING: [union_nut(a+[0, 0, 0], (0, 0, 1), 12, 19)],
                STEEL: [cylinder(a+[3.8, -24, 14.2], a+[8, -50, 11], 9.5, n=28)],
                RUBBER: [pipe([a+[7.7, -48, 11.2], a+[14, -70, 4], (-1741, 449, 308)], 8.5, 20, 24, 4)]}
    keep = []
    for p in atlas.parts(400):
        v, _, f, *_ = atlas.data_of(p)
        m = v[f].mean(1)[:, 0] > -1500
        if m.any():
            keep.append(atlas.keep(p, m))
    b = np.array([-1787, 664, 368.])                                  # racordul lateral al rezervorului
    d = np.array([.1, 0, .995])
    back = {MACHINED: [pipe([b, b+d*8, b+d*15+[0, -9, 0], b+d*15+[0, -32, 0]], 7, 9, 20, 3)],
            FITTING: [union_nut(b+d*1, d, 11, 19)],
            RUBBER: [pipe([b+d*15+[0, -20, 0], b+d*15+[1, -52, -1], (-1764, 540, 372), (-1737, 450, 341), (-1735, 429, 341.5)], 9.8, 30, 24, 4)],
            GALV: [cylinder(b+d*15+[0, -24, 0], b+d*15+[.2, -32, 0], 11.2, n=32)+rbox(b+d*15+[-17, -32, -5], b+d*15+[-10, -24, 6], 1.5),
                   cylinder((-1737.6, 453, 342), (-1736.8, 445, 341), 11.2, n=32)+rbox((-1744, 445, 351), (-1731, 453, 357), 1.5)]}
    return pressure, keep, back


def update(atlas):
    put(atlas, 0, alternator())
    put(atlas, 1, fan(), [p for p in atlas.parts(1) if p['material'] == STEEL])
    put(atlas, 2, regulator())
    stud, plug = terminals()
    put(atlas, 3, stud)
    put(atlas, 4, plug)
    atlas.g['meshes'][atlas.g['nodes'][6]['mesh']]['primitives'] = [away(atlas, p) for p in atlas.parts(6)]
    keep, group = cable(atlas)
    put(atlas, 5, group, keep)
    put(atlas, 827, bracket())
    put(atlas, 1350, {212: [stator()]})
    shaft = []
    for p in atlas.parts(1353):
        v, *_ = atlas.data_of(p)
        v = v.copy()
        v[:, 0] = np.maximum(v[:, 0], -1841)
        shaft.append(atlas.place(p, v))
    put(atlas, 1353, {}, shaft)
    put(atlas, 383, pump())
    put(atlas, 1354, pulley())
    pressure, keep, back = hoses(atlas)
    put(atlas, 395, pressure)
    put(atlas, 400, back, keep)
    atlas.g['meshes'][atlas.g['nodes'][1355]['mesh']]['primitives'] = [atlas.place(p, atlas.data_of(p)[0]+PUMP_SHIFT) for p in atlas.parts(1355)]
    return {
        0: 'Carcasă Bosch 0120489323: capac de aluminiu în față cu două picioare, tambur închis în spate, cu fante în arc',
        1: 'Ventilator ambutisat cu 12 palete și fulia diesel adâncă, cu piulița în interior',
        2: 'Regulator rotund pe placă gălbuie, cu două șuruburi, și condensatorul de lângă el',
        3: 'Borna B+ mutată unde o lasă liberă regulatorul',
        4: 'Priză dreptunghiulară cu trei contacte, lângă butucul din spate',
        5: 'Capetele cablului duse la priza și la borna mutate',
        6: 'Fișa veche, mutată odată cu capătul cablului, în spatele turnului',
        383: 'Pompă Vickers: corp dreptunghiular, flanșă cu patru șuruburi, gât conic cu nervuri, flanșă de antrenare și plăcuță',
        395: 'Capăt metalic cotit cu piuliță olandeză, mufă sertizată și furtun',
        400: 'Capăt metalic cu piuliță olandeză și colier, din rezervor până la conducta de retur',
        1355: 'Rotorul vechi, mutat odată cu pompa',
        827: 'Suport turnat cu talpă și două limbi, estimat',
        1350: 'Pachetul statorului, vizibil ca bandă îngustă ruginită între capace',
        1353: 'Capătul axului nu mai iese din fulie',
        1354: 'Fulie ambutisată închisă, cu trei găuri, ca la un 190 D',
    }
