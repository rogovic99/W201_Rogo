"""Ștergătorul cu un singur braț, în mm glTF. Forme după EPC 82/120 și fotografii 190 E 1991 și 190 D 1992.

Reper local al capacului: a = transversal (Z), b = în sus pe parbriz, c = perpendicular pe parbriz.
"""
import numpy as np
from manifold3d import Manifold
from solid import box, circle, cylinder, loft, merge, mesh, ray_depth, rounded, shade, sweep

TILT = np.radians(33.5)                          # panta medie a parbrizului V20 în zona ștearsă
U = np.array([np.cos(TILT), np.sin(TILT), 0])
N = np.array([-np.sin(TILT), np.cos(TILT), 0])
S = np.array([0, 0, 1.])
C = np.array([-992, 912, -40.])
FRAME = np.c_[S, U, N, C]
A, B, B0 = 54, 44, 7                             # jumătăți de lățime și adâncime ale capacului, centrul pe b
BLADE = np.array([[-966, 55.], [-838, 655]])      # capetele lamelei: X, Z
HOLE = 9                                         # rost în jurul capacului


def local(p):
    return (np.asarray(p, float)-C) @ np.c_[S, U, N]


def world(p):
    return np.asarray(p, float) @ np.c_[S, U, N].T + C


def put(solid):
    return solid.transform(FRAME.tolist())


def outline(extra=0, n=72):
    """Contur superelipsă, mai plin decât un oval."""
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    return np.c_[(A+extra)*np.sign(c)*abs(c)**(2/2.7), B0+(B+extra)*np.sign(s)*abs(s)**(2/2.7)]


def inside(p, extra=0):
    q = local(p)
    return (abs(q[:, 0]/(A+extra))**2.7+abs((q[:, 1]-B0)/(B+extra))**2.7)**(1/2.7)


def dome():
    """Capacul 53: partea din față rămâne sub buza capotei, iar creasta urcă în fața parbrizului."""
    rim, mid, rings = outline(), np.array([0, B0]), []
    top = lambda b: 26+16*np.exp(-((b-24)/22)**2)
    for c in (3, 4.2, 10):
        xy = mid+(rim-mid)*(.985 if c == 3 else 1)
        rings.append(np.c_[xy, np.full(len(xy), c)])
    for r in np.r_[np.linspace(1, .9, 6)[1:], np.linspace(.9, .04, 14)[1:]]:
        xy = mid+(rim-mid)*r
        rings.append(np.c_[xy, 10+(top(xy[:, 1])-10)*(1-r**4)**(1/2.2)])
    return loft(rings)


def arm_line(glass):
    """Direcția brațului: de la ax la mijlocul lamelei. Întoarce originea, direcția și lungimea în planul (a, b)."""
    mid = local(contact(glass, [.5]))[0]
    d = mid[:2]-[0, B0]
    return d/np.linalg.norm(d), np.linalg.norm(d), mid[2]


def contact(glass, t):
    """Linia de contact: dreaptă văzută perpendicular pe geam, urmărind curbura lui."""
    out = []
    ends = [np.array([x, ray_depth(glass, 1, x, z, 1), z]) for x, z in BLADE]
    for k in t:
        p = ends[0]+(ends[1]-ends[0])*k
        h = 0
        for _ in range(12):
            q = p+N*h
            h += (ray_depth(glass, 1, q[0], q[2], 1)-q[1])*N[1]
        out.append(p+N*h)
    return np.array(out)


def hub():
    """834: capac cu gât, guler de cauciuc 56, ax și lagăr."""
    body = put(dome())
    collar = []
    for c, e0 in ((2.2, 8), (3.2, 8.6), (8, 7.6), (9, 6)):
        collar.append(np.c_[outline(e0), np.full(72, c)])
    ring = loft(collar)-loft([np.c_[outline(.5), np.full(72, c)] for c in (-5, 20)])
    axis = put(cylinder([0, -6, -36], [0, -6, 4], 8))
    sleeve = put(cylinder([0, -6, -26], [0, -6, -5], 13)-cylinder([0, -6, -40], [0, -6, 5], 8.2))
    return body, put(ring), axis, sleeve


