"""Vecinii instalației: perete, izolație, traversă, planșa ascunsă, mochetă, covorașe și cablurile care traversau canalele.

Piesele rămân cele din V42; se decupează doar locul sistemului de încălzire și se mută traseele flexibile.
"""
import numpy as np
from ducting import *
from ducts import PLAN, footprint
from doors import inside, smooth
from roof import cut

ROUTES = {
    80: [[-598, 421, -118], [-600, 426, -115], [-604, 439, -125], [-620, 456, -125], [-645, 475, -115], [-679, 492, -89], [-720, 505, -50], [-770, 507, 5], [-820, 505, 50],
         [-850, 508, 74], [-866, 524, 88], [-863, 546, 96], [-858, 572, 114], [-854, 590, 152], [-850, 612, 204], [-841, 634, 244], [-828, 639, 262], [-810, 632, 300], [-796, 627, 336], [-788, 625, 370],
         [-790, 629, 409], [-795, 642, 440], [-794, 668, 448], [-790, 700, 447], [-781, 731, 447], [-772, 760, 445], [-765, 787, 444], [-760, 810, 440], [-755, 830, 426], [-750, 845, 410],
         [-747, 853, 395], [-745, 856, 382], [-742, 857, 375], [-739, 857, 370]],
    1189: [[-787, 660, 60], [-788, 660, 110], [-800, 662, 165], [-828, 665, 205], [-858, 668, 240], [-882, 671, 300], [-885, 676, 380], [-880, 680, 450], [-870, 660, 580], [-855, 620, 700], [-820, 500, 700],
           [-805, 360, 690], [-775, 265, 715], [-100, 244, 704], [200, 242, 708], [800, 243, 708]],
    475: [[-950, 215, 400], [-900, 200, 400], [-862, 174, 400], [-800, 165, 400], [-740, 173, 400], [-656, 177, 401], [-520, 183, 401], [-302, 187.5, 402], [90, 191, 403], [280, 190, 403], [448, 181, 403],
          [560, 173, 402], [700, 160, 400], [790, 156, 398], [845, 186, 394], [866, 232, 390], [865, 261, 387], [848, 281, 376]],
    270: [[-729, 787, -275], [-739, 794, -200], [-752, 791, -162], [-762, 776, -136], [-763, 769, -105], [-763, 768, 0], [-763, 769, 105], [-762, 776, 140], [-757, 789, 186], [-757, 785, 280], [-768, 769, 377], [-784, 749, 472],
          [-800, 720, 550], [-814, 680, 601], [-828, 632, 634], [-840, 580, 660], [-851, 522, 682], [-860, 459, 697], [-860, 400, 710], [-845, 349, 723], [-821, 302, 734], [-797, 255, 745]],
}
VACUUM = [[-722, 717, 270], [-771, 708, 251], [-800, 706, 240], [-838, 712, 230], [-868, 735, 222], [-900, 746, 212], [-938, 750, 209], [-962, 744, 208], [-982, 716, 204], [-1000, 700, 200]]
STOP = [[-722, 712, 262], [-763, 700, 242], [-790, 695, 230], [-838, 700, 222], [-868, 724, 213], [-898, 742, 201], [-938, 744, 198], [-962, 736, 197], [-982, 706, 191], [-1000, 690, 185]]


def carve(atlas, i, planes, material=None):
    """Ca punch(), dar păstrează culorile și UV-ul: scoate ce se află în regiunea convexă n·p < d."""
    gone = []
    for k, p in enumerate(atlas.parts(i)):
        if material is not None and p['material'] not in material:
            continue
        v, n, f, c, uv = atlas.data_of(p)
        rows = np.hstack([q for q in (v, n, c, uv) if q is not None]).astype(float)[f]
        touched = np.ones(len(rows), bool)
        for normal, d in planes:
            touched &= (rows[:, :, :3]@np.asarray(normal, float)).min(1) < d
        if not touched.any():
            continue
        kept, rest = [], rows[touched]
        for normal, d in planes:
            a, rest = cut(rest, np.asarray(normal, float), d)
            kept += a
        if not rest:
            continue
        part = np.concatenate([rows[~touched], np.array(kept).reshape(-1, 3, rows.shape[2])])
        area = np.linalg.norm(np.cross(part[:, 1, :3]-part[:, 0, :3], part[:, 2, :3]-part[:, 0, :3]), axis=1)
        if (area > 1e-4).any():
            store(atlas, i, k, p, part[area > 1e-4], c, uv)
        else:
            gone.append(k)
    for k in gone[::-1]:
        del atlas.parts(i)[k]


