"""Toba finală 1141, clema 1142, inelele 1143, cârligele 1144, țeava 1236, scutul 1049 și șuruburile 1050.

Planșa EPC 49/285 (190 D 2.5, poziția 26) arată corpul oval în linie cu țeava, deci pe lungul mașinii.
Desenul cotat references/1990_Mercedes-Benz-190_W201-012.gif, vederea din spate la 4,0 mm/px: centrul corpului la
circa 345 mm spre stânga, partea de jos la circa 230 mm de sol; vederea laterală: capătul țevii la circa 236 mm.
În V16 corpul era transversal, cu partea de jos la 108 mm. Lungimea, secțiunea și razele sunt estimări.
"""
import numpy as np
from manifold3d import Manifold, OpType

import rear
from solid import box, circle, cylinder, hull, loft, merge, mesh, rounded, smooth_path, sweep

PIPE, BODY = 22.5, (1650., 1970.)     # raza exterioară a țevii din V16; capetele corpului
CENTER = (296., 356.)                 # Y, Z
SIZE = (166., 122.)                   # lățime și înălțime
JOINT = 1395.                         # clema 49/285:32, între țeava intermediară și toba finală
INLET = [(1330, 175, -240), (JOINT, 175, -240), (1478, 180, -196), (1560, 205, -60), (1604, 213, 120), (1618, 232, 262),
         (1628, 284, 338), (1672, 292, 350)]
TAIL = [(1950, 271, 386), (1996, 267, 388), (2040, 243, 390)]   # sub buza barei, care începe la Y 301
RING = [(1712., 470.), (1915., 470.)] # inelele 49/285:110, pe latura dinspre lonjeron


def oval(x, grow=0.):
    p = rounded(SIZE[0]+2*grow, SIZE[1]+2*grow, 58+grow, 12)
    return np.c_[np.full(len(p), x), CENTER[0]+p[:, 1], CENTER[1]+p[:, 0]]


def muffler():
    a, b = BODY
    rings = [oval(x, g) for x, g in ((a+5, -7), (a+1, -3), (a, 2.2), (a+6, 2.2), (a+7, 0), (a+9, 0))]
    for q in (a+92, b-92):            # nervuri de rigidizare
        rings += [oval(q-9, 0), oval(q-4, 1.6), oval(q+4, 1.6), oval(q+9, 0)]
    rings += [oval(x, g) for x, g in ((b-9, 0), (b-7, 0), (b-6, 2.2), (b, 2.2), (b-1, -3), (b-5, -7))]
    return loft(rings)


def tube(points, r, wall=1.6, radius=60):
    path = smooth_path(points, 7, radius)
    t0, t1 = path[1]-path[0], path[-1]-path[-2]
    inner = np.vstack([path[0]-t0, path, path[-1]+t1])
    return sweep(path, circle(r)), sweep(inner, circle(r-wall))


def pipes():
    outer, bore = tube(INLET, PIPE)
    tail, hole = tube(TAIL, 21, 1.8, 45)
    # capătul tăiat aproape vertical, ca pe fotografia laterală
    tail -= box((2046, 150, 300), (2200, 350, 480))
    collar = cylinder((1966, 270.5, 386.5), (1977, 269, 387), 24.5, 22.5)
    front = cylinder((1640, 290, 343), (1654, 291, 344), 25, 28)
    body = muffler()
    joint = cylinder((JOINT-33, 175, -240), (JOINT+2, 175, -240), 24.6)
    joint -= cylinder((JOINT-40, 175, -240), (JOINT+1.5, 175, -240), PIPE+.2)      # mufa peste capătul țevii 1236
    keep = box((JOINT+1.2, 0, -900), (2400, 600, 900))
    all_ = ((outer ^ keep)+joint+tail+collar+front+body)
    return all_ - (bore ^ keep) - (hole - box((1900, 200, 300), (1955, 400, 460)))


def clamp():
    x = JOINT-12
    ring = cylinder((x-9, 175, -240), (x+9, 175, -240), 27) - cylinder((x-12, 175, -240), (x+12, 175, -240), 24.8)
    ears = box((x-9, 196, -246.5), (x+9, 226, -242))+box((x-9, 196, -238), (x+9, 226, -233.5))
    bolt = cylinder((x, 214, -257), (x, 214, -222), 4)+cylinder((x, 214, -262), (x, 214, -256), 7.5, n=6)
    bolt += cylinder((x, 214, -233.5), (x, 214, -227), 7.5, n=6)
    slot = box((x-12, 180, -242), (x+12, 240, -238))
    return (ring-slot)+ears+bolt