def along(d, t, w, c):
    """Punct local pe braț: t în lung, w lateral."""
    return [d[0]*t-d[1]*w, B0+d[1]*t+d[0]*w, c]


def tube_of(d, rows, r=3, n=6):
    """Corp cu secțiuni dreptunghiulare rotunjite: t, lățime, c jos, c sus."""
    rings = []
    for t, width, lo, hi in rows:
        q = rounded(width, hi-lo, min(r, .46*(hi-lo), .46*width), n)
        rings.append([along(d, t, w, (lo+hi)/2+c) for w, c in q])
    return loft(rings)


def arm(glass):
    d, length, floor = arm_line(glass)
    end = floor+29.5                             # tija trece peste călărețul lamelei
    line = lambda t: 27+(end-27)*np.clip((t-100)/(length-100), 0, 1.1)
    neck = tube_of(d, [(30, 30, 17, 33), (60, 30, 16.5, 35), (104, 27, 17.5, 34)], 4)
    cover = tube_of(d, [(50, 37, 14.6, 37.5), (54, 38.5, 14.2, 38.8), (122, 35, 15, 38.2), (131, 33.5, 15.4, 37.2)], 7)
    cover -= tube_of(d, [(40, 33.5, 5, 36), (126, 31, 5, 35.4), (140, 30.5, 5, 35)], 5)
    joint = cylinder(along(d, 96, -15.2, 26), along(d, 96, 15.2, 26), 4, n=32)
    # 89: ramă care cuprinde articulația, corp nituit care se îngustează, apoi tijă plată cu cârlig.
    rows = [(88, 30, 18, 34)]
    for t, width, h in ((132, 33, 19), (140, 33.5, 20), (170, 30, 18.5), (230, 23, 14.5), (290, 16, 10.5), (306, 14.5, 9), (312, 13, 7.5)):
        rows.append((t, width, line(t)-h*.45, line(t)+h*.55))
    body = tube_of(d, rows, 5)
    for t in (236, 252):                         # nituri peste tijă
        body += cylinder(along(d, t, 0, line(t)+4), along(d, t, 0, line(t)+9.2), 3, n=24)
    path = [along(d, t, 0, line(t)) for t in np.linspace(298, length+3, 14)]
    r = 6.6
    for k in np.radians(np.linspace(20, 180, 12)):
        path.append(along(d, length+3+r*np.sin(k), 0, line(length+3)-r+r*np.cos(k)))
    path.append(along(d, length-11, 0, line(length)-2*r))
    rod = sweep(np.array(path), rounded(9, 3, 1, 4), up=(0, 0, 1))
    screw = cylinder(along(d, 74, 0, 34), along(d, 74, 0, 35.2), 6, n=32)
    return dict(neck=put(neck), cover=put(cover), joint=put(joint), body=put(body), rod=put(rod), screw=put(screw),
                pin=np.array(along(d, length, 0, line(length+3)-r)), lateral=np.array([-d[1], d[0], 0]))


