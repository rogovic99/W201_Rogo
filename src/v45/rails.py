"""Partea de sus a lonjeroanelor 68 și 73, care lipsea: podeaua dintre motor și pasajul roții, peste domul arcului.

Surse: planșa 62/030 (29 și 41: lonjeronul se înalță și se lățește spre spate; 43: domul stă în el) și fotografiile proprietarului,
unde muchia interioară din dreapta iese la z −386 cu cota y 475, orizontală între x −1690 și −1500. Restul cotelor sunt estimate.
"""
from manifold3d import Error, Mesh

from bay import *
from towers import swollen

SHEET, FLOOR, PAINT = 1.8, 475., 15
FRONT, REAR = -1838., -1186.


def ease(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def top(x):
    """Podeaua coboară spre față, până la lonjeronul vechi."""
    return FLOOR-118*ease(-1690, FRONT+6, x)


def edge(x, side):
    """Muchia dinspre motor; în stânga se retrage la caseta de direcție."""
    return 386+(28*ease(-1478, -1440, x) if side > 0 else 14*ease(-1470, -1400, x))


def rounded(points, r, n=5):
    """Colțuri rotunjite, cu același număr de puncte la fiecare secțiune."""
    out = [points[0]]
    for a, b, c in zip(points[:-2], points[1:-1], points[2:]):
        u, w = a-b, c-b
        lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        k = min(r, lu*.45, lw*.45)
        p, q = b+u/lu*k, b+w/lw*k
        t = np.linspace(0, 1, n)[:, None]
        out += list((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return np.array(out+[points[-1]])


def section(x, side):
    """Profilul (z, y): peretele spre motor, muchia, jgheabul, podeaua, apoi peretele din fața amortizorului."""
    y, e = top(x), edge(x, side)
    low = 338+(70*ease(-1360, -1326, x) if x > -1420 else 0)
    foot = max(e+3, 404.)
    w = ease(-1590, -1556, x)*(1-ease(-1372, -1336, x))                                              # lângă amortizor podeaua urcă până la pasaj
    k = 1-ease(-1690, -1760, x)
    out = [(foot, min(low, y-10)), (e, y-3), (e+34, y), (e+38, y-7*k), (e+50, y-7*k), (e+54, y+1)]
    d = 34*ease(-1692, -1732, x)                                           # adâncitura de sub rezervorul spălătorului
    a = np.array([(500, y+1), (518, y-d), (560, y-6-d), (640, y-12-d)], float)
    b = np.array([(478, y+4), (508, y+72), (513, y+90), (640, y+96)], float)
    b[:, 0] = np.maximum(b[:, 0], e+58+np.arange(4)*4)
    return rounded(np.vstack([out, a*(1-w)+b*w]), 6)


def shell(side):
    xs = np.unique(np.r_[np.arange(FRONT, REAR, 8.), -1590:-1556:9j, REAR])
    p = np.array([[(x, y, z) for z, y in section(x, side)] for x in xs])
    d = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    d *= np.sign(d[..., 1].mean())
    a, b = p.shape[:2]
    v = np.vstack([p.reshape(-1, 3), (p-d*SHEET).reshape(-1, 3)])
    k = np.arange(a*b).reshape(a, b)
    q = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    rim = np.r_[k[0, :-1], k[:-1, -1], k[-1, :0:-1], k[:0:-1, 0]]
    s = np.roll(rim, -1)
    n = a*b
    f = np.vstack([f, f[:, ::-1]+n, np.c_[s, rim, rim+n], np.c_[s, rim+n, s+n]])
    m = Manifold(Mesh((v*[1, 1, side]).astype('f4'), f.astype('u4')))
    if m.status() != Error.NoError or m.volume() < 0:
        m = Manifold(Mesh((v*[1, 1, side]).astype('f4'), f[:, ::-1].astype('u4')))
    assert m.status() == Error.NoError and m.volume() > 0, (m.status(), m.volume())
    return m


def rail(side):
    dome = cylinder((-1505, 300, side*440), (-1505, 424, side*440), 73.5, n=72)      # domul 1167 trece prin perete
    m = shell(side)-swollen(-1., side)-dome
    if side < 0:                                                           # tabla cu șurub din fotografie, pe marginea jgheabului
        c = np.array([-1592., FLOOR+.2, -404.])
        m = [m, flat(area([(c[0]-24, c[2]+13), (c[0]+22, c[2]+13), (c[0]-4, c[2]-21)]), c[1], c[1]+2)]
        return m, nut(c+[-2, 2, 0], c+[-2, 7, 0], 10)
    return [m], None


def lifted(atlas, i, r=2.5):
    """Conductele de pe lonjeron stau pe podeaua lui, cu 3 mm loc."""
    parts = []
    for p in atlas.parts(i):
        v, n, *_ = atlas.data_of(p)
        c = v-n*r
        z = abs(c[:, 2])
        on = ease(-1812, -1772, c[:, 0])*(1-ease(-1500, -1470, c[:, 0]))*(1-ease(476, 500, z))
        on *= np.array([ease(e-34, e-6, q) for e, q in zip(edge(c[:, 0], 1), z)])
        up = np.maximum(top(c[:, 0])+r+3-c[:, 1], 0)*on*(c[:, 1] > 330)
        parts.append(atlas.place(p, v+np.c_[0*up, up, 0*up]) if up.max() > .2 else p)
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts


def update(atlas):
    for i in (473, 475):
        lifted(atlas, i)
    mesh = atlas.g['meshes'][atlas.g['nodes'][290]['mesh']]               # papucul cablului de masă stă pe perete, nu în el
    mesh['primitives'] = [atlas.place(p, v+np.c_[0*v[:, :2], 13*ease(362, 390, -v[:, 2])]) for p in atlas.parts(290) for v in [atlas.data_of(p)[0]]]
    for i, side in ((68, 1), (73, -1)):
        sheets, bolt = rail(side)
        put(atlas, i, {PAINT: sheets, **({ZINC: [bolt]} if bolt else {})}, atlas.parts(i))
    note = 'Podeaua lonjeronului peste domul arcului, cu jgheab, racordată la pasajul roții; marginea din dreapta este măsurată din fotografie, restul estimat'
    return {68: note, 73: note}
