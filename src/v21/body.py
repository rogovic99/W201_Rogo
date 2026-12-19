"""Rosturi și suprapuneri la caroserie, în mm glTF. Reperele vin din secțiuni prin V20, formele din fotografii."""
import numpy as np
from solid import loft, merge, mesh, ray_depth, rounded, shade


def triangles(a, i, materials=None):
    return np.concatenate([(lambda d: d[0][d[2]])(a.data_of(p)) for p in a.parts(i)
                           if materials is None or p['material'] in materials])


def section(tri, axis, at):
    """Segmentele secțiunii prin planul `axis` = at."""
    s = tri[:, :, axis]-at
    m = (s.min(1) <= 0) & (s.max(1) > 0)
    out = []
    for q, w in zip(tri[m], s[m]):
        out.append([q[k]+(q[(k+1) % 3]-q[k])*w[k]/(w[k]-w[(k+1) % 3]) for k in range(3) if (w[k] <= 0) != (w[(k+1) % 3] <= 0)])
    return np.array(out).reshape(-1, 2, 3)


def free_ends(seg):
    """Capetele libere ale unei secțiuni, adică marginile tablei."""
    p = seg.reshape(-1, 3)
    key, count = np.unique(p.round(1), axis=0, return_counts=True)
    return key[count == 1]


def moved(a, p, v):
    return dict(p, attributes=dict(p['attributes'], POSITION=a.append(v/1000)))


def smoothstep(x, lo, hi):
    t = np.clip((x-lo)/(hi-lo), 0, 1)
    return t*t*(3-2*t)


def mirror(a, i):
    """Primitivele nodului, oglindite față de planul median."""
    out = []
    for p in a.parts(i):
        v, n, f, color, uv = a.data_of(p)
        out.append(a.primitive(p['material'], v*[1, 1, -1], n*[1, 1, -1], f[:, ::-1], color, uv))
    return out


def flap(a, m):
    """Clapeta 423: piele continuă la nivelul aripii, rost perimetral și etichetă pe fața interioară."""
    wing = triangles(a, 78, [m['Vopsea 355']])
    cx, cy, w, h, r = 1500, 849, 112, 94, 17
    skin = lambda x, y: ray_depth(wing, 2, x, y, -1)
    xs, ys = np.linspace(cx-56, cx+56, 25), np.linspace(cy-47, cy+47, 25)
    z = np.array([[skin(x, y) for x in xs] for y in ys])
    gx, gy = np.meshgrid((xs-cx)/56, (ys-cy)/47)
    basis = lambda x, y: np.stack([x**i*y**j for i in range(3) for j in range(4)], -1)
    fit = np.linalg.lstsq(basis(gx.ravel(), gy.ravel()), z.ravel(), rcond=None)[0]
    smooth = lambda q: basis((q[:, 0]-cx)/56, (q[:, 1]-cy)/47) @ fit
    lift = .5+(basis(gx.ravel(), gy.ravel()) @ fit-z.ravel()).max()      # pielea netedă rămâne peste aripă
    assert lift < 2.5, lift
    real = lambda q: np.array([skin(*k) for k in q])

    def ring(d):
        """Contur rotunjit cu puncte dese și pe laturile drepte, ca rostul să urmeze aripa."""
        q = rounded(w+2*d, h+2*d, max(r+d, 2), 8)+[cx, cy]
        q = np.vstack([q, q[:1]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        t = np.linspace(0, s[-1], 97)[:-1]
        return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]

    def sheet(rings, out=-1):
        k = len(rings[0])
        v = np.vstack(rings+[rings[-1].mean(0)[None]])
        f = [(i*k+j, i*k+(j+1) % k, (i+1)*k+j) for i in range(len(rings)-1) for j in range(k)]
        f += [(i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(rings)-1) for j in range(k)]
        f += [((len(rings)-1)*k+j, (len(rings)-1)*k+(j+1) % k, len(v)-1) for j in range(k)]
        f = np.array(f)
        if np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])[:, 2].sum()*out < 0:
            f = f[:, ::-1]
        return shade(v, f, 50)

    edge = [np.c_[ring(0), real(ring(0))-.15]]
    top = [np.c_[q, smooth(q)-lift+e] for q, e in ((ring(-d), e) for d, e in ((.5, .25), (1.2, 0), (4, 0), (9, 0), (15, 0), (22, 0), (30, 0), (38, 0), (44, 0)))]
    outer = sheet(edge+top)
    inner = sheet([np.c_[q, real(q)-.35] for q in (ring(-d) for d in (.4, 6, 15, 26, 38, 44))], 1)
    q0, q1 = ring(-.2), ring(2.1)
    seam = np.vstack([np.c_[q0, real(q0)-.5], np.c_[q1, real(q1)-.5]])
    k = len(q0)
    f = np.array([t for j in range(k) for t in ((j, (j+1) % k, k+j), ((j+1) % k, k+(j+1) % k, k+j))])
    if np.cross(seam[f[:, 1]]-seam[f[:, 0]], seam[f[:, 2]]-seam[f[:, 0]])[:, 2].sum() > 0:
        f = f[:, ::-1]
    # Eticheta de presiune rămâne citibilă din interior, ca în V20.
    gx, gy = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 4))
    q = np.c_[1455+90*gx.ravel(), 886-13.4*gy.ravel()]
    uv = np.c_[.0617*gx.ravel(), .038*gy.ravel()]
    g = np.array([t for y in range(3) for x in range(8) for b in [y*9+x] for t in ((b, b+1, b+9), (b+1, b+10, b+9))])
    v = np.c_[q, real(q)-.22]
    if np.cross(v[g[:, 1]]-v[g[:, 0]], v[g[:, 2]]-v[g[:, 0]])[:, 2].sum() < 0:
        g = g[:, ::-1]
    label = v, np.tile([0, 0, 1.], (len(v), 1)), g
    keep = [p for p in a.parts(423) if p['material'] in (m['Oțel zincat'], m['Oțel'])]
    a.parts(423)[:] = [a.primitive(m['Vopsea 355'], *merge(outer, inner)), a.primitive(m['Cauciuc'], *shade(seam, f)), *keep,
                       a.primitive(m['Vopsea clapetă rezervor (etichete presiune și Diesel)'], *label, None, uv)]


