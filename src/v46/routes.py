"""Piesele vechi din jurul direcției: conductele și cablurile primesc trasee noi, tabla și bordul primesc trecerile coloanei.

Traseele sunt estimate: fotografiile arată caseta fără conductele de combustibil ale motorului diesel.
"""
import numpy as np
import clear
import column
import post
from clear import frame_box
from shop import *




def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def reach(p, line):
    """Distanța punctelor la o linie frântă."""
    best = np.full(len(p), np.inf)
    for a, b in zip(line, line[1:]):
        d = b-a
        s = np.clip((p-a)@d/(d@d), 0, 1)
        best = np.minimum(best, np.linalg.norm(p-a-s[:, None]*d, axis=1))
    return best


def along(p, line, length):
    """Distanța până la linia frântă și lungimea parcursă pe ea."""
    best, s = np.full(len(p), np.inf), np.zeros(len(p))
    for a, b, l in zip(line, line[1:], length):
        d = b-a
        k = np.clip((p-a)@d/(d@d), 0, 1)
        e = np.linalg.norm(p-a-k[:, None]*d, axis=1)
        s = np.where(e < best, l+k*np.linalg.norm(d), s)
        best = np.minimum(best, e)
    return best, s


def respan(atlas, i, material, old, new, r, within=9, corner=22):
    """Scoate porțiunea veche a unei conducte, dată prin linia ei mediană, și pune un tub pe traseul nou, lipit de inelele rămase."""
    from scipy.spatial import cKDTree
    old, new, out, removed, rim = np.asarray(old, float), np.array(new, float), [], 0, []
    far = lambda a, b: a+(a-b)/np.linalg.norm(a-b)*70
    line = np.vstack([far(old[0], old[1]), old, far(old[-1], old[-2])])          # și fețele care trec peste capete
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    lo, hi = 70, length[-1]-70
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        if p['material'] == material:
            q = v[f]
            d, s = along(v, line, length)
            mine = (d < within) & (s > lo) & (s < hi)
            mine |= (d < within) & (cKDTree(v[mine]).query(v, distance_upper_bound=2.6*r)[0] < 2.6*r)       # inele întregi
            drop = mine[f].any(1) & (reach(q.mean(1), line) < within)
            removed += drop.sum()
            if drop.any():
                a, b = v[np.unique(f[drop])], v[np.unique(f[~drop])]
                rim.append(b[cKDTree(a).query(b)[0] < .02])          # vârfurile comune: inelele unde se lipește tubul
                if drop.all():
                    continue
                used, k = np.unique(f[~drop], return_inverse=True)
                p = atlas.primitive(material, v[used], n[used], k.reshape(-1, 3), None if c is None else c[used], None if t is None else t[used])
        out.append(p)
    assert removed > 8, (i, removed)
    rim = np.vstack(rim)
    for end, other in ((0, 1), (-1, -2)):
        near = rim[np.linalg.norm(rim-old[end], axis=1) < 60+r]
        if len(near) > 3:
            first = near[np.linalg.norm(near-new[end], axis=1).argmin()]
            ring = np.unique(near[np.linalg.norm(near-first, axis=1) < 3*r].round(2), axis=0)
            new[end] = ring.mean(0)
    tube = sweep(smooth_path(new, 4, corner), circle(r, 14))
    out.append(atlas.primitive(material, *merge(mesh(tube, 40))))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def material_of(atlas, i, name):
    return next(p['material'] for p in atlas.parts(i) if atlas.g['materials'][p['material']]['name'].startswith(name))


