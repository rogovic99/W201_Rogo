"""Lămpile de număr 744 (stânga) și 745 (dreapta), claxoanele 426. Planșa EPC 82/225.

Fotografii Classic Mercedes Parts: 54169 și 25353 (lămpi Hella 124 820 02 56), 54100 (claxon Hella 003 542 75 20, 400 Hz).
Lampa: 100 × 21 mm, din raportul cu becul de 36 mm. Claxonul: 98 mm diametru, estimat; suportul, din raportul cu discul.
"""
from materials import *
from glass import *

ZINC, STEEL, BLACK, BULB, SCREW = 17, 21, 2, 92, 18
TILT = np.radians(8.6)
SPOT = np.array([2136., 757.6, 200.])                      # fața de jos a panoului spate, la mijlocul lămpii
U, V = np.array([0, 0, 1.]), np.array([np.cos(TILT), np.sin(TILT), 0])
M = np.c_[U, V, np.cross(U, V), SPOT]                      # local: lungime, lățime, spre portbagaj


def stadium(a, b, n=40):
    return bar((-(a-b)/2, 0), ((a-b)/2, 0), b/2, n=n)


def side(path, width, half):
    """Lamelă îndoită în planul lungime-înălțime."""
    return band(path, half, -width/2, width/2).transform([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]])


def plate_lamp():
    s = up(stadium(100, 21), -3.4, 0)+up(stadium(98.8, 19.8), -4.2, -3.4)+up(stadium(95, 16.4)-stadium(92.2, 13.6), 0, 3.2)
    s -= up(stadium(96.6, 17.6)-stadium(94.2, 15.2), -5, -3.5)      # șanțul dintre cele două buze
    s -= up(stadium(92.2, 13.6), -2.2, 0)
    for x in (-39.5, 39.5):
        s += pin((x, 0), -3, .6, 5.4)-pin((x, 0), -3, 1, 4.2)
        s -= pin((x, 0), -5, 1, 2)+pin((x, 0), -5, -3, 4.4)
        s += pin((x, 0), -3, -1.8, 4.6)-pin((x, 0), -5, 1, 2)
    metal, screws = [], []
    for k in (-1, 1):
        wall = side([(k*27.5, -2.4), (k*27.5, 12), (k*30.5, 21)], 8, .9)
        wall += side([(k*21.5, -2.4), (k*21.5, 5)], 8, .8)
        wall += hull([(k*x, y, z) for x, z in ((21.5, -2.4), (21.5, 4), (27.5, -2.4), (27.5, 8)) for y in (3.2, 4)])
        s += wall
        metal.append(side([(k*30.8, 19), (k*28.4, 11), (k*28, 3), (k*25.8, .6), (k*23.6, 1.2), (k*22.8, 5), (k*18.6, 9.5), (k*18.2, 13), (k*18.8, 17), (k*20.4, 18.6)], 6.4, .28))
        metal.append(side([(k*30.6, 18.6), (k*27.2, 23), (k*22.6, 27.4)], 6.3, .4)-pin((k*24.8, 0), 20, 30, .9))
        metal.append(cylinder((k*13, 0, 13), (k*16.6, 0, 13), 4.5, n=28)+cylinder((k*16.6, 0, 13), (k*18.2, 0, 13), 4.1, 1.6, 28))
        screws.append(screw((k*39.5, 0, -3.2), (0, 0, -1), 4.2, 1.7, 13, 1.7))
    u = np.linspace(-20.5, 20.5, 61)
    w = np.linspace(-5.8, 5.8, 57)
    a, b = np.meshgrid(u, w)
    cell = ((a+20.5)/8.2) % 1
    saw = ((b+5.8)/1.66+.18*(2*cell-1)**2) % 1
    h = -2.1+.25+1.1*saw
    prisms = surface(np.dstack([a, b, h])[:, ::-1], 30)
    marks = letters('124 820 02 56', np.array([[-1, 0, 0, 15], [0, 1, 0, -5.4], [0, 0, -1, -2.15]], float), 2.6, .22, .16)
    bulb = cylinder((-13.2, 0, 13), (13.2, 0, 13), 3.9, n=28)
    wire = cylinder((-12, 0, 13), (12, 0, 13), .12, n=6)
    t = lambda q: q.transform(M) if isinstance(q, Manifold) else (q[0]@M[:, :3].T+M[:, 3], q[1]@M[:, :3].T, q[2])
    return {ZINC: [t(union(metal)), t(wire)], CLEAR: [t(s), t(prisms), t(marks), t(bulb)], SCREW: [t(q) for q in screws]}


HORN = np.array([-2063., 450., 400.])                      # centrul feței, partea stângă
FRONT = [(5.5, .4), (5.5, 6.5), (6.6, 8.6), (5.6, 11), (3.2, 15), (1, 21), (0, 27), (.6, 32), (3, 35.5), (7, 36.8), (9.4, 38), (9.8, 41), (9.2, 44), (7.6, 45.4), (7.2, 47), (8, 48.6),
         (10, 49), (12.4, 48.4), (13.6, 46.4), (14.8, 45), (19, 44.2), (23, 42), (25.4, 37), (26.6, 28), (28, 24.6), (36, 22.6), (39.6, 20), (40.4, 15), (40.4, .4)]


