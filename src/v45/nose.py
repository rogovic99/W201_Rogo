"""Marginea din față: 95, 971, 972, 974, 1170.

Fotografiile proprietarului: placa de aluminiu a radiatorului se vede între traversă și carcasa ventilatorului, cu un profil de cauciuc
în față, cleme la capete și agrafe pe carcasă. Planșele EPC 50/015 (radiatorul 5, clemele 74, profilul 134) și 62/060 (traversa 8).
Cotele sunt estimate din fotografii și din spațiul dintre traversă și ventilator.
"""
from bay import *
from cooling import crest

TOP = dict(name='Tablă de aluminiu oxidată', pbrMetallicRoughness=dict(baseColorFactor=[.56, .52, .46, 1], metallicFactor=.25, roughnessFactor=.72))
REAR = -1989.                                              # muchia din spate a traversei, înaintea radiatorului
Y = 758.                                                   # fața de sus a plăcii radiatorului


def clipped(atlas, p, planes):
    """Primitiva tăiată cu semiplane (n, d), păstrând n·x <= d; normalele se interpolează pe muchii."""
    v, n, f, *_ = atlas.data_of(p)
    polys = [np.c_[v[t], n[t]] for t in f]
    for a, d in planes:
        out = []
        for q in polys:
            s = q[:, :3]@np.asarray(a, float)-d
            if (s <= 1e-6).all():
                out.append(q)
            elif (s < -1e-6).any():
                r = []
                for k in range(len(q)):
                    j = (k+1) % len(q)
                    if s[k] <= 0:
                        r.append(q[k])
                    if (s[k] < 0) != (s[j] < 0) and s[k] != s[j]:
                        r.append(q[k]+(q[j]-q[k])*s[k]/(s[k]-s[j]))
                if len(r) > 2:
                    out.append(np.array(r))
        polys = out
    if not polys:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    w = np.concatenate(polys)
    base = np.cumsum([0]+[len(q) for q in polys])
    g = np.array([(b, b+k, b+k+1) for b, q in zip(base, polys) for k in range(1, len(q)-1)])
    t = w[g][:, :, :3]
    g = g[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-4]
    m = w[:, 3:]/np.maximum(np.linalg.norm(w[:, 3:], axis=1), 1e-9)[:, None]
    return w[:, :3], m, g


def crossmember(atlas):
    """Traversa se oprește înaintea radiatorului, cu buză îndoită în jos; rămâne o limbă sub încuietoare."""
    parts = [p for p in atlas.parts(1170)]
    # Zona scoasă: x > REAR și |z| sub diagonala (REAR, 292) – (-1930, 342), fără limba de 72 mm de sub încuietoare.
    pieces = []
    paint = [p for p in parts if p['material'] == 15]
    slope = (-1930-REAR)/50.
    right = (np.array([1., 0, -slope]), REAR-292*slope)                            # x - slope·z <= REAR - 292·slope: dincolo de diagonală
    left = (np.array([1., 0, slope]), REAR-292*slope)
    neg = lambda q: (-q[0], -q[1])
    front = (np.array([1., 0, 0]), REAR)
    for p in paint:
        pieces += [clipped(atlas, p, [front]), clipped(atlas, p, [neg(front), right]), clipped(atlas, p, [neg(front), left])]
        pieces.append(clipped(atlas, p, [neg(front), (np.array([0, 0, 1.]), 36), (np.array([0, 0, -1.]), 36), (np.array([0, -1., 0]), -770)]))
    pieces = [q for q in pieces if len(q[2])]
    v = np.concatenate([q[0] for q in pieces])
    n = np.concatenate([q[1] for q in pieces])
    f = np.concatenate([q[2]+k for q, k in zip(pieces, np.cumsum([0]+[len(q[0]) for q in pieces]))])
    lip = []
    for s in (-1, 1):
        line = [(REAR, 36*s), (REAR, 292*s), (-1930, 342*s)]
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            lip.append(hull([(x+d, y, z) for x, z in ((x0, z0), (x1, z1)) for d in (-.6, .6) for y in (757, 775.5)]))
    plate = [box((-2027, 781.2, -212), (-1999, 782, -143))]
    lines = [box((-2024+4*k, 781.9, -207), (-2023.2+4*k, 782.2, -207+w)) for k, w in enumerate((58, 40, 52, 34, 58, 46))]
    return [atlas.primitive(15, v, n, f)]+[p for p in parts if p['material'] not in (15, 161)], {15: [union(lip)], BLACK: [union(plate)], LABEL_GREY: [union(lines)]}


LABEL_GREY = 183


