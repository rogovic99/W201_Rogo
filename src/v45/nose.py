"""Marginea din față: 95, 971, 972, 974, 1170.

Fotografiile proprietarului: placa de aluminiu a radiatorului se vede între traversă și carcasa ventilatorului, cu un profil de cauciuc
în față, cleme la capete și agrafe pe carcasă. Planșele EPC 50/015 (radiatorul 5, clemele 74, profilul 134) și 62/060 (traversa 8).
Cotele sunt estimate din fotografii și din spațiul dintre traversă și ventilator.
"""
from bay import *
from cooling import crest

TOP = dict(name='Tablă de aluminiu oxidată', pbrMetallicRoughness=dict(baseColorFactor=[.56, .52, .46, 1], metallicFactor=.25, roughnessFactor=.72))
REAR = -1989.                                              # muchia din spate a traversei, înaintea radiatorului
Y = 708.                                                   # fața de sus a plăcii radiatorului: 702-706 triangulat în cinci puncte
SEAL = 752.                                                # cordonul 974 stă sus, pe muchia traversei
WIDE = 1.075                                               # capetele radiatorului sunt la circa z 330-345, nu 305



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


EDGE = 286.                                                # dincolo de |z| = EDGE traversa continuă cu panoul lat de peste faruri


def trimmed(atlas, p):
    """Primitiva tăiată la |z| <= EDGE, plus ce are sub y 735 (stâlpii)."""
    return clipped(atlas, p, [(np.array([0, 0, 1.]), EDGE), (np.array([0, 0, -1.]), EDGE)])


def wing(side):
    """Panoul de peste far: prag lângă radiator, bușon galben, gaură pătrată, locaș rotund cu tampon și margini îndoite."""
    rear = ([284, 330, 344, 356, 366, 380, 435, 500, 560, 620, 684], [-1990, -1990, -1987, -1974, -1960, -1954, -1935, -1914, -1893, -1874, -1857])
    front = ([284, 298, 345, 375, 412, 491, 578, 639, 684], [-2020, -2011, -2011, -2010, -2004, -1992, -1974, -1962, -1951])
    crown = ([284, 292, 318, 345, 400, 520, 684], [782.6, 781, 762, 756, 754, 752, 748])
    c, rings = np.array([-1974., 411.]), []
    for z in np.r_[np.arange(284, 372, 2.), np.arange(372, 446, 1.5), np.arange(446, 684.1, 6)]:
        x0, x1, y = (np.interp(z, *k) for k in (front, rear, crown))
        t = np.linspace(0, 1, 40)
        x = x0+(x1-x0)*t
        h = y-np.interp(t, [0, .25, 1], [np.interp(z, [284, 330, 684], [2, 3.5, 3]), 1.6, 0])
        r = np.hypot(x-c[0], z-c[1])
        h -= 11*(1-ease((r-15)/11))
        lip = [(x0-.2, h[0]-3), (x0, h[0]-1)], [(x1, h[-1]-1.5), (x1+.2, h[-1]-8)]
        top = np.array([*lip[0], *zip(x, h), *lip[1]])
        d = np.gradient(top, axis=0)
        n = np.c_[-d[:, 1], d[:, 0]]/np.linalg.norm(d, axis=1)[:, None]
        sec = np.vstack([top, (top-n*1.3)[::-1]])
        rings.append(np.c_[sec, np.full(len(sec), z)])
    sheet = loft(rings)
    sheet -= cylinder((-1999, 700, 326), (-1999, 800, 326), 8, n=32)+box((-2007, 700, 341), (-1997, 800, 351))
    sheet += rbox((-2006, 726, 328), (-1994, 754, 340), 1)                      # legătura cu stâlpul farului
    y = np.interp(326, *crown)-3
    grommet = turned([(-7, 5), (-7, 9), (-1.5, 9), (-1.5, 13), (.5, 13), (2.5, 11.5), (2.5, 9.5), (-3, 6.5), (-3, 5)], (-1999, y, 326), (0, 1, 0), 40)
    screw = turned([(-3, 3), (0, 3), (0, 6.5), (1.8, 6), (2.4, 4), (2.4, .5)], (-1974, 750.6, 447), (0, 1, 0), 28)
    y = 740.4
    pad = turned([(0, 13.5), (2.5, 13.5), (3.5, 12), (3.5, 9), (2, 8.4), (2, 6), (6, 5.4), (6.6, 4), (6.6, .5)], (c[0], y, c[1]), (0, 1, 0), 40)
    pad -= union([box((c[0]-20, y+1.6, c[1]-1), (c[0]+20, y+12, c[1]+1)).rotate([0, 0, 0])])
    out = [sheet, grommet+screw, pad]
    return out if side > 0 else [m.mirror([0, 0, 1]) for m in out]