def rings():
    out = []
    for x, z in RING:
        y = 330.
        hoop = [np.array([[x+dx, y+np.sin(a)*(17.2+dr), z+np.cos(a)*(17.2+dr)] for dx, dr in circle(5.8, 20)])
                for a in np.linspace(0, 2*np.pi, 40, endpoint=False)]
        out.append(loft(hoop, closed=True))
    return out[0]+out[1]


def hooks():
    """Cârligul de pe raft intră în inel de sus, brațul tobei îl ține de jos."""
    out = []
    for x, z in RING:
        path = smooth_path([(x-24, rear.SHELF-2, z+13), (x-24, 337, z+13), (x-24, 337, z), (x+14, 337, z)], 4, 9)
        out.append(sweep(path, circle(4.2, 20), up=(1, .2, 0)))
        out.append(box((x-38, rear.SHELF-4, z), (x-10, rear.SHELF-.4, z+27)))
    return Manifold.batch_boolean(out, OpType.Add)


def arms():
    out = []
    for x, z in RING:
        path = smooth_path([(x+26, 300, CENTER[1]+SIZE[0]/2-4), (x+26, 300, z), (x+26, 323, z), (x-12, 323, z)], 4, 8)
        out.append(sweep(path, circle(4.2, 20), up=(.2, 1, 0)))
    return out[0]+out[1]


def shield():
    """Tablă de 1 mm sub raft, cu margini ridicate și trei nervuri."""
    a, b, c, d = 1655., 1968., 272., 448.
    plate = box((a, 366.5, c), (b, 367.5, d))
    plate += box((a, 363.6, c), (a+1, 367.5, d))+box((b-1, 363.6, c), (b, 367.5, d))
    for q in (316, 360, 404):
        plate += hull([(x, y, z) for x in (a+18, b-18) for y, w in ((366, 6), (364.2, 3)) for z in (q-w, q+w)])
    return plate


def screws():
    out = []
    for x in (1690, 1933):
        for z in (284, 438):
            out.append(cylinder((x, 366.6, z), (x, 365.2, z), 8)+cylinder((x, 365.4, z), (x, 361, z), 5.5, n=6)
                       + cylinder((x, 366, z), (x, rear.SHELF-.3, z), 3))
    return Manifold.batch_boolean(out, OpType.Add)


def update(atlas):
    material = {i: atlas.parts(i)[0]['material'] for i in (1141, 1142, 1143, 1144, 1049, 1236)}
    put = lambda i, *solids: atlas.parts(i).__setitem__(slice(None), [
        atlas.primitive(material[i], *merge(*[mesh(s) for s in solids]))])
    put(1141, pipes()+arms())
    put(1142, clamp())
    put(1143, rings())
    put(1144, hooks())
    put(1049, shield())
    # 1236 își păstrează traseul V16 până la clemă; restul trece în 1141, ca pe 49/285:17 și 26.
    p, = atlas.parts(1236)
    v, n, f, color, uv = atlas.data_of(p)
    keep = v[f][:, :, 0].max(1) <= JOINT-40
    end = v[np.unique(f[keep])]
    x0 = end[:, 0].max()
    ring = end[end[:, 0] > x0-3]
    c = (ring.min(0)+ring.max(0))/2
    link = cylinder((x0-6, *c[1:]), (JOINT+1, 175, -240), PIPE) - cylinder((x0-8, *c[1:]), (JOINT+3, 175, -240), PIPE-1.6)
    atlas.parts(1236)[:] = [atlas.keep(p, keep), atlas.primitive(material[1236], *mesh(link))]
    # 1050: cele două șuruburi de sub vechea tobă devin patru, pe scutul nou
    p, = atlas.parts(1050)
    v, f = atlas.mesh(p)
    atlas.parts(1050)[:] = [atlas.keep(p, v[f][:, :, 0].max(1) < 1.8), atlas.primitive(p['material'], *mesh(screws()))]
    return {1141: 'Corp oval longitudinal, în linie cu țeava, și capăt sub bara spate', 1142: 'Clemă strânsă cu șurub la îmbinarea cu țeava',
            1143: 'Două inele de cauciuc pe brațele tobei', 1144: 'Cârlige sub raftul podelei', 1049: 'Scut termic sub raft, cu nervuri',
            1050: 'Șuruburi mutate pe noul scut al tobei finale', 1236: 'Țeavă scurtată la clema 49/285:32'}