def store(atlas, i, k, p, tris, c, uv):
    data, index = np.unique(tris.reshape(-1, tris.shape[2]).round(5), axis=0, return_inverse=True)
    m = 6+(0 if c is None else c.shape[1])
    normals = data[:, 3:6]/np.maximum(np.linalg.norm(data[:, 3:6], axis=1), 1e-9)[:, None]
    atlas.parts(i)[k] = atlas.primitive(p['material'], data[:, :3], normals, index.reshape(-1, 3), None if c is None else data[:, 6:m], None if uv is None else data[:, m:])


def hull_planes(points, y0, y1):
    """Planele unei prisme verticale peste un contur convex X, Z."""
    c = CrossSection.hull_points([tuple(map(float, p)) for p in points]).to_polygons()[0]
    q = np.roll(c, -1, 0)
    e = q-c
    n = np.c_[e[:, 1], -e[:, 0]]/np.linalg.norm(e, axis=1)[:, None]
    return [((a, 0, b), a*x+b*z) for (a, b), (x, z) in zip(n, c)]+[((0, 1, 0), y1), ((0, -1, 0), -y0)]


def cable(points, r, n=10, step=6):
    p = np.asarray(points, float)
    s = np.linalg.norm(np.diff(p, axis=0), axis=1)
    out = [p[0]]
    for k in range(len(s)):
        m = max(1, int(np.ceil(s[k]/40)))
        a, b, c, d = p[max(k-1, 0)], p[k], p[k+1], p[min(k+2, len(p)-1)]
        # Hermite cu tangente limitate la lungimea segmentului, ca traseul să nu iasă din puncte.
        def tangent(u, w):
            t = w-u
            return t/max(np.linalg.norm(t), 1e-9)*s[k]*.9
        t0, t1 = tangent(a, c), tangent(b, d)
        for t in np.arange(1, m+1)/m:
            h = (2*t**3-3*t**2+1, t**3-2*t**2+t, -2*t**3+3*t**2, t**3-t**2)
            out.append(h[0]*b+h[1]*t0+h[2]*c+h[3]*t1)
    return sweep(np.array(out), circle(r, n))


def pieces(atlas, p):
    """Componentele legate ale unei primitive, ca măști de triunghiuri."""
    v, _, f, _, _ = atlas.data_of(p)
    _, ix = np.unique(v.round(2), axis=0, return_inverse=True)
    root = np.arange(ix.max()+1)
    g = ix.ravel()[f]
    while True:
        low = root[g].min(1)
        new = root.copy()
        for k in range(3):
            np.minimum.at(new, g[:, k], low)
        new = new[new]
        if (new == root).all():
            break
        root = new
    label = root[g[:, 0]]
    return [label == q for q in np.unique(label)], v, f