def lamp_back(atlas, side):
    """Spatele farului, planșa 82/180: arcul de sârmă 50 al capacului 26, nervurile de sub el și cele două reglaje negre."""
    turn = lambda m: m if side > 0 else m.mirror([0, 0, 1])
    y = 741.
    wire = pipe([(-1953, 729, 353), (-1953, y, 353.5), (-1942, y, 355.5), (-1937, y, 370), (-1933, y, 380), (-1925, y, 382.5), (-1922.5, y, 392), (-1928, y, 398), (-1925, y, 411), (-1919.5, y, 424)], 1.1, 4, 10, 2)
    ribs = hull([(x, h, z) for x, h in ((-1955, 727), (-1955, 738), (-1938, 739.5), (-1926, 727)) for z in (369, 371.4)])
    ribs += hull([(x, h, z) for x, h in ((-1944, 727), (-1942, 737), (-1926, 739.5), (-1916, 727)) for z in (410, 412.4)])
    ribs += hull([(x, h, z) for x, z in ((-1955, 350), (-1953, 350), (-1955, 371), (-1953, 371)) for h in (727, 736)])
    ribs += hull([(x, h, z) for x, z in ((-1941, 371), (-1928, 371), (-1936, 411), (-1922, 411)) for h in (727, 731.5)])
    square = rbox((-1948, 727, 383), (-1937, 738, 393), 1.5)-box((-1945.6, 729, 385.4), (-1939.4, 745, 390.6))
    knobs, feet = [], []
    for x, z in ((-1923, 433), (-1910.5, 474)):
        feet.append(box((x-4, 726, z-5), (x+4, 737, z+5)))
        knobs.append(rbox((x-6.5, 736, z-8), (x+6.5, 749, z+8), 1.6)-box((x-7, 747.6, z-1), (x+7, 750, z+1)))
    for i, groups in ((637, {89: [union([ribs, square, *feet])]}), (643, {17: [wire]}), (645, {BLACK: knobs})):
        i = i if side > 0 else i-16
        put(atlas, i, {m: [turn(q) for q in g] for m, g in groups.items()}, atlas.parts(i))


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def frame(atlas):
    """1101 și 1171: rămân mijlocul și stâlpii; arcul din spatele farurilor nu există pe mașină, în locul lui este panoul lat."""
    panel, *rest = atlas.parts(1101)
    v, n, f = trimmed(atlas, panel)
    wings = [wing(s) for s in (-1, 1)]
    put(atlas, 1101, {15: [w[0] for w in wings], 211: [w[1] for w in wings], BLACK: [w[2] for w in wings]}, [atlas.primitive(15, v, n, f), *rest])
    p = atlas.parts(1171)[0]
    v, _, f, *_ = atlas.data_of(p)
    c = v[f].mean(1)
    atlas.g['meshes'][atlas.g['nodes'][1171]['mesh']]['primitives'] = [atlas.keep(p, (c[:, 1] < 742.5) & ((abs(c[:, 2]) < 350) | (abs(c[:, 2]) > 645)))]


def crossmember(atlas):
    """Traversa se oprește înaintea radiatorului, cu buză îndoită în jos; rămâne o limbă sub încuietoare."""
    parts = [p for p in atlas.parts(1170)]
    pieces = []
    paint = [p for p in parts if p['material'] == 15]
    front = (np.array([1., 0, 0]), REAR)
    ends = [(np.array([0, 0, 1.]), EDGE), (np.array([0, 0, -1.]), EDGE)]
    for p in paint:
        pieces.append(clipped(atlas, p, [front, *ends]))
        pieces.append(clipped(atlas, p, [(-front[0], -REAR), (np.array([0, 0, 1.]), 36), (np.array([0, 0, -1.]), 36), (np.array([0, -1., 0]), -770)]))
    pieces = [q for q in pieces if len(q[2])]
    v = np.concatenate([q[0] for q in pieces])
    n = np.concatenate([q[1] for q in pieces])
    f = np.concatenate([q[2]+k for q, k in zip(pieces, np.cumsum([0]+[len(q[0]) for q in pieces]))])
    lip = [hull([(REAR+d, y, z*s) for z in (36, EDGE) for d in (-.6, .6) for y in (757, 775.5)]) for s in (-1, 1)]
    plate = [box((-2027, 781.2, -212), (-1999, 782, -143))]
    lines = [box((-2024+4*k, 781.9, -207), (-2023.2+4*k, 782.2, -207+w)) for k, w in enumerate((58, 40, 52, 34, 58, 46))]
    return [atlas.primitive(15, v, n, f)]+[p for p in parts if p['material'] not in (15, 161)], {15: [union(lip)], BLACK: [union(plate)], LABEL_GREY: [union(lines)]}