def shift(atlas, i, move, where=lambda v: np.ones(len(v), bool)):
    """Mută rigid bucățile (componentele legate) ale căror vârfuri sunt toate în zona cerută."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    out, moved = [], 0
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        same = np.unique(v.round(2), axis=0, return_inverse=True)[1].ravel()
        e = np.vstack([same[f[:, [0, 1]]], same[f[:, [1, 2]]]])
        g = connected_components(coo_matrix((np.ones(len(e)), e.T), (same.max()+1,)*2), directed=False)[1][same]
        inside = np.bincount(g, where(v)) == np.bincount(g)
        moved += inside[g].sum()
        out.append(atlas.primitive(p['material'], v+np.outer(inside[g], move), n, f, c, t))
    assert moved, i
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def fuel(atlas):
    """Prefiltrul stă înaintea casetei; furtunurile coboară printre casetă și electromotor."""
    m = material_of(atlas, 468, 'Cauciuc')
    respan(atlas, 468, m, [(-1512, 545, 230), (-1499, 531, 240), (-1476, 472, 270), (-1452, 422, 291), (-1419, 395, 301), (-1389, 385, 301), (-1350, 377, 300)],
           [(-1519, 554, 222), (-1510, 543, 231), (-1500, 520, 250), (-1492, 470, 280), (-1489, 440, 286), (-1477, 436, 287), (-1469, 436, 287)], 4.4, 14)
    respan(atlas, 468, m, [(-1275, 377, 300), (-1245, 366, 300), (-1220, 358, 300), (-1200, 350, 300), (-1186, 339, 300), (-1166, 328, 300)],
           [(-1406, 436, 287), (-1396, 436, 286), (-1374, 426, 249), (-1338, 392, 262), (-1285, 386, 267), (-1235, 378, 266), (-1205, 345, 270), (-1188, 326, 285), (-1174, 325, 300), (-1160, 326, 300)], 4.4, 14)
    delta = np.array([-128, 61, -13.])
    shift(atlas, 468, delta, lambda v: (v[:, 0] < -1255) & (v[:, 0] > -1360) & (v[:, 1] < 396) & (v[:, 2] > 280))
    shift(atlas, 469, delta)
    m = material_of(atlas, 470, 'Cauciuc')
    respan(atlas, 470, m, [(-1460, 543, 272), (-1450, 525, 280), (-1415, 470, 309), (-1376, 435, 323), (-1337, 411, 329), (-1318, 398, 335), (-1266, 372, 337), (-1235, 356, 336), (-1192, 335, 335)],
           [(-1465, 552, 262), (-1455, 535, 262), (-1420, 480, 254), (-1385, 452, 240), (-1340, 385, 243), (-1285, 384, 255), (-1235, 372, 254), (-1210, 335, 262), (-1196, 318, 290), (-1190, 318, 320), (-1184, 322, 334), (-1172, 330, 334)], 3.6, 14)


def brakes(atlas):
    """Conducta spre puntea spate trece peste lonjeron, pe sub servofrână, și coboară în spatele casetei."""
    m = material_of(atlas, 475, 'Conductă')
    respan(atlas, 475, m, [(-1397, 560, 433), (-1397, 540, 430), (-1397, 500, 420), (-1397, 470, 370), (-1378, 393, 335), (-1371, 392, 334), (-1342, 381, 333), (-1311, 369, 333), (-1280, 354, 333), (-1250, 339, 334), (-1219, 323, 338), (-1190, 303, 342), (-1159, 283, 347), (-1130, 264, 353), (-1099, 250, 360), (-1068, 238, 367), (-1033, 229, 377)],
           [(-1397, 562, 433), (-1397, 540, 436), (-1397, 500, 440), (-1384, 483, 437), (-1330, 482, 437), (-1210, 482, 437), (-1150, 478, 436), (-1106, 440, 408), (-1098, 380, 384), (-1096, 285, 366), (-1086, 250, 365), (-1040, 232, 376), (-1000, 223.5, 386.5)], 3, 30)


def clutch(atlas):
    """Conducta ambreiajului ocolește pe sus trecerea coloanei."""
    m = material_of(atlas, 524, 'Cauciuc')
    respan(atlas, 524, m, [(-976, 582, 297), (-974, 601, 352), (-954, 635, 459)], [(-976, 582, 294), (-972, 609, 316), (-967, 618, 342), (-965, 618, 362), (-969, 611, 384), (-968, 617, 405), (-954, 635, 460)], 4, 7)


def exhaust(atlas):
    """Țeava din față trece pe lângă levierul pendular, cu până la 76 mm spre cutia de viteze."""
    line = np.array([(-1245, 470, -205), (-1240, 420, -222), (-1232, 360, -262), (-1189, 302, -311), (-1158, 239, -330), (-1129, 172, -328), (-1083, 130, -299), (-1021, 122, -262), (-949, 128, -229), (-883, 133, -212)], float)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]

    def move(v):
        d, s = along(v, line, length)
        w = smooth(s/190)*smooth((length[-1]-s)/330)*(d < 60)
        return v+np.c_[0*w, 0*w, 76*w]
    clear.warp(atlas, 1230, move)


def pan(atlas):
    """Partea joasă din spate a băii de ulei, ridicată: la bracare bara centrală urcă circa 15 mm și intra în fundul vechi."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(794)])
    tilt = np.radians(15)                               # motorul stă înclinat 15° spre dreapta
    up_ = np.array([0, np.cos(tilt), -np.sin(tilt)])
    top = (v@up_).max()-14                              # sub rama de etanșare

    def move(q):
        depth = np.maximum(top-q@up_, 0)
        w = smooth((q[:, 0]+1540)/50)*smooth((-1236-q[:, 0])/6)
        return q+(depth*.58*w)[:, None]*up_
    clear.warp(atlas, 794, move)