def vents(a):
    """741: marginea din față ajunge la rostul ușii. Fantele și pielea se întind pe ultimii 34 mm."""
    y = [926, 932, 938, 944, 950, 956, 962, 968, 974]
    edge = [1182, 1179, 1175.9, 1172.8, 1169.5, 1166, 1162.2, 1158.2, 1153.9]      # garnitura panoului V20
    door = [1173.1, 1167.3, 1161.4, 1155.5, 1149.6, 1143.8, 1138, 1132.5, 1127]    # spatele ușii
    lift = [0, -.6, -2.6, -5.4, -6, -5.7, -4.5, -1.8, 1.2]                       # |Z| spre nivelul ușii
    for k, p in enumerate(a.parts(741)):
        v = a.data_of(p)[0]
        e = np.interp(v[:, 1], y, edge)
        w = 1-smoothstep(v[:, 0], e+2, e+36)
        v[:, 0] -= w*np.maximum(e-np.interp(v[:, 1], y, door)-6, 0)
        v[:, 2] += np.sign(v[:, 2])*w*np.interp(v[:, 1], y, lift)
        a.parts(741)[k] = moved(a, p, v)


def belt(a, m, i, side, x0, x1):
    """Închide fanta de 4 mm dintre panoul ușii și rama geamului, cu o fâșie în vopseaua ușii."""
    tri = triangles(a, i, [m['Vopsea 355']])
    low, high = [], []
    for x in np.r_[np.arange(x0, x1, 12), x1]:
        s = section(tri, 0, x)
        s = s[(s[:, :, 2]*side > 690).all(1) & (s[:, :, 1] > 855).all(1) & (s[:, :, 1] < 960).all(1)]
        ends = free_ends(s)
        want = 890.5+.0284*x                      # dreapta marginii superioare, citită din secțiuni
        e = ends[(abs(ends[:, 1]-want) < 4) & (ends[:, 2]*side > 722)]
        if not len(e):
            continue
        e = e[e[:, 1].argmin()]
        q = s.reshape(-1, 3)
        q = q[(q[:, 1] > e[1]+2) & (q[:, 1] < e[1]+7)]
        if not len(q) and not high:
            continue
        low.append(e)                             # dincolo de colțul ramei se păstrează aceeași înălțime
        high.append(q[(q[:, 2]*side).argmax()] if len(q) else e+high[-1]-low[-2])
    low, high = np.array(low), np.array(high)
    assert len(low) > 30, (i, len(low))
    low[:, 1] -= .6
    high[:, 1] += 1
    back = np.array([0, 0, -1.4*side])
    rings = [[p, q, q+back, p+back] for p, q in zip(low-back*.1, high+back*.2)]
    color = a.data_of(next(p for p in a.parts(i) if p['material'] == m['Vopsea 355']))[3]
    v, n, f = mesh(loft(rings))
    a.parts(i).append(a.primitive(m['Vopsea 355'], v, n, f, None if color is None else np.ones((len(v), 4))))
    return len(low)