def blade(glass, pin):
    """95/98: lamă de cauciuc, șine de oțel și punte cu fante. Înălțimile se măsoară de la geam."""
    t = np.linspace(0, 1, 121)
    p = contact(glass, t)
    tangent = np.gradient(p, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    up = N-tangent*(tangent@N)[:, None]
    up /= np.linalg.norm(up, axis=1)[:, None]
    side = np.cross(tangent, up)
    total = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()

    def strip(s0, s1, section, count=60):
        rings = []
        for s in np.linspace(s0, s1, count):
            k = s/total
            q, g, w = ([np.interp(k, t, m[:, j]) for j in range(3)] for m in (p, up, side))
            rings.append([np.add(q, np.multiply(w, x)+np.multiply(g, y)) for x, y in section(s)])
        return loft(rings)

    lip = [(-.45, .25), (.45, .25), (.9, 3.2), (.8, 4.4), (3.3, 5), (3.3, 6.4), (1.1, 7), (1.1, 7.6), (3.2, 8), (3.2, 9.8),
           (-3.2, 9.8), (-3.2, 8), (-1.1, 7.6), (-1.1, 7), (-3.3, 6.4), (-3.3, 5), (-.8, 4.4), (-.9, 3.2)]
    rubber = strip(0, total, lambda s: lip, 121)
    rails = [strip(2, total-2, lambda s, x=x: np.add(rounded(1.1, .9, .3, 3), [x, 7.3]), 80) for x in (-1.9, 1.9)]

    def bow(s0, s1, lo, rise, width, slots):
        """Punte arcuită în formă de U, cu gheare la capete."""
        mid, half = (s0+s1)/2, (s1-s0)/2
        h = lambda s: lo+rise*(1-((s-mid)/half)**2)
        w = lambda s: width*(.78+.22*(1-abs((s-mid)/half)))
        out = strip(s0, s1, lambda s: np.add(rounded(w(s), 4.6, 1.3, 4), [0, h(s)+2.3]), 50)
        out -= strip(s0-2, s1+2, lambda s: np.add(rounded(w(s)-2.2, 5, .6, 3), [0, h(s)+.9]), 50)
        for a, b in slots:
            out -= strip(a, b, lambda s: np.add(rounded(w(s)*.46, 9, .5, 3), [0, h(s)+5]), 8)
        return out

    def claw(s):
        """Gheară care strânge capul cauciucului."""
        outer = strip(s-4.5, s+4.5, lambda _: np.add(rounded(9.4, 6.2, 1.2, 4), [0, 9.7]), 4)
        return outer-strip(s-6, s+6, lambda _: np.add(rounded(7, 4.4, .4, 3), [0, 8.4]), 4)-strip(
            s-6, s+6, lambda _: np.add(rounded(3, 6, .3, 3), [0, 5.8]), 4)

    mid = total/2
    parts = []
    for c in (total*.2, total*.8):               # două punți secundare
        parts.append(bow(c-112, c+112, 10.4, 3.2, 9, [(c-80, c-52), (c-44, c-16), (c+16, c+44), (c+52, c+80)]))
        parts += [claw(c-108), claw(c+108)]
    slots = [(mid+k*34-13, mid+k*34+13) for k in (-4, -3, -2, -1, 1, 2, 3, 4)]
    parts.append(bow(mid-190, mid+190, 14.2, 4, 11, slots))
    bridge = parts[0]
    for q in parts[1:]:
        bridge += q
    # Știftul și călărețul din mijloc, sub cârligul tijei.
    base = np.array([np.interp(.5, t, p[:, j]) for j in range(3)])
    axis = world(pin)
    g, w, e = (np.array([np.interp(.5, t, m[:, j]) for j in range(3)]) for m in (up, side, tangent))
    rider = Manifold()
    for x in (-5.6, 5.6):
        foot = [base+w*(x+i)+g*j+e*k for i in (-.7, .7) for j in (17.5, 21.5) for k in (-12, 12)]
        head = [axis+w*(x+i)+g*j+e*k for i in (-.7, .7) for j in (-3, 4) for k in (-5, 5)]
        rider += Manifold.hull_points(np.array(foot+head, 'f4'))
    steel = cylinder(axis-w*6.8, axis+w*6.8, 2.5, n=24)
    return rubber, rails, bridge+rider, steel


def drive():
    """Motor, placă și pârghii, coborâte în spațiul dintre izolație și capacul de aer."""
    loc = lambda a, b, c: [a, b, c]
    plate = Manifold()
    nodes = [(0, -6, 24), (70, -30, 13), (215, -62, 24)]
    for (a0, b0, r0), (a1, b1, r1) in zip(nodes, nodes[1:]):
        pts = [(a+r*np.cos(k), b+r*np.sin(k), c) for a, b, r in ((a0, b0, r0*.62), (a1, b1, r1*.62))
               for k in np.linspace(0, 2*np.pi, 28, endpoint=False) for c in (-24.5, -22)]
        plate += Manifold.hull_points(np.array(pts, 'f4'))
    for a, b, r in nodes:
        plate += cylinder(loc(a, b, -24.5), loc(a, b, -22), r*.9)
    plate -= cylinder(loc(0, -6, -40), loc(0, -6, 0), 13.2)
    pads = [cylinder(loc(a, b, -31), loc(a, b, -18), 7, n=24)-cylinder(loc(a, b, -40), loc(a, b, 0), 3.2, n=20)
            for a, b in ((70, -30),)]
    gear = cylinder(loc(215, -62, -48), loc(215, -62, -25), 21)+cylinder(loc(215, -62, -52), loc(215, -62, -47), 17)
    center = world(loc(215, -62, -42))
    motor = cylinder(center+[0, 6, 16], center+[0, 6, 140], 24)+cylinder(center+[0, 6, 138], center+[0, 6, 146], 17)
    lever = lambda p, q, c: Manifold.hull_points(np.array(
        [(x+7*np.cos(k), y+7*np.sin(k), z) for x, y in (p, q) for k in np.linspace(0, 2*np.pi, 24, endpoint=False) for z in (c, c+3)], 'f4'))
    links = lever((0, -6), (-8, -40), -36)+lever((-8, -40), (193, -84), -32.6)+lever((193, -84), (215, -62), -29.2)
    return put(plate), put(pads[0]), put(gear), motor, put(links)


def punch(a, p, limit):
    """Decupaj în jurul capacului. Împarte triunghiurile din zonă și așază marginea pe contur."""
    v, n, f, color, uv = a.data_of(p)
    value = lambda q: np.where((local(q)[:, 2] > -60) & (local(q)[:, 2] < 60), inside(q, limit), 9)
    if value(v[f].reshape(-1, 3)).min() > 1 and value(v[f].mean(1)).min() > 1.6:
        return p
    if 'TEXCOORD_1' in p['attributes']:          # două fâșii de 2 mm de la baza geamului, acoperite de ornament
        return a.keep(p, value(v[f].mean(1)) > 1.6)
    data = np.hstack([x for x in (v, n, color, uv) if x is not None])
    for _ in range(9):
        q = data[f][:, :, :3]
        size = np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1)
        near = np.min([value(q[:, k]) for k in range(3)]+[value(q.mean(1))], 0) < 1+size/50
        split = near & (size > 2.5)
        if not split.any():
            break
        g, k = f[split], len(data)
        mids = [(data[g[:, i]]+data[g[:, (i+1) % 3]])/2 for i in range(3)]
        data = np.vstack([data, *mids])
        ab, bc, ca = (np.arange(len(g))+k+i*len(g) for i in range(3))
        f = np.vstack([f[~split], np.c_[g[:, 0], ab, ca], np.c_[ab, g[:, 1], bc], np.c_[ca, bc, g[:, 2]], np.c_[ab, bc, ca]])
    inner = value(data[:, :3]) < 1
    f = f[~inner[f].all(1)]
    move = np.intersect1d(np.unique(f), np.flatnonzero(inner))
    q = local(data[move, :3])
    s = value(data[move, :3])[:, None]
    q[:, :2] = [0, B0]+(q[:, :2]-[0, B0])/np.maximum(s, 1e-6)
    data[move, :3] = world(q)
    cut = np.split(data, np.cumsum([3, 3]+([color.shape[1]] if color is not None else []))[:], axis=1)
    normal = cut[1]/np.maximum(np.linalg.norm(cut[1], axis=1), 1e-9)[:, None]
    return a.primitive(p['material'], cut[0], normal, f, cut[2] if color is not None else None, cut[-1] if uv is not None else None)