def raise_carpet(atlas, i, k, top):
    """Ridică mocheta peste canalele podelei, cu treceri line; triunghiurile din zonă se subdivid."""
    p = atlas.parts(i)[k]
    v, n, f, c, uv = atlas.data_of(p)
    rows = np.hstack([q for q in (v, n, c, uv) if q is not None]).astype(float)[f]
    outline = {s: np.asarray(max(footprint(s, 5).to_polygons(), key=len)) for s in (1, -1)}
    def weight(x, z):
        """1 peste canal, coboară lin la 0 pe 18 mm în afara lui."""
        d = np.maximum(*(inside(outline[s], x, s*z) for s in (1, -1)))
        return smooth(np.clip(1+d/18, 0, 1))
    low, high = rows[:, :, :3].min(1), rows[:, :, :3].max(1)
    near = (low[:, 0] < 0) & (high[:, 0] > -700) & (low[:, 1] > 203) & (np.abs(rows[:, :, 2]).max(1) > 300) & (np.abs(rows[:, :, 2]).min(1) < 585)
    rest, busy = [rows[~near]], rows[near]
    while len(busy):
        e = np.linalg.norm(busy[:, :, :3]-np.roll(busy[:, :, :3], -1, 1), axis=2)
        big = e.max(1) > 34
        # Triunghiurile departe de canal rămân întregi.
        q = np.concatenate([busy[:, :, :3], busy[:, :, :3].mean(1)[:, None]], 1)
        lo, hi = q.min(1), q.max(1)
        away = (lo[:, 0] > 0) | (hi[:, 0] < -690) | ((lo[:, 2] > 575) | (hi[:, 2] < -580)) | ((lo[:, 2] > -290) & (hi[:, 2] < 290))
        done = ~big | away
        rest.append(busy[done])
        t, e = busy[~done], e[~done]
        if not len(t):
            break
        j = e.argmax(1)
        r = np.arange(len(t))
        a, b, d = t[r, j], t[r, (j+1) % 3], t[r, (j+2) % 3]
        m = (a+b)/2
        busy = np.concatenate([np.stack([a, m, d], 1), np.stack([m, b, d], 1)])
    rows = np.concatenate(rest)
    flat = rows.reshape(-1, rows.shape[2])
    m = (flat[:, 1] > 203) & (flat[:, 1] < top) & (flat[:, 0] > -700) & (flat[:, 0] < 0)
    w = np.zeros(len(flat))
    w[m] = weight(flat[m, 0], flat[m, 2])
    flat[:, 1] += (top-flat[:, 1])*w
    store(atlas, i, k, p, flat.reshape(rows.shape), c, uv)