def passages(atlas):
    """Trecerile coloanei prin bord și prin peretele despărțitor, locașurile bieletelor în lonjeroane și ale traversei în capsulă."""
    angle = np.degrees(np.arctan2(column.D[1], column.D[0]))
    along = lambda t0, t1, r, up=None: frame_box([t0, -(up or r), -r], [t1, up or r, r], angle, column.SEAT)
    hole = [along(520, 625, 72*np.cos(q), 72*np.sin(q)) for q in np.radians(np.arange(8, 90, 9))]      # gaură aproape rotundă, din dreptunghiuri suprapuse
    for i in (925, 926, 778):
        for b in hole:
            try:
                clear.carve(atlas, i, [b])
            except AssertionError:                     # tabla era deja scoasă de cutia dinainte
                pass
    for i, s in ((68, 1), (73, -1)):
        clear.carve(atlas, i, [frame_box([-1402, 212, 360], [-1310, 300, 500])], s)
    for i, s in ((349, 1), (349, -1), (351, 1), (354, -1), (352, 1), (355, -1)):
        for x, a, b in ((-1614, 225, 257), (-1655, 257, 288), (-1718, 288, 325)):       # trepte după marginea traversei
            try:
                clear.carve(atlas, i, [frame_box([x, 155, a], [-1535, 236, b])], s)
            except AssertionError:
                pass
    clear.carve(atlas, 357, [frame_box([-1185, 150, -300], [-1095, 200, -208])])
    clear.carve(atlas, 357, [frame_box([-1306, 180, -304], [-1270, 202, -286])])          # consola amortizorului
    # Gâtul ambutisat din jurul coloanei: peretele real este mai aproape de motor decât cel din model.
    t = lambda *rows: column.lathe(rows, 72)
    neck = t((520, 71), (586, 67), (640, 60.5), (662, 58), (671, 57.2))-t((518, 68.4), (586, 64.6), (640, 58.4), (669.6, 55.4))-t((660, 54), (680, 54))-rbox((-971, 400, 200), (-800, 800, 500), 1, 1)
    flat = (t((500, 82), (660, 82))-t((498, 68.4), (586, 64.6), (640, 58.4), (662, 57)))^rbox((-974.6, 400, 200), (-969.6, 800, 500), .5, 0)      # talpa lipită de perete
    flat -= cylinder([-1000, 668, 430], [-900, 668, 430], 76, n=64)
    collar = t((664, 63), (672.8, 63))-t((660, 51.4), (680, 51.4))
    new = atlas.primitive(atlas.parts(925)[0]['material'], *merge(*[mesh(s, 34) for s in (neck, flat, collar)]))
    atlas.g['meshes'][atlas.g['nodes'][925]['mesh']]['primitives'] = [*atlas.parts(925), new]


def vacuum(atlas):
    """Conductele supapei de oprire coboară sub priza contactului."""
    move = column.LOCK-[-644, 729, 250]
    follow = lambda v: v+np.outer(smooth((v[:, 0]+900)/120), move)-np.c_[0*v[:, 0], 14*smooth((v[:, 0]+835)/30)*smooth((-722-v[:, 0])/16), 0*v[:, 0]]
    post.shifted(atlas, 1221, follow)
    for i in (1220, 272):
        post.shifted(atlas, i, lambda v: v+move)


def clips(atlas):
    """Colierul vechi al furtunului de retur, rămas în casetă, se scoate."""
    out = []
    for p in atlas.parts(400):
        v = atlas.data_of(p)[0]
        if v[:, 0].min() < -1500:
            out.append(p)
    assert len(out) == len(atlas.parts(400))-1
    atlas.g['meshes'][atlas.g['nodes'][400]['mesh']]['primitives'] = out


def update(atlas):
    fuel(atlas)
    brakes(atlas)
    clutch(atlas)
    exhaust(atlas)
    pan(atlas)
    vacuum(atlas)
    clips(atlas)
    passages(atlas)
    text = {468: 'Traseu nou, printre casetă și electromotor', 469: 'Mutat înaintea casetei de direcție', 470: 'Traseu nou, printre casetă și electromotor',
            475: 'Conducta spre spate trece peste lonjeron, pe sub servofrână', 524: 'Ocolește pe sus trecerea coloanei de direcție', 1230: 'Mutată cu până la 76 mm spre cutie, pe lângă levierul pendular',
            1221: 'Urmează contactul și trece pe sub priza lui', 1220: 'Mutată odată cu contactul', 272: 'Mutat odată cu contactul', 400: 'Colierul vechi de la casetă scos; restul din V45', 925: 'Trecerea coloanei cu gât ambutisat', 926: 'Trecere pentru coloană', 778: 'Trecere pentru coloană'}
    text[68] = text[73] = 'Decupaj pentru bieletă'
    for i in (349, 351, 352, 354, 355):
        text[i] = 'Decupaj pentru traversă'
    text[794] = 'Partea joasă din spate ridicată, ca bara centrală să treacă și la bracare'
    text[357] = 'Decupaj pentru țeava de evacuare'
    return text