def nozzles(hood):
    """Duzele 86/015:104 pe capotă, la 61 mm de margine și ±169 mm, cote citite din desenul cotat."""
    caps, stems = [], []
    for side in (-1, 1):
        z = side*169
        x0 = -1079
        y = lambda x: ray_depth(hood, 1, x, z, 1)
        slope = (y(x0+9)-y(x0-9))/18
        e = np.array([1, slope, 0])/np.hypot(1, slope)
        g = np.array([-e[1], e[0], 0])
        o = np.array([x0, y(x0), z])
        rings = []
        for s, w, h in ((-11, 6, 1.2), (-9.5, 8.5, 2.6), (-2, 11, 5.6), (6, 12, 7.4), (10, 11.5, 7.2), (11, 10, 6)):
            q = rounded(w, h+.6, min(2, .4*h+.2), 5)
            rings.append([o+e*s+np.array([0, 0, 1])*i+g*(j+h/2-.1) for i, j in q])
        cap = loft(rings)
        for k in (-2.6, 2.6):
            cap -= cylinder(o+e*7+g*4.4+[0, 0, k], o+e*14+g*5.2+[0, 0, k], .9, n=16)
        caps.append(cap)
        stems.append(cylinder(o-g*10, o+g*1, 3.4, n=24)+cylinder(o-g*8.5, o-g*8.5-[0, 0, side*14], 2.6, n=20))
    return caps, stems