def gutter(a, m):
    """Fundul jgheaburilor de plafon: bandă neagră la 2 mm sub nivelul tablei."""
    roof = triangles(a, 936)
    bands = []
    for side in (-1, 1):
        rings = []
        for x in np.arange(-285, 1041, 15):
            e = free_ends(section(roof, 0, x))
            e = e[(e[:, 2]*side > 470) & (e[:, 2]*side < 566) & (e[:, 1] > 1290)]
            if len(e) < 2:
                continue
            e = e[np.argsort(e[:, 2]*side)]
            gaps = np.diff(e[:, 2]*side)
            k = next((k for k in range(len(gaps)) if 1 < gaps[k] < 12), None)
            if k is None:
                continue
            q, w = e[k], e[k+1]
            rings.append([[x, q[1]-2, q[2]-side*1.2], [x, w[1]-2, w[2]+side*1.2],
                          [x, w[1]-3.2, w[2]+side*1.2], [x, q[1]-3.2, q[2]-side*1.2]])
        assert len(rings) > 60, len(rings)
        bands.append(mesh(loft(rings)))
    a.parts(788).append(a.primitive(m['Plastic negru satinat'], *merge(*bands)))


def roof_seals(a, m):
    """Închide din spate rosturile de 2–4 mm dintre plafon și ornamentele parbrizului și lunetei."""
    roof = triangles(a, 936, [m['Vopsea 355']])
    front, rear = [], []
    for z in np.linspace(-492, 492, 83):
        e = free_ends(section(roof, 2, z))
        p, q = e[e[:, 0].argmin()], e[e[:, 0].argmax()]
        # Față: plăcuță dublând buza ornamentului. Spate: fund la 12 mm sub tablă, până la rama lunetei.
        assert p[0] < -280, (z, p)
        front.append([[p[0]+x, p[1]+y, z] for x, y in ((5, .4), (6.2, .4), (5.2, -11), (4, -11))])
        if q[0] > 1000:                           # spre colțuri tabla se unește cu montantul C
            rear.append([[q[0]+x, q[1]+y, z] for x, y in ((-6, -11.5), (-.6, -11.5), (-1.8, -13.2), (-7, -13.2))])
    assert len(rear) > 70, len(rear)
    for i, rings in ((914, front), (742, rear)):
        a.parts(i).append(a.primitive(m['Cauciuc'], *mesh(loft(rings))))


def wheelhouse(a, m):
    """Bancheta și mocheta se opresc la pereții pasajelor, iar pasajul spate primește peretele din față."""
    def limit(v, x0, x1, y1, old, new=587):
        w = smoothstep(v[:, 0], x0, x1)*(1-smoothstep(v[:, 1], y1, y1+50))
        z = abs(v[:, 2])
        inner = 500+(z-500)*(new-500)/(old-500)
        v[:, 2] = np.sign(v[:, 2])*np.where(z > 500, z+(np.minimum(inner, z)-z)*w, z)
        return v
    for i, args in ((410, (900, 930, 660, 682)), (418, (900, 930, 660, 682)), (131, (800, 868, 660, 650)), (132, (800, 868, 660, 600)), (134, (900, 928, 660, 606))):
        for k, p in enumerate(a.parts(i)):
            a.parts(i)[k] = moved(a, p, limit(a.data_of(p)[0], *args))
    for i in (772, 773):
        for k, p in enumerate(a.parts(i)):
            v = a.data_of(p)[0]
            out = (abs(v[:, 2]) > 588) & (v[:, 0] > 872)
            if out.any():
                v[out, 0] = 872
                a.parts(i)[k] = a.place(p, v)
    line = np.array([(873, 300), (874, 360), (878, 405), (888, 425), (903, 458), (918, 494), (938, 527), (960, 561), (1000, 592), (1050, 615)])
    d = np.gradient(line.astype(float), axis=0)
    d = np.c_[-d[:, 1], d[:, 0]]/np.linalg.norm(d, axis=1)[:, None]
    walls = []
    for side in (-1, 1):
        rings = [[[*p, side*593], [*p, side*768], [*(p+q*1.5), side*768], [*(p+q*1.5), side*593]] for p, q in zip(line, d)]
        walls.append(mesh(loft(rings)))
    a.parts(1112).append(a.primitive(m['Căptușeală aripă'], *merge(*walls)))


