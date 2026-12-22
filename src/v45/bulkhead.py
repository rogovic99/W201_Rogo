"""Peretele despărțitor din stânga și chederul lui, plus filtrul de aer scurtat și gura scurtă de admisie.

Surse: 190 D 1992 (gura filtrului) și 190 D 2.5 Turbo 1987, volan pe stânga (linia chederului). Cote estimate.
"""
from bay import *

PAINT, SEAL = 15, 14
LINE = [(-1000., 400.), (-1100., 400.), (-1235., 458.), (-1246., 556.)]     # X, Z
FRONT, SCALE = -1749., .896                                                   # filtrul se scurtează față de capătul din față


def height(x, z):
    """Mijlocul chederului: 35 mm sub capotă, din secțiuni prin capota modelului."""
    s = np.clip(np.interp(x, [-1235, -1100, -1000], [2, 1, 0]), 0, 2)
    y = np.interp(s, [0, 1, 2], [864, 860.5, 847])
    return y if x > -1234 else np.interp(z, [458, 500, 540, 580], [847, 841.5, 829, 825])


def track(radius=34, step=7):
    p = smooth_path([(x, 0, z) for x, z in LINE], step, radius)
    return np.array([(x, height(x, z), z) for x, _, z in p])


def wall():
    p = track()
    d = np.gradient(p[:, [0, 2]], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.c_[-d[:, 1], np.zeros(len(d)), d[:, 0]]
    rings = []
    for q, n in zip(p, side):
        low, high = (779, 820) if q[0] > -1030 else (788, q[1]-10)
        mid = (low+high)/2
        prof = [(-.8, low), (-.8, mid-14), (-4.6, mid-7), (-4.6, mid+7), (-.8, mid+14), (-.8, high), (.8, high), (.8, mid+13.4), (-3, mid+6.6), (-3, mid-6.6), (.8, mid-13.4), (.8, low)]
        rings.append(np.array([[q[0]+n[0]*a, y, q[2]+n[2]*a] for a, y in prof]))
    sheet = mesh(loft(rings), 34)
    return {PAINT: [sheet]}


def seal():
    p = track()
    p = p[p[:, 0] < -1062]
    last = p[-1]
    p = np.vstack([p, [[last[0], height(last[0], 562), 562], [last[0], height(last[0], 568), 568]]])
    t = np.linspace(0, 2*np.pi, 25)[:-1]
    bulb = np.c_[10*np.cos(t)*(1+.12*np.sin(t)), 16.5*np.sin(t)]
    clip = np.array([(-4, -9), (-4, -27), (4, -27), (4, -9)])
    a = sweep(p, bulb, up=(0, 1, 0))
    q = p[p[:, 2] < 553]
    d = np.gradient(q[:, [0, 2]], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.c_[-d[:, 1], np.zeros(len(d)), d[:, 0]]
    b = loft([np.array([c+n*u+[0, v, 0] for u, v in clip]) for c, n in zip(q, side)])
    return {SEAL: [a, b]}


def shorten(atlas, i, materials=None, rear=None):
    """Scurtare liniară pe X față de capătul din față. `rear` mută rigid numai corpurile din spate."""
    parts = []
    for p in atlas.parts(i):
        if materials and p['material'] not in materials:
            parts.append(p)
            continue
        v = atlas.data_of(p)[0]
        if rear is None:
            v[:, 0] = FRONT+(v[:, 0]-FRONT)*SCALE
        else:
            c = v[:, 0] > rear
            assert c.any() and not ((v[:, 0] > rear-20) & (v[:, 0] <= rear)).any()
            m = v[c, 0].mean()
            v[c, 0] += FRONT+(m-FRONT)*SCALE-m
        parts.append(atlas.place(p, v))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts


def snout():
    """Gură scurtă, deschisă spre față, care iese din fața carcasei."""
    a, b = np.array([-1640., 688, 412]), np.array([-1796., 688, 416])
    d = (b-a)/np.linalg.norm(b-a)
    tube = turned([(0, 34), (18, 39), (138, 40), (144, 42), (152, 42), (156.05, 40)], a, d, 64)
    bore = turned([(20, 34), (140, 35.5), (150, 37), (160, 39)], a, d, 56)
    return {PLASTIC: [tube-bore]}


def update(atlas):
    keep = cut_start(atlas, 932, lambda c, m: c[:, 2] < 380)
    put(atlas, 932, wall(), keep)
    keep = [q for p in atlas.parts(933) for q in ([p] if p['material'] != SEAL else [atlas.keep(p, k) for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 2] < 0] if k.any()])]
    put(atlas, 933, seal(), keep)
    shorten(atlas, 653, {96})
    shorten(atlas, 654)
    shorten(atlas, 655)
    shorten(atlas, 658, rear=-1300)
    put(atlas, 656, snout())
    return {
        932: 'Partea din stânga urmează linia chederului din fotografii, cu nervură de rigidizare; partea din dreapta este neschimbată',
        933: 'Chederul din stânga ocolește servofrâna și cutia de siguranțe; restul este neschimbat',
        653: 'Carcasa scurtată la 500 mm, ca să se termine înaintea pompei de frână; racordurile galeriei sunt neschimbate',
        654: 'Element filtrant scurtat odată cu carcasa', 655: 'Capac scurtat odată cu carcasa, cu clemele la locul lor',
        658: 'Suportul din spate mutat sub carcasa scurtată',
        656: 'Gură scurtă deschisă spre față, ca la 190 D 1992, în locul tubului lung',
    }