def update(a):
    m = {x['name']: k for k, x in reversed(list(enumerate(a.g['materials'])))}
    tris = lambda i: np.concatenate([(lambda d: d[0][d[2]])(a.data_of(p)) for p in a.parts(i)])
    glass, hood = tris(912), tris(348)
    prim = lambda name, *solids: a.primitive(m[name], *merge(*[mesh(s) for s in solids]))
    node = lambda i, *parts: a.parts(i).__setitem__(slice(None), parts)
    body, collar, axis, sleeve = hub()
    bar = arm(glass)
    rubber, rails, bridge, pin = blade(glass, bar['pin'])
    plate, pad, gear, motor, links = drive()
    conn = [a.move(p, np.eye(3), [-100, 86, -48]) for p in a.parts(832)]
    node(1226, prim('Cauciuc', rubber), prim('Negru mat ștergător', bridge), prim('Oțel', *rails, pin))
    node(1227, prim('Negru mat ștergător', bar['body'], bar['rod']), prim('Oțel', bar['joint']))
    node(1228, prim('Plastic negru satinat', bar['cover']), prim('Oțel', bar['screw']))
    node(834, prim('Plastic negru satinat', body, bar['neck']), prim('Cauciuc', collar), prim('Oțel', axis), prim('Aluminiu turnat', sleeve))
    node(830, prim('Oțel', plate), prim('Cauciuc', pad))
    node(831, prim('Oțel vopsit negru', motor), prim('Aluminiu turnat', gear))
    node(832, *conn)
    node(833, prim('Oțel', links))
    caps, stems = nozzles(hood)
    node(1011, prim('Plastic negru', *caps, *stems))
    for i in (342, 914):
        for k, p in enumerate(a.parts(i)):
            a.parts(i)[k] = punch(a, p, HOLE)
    return {1226: 'Lamă cu buză, două șine și punte cu fante, pe curbura parbrizului',
            1227: 'Braț nituit cu articulație, tijă plată și cârlig',
            1228: 'Capac peste articulație și șurub de fixare',
            834: 'Capac excentric cu gât, guler de cauciuc, ax și lagăr',
            830: 'Placă de montaj în spațiul de sub capacul de aer', 831: 'Motor cu reductor, mutat în fața bordului',
            832: 'Conector și cablu la noua poziție a motorului', 833: 'Pârghii între reductor și ax',
            1011: 'Duze pe capotă, cu racorduri', 342: 'Decupaj pentru capacul ștergătorului',
            914: 'Ornament inferior întrerupt în dreptul ștergătorului'}