LABEL_GREY = 183


def radiator():
    """Placa de sus cu margini îndoite, găuri ovale și cleme la capete."""
    cap = rbox((-1976, Y-21, -319), (-1931.5, Y, 319), 1.6)-box((-1974.6, Y-60, -322), (-1932.9, Y-1.4, 322))
    for z in (-217, 178):
        cap -= hull([(x, y, z+dz) for y in (Y-4, Y+4) for a in np.linspace(0, 2*np.pi, 17)[:-1] for x, dz in [(-1954+5.5*np.cos(a), 3.6*np.sin(a))]])
    for s in (-1, 1):
        for x in (-1970, -1962, -1954, -1946, -1938):
            cap -= box((x-2.4, Y-3, 309*s-5), (x+2.4, Y+3, 309*s+5))
    for z in CLAMPS:                                                    # crestăturile agrafelor
        cap -= box((-1936, Y-9, z-13), (-1925, Y+3, z+13))
    for z in (-248, -150, -40, 114, 263):                               # fante înguste pe muchia din spate
        cap -= box((-1941, Y-3, z-1.5), (-1925, Y+3, z+1.5))
    ends = []
    for s in (-1, 1):
        z0, z1 = sorted((319.5*s, 328*s))
        ends.append(rbox((-1978, Y-14, z0), (-1925, Y+5, z1), 1.6))
    dark = [rbox((-1972, Y-32, -318), (-1935, Y-4, 318), 2)]
    return {'top': [cap], GALV: ends, BLACK: dark}


def strip():
    """Profilul 134: cordon tubular pe muchia din față a radiatorului, ținut de două cleme."""
    t = np.linspace(0, 2*np.pi, 17)[:-1]
    ring = [(-1981.6+3.9*np.cos(a), SEAL+3.5+4.2*np.sin(a)) for a in t]
    cord = CrossSection([ring])
    if cord.area() < 1:
        cord = CrossSection([ring[::-1]])
    foot = CrossSection([[(-1982.6, SEAL-44), (-1977, SEAL-44), (-1977, SEAL+1), (-1982.6, SEAL+1)]])
    body = (cord+foot).extrude(556).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -278]], float))
    clips = []
    for z in (-205, 167):
        clips += [box((-1986.8, SEAL-10, z-11), (-1985.8, SEAL+8.8, z+11)), box((-1986.8, SEAL+7.9, z-11), (-1970, SEAL+8.8, z+11)), hull([(x, y, z+d) for d in (-11, 11) for x, y in ((-1971, SEAL+8.8), (-1970, SEAL+8.8), (-1966, SEAL-12), (-1967, SEAL-12))])]
    return {RUBBER: [body], SATIN: [union(clips)]}


CLAMPS = (-150, 205)


def clamps():
    """Agrafele 74, de la placa radiatorului peste puntea carcasei."""
    out = []
    for z in CLAMPS:
        h = float(crest(z)) if z < 60 else 704.
        for (a, b) in (((-1940, Y+.4), (-1931, Y+.4)), ((-1931, Y+.4), (-1927, h+5)), ((-1927, h+5), (-1906, h+4)), ((-1906, h+4), (-1901, h+.3))):
            d = np.array([b[0]-a[0], b[1]-a[1]])
            m = np.array([-d[1], d[0]])/np.linalg.norm(d)*1.3
            out.append(hull([(q[0]+k*m[0], q[1]+k*m[1], z+w) for q in (a, b) for k in (0, 1) for w in (-10, 10)]))
    return [union(out)]