def update(atlas):
    # Peretele central: rama veche din spatele plăcii ventilatorului și golul carcasei.
    carve(atlas, 925, slot((-972.6, 560, -199), (-940, 800, 199)))
    carve(atlas, 925, slot((-985, 630, -192), (-960, 794, 192)))
    carve(atlas, 930, slot((-985, 632, -212), (-972, 792, 212)))
    for s in (1, -1):
        z = sorted((s*103, s*262))
        carve(atlas, 929, slot((-951, 834, z[0]), (-866, 862, z[1])))
        carve(atlas, 203, slot((-951, 834, z[0]), (-866, 862, z[1])))
        z = sorted((s*16, s*566))
        carve(atlas, 929, slot((-938, 838, z[0]), (-884, 862, z[1])))
        carve(atlas, 203, slot((-946, 838, z[0]), (-884, 861.5, z[1])))
    # Structura ascunsă a planșei, care trecea prin carcasă și prin conducte.
    carve(atlas, 203, slot((-1000, 600, -360), (-800, 838, 360)))
    carve(atlas, 203, slot((-725, 664, -112), (-642, 742, 112)))
    carve(atlas, 203, slot((-700, 777, -153.6), (-650, 839, 153.6)))
    for s in (1, -1):
        z = sorted((s*589, s*695))
        carve(atlas, 203, slot((-715, 774, z[0]), (-650, 842, z[1])))
    # Rama consolei primește trei treceri pentru axele comenzilor, ascunse sub discurile butoanelor.
    for z in (-75, 0, 75):
        carve(atlas, 480, slot((-645, 692, z-11), (-624, 714, z+11)))
    # Cablurile și furtunurile ocolesc carcasa și conductele.
    for i, r in ((80, 4.6), (1189, 3.4)):
        p, *more = atlas.parts(i)
        masks, v, f = pieces(atlas, p)
        keep = []
        if i == 1189:
            far = np.zeros(len(f), bool)
            for m in masks:
                if v[f[m]].reshape(-1, 3)[:, 0].min() > 1000:
                    far |= m
            keep = [atlas.keep(p, far), *more]
        put(atlas, i, {p['material']: [cable(ROUTES[i], r)]+([cylinder((-598, 419, -113), (-598, 423, -121), 6.4, n=20)] if i == 80 else [])}, keep)
    q = np.array(ROUTES[80][10], float)
    d = np.array([.05, .93, .36])
    grommet = cylinder(q-d*6, q+d*2, 17, 15, 32)+cylinder(q+d*2, q+d*7, 11, 9, 28)+cylinder(q+d*7, q+d*20, 9, 6.4, 28)
    put(atlas, 83, {14: [grommet]})
    p, = atlas.parts(475)
    v, _, f, _, _ = atlas.data_of(p)
    x, y, z = v[f].mean(1).T
    wrong = (x > -1050) & (x < 868) & (y < 258)
    q = v[f].reshape(-1, 3)
    put(atlas, 475, {p['material']: [cable([[-1003, 224, 386], [-974, 219, 394], *ROUTES[475]], 3.6, 8)]}, [atlas.keep(p, ~wrong)])
    old = atlas.parts(270)
    masks, v, f = pieces(atlas, old[0])
    main = max(masks, key=lambda m: m.sum())
    clip, vc, fc = pieces(atlas, old[2])
    moved = next(m for m in clip if abs(vc[fc[m]].reshape(-1, 3)[:, 2]).max() < 20)
    ids = np.zeros(len(vc), bool)
    ids[np.unique(fc[moved])] = True
    put(atlas, 270, {old[0]['material']: [cable(ROUTES[270], 13.2, 12)]}, [atlas.keep(old[0], ~main), old[1], atlas.move(old[2], np.eye(3), np.array([-24., -37, 0]), ids)])
    hard, soft_ = atlas.parts(1221)
    put(atlas, 1221, {hard['material']: [cable(VACUUM, 4.5)], soft_['material']: [cable(STOP, 4.3)]})
    # Podeaua: izolația se decupează, mocheta se ridică, marginea covorașelor lasă loc gulerului.
    for s in (1, -1):
        front = [(x, s*z) for x, z, _ in PLAN[s] if x < -390]
        back = [(x, s*z) for x, z, _ in PLAN[s] if x > -412]
        for q in (front, back, [(x, s*z) for x in (-215, -120) for z in ((408, 514) if s > 0 else (440, 554))]):
            carve(atlas, 773, hull_planes(q, 190, 216))
    raise_carpet(atlas, 771, 0, 211.2)
    for i in (774, 776):
        for k, p in enumerate(atlas.parts(i)):
            v = atlas.data_of(p)[0].copy()
            a = np.abs(v[:, 2])
            # Marginea interioară trece lin de la forma V41 la una care ocolește gura canalului.
            edge = np.interp(v[:, 0], [-720, -600, -550, -500, -450, -412], [355, 328, 311, 284, 246, 238])
            limit = np.interp(v[:, 0], [-720, -660, -503, -412], [355, 347, 345, 288])
            new = np.where(a < 430, limit+(np.maximum(a, edge-2)-edge)*(430-limit)/(430-edge), a)
            gate = np.clip((v[:, 0]+720)/45, 0, 1)
            v[:, 2] = np.sign(v[:, 2])*(a+(new-a)*gate)
            atlas.parts(i)[k] = atlas.place(p, v)
    return {
        925: 'Gol pentru carcasa de încălzire și rama veche eliminată', 930: 'Gol pentru placa ventilatorului', 929: 'Deschideri pentru conductele de dezaburire',
        480: 'Trei treceri pentru axele comenzilor', 203: 'Structură ascunsă decupată în jurul carcasei și conductelor', 80: 'Traseu mutat pe lângă piciorul carcasei', 83: 'Garnitură de trecere pe noul traseu',
        1189: 'Traseu mutat prin spatele carcasei', 270: 'Trunchi coborât sub pâlnia centrală', 1221: 'Furtunuri ridicate peste ieșirea laterală',
        475: 'Conductă coborâtă sub podea', 773: 'Decupaj pentru canalele podelei', 771: 'Mochetă ridicată peste canalele podelei',
        774: 'Margine retrasă lângă gura canalului', 776: 'Margine retrasă lângă gura canalului',
    }