def horn():
    s = turned(FRONT, HORN, (1, 0, 0), 72)
    x, y, z = HORN
    s += cylinder((x+3.6, y, z), (x+6, y, z), 4.6, n=24)
    c = shape([(0, -11), (0, 11), (62, 11), (62, -11)], 5)+disc((0, 0), 13)
    c += shape([(56, -12.5), (56, 12.5), (80, 12.5), (80, -12.5)], 2)
    c -= disc((69, 0), 5)
    arm = up(c, 0, 3).transform([[0, 0, 1, x+41], [.10, .995, 0, y], [-.995, .10, 0, z]])
    s += arm
    base = box((x+25, y-41, z-19), (x+30, y-31, z+19))+box((x+25, y-40, z-4), (x+39, y-33, z+4))
    s += base
    steel = nut((x+44, y, z), (x+50, y, z), 13)+cylinder((x+40, y, z), (x+54, y, z), 4, n=20)
    for q in (-14, 14):
        steel += cylinder((x+30, y-34.5, z+q), (x+32, y-34.5, z+q), 3.4, n=20)+box((x+29.4, y-41, z+q-3.2), (x+30.2, y-31, z+q+3.2))+box((x+29.4, y-41.8, z+q-3.2), (x+40, y-41, z+q+3.2))
    h = np.array([x+41+1.5, y+6.9, z-68.7])                # șurubul care prinde brațul de întăritură
    bolt_ = nut(h-[8, 0, 0], h-[2, 0, 0], 13)+cylinder(h-[2, 0, 0], h+[9, 0, 0], 4, n=20)
    return {BLACK: [s], ZINC: [steel, bolt_]}


def sliced(q, a, d):
    """Poligonul tăiat cu semiplanul a·x <= d; atributele se interpolează pe muchii."""
    s, r = q[:, :3]@a-d, []
    for k in range(len(q)):
        j = (k+1) % len(q)
        if s[k] <= 0:
            r.append(q[k])
        if (s[k] < 0) != (s[j] < 0) and s[k] != s[j]:
            r.append(q[k]+(q[j]-q[k])*s[k]/(s[k]-s[j]))
    return np.array(r) if len(r) > 2 else None


def cutout(atlas, p, planes):
    """Primitiva fără partea din interiorul prismei convexe date prin plane. Triunghiurile neatinse rămân la fel."""
    v, n, f, color, uv = atlas.data_of(p)
    data = np.hstack([x for x in (v, n, color, uv) if x is not None])
    far = np.any([(v[f]@a > d).all(1) for a, d in planes], 0)
    if far.all():
        return p
    rows, tris, m = [data], [f[far]], len(data)
    for t in f[~far]:
        rest = data[t]
        for a, d in planes:
            piece = sliced(rest, -a, -d)
            if piece is not None:
                rows.append(piece)
                tris.append([(m, m+k, m+k+1) for k in range(1, len(piece)-1)])
                m += len(piece)
            rest = sliced(rest, a, d)
            if rest is None:
                break
    w = np.vstack(rows)
    c = None if color is None else w[:, 6:10]
    u = None if uv is None else w[:, -2:]
    return atlas.primitive(p['material'], w[:, :3], w[:, 3:6]/np.maximum(np.linalg.norm(w[:, 3:6], axis=1), 1e-9)[:, None], np.vstack(tris), c, u)


def update(atlas):
    lamp, blow = plate_lamp(), horn()
    turn = lambda q: flip(q) if isinstance(q, Manifold) else (q[0]*[1, 1, -1], q[1]*[1, 1, -1], q[2][:, ::-1])
    put(atlas, 744, lamp)
    put(atlas, 745, {k: [turn(q) for q in v] for k, v in lamp.items()})
    put(atlas, 426, {k: [*v, *[turn(q) for q in v]] for k, v in blow.items()})
    wires = []
    for z in (200-22.6, 200+22.6):                         # firele lămpii, pe sub garnitură, până la cablajul 275
        k = 1 if z > 200 else -1
        wires.append(pipe([(2131.6, 784, z), (2131, 778, z+6*k), (2129, 768, z+9*k), (2112, 765.5, z+9*k), (2100, 771, z+5*k)], 1.2, 4, 8, 3))
    put(atlas, 275, {BLACKPL: [*wires, *map(flip, wires)]}, atlas.parts(275))
    node = atlas.g['meshes'][atlas.g['nodes'][874]['mesh']]   # decupajele lămpilor din panoul spate
    for j, p in enumerate(node['primitives']):
        for s in (1, -1):
            a = np.linspace(0, 2*np.pi, 20, endpoint=False)
            planes = [(np.cos(t)*U+np.sin(t)*V, abs(np.cos(t))*39.3+8.4) for t in a]
            planes = [((q*[1, 1, s]), float(q@SPOT+d)) for q, d in [(M[:, 2], 6), (-M[:, 2], 4), *planes]]
            if p['material'] in (11, 15):
                p = cutout(atlas, p, planes)
        node['primitives'][j] = p