def cable(atlas):
    """Cablul 95 trece pe traversă, coboară lângă capătul radiatorului și merge pe sub marginea panoului, deasupra farului, la aripă."""
    old, out = atlas.parts(95), []
    for p in old:
        v, _, f, *_ = atlas.data_of(p)
        c = v[f]
        gone = (c[:, :, 2].max(1) > 236) & (c[:, :, 0].min(1) < -1762)
        q = atlas.keep(p, ~gone)
        v = atlas.data_of(q)[0].copy()
        v[:, 1] += 5*ease((40-abs(v[:, 2]-200))/60)*(v[:, 0] < -1900)*0
        out.append(q)
    new = pipe(CABLE_PATH, 3, 24, 12, 4)
    put(atlas, 95, {old[0]['material']: [new]}, out)


CABLE_PATH = [(-1994, 787, 225), (-1994, 786.5, 262), (-1983, 788.5, 290), (-1960, 779, 324), (-1936, 757, 364), (-1911, 751, 420), (-1895, 753, 480), (-1882, 752, 540), (-1864, 744, 590), (-1830, 740, 616), (-1790, 739, 621.5), (-1745, 743, 622)]


def core(atlas, i=971):
    """Miezul și bazinele vechi, aduse la înălțimea și lățimea din fotografii."""
    out = []
    for p in atlas.parts(i):
        v = atlas.data_of(p)[0].copy()
        v[:, 1] = 286+(v[:, 1]-286)*(Y-26-286)/(744-286)
        v[:, 2] *= WIDE*.94
        out.append(atlas.place(p, v))
    return out


NECK = np.array([[-1952., 640, 346], [-1949, 664, 356], [-1936, 690, 366], [-1925, 706, 371]])      # gâtul bazinului, spre furtunul de sus


def neck(atlas):
    """1358: gâtul de sus pornește din capătul bazinului și urcă oblic; restul este neschimbat."""
    keep = []
    for p in atlas.parts(1358):
        v, _, f, *_ = atlas.data_of(p)
        k = v[f].mean(1)[:, 1] < 600
        if k.any():
            keep.append(atlas.keep(p, k))
    d = NECK[-1]-NECK[-2]
    d /= np.linalg.norm(d)
    tube = pipe(NECK, 16, 20, 32, 5)
    root = hull([(x, y, z) for x in (-1978, -1932) for y, z in ((600, 330), (672, 330), (655, 366), (600, 358))])
    fin = hull([(x, y, z) for x in (-1986, -1984) for y, z in ((676, 326), (704, 326), (704, 344), (668, 374))])
    return keep, {185: [union([root, tube, fin])], RUBBER: []}


def update(atlas):
    top = len(atlas.g['materials'])
    atlas.g['materials'].append(TOP)
    keep, group = crossmember(atlas)
    put(atlas, 1170, group, keep)
    put(atlas, 971, {top if m == 'top' else m: s for m, s in radiator().items()}, core(atlas))
    atlas.g['meshes'][atlas.g['nodes'][1357]['mesh']]['primitives'] = core(atlas, 1357)
    keep, group = neck(atlas)
    put(atlas, 1358, {m: g for m, g in group.items() if g}, keep)
    put(atlas, 974, strip())
    put(atlas, 972, {SATIN: clamps()}, atlas.parts(972))
    cable(atlas)
    frame(atlas)
    for side in (-1, 1):
        lamp_back(atlas, side)
    return {
        **{i: 'Nervurile și suporții de pe spatele carcasei, lângă panou; restul este neschimbat' for i in (621, 637)},
        **{i: 'Arcul de sârmă al capacului, ca în planșa 82/180; restul este neschimbat' for i in (627, 643)},
        **{i: 'Două reglaje negre lângă marginea panoului; restul este neschimbat' for i in (629, 645)},
        95: 'Cablul trece pe traversă și pe sub marginea panoului de peste far',
        1101: 'Panou lat peste faruri, cu prag, bușon galben, gaură pătrată și locaș rotund cu tampon',
        1171: 'Au rămas stâlpii; arcul din spatele farurilor nu există pe mașină',
        971: 'Placă de aluminiu deasupra, cu găuri și cleme la capete; miezul și bazinele vechi, la înălțimea și lățimea triangulate',
        1357: 'Lamelele vechi, la înălțimea și lățimea triangulate',
        1358: 'Gâtul de sus pornește oblic din capătul bazinului, ca în fotografii; cel de jos este neschimbat',
        974: 'Cordon de cauciuc pe muchia din față a radiatorului, cu două cleme',
        1170: 'Se oprește înaintea radiatorului, cu buză îndoită; plăcuța a trecut pe partea dreaptă și nu are text',
    }