def bumper(a):
    """Peretele din spate al măștii 149/150 trecea prin motor. Rămân returul de jos și închiderile de la pasaje."""
    for i, x0 in ((149, -1836), (150, -1800)):
        for k, p in enumerate(a.parts(i)):
            v, n, f, color, uv = a.data_of(p)
            q = v[f]
            drop = (q[:, :, 0].min(1) > x0) & (abs(q[:, :, 2]).max(1) < 604) & (q[:, :, 1].max(1) > 226)
            if drop.any():
                a.parts(i)[k] = a.keep(p, ~drop)


def update(a):
    m = {x['name']: k for k, x in reversed(list(enumerate(a.g['materials'])))}
    flap(a, m)
    vents(a)
    for i, side, x0, x1 in ((1200, -1, -640, 192), (1201, 1, -640, 192), (1202, -1, 204, 1170), (1203, 1, 204, 1170)):
        belt(a, m, i, side, x0, x1)
    gutter(a, m)
    roof_seals(a, m)
    for right, left in ((298, 306), (303, 311), (110, 117)):     # colțul din dreapta al parbrizului era deformat
        a.parts(right)[:] = mirror(a, left)
    k = 1                                                        # fâșiile vopsite de la baza montanților A
    p = a.parts(913)[k]
    v, n, f, color, uv = a.data_of(p)
    z, x = v[f][:, :, 2].mean(1), v[f][:, :, 0].mean(1)
    sides = (v, n, f), (v*[1, 1, -1], n*[1, 1, -1], np.where((z > 0)[:, None] | (x > -812)[:, None], f[:, ::-1], -1))
    g = sides[1][2][(sides[1][2] >= 0).all(1)]
    a.parts(913)[k] = a.primitive(p['material'], *merge(sides[0], (*sides[1][:2], g)), None if color is None else np.vstack([color, color]))
    for i, s in ((409, -5), (417, 5)):                           # ghidajele centurilor ieșeau prin stâlpul C
        for k, p in enumerate(a.parts(i)):
            v = a.data_of(p)[0]
            a.parts(i)[k] = moved(a, p, v+[0, 0, s])
    wheelhouse(a, m)
    bumper(a)
    return {423: 'Clapetă la nivelul aripii, cu rost perimetral', 741: 'Panou prelungit până la rostul ușii',
            1200: 'Fantă închisă sub rama geamului', 1201: 'Fantă închisă sub rama geamului',
            1202: 'Fantă închisă sub rama geamului', 1203: 'Fantă închisă sub rama geamului',
            742: 'Rost închis între plafon și rama lunetei', 788: 'Jgheaburi de plafon cu fund negru', 298: 'Colț superior refăcut după partea stângă',
            303: 'Garnitură refăcută după partea stângă', 110: 'Garnitură refăcută după partea stângă',
            913: 'Fâșii vopsite completate pe ambele părți',
            409: 'Ghidaj retras sub stâlpul C', 417: 'Ghidaj retras sub stâlpul C',
            410: 'Ancoră retrasă din pasajul roții', 418: 'Ancoră retrasă din pasajul roții',
            131: 'Pernă îngustată între pasajele roților', 132: 'Cadru îngustat între pasajele roților',
            134: 'Spătar îngustat între pasajele roților', 772: 'Mochetă oprită în fața pasajelor',
            773: 'Izolație oprită în fața pasajelor', 1112: 'Pasaje închise în față',
            149: 'Mască fără peretele care trecea prin motor', 150: 'Bară fără peretele care trecea prin motor'}