def radiator():
    """Placa de sus cu margini îndoite, găuri ovale și cleme la capete."""
    cap = rbox((-1976, 737, -297), (-1931.5, Y, 297), 1.6)-box((-1974.6, 700, -300), (-1932.9, Y-1.4, 300))
    for z in (-196, -20, 178):
        cap -= hull([(x, y, z+dz) for y in (Y-4, Y+4) for a in np.linspace(0, 2*np.pi, 17)[:-1] for x, dz in [(-1954+5.5*np.cos(a), 3.6*np.sin(a))]])
    for s in (-1, 1):
        for x in (-1970, -1962, -1954, -1946, -1938):
            cap -= box((x-2.4, Y-3, 288*s-5), (x+2.4, Y+3, 288*s+5))
        cap -= box((-1936, Y-9, 120*s-13), (-1925, Y+3, 120*s+13))        # crestăturile agrafelor
    ends = []
    for s in (-1, 1):
        z0, z1 = sorted((297.5*s, 305*s))
        ends.append(rbox((-1967, 744.5, z0), (-1927, Y+4, z1), 1.6))
    dark = [rbox((-1972, 726, -296), (-1935, Y-4, 296), 2)]
    return {'top': [cap], GALV: ends, BLACK: dark}


def strip():
    """Profilul 134: cordon tubular pe muchia din față a radiatorului, ținut de două cleme."""
    t = np.linspace(0, 2*np.pi, 17)[:-1]
    ring = [(-1981.6+3.9*np.cos(a), Y+3.5+4.2*np.sin(a)) for a in t]
    cord = CrossSection([ring])
    if cord.area() < 1:
        cord = CrossSection([ring[::-1]])
    foot = CrossSection([[(-1982.6, Y-13), (-1977, Y-13), (-1977, Y+1), (-1982.6, Y+1)]])
    body = (cord+foot).extrude(556).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -278]], float))
    clips = []
    for z in (-238, 232):
        clips += [box((-1986.8, Y-10, z-11), (-1985.8, Y+8.8, z+11)), box((-1986.8, Y+7.9, z-11), (-1970, Y+8.8, z+11)), hull([(x, y, z+d) for d in (-11, 11) for x, y in ((-1971, Y+8.8), (-1970, Y+8.8), (-1966, Y+.4), (-1967, Y+.4))])]
    return {RUBBER: [body], SATIN: [union(clips)]}


def clamps():
    """Agrafele 74, de la placa radiatorului peste puntea carcasei."""
    out = []
    for z in (-120, 120):
        h = float(crest(z))
        for (a, b) in (((-1940, Y+.4), (-1931, Y+.4)), ((-1931, Y+.4), (-1927, h+5)), ((-1927, h+5), (-1906, h+4)), ((-1906, h+4), (-1901, h+.3))):
            d = np.array([b[0]-a[0], b[1]-a[1]])
            m = np.array([-d[1], d[0]])/np.linalg.norm(d)*1.3
            out.append(hull([(q[0]+k*m[0], q[1]+k*m[1], z+w) for q in (a, b) for k in (0, 1) for w in (-10, 10)]))
    return [union(out)]


def cable(atlas):
    """Cablul 95 trece pe traversă, nu deasupra radiatorului."""
    out = []
    for p in atlas.parts(95):
        v = atlas.data_of(p)[0].copy()
        t = 1-np.clip((v[:, 2]-240)/80, 0, 1)
        t = t*t*(3-2*t)*np.clip((-1900-v[:, 0])/40, 0, 1)
        v[:, 0] -= 17*t
        v[:, 1] += 5*t
        out.append(atlas.place(p, v))
    atlas.g['meshes'][atlas.g['nodes'][95]['mesh']]['primitives'] = out


def update(atlas):
    top = len(atlas.g['materials'])
    atlas.g['materials'].append(TOP)
    keep, group = crossmember(atlas)
    put(atlas, 1170, group, keep)
    put(atlas, 971, {top if m == 'top' else m: s for m, s in radiator().items()}, atlas.parts(971))
    put(atlas, 974, strip())
    put(atlas, 972, {SATIN: clamps()}, atlas.parts(972))
    cable(atlas)
    return {
        95: 'Capătul din față al cablului trece pe traversă',
        971: 'Placă de aluminiu deasupra, cu găuri și cleme la capete; miezul și bazinele sunt cele vechi',
        974: 'Cordon de cauciuc pe muchia din față a radiatorului, cu două cleme',
        1170: 'Se oprește înaintea radiatorului, cu buză îndoită; plăcuța a trecut pe partea dreaptă și nu are text',
    }
