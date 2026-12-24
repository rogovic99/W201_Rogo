"""Panourile ușilor mutate spre habitaclu și tabla interioară a ușilor.

În V45 spatele panoului urma tabla exterioară la 43 mm; macaraua și motorul real cer 75–80 mm. Sub linia mânerului, panoul coboară
acum vertical, ca în fotografiile ușilor deschise (docs/V35.md). Marginile de lângă stâlpul B rămân aproape de locul vechi.
Tabla interioară urmează planșele EPC 72/015:5 și 73/015; adâncimea și poziția golurilor sunt estimate.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shop import *

FRONT, REAR = (881, 882, 883, 884, 885), (893, 894, 895, 896, 897)
RIGHT = {881: 875, 882: 876, 883: 877, 884: 878, 885: 879, 893: 887, 894: 888, 895: 889, 896: 890, 897: 891}
SKINS = {True: (1201, 1200), False: (1203, 1202)}
YS = [300, 340, 465, 515, 565, 690, 715, 740, 765, 790, 815, 840, 865]
BACK = [781, 781.5, 782, 783.5, 785, 785, 783, 781, 776, 766, 756, 748, 746]      # spatele panoului din V45


SHIFT = PchipInterpolator([290, 640, 700, 740, 765, 790, 815, 835, 900], [38, 38, 36.5, 27, 19, 9, 2.4, 0, 0])
BACKLINE = PchipInterpolator(YS, BACK)
WIDE = 7                                                   # fereastra de netezire a cantului, în pași de contur
GAP = 8.                                                   # loc pentru piulițe între panou și tablă


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def shift(x, y, front):
    s = SHIFT(np.clip(y, 290, 900))
    low = smooth((445-np.asarray(y, float))/40)
    if front:
        # Sub broască panoul rămâne mai aproape de ușă, ca să nu atingă bordura montantului B.
        w = 1-smooth((x-60)/68)*(.55+.2*smooth((575-np.asarray(y, float))/50)), 1-smooth((x-25)/60)
    else:
        w = 1-smooth((376-x)/76)*.75, 1-smooth((440-x)/68)
    return s*(w[0]*(1-low)+w[1]*low)


def skin(x, y, front):
    """Fața dinspre habitaclu a tablei: la 8 mm în spatele panoului, mai puțin la belt."""
    return BACKLINE(np.clip(y, 300, 865))-shift(x, y, front)+GAP-5*smooth((np.asarray(y, float)-770)/50)


def refine(table, f, d, limit=.05):
    """Împarte muchiile pe care mutarea se abate de la linia dreaptă; altfel stratul de dedesubt ar străpunge stofa."""
    for _ in range(8):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        u, back = np.unique(e, axis=0, return_inverse=True)
        a, b = table[u[:, 0]], table[u[:, 1]]
        mid = (a+b)/2
        off = np.abs(d(mid)-(d(a)+d(b))/2) > limit
        if not off.any():
            break
        index = np.where(off, len(table)+np.cumsum(off)-1, -1)
        table = np.vstack([table, mid[off]])
        m = index[back.ravel()].reshape(3, -1).T
        out = [f[(m < 0).all(1)]]
        for tri, k in zip(f[(m >= 0).any(1)], m[(m >= 0).any(1)]):
            ring = [q for j in range(3) for q in (tri[j], k[j]) if q >= 0]
            start = next(j for j, q in enumerate(ring) if q in k)          # evantai dintr-un vârf nou, ca să nu iasă fețe nule
            ring = ring[start:]+ring[:start]
            out.append(np.array([[ring[0], ring[j], ring[j+1]] for j in range(1, len(ring)-1)]))
        f = np.vstack(out)
    return table, f


def move(atlas):
    """Mută vârfurile panourilor; normalele se reașează după noua pantă."""
    for front, ids in ((True, FRONT), (False, REAR)):
        for left in ids:
            for i, side in ((left, 1), (RIGHT[left], -1)):
                out = []
                for p in atlas.parts(i):
                    v, n, f, c, t = atlas.data_of(p)
                    table = np.hstack([q for q in (v, n, c, t) if q is not None])
                    table, f = refine(table, f, lambda q: shift(q[:, 0], q[:, 1], front))
                    v, n = table[:, :3], table[:, 3:6]
                    n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
                    k = 6+(0 if c is None else c.shape[1])
                    c, t = None if c is None else table[:, 6:k], None if t is None else table[:, k:]
                    x, y = v[:, 0], v[:, 1]
                    d = lambda a, b: shift(a, b, front)
                    gx, gy = (d(x+1, y)-d(x-1, y))/2*side, (d(x, y+1)-d(x, y-1))/2*side
                    # z' = z − side·d; normala se transformă cu inversa transpusă a matricei Jacobi.
                    m = n+np.c_[gx, gy, np.zeros(len(n))]*n[:, 2:3]
                    m /= np.linalg.norm(m, axis=1)[:, None]
                    w = v.copy()
                    w[:, 2] -= side*d(x, y)
                    out.append(atlas.primitive(p['material'], w, m, f, c, t))
                atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


OUTLINE = {
    True: ([(-832, 338, 30), (-838, 560, 60), (-838, 730, 30), (-823, 800, 12), (-820, 828, 8), (150, 828, 8), (152, 775, 10), (163, 752, 8), (162, 610, 8), (148, 588, 10), (146, 540, 60), (131, 440, 60), (112, 338, 24)],),
    False: ([(302, 338, 24), (296, 560, 60), (292, 828, 8), (1098, 828, 8), (1070, 776, 8), (1022, 766, 6), (1016, 716, 6), (985, 684, 30), (925, 636, 60), (880, 592, 60), (842, 536, 60), (806, 470, 60), (770, 338, 24)],)}
# Marginea exterioară a cantului, lângă tabla ușii.
EDGE = {True: [(-838, 330, 34), (-849, 560, 60), (-852, 700, 40), (-834, 800, 12), (-831, 834, 8), (172, 834, 8), (168, 700, 30), (162, 560, 60), (148, 440, 60), (124, 330, 24)],
        False: [(262, 330, 24), (244, 440, 60), (243, 760, 40), (236, 834, 8), (1128, 834, 8), (1104, 762, 20), (1040, 716, 30), (965, 660, 60), (892, 600, 60), (850, 540, 60), (812, 440, 60), (780, 330, 24)]}
HOLES = {
    True: [[(-392, 352, 22), (-430, 372, 22), (-452, 432, 24), (-330, 572, 20), (-296, 596, 20), (60, 596, 26), (76, 560, 26), (66, 400, 40), (30, 352, 30)],   # golul mare, prin care intră macaraua
           [(-700, 420, 14), (-655, 396, 12), (-588, 560, 12), (-690, 612, 14)],
           [(-452, 752, 10), (-452, 800, 10), (-330, 800, 10), (-330, 752, 10)], [(-300, 752, 10), (-300, 800, 10), (-178, 800, 10), (-178, 752, 10)],
           [(-150, 700, 8), (-150, 800, 10), (-20, 800, 10), (-20, 700, 8)], [(-800, 520, 8), (-800, 600, 8), (-764, 600, 8), (-764, 520, 8)],
           [(40, 700, 8), (40, 790, 8), (92, 790, 8), (92, 700, 8)]],
    False: [[(352, 352, 20), (346, 420, 20), (362, 520, 20), (430, 560, 24), (590, 560, 20), (604, 540, 16), (604, 440, 20), (590, 352, 20)],
            [(676, 380, 14), (676, 560, 16), (800, 560, 20), (752, 380, 16)], [(400, 700, 8), (400, 800, 8), (560, 800, 8), (560, 700, 8)],
            [(700, 660, 12), (700, 800, 8), (860, 800, 8), (860, 660, 12)], [(905, 716, 8), (905, 796, 8), (965, 796, 8), (965, 716, 8)]]}
DOTS = {True: [(-620, 700, 8), (-585, 700, 8), (-560, 720, 5), (110, 760, 7), (112, 600, 9), (100, 500, 7), (-740, 700, 10), (-740, 460, 7), (-520, 420, 8), (90, 640, 6), (-640, 360, 9), (-560, 356, 9), (-60, 640, 6)],
        False: [(330, 640, 8), (330, 600, 8), (1040, 796, 6), (980, 690, 6), (900, 690, 8), (700, 620, 8), (780, 610, 8), (640, 700, 0), (330, 460, 6)]}
# Trecerile din cant: lama opritorului și gura broaștei.
CUTS = {True: [([-875, 558, 784], [-826, 590, 824]), ([138, 662, 750], [182, 690, 824]), ([143, 632, 750], [182, 718, 779.5])], False: [([225, 587, 784], [322, 637, 826])]}


def sheet(front, bolts, pads, straps=()):
    """Tablă de 1,2 mm cu goluri răsfrânte, nervuri și cant spre exterior."""
    ins = poly(OUTLINE[front][0], 10)
    holes = [poly(h, 10) for h in HOLES[front]]
    dots = [disc(p[:2], p[2], 24) for p in DOTS[front] if p[2]]+[disc(b, 4.2, 20) for b in bolts]
    keep = [disc(b, 15, 32) for b in bolts]+[bar(a, b, 15) for a, b in straps]   # în jurul prinderilor rămâne tablă
    cut = joined(holes)-joined(keep)
    plate = up(ins-cut-joined(dots), 0, 1.2)
    lips = up((cut.offset(1.2)-cut)^ins, .2, 4.5)
    # Nervuri ambutisate: benzi paralele cu marginile golurilor.
    beads = []
    for line in ([[(-770, 640), (-600, 640)], [(-800, 440), (-790, 380), (-700, 354), (-540, 354)], [(-740, 732), (-480, 732)], [(-140, 660), (40, 660)], [(-420, 700), (-180, 700)]] if front else
                 [[(330, 690), (380, 660), (560, 640)], [(700, 640), (880, 650)], [(330, 380), (330, 560)], [(300, 780), (380, 780)]]):
        beads.append(up(trail(line, 6)-cut.offset(3)-joined([d.offset(3) for d in dots]), 1, 4.2))
    # Cantul: trapez între conturul tablei și marginea ușii.
    skirt = band_between(ins, poly(EDGE[front], 10), front)
    s = union([plate, lips, *beads, *(up(disc(b, 11, 32), .8, 1.2+h)-pin(b, -1, h+3, 4.2) for b, h in pads)])
    s = s.refine_to_length(13)
    s = union([bend(s, lambda x, y: skin(x, y, front)), skirt])
    out = [box(*c) for c in CUTS[front]]
    if not front:                                          # gura broaștei din spate stă la 50°, ca broasca
        out.append(box([-34, -46, -40], [5, 46, 44]).rotate([0, 0, -58.4]).translate([1068.2, 723, 782]))
    return s-union(out)


def band_between(inner, outer, front, n=220):
    """Fâșie de tablă între două contururi închise, la același unghi."""
    def ring(c, k):
        c = c.offset(-k, JoinType.Round, 2, 24) if k else c
        q = np.asarray(max(c.to_polygons(), key=len), float)
        q = np.vstack([q, q[:1]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        t = np.linspace(0, s[-1], 3000)
        d = np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]
        return d
    a = ring(inner, 0)
    # Pas uniform pe conturul interior; perechea este cel mai apropiat punct de pe exterior, monoton.
    a = a[np.linspace(0, len(a)-1, n, endpoint=False).astype(int)]
    g = np.roll(a, -1, 0)-np.roll(a, 1, 0)
    g /= np.linalg.norm(g, axis=1)[:, None]
    area2 = np.sum(a[:, 0]*np.roll(a[:, 1], -1)-np.roll(a[:, 0], -1)*a[:, 1])
    o = np.c_[g[:, 1], -g[:, 0]]*np.sign(area2)
    b = ring(outer, 0)
    from scipy.spatial import cKDTree
    # Parametrul pe exterior crește monoton și este netezit, ca să nu se adune toate laturile într-un colț.
    N = len(b)-1
    k = cKDTree(b).query(a)[1].astype(float)
    k = k[0]+np.cumsum(np.r_[0, (np.diff(k)+N/2)%N-N/2])
    turn = np.sign(k[-1]-k[0])*N
    k = np.maximum.accumulate(k*np.sign(turn))*np.sign(turn)
    w = np.hanning(2*WIDE+1)/np.hanning(2*WIDE+1).sum()
    k = np.convolve(np.r_[k[-WIDE:]-turn, k, k[:WIDE]+turn], w, 'valid')
    e = b[np.round(k).astype(int) % N]
    za = skin(a[:, 0], a[:, 1], front)
    ze = np.maximum(za+6, 792)
    ze = np.where(a[:, 1] > 790, np.maximum(za+2, np.minimum(ze, 776)), ze)
    rows = [np.c_[a, za], np.c_[e, ze], np.c_[e-o*1.2, ze], np.c_[a-o*1.2, za+1.2]]
    return loft([[r[k] for r in rows] for k in range(n)], True)


def update(atlas, front_mounts, rear_mounts):
    move(atlas)
    for front, mounts in ((True, front_mounts), (False, rear_mounts)):
        s = sheet(front, *mounts)
        for i, side in zip(SKINS[front], (1, -1)):
            node = atlas.g['nodes'][i]
            new = atlas.primitive(15, *merge(mesh(s if side > 0 else flip(s), 34)))
            atlas.g['meshes'][node['mesh']]['primitives'] = [*atlas.parts(i), new]
