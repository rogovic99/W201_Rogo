"""Fețele de uși: panou turnat, cotieră, buzunar, mânere, comenzi. Estimări în mm glTF.

Proporții după panoul spate demontat 42673 și ușile deschise din trei mașini (docs/V35.md).
Construim partea stângă, cu fața spre habitaclu (−Z). Dreapta este oglindită.
Relieful este o suprafață de înălțimi h(x, y), măsurată de la planul stofei spre habitaclu.
"""
import numpy as np
from manifold3d import CrossSection, Manifold, Mesh, JoinType
from solid import cylinder, hull, loft, merge, mesh, rounded, smooth_path

REAR = 992                       # decalajul dintre aceleași repere pe ușa spate și pe ușa față
LEATHER, MATT, BLACK, CLOTH, PIPING, THREAD, CHROME, WHITE, STEEL = 43, 35, 30, 220, 192, 193, 32, 46, 77

SIDES = {'față stânga': (881, 1), 'față dreapta': (875, -1), 'spate stânga': (893, 1), 'spate dreapta': (887, -1)}
LABELS = {}
for name, (i, _) in SIDES.items():
    front = 'față' in name
    LABELS.update({
        i: f'Panou {name} turnat, cu inserție de stofă și tiv cu două cusături',
        i+1: f'Cotieră {name} turnată în panou, cu mâner de tragere curbat',
        i+2+front: f'Ramă trapezoidală {name}, cu clapetă cromată și locaș adânc',
        i+3+front: f'Buton de blocare {name}, cu ghidaj în bordura panoului',
    })
    LABELS[i+2 if front else i+4] = (f'Buzunar de hărți {name} gol, în formă de L' if front
                                     else f'Comutator basculant {name}, vertical pe stofă')

# Contururi, în sensul acelor de ceas sau invers, după fotografii.
OUTLINE = {
    True: [(-786, 832), (-757, 866), (148, 866), (148, 716), (130, 712), (114, 698), (112, 652), (128, 638), (146, 634), (147, 520), (139, 460),
           (124, 390), (113, 340), (98, 309, 20), (-762, 309, 46), (-784, 420, 200), (-792, 540, 200)],
    False: [(288, 866), (1100, 866), (1068, 779), (1045, 781), (1014, 772), (1008, 745), (1014, 717), (1022, 710), (1008, 696), (962, 676, 60),
            (922, 644, 90), (878, 608, 120), (838, 552, 200), (803, 492, 200), (774, 420, 200), (742, 309, 16), (300, 309, 26), (290, 560, 100)],
}
CLOTH_EDGE = {
    True: [(90, 739), (-690, 739), (-737, 704), (-757, 632), (-760, 548), (-748, 505), (-735, 400), (-404, 400), (-411, 500), (-460, 630),
           (-453, 651), (-430, 670), (90, 634)],
    False: [(990, 737), (408, 737), (366, 706), (340, 632), (338, 556), (353, 516), (376, 502), (562, 484), (583, 495), (581, 516),
            (535, 625), (541, 651), (560, 669), (858, 642), (882, 656), (952, 710)],
}
# Piciorul cotierei; coama este obținută din pantele flancurilor.
FOOT = {
    True: [(112, 622), (-432, 660), (-450, 634), (-400, 500), (-383, 440), (-383, 250), (96, 250), (104, 340)],
    False: [(862, 630), (557, 661), (539, 633), (584, 505), (789, 470)],
}
# Convexul folosit la pante. La ușa față, capătul dinspre buzunar este frânt și se adaugă separat.
WEDGE = {True: [(112, 622), (-600, 672), (-600, 200), (94, 200), (104, 340)], False: FOOT[False]}
SLOPES = {True: [3., 99., 9., 3., 2.4], False: [3., 2.2, 1.7, 1.9, 1.9]}


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def smin(a, b, k):
    t = np.maximum(k-np.abs(a-b), 0)/k
    return np.minimum(a, b)-t*t*k/4


def inside(poly, x, y):
    """Distanța cu semn până la contur, pozitivă în interior."""
    p = np.asarray(poly, float)
    q = np.stack([x, y], -1)
    best, flag = np.full(x.shape, np.inf), np.zeros(x.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        d = b-a
        t = np.clip(((q-a)@d)/(d@d), 0, 1)
        best = np.minimum(best, np.linalg.norm(q-a-t[..., None]*d, axis=-1))
        cross = (a[1] > y) != (b[1] > y)
        if a[1] != b[1]:
            flag ^= cross & (x < a[0]+(y-a[1])/(b[1]-a[1])*d[0])
    return np.where(flag, best, -best)


def prism(poly, x, y, slopes, k=9):
    """Trunchi de piramidă cu flancuri înclinate diferit, racordate."""
    p = np.asarray(poly, float)
    area = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
    out = None
    for a, b, s in zip(p, np.roll(p, -1, 0), slopes):
        d = (b-a)/np.linalg.norm(b-a)*np.sign(area)
        h = ((y-a[1])*d[0]-(x-a[0])*d[1])*s
        out = h if out is None else smin(out, h, k)
    return out


def section(poly):
    """Secțiune plană, indiferent de sensul conturului."""
    p = np.asarray(poly, float)
    area = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
    return CrossSection([(p if area > 0 else p[::-1]).tolist()])


def round_poly(poly, r):
    """Contur cu fiecare colț racordat; un al treilea număr în punct înlocuiește raza r."""
    p = np.array([q[:2] for q in poly], float)
    radius = [q[2] if len(q) > 2 else r for q in poly]
    out = []
    for a, b, c, k in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0), radius):
        u, w = (a-b)/np.linalg.norm(a-b), (c-b)/np.linalg.norm(c-b)
        half = np.arccos(np.clip(u@w, -1, 1))/2
        cut = min(k/np.tan(half), .49*np.linalg.norm(a-b), .49*np.linalg.norm(c-b))
        if np.pi/2-half < .02:
            out.append(b[None])
            continue
        k = cut*np.tan(half)
        center = b+(u+w)/np.linalg.norm(u+w)*k/np.sin(half)
        s, e = b+u*cut-center, b+w*cut-center
        turn = np.arctan2(s[0]*e[1]-s[1]*e[0], s@e)
        g = np.linspace(0, turn, max(3, int(abs(turn)*max(k, 4)/2.2)))
        out.append(center+np.c_[s[0]*np.cos(g)-s[1]*np.sin(g), s[0]*np.sin(g)+s[1]*np.cos(g)])
    return section(np.vstack(out)).to_polygons()[0]


def curve(x, xs, ys):
    """Interpolare Hermite monotonă, fără cute la reperele de cotă."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(xs), np.diff(ys)/np.diff(xs)
    m = np.r_[d[0], np.where(d[1:]*d[:-1] > 0, 2*d[1:]*d[:-1]/np.where(d[1:]+d[:-1] == 0, 1, d[1:]+d[:-1]), 0), d[-1]]
    x = np.clip(x, xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x, 'right')-1, 0, len(h)-1)
    u = (x-xs[i])/h[i]
    return ((1+2*u)*(1-u)**2*ys[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*ys[i+1]+u*u*(u-1)*h[i]*m[i+1])


class Card:
    def __init__(self, front):
        self.front = front
        self.outline = round_poly(OUTLINE[front], 9)
        self.cloth = round_poly(CLOTH_EDGE[front], 22)
        self.shift = 0 if front else REAR

    def plane(self, x, y):
        """Planul stofei: curbura ușii pe X și înclinarea spre geam pe Y."""
        x = x-self.shift
        lift = curve(x, [-800, -650, -450, -250, -50, 150], [-7, -5, -2, -1, 0, 0]) if self.front else -1-6*smooth((x+REAR-770)/110)
        return lift+self.lean(y)

    @staticmethod
    def lean(y):
        return curve(y, [300, 400, 560, 640, 690, 739, 800, 866], [780, 780, 783, 784, 783, 779, 762, 744])

    def strip(self, x, y):
        """Bordura de sus, rotunjită spre geam."""
        base = self.plane(x, y)-self.lean(y)
        if self.front:
            base = base+15*smooth((-535-x)/85)      # loc pentru capătul bordului
        return base+curve(y, [300, 700, 727, 739, 755, 780, 805, 825, 838, 848, 856, 861, 866],
                          [1205, 805, 779, 769.5, 761, 748, 735, 724.5, 718.5, 715.5, 716, 719, 727])

    def crown(self, x, y):
        """Înălțimea feței cotierei, care scade spre marginea de jos."""
        return curve(y, [300, 412, 470, 610, 680], [20, 26, 38, 58, 58.1]) if self.front else curve(y, [460, 610, 680], [44, 58, 58.1])

    @staticmethod
    def end(y):
        return np.interp(y, [250, 445, 500, 634, 672], [-421, -387, -400, -450, -464])

    def bulge(self, x, y):
        h = prism(WEDGE[self.front], x, y, SLOPES[self.front])
        if self.front:
            end = x-self.end(y)
            h = smin(h, end*curve(y, [430, 540], [8, 1.7]), 9)
        h = smin(h, self.crown(x, y), 12)
        if self.front:
            # Treapta de sub cotieră: un câmp retras, cu colțuri rotunjite, deschis spre buzunar.
            field = [(-12, 455), (-620, 484), (-620, 425), (-420, 414), (6, 382)]
            d = prism(field, x, y, [1, 1, 1, 1, 1], 14)
            low = np.interp(y, [380, 478], [6, 13])
            h = h-low*smooth(d/11+.15)
        return h

    def height(self, x, y):
        edge = inside(self.outline, x, y)
        cloth = inside(self.cloth, x, y)
        # Rama turnată stă cu 6 mm peste stofă; marginea panoului se rotunjește spre tablă.
        frame = 6*smooth(-(cloth-1)/11)
        if self.front:
            frame -= 9*smooth((34-edge)/26)*smooth((765-y)/80)
        else:
            # Câmpul jos, ridicat cu 9 mm, sub linia care urcă spre balamale.
            line = np.interp(x, [334, 782], [517, 452])
            field = smin(line-y, smin(edge-24, 60+0*x, 5), 12)
            frame += 9*smooth(field/10)
            frame -= 11*smooth((334-x)/44)*smooth((765-y)/80)
        h = frame-8*smooth(1-edge/7)*smooth((858-y)/10)
        h = np.maximum(h, self.bulge(x, y)) if self.front else -smin(-h, -self.bulge(x, y), 7)
        z = self.plane(x, y)-h
        # Bordura de sus se racordează cu o scobitură în ramă.
        top = self.strip(x, y)+8*smooth(1-edge/7)*smooth((858-y)/10)
        return smin(z, top, 16)

    def back(self, x, y):
        """Spatele plăcii, la distanță de geam, broască și motor."""
        return np.minimum(self.plane(x, y)+1.5, self.strip(x, y)+21)

    def normal(self, x, y, e=.35):
        gx = (self.height(x+e, y)-self.height(x-e, y))/(2*e)
        gy = (self.height(x, y+e)-self.height(x, y-e))/(2*e)
        n = np.stack([gx, gy, -np.ones_like(gx)], -1)
        return n/np.linalg.norm(n, axis=-1)[..., None]

    def grid(self, step=3.):
        """Rețea ale cărei linii urmează muchiile oblice, ca să nu iasă în trepte."""
        lo, hi = self.outline.min(0)-6, self.outline.max(0)+6
        line = lambda *p: (lambda q: np.interp(q, *np.array(sorted(p), float).T))
        flat = lambda k: (lambda q: k+0*q)
        if self.front:
            rows = [flat(lo[1]), line((6, 382), (-420, 414)), line((-12, 455), (-620, 484)), line((112, 622), (-432, 660)), flat(739), flat(hi[1])]
            cols = [flat(lo[0]), self.end, flat(108), flat(hi[0])]
        else:
            step_ = line((334, 517), (782, 452))
            rows = [flat(lo[1]), step_, lambda q: np.maximum(line((789, 470), (584, 505))(q), step_(q)+16),
                    line((862, 630), (557, 661)), flat(739), flat(hi[1])]
            cols = [flat(lo[0]), line((633, 539), (505, 584)), line((630, 862), (470, 789), (309, 736)), flat(hi[0])]
        def spread(lines, at):
            k = np.array([float(l(np.array(at))) for l in lines])
            return np.unique(np.concatenate([np.linspace(a, b, max(2, round((b-a)/step))) for a, b in zip(k, k[1:])])), k
        (us, ku), (vs, kv) = spread(cols, 560.), spread(rows, -300. if self.front else 700.)
        U, V = np.meshgrid(us, vs)
        X, Y = U.copy(), V.copy()

        def blend(lines, k, t, q):
            f = np.stack([l(q) for l in lines])
            i = np.clip(np.searchsorted(k, t, 'right')-1, 0, len(k)-2)
            w = (t-k[i])/(k[i+1]-k[i])
            return np.take_along_axis(f, i[None], 0)[0]*(1-w)+np.take_along_axis(f, i[None]+1, 0)[0]*w
        for _ in range(12):
            X, Y = blend(cols, ku, U, Y), blend(rows, kv, V, X)
        return X, Y

    def slab(self):
        """Corp închis între relief și spate, pe o rețea regulată, simplificat unde e neted."""
        X, Y = self.grid()
        m, n = X.shape
        top = np.c_[X.ravel(), Y.ravel(), self.height(X, Y).ravel()]
        low = np.c_[X.ravel(), Y.ravel(), self.back(X, Y).ravel()]
        g = np.arange(m*n).reshape(m, n)
        a, b, c, d = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel()
        up = np.vstack([np.c_[a, c, b], np.c_[a, d, c]])                   # spre −Z
        rim = np.r_[g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]
        nxt = np.roll(rim, -1)
        k = m*n
        f = np.vstack([up, up[:, ::-1]+k, np.c_[rim, nxt, nxt+k], np.c_[rim, nxt+k, rim+k]])
        s = Manifold(Mesh(np.vstack([top, low]).astype('f4'), f.astype('u4')))
        assert s.status().name == 'NoError' and s.volume() > 0, (s.status(), s.volume())
        return s.simplify(.07)

    def skin(self, solid):
        """Normale din relief pe față; restul, după unghi."""
        m = solid.to_mesh()
        v, f = np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(int)
        on = np.abs(v[:, 2]-self.height(v[:, 0], v[:, 1])) < .25
        front = on[f].all(1)
        p = v[f]
        nz = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
        front &= nz[:, 2] < -1e-3*np.linalg.norm(nz, axis=1)
        a = np.unique(f[front])
        remap = np.zeros(len(v), int)
        remap[a] = np.arange(len(a))
        face = (v[a], self.normal(v[a, 0], v[a, 1]), remap[f[front]])
        from solid import shade
        return face, shade(v, f[~front], 38)


def column(poly):
    return section(poly).extrude(400).translate([0, 0, 500])


def walk(poly, step):
    p = np.vstack([poly, poly[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    k = np.arange(0, s[-1], s[-1]/round(s[-1]/step))
    return np.c_[np.interp(k, s, p[:, 0]), np.interp(k, s, p[:, 1])]


def ring(card, inset, w, lift, step=9):
    """Cordon lat, ușor bombat, așezat pe relief de-a lungul tivului."""
    q = walk(section(card.cloth).offset(-inset, JoinType.Round, 2, 40).to_polygons()[0], step)
    t = np.roll(q, -1, 0)-np.roll(q, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.c_[-t[:, 1], t[:, 0]]
    rings = []
    for u, l in ((-w/2, -2.5), (-w/2, .1), (-w/3, lift*.8), (0, lift), (w/3, lift*.8), (w/2, .1), (w/2, -2.5)):
        p = q+side*u
        rings.append(np.c_[p, card.height(p[:, 0], p[:, 1])-l])
    return loft(np.array(rings).transpose(1, 0, 2), True)


def stitches(card, inset, lift, keep, pitch=5.2, length=3.5):
    q = walk(section(card.cloth).offset(-inset, JoinType.Round, 2, 40).to_polygons()[0], pitch)
    q = q[keep(q[:, 0], q[:, 1])]
    t = np.zeros((len(q), 2))
    c = np.vstack([card.cloth, card.cloth[:1]])
    for k, a in enumerate(q):
        d = c[1:]-c[:-1]
        s = np.clip(((a-c[:-1])*d).sum(1)/np.maximum((d*d).sum(1), 1e-9), 0, 1)
        j = np.linalg.norm(a-c[:-1]-s[:, None]*d, axis=1).argmin()
        t[k] = d[j]/np.linalg.norm(d[j])
    side = np.c_[-t[:, 1], t[:, 0]]
    z = card.height(q[:, 0], q[:, 1])-lift
    v, f = [], []
    # Fir cu secțiune triunghiulară, îngropat la capete.
    for e, w, h in ((-.5, 0, -.5), (-.28, .5, -.2), (-.28, 0, .45), (-.28, -.5, -.2), (.28, .5, -.2), (.28, 0, .45), (.28, -.5, -.2), (.5, 0, -.5)):
        p = q+t*e*length+side*w
        v.append(np.c_[p, z-h])
    v = np.stack(v, 1)
    pattern = [(0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2), (2, 5, 6), (2, 6, 3), (7, 5, 4), (7, 6, 5)]
    f = (np.arange(len(q))[:, None, None]*8+np.array(pattern)[None]).reshape(-1, 3)
    n = np.zeros_like(v)
    n[..., 2] = -1
    n[:, [1, 4], :2] = side[:, None]*.8
    n[:, [3, 6], :2] = -side[:, None]*.8
    n /= np.linalg.norm(n, axis=2)[..., None]
    v, n = v.reshape(-1, 3), n.reshape(-1, 3)
    p = v[f]
    flip = (np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])*n[f].mean(1)).sum(1) < 0
    f[flip] = f[flip][:, ::-1]
    return v, n, f


def frame_of(card, x, y):
    """Reper pe panou: a spre spate, b în sus pe suprafață, w spre habitaclu."""
    b = np.array([0, 24., card.strip(x, y+12)-card.strip(x, y-12)])
    b /= np.linalg.norm(b)
    a = np.array([1., 0, 0])
    w = np.array([0, b[2], -b[1]])
    return np.c_[a, b, w, [x, y, card.strip(np.array(x), np.array(y))]]


def lay(solid, m):
    """Aplică reperul; oglindirea întoarce fețele automat."""
    return solid.transform(np.asarray(m, float).tolist())


def plate_poly(grow=0):
    # Ramă trapezoidală: capătul spre spate, unde intră mânerul, este tăiat oblic.
    return section(round_poly([(-82, -31), (82, -31), (56, 31), (-82, 31)], 8)).offset(grow, JoinType.Round, 2, 40)


def slab2(section, lo, hi, bevel=0):
    """Extrudare pe w între lo și hi, cu muchia de sus teșită."""
    if not bevel:
        return section.extrude(hi-lo).translate([0, 0, lo])
    parts = [section.extrude(hi-lo-bevel).translate([0, 0, lo])]
    for t in (.35, .7, 1):
        parts.append(section.offset(-bevel*(1-np.sqrt(1-t*t*.98)), JoinType.Round, 2, 40).extrude(hi-lo-bevel+bevel*t).translate([0, 0, lo]))
    return Manifold.batch_boolean(parts, __import__('manifold3d').OpType.Add)


def poly(points, r):
    return section(round_poly(points, r))


def handle(card):
    """Rama neagră și clapeta. Locașul are fund înclinat, ca în 36620."""
    m = frame_of(card, -514+card.shift, 789)
    grip = poly([(18, -20), (65, -20), (48, 20), (18, 20)], 5)
    cup = poly([(-75, -22), (10, -22), (10, 22), (-75, 22)], 7)
    body = slab2(plate_poly(), -2, 5, 3)+slab2(cup.offset(2.2, JoinType.Round, 2, 40), -17, 1)+slab2(grip.offset(2, JoinType.Round, 2, 40), -15, 1)
    body -= slab2(cup, -15, 9)
    body -= slab2(grip, -13, 9)
    # Buza care înconjoară locașul clapetei.
    lip = slab2(cup.offset(2.6, JoinType.Round, 2, 40), 3, 6.2, 1)-slab2(cup, -2, 9)
    lever = poly([(7, 19), (7, -19), (-68, -19), (-68, -8), (-27, -7), (-17, 3), (-10, 19)], 3.2)
    lever = slab2(lever, 0, 5, 2.4)
    # Clapeta se retrage spre vârf, ca degetele să intre în spatele ei.
    lever = lever.warp_batch(lambda v: np.c_[v[:, :2], v[:, 2]+1.5+np.clip(-v[:, 0]-10, 0, 60)*.02])
    lever += cylinder([2, -21, 1.5], [2, 21, 1.5], 2.4, n=20)
    return {BLACK: [lay(body+lip, m)], CHROME: [lay(lever, m)]}, m, grip


def pull(card, m):
    """Mânerul A 201 810 04 51: lamă plată spre habitaclu, deschisă într-o talpă rombică pe coama cotierei."""
    s = card.shift-REAR
    target, inward = (m@np.array([43, 1, 0, 1.]))[:3], -m[:3, 2]/np.linalg.norm(m[:3, 2])
    # Marginea din spate, marginea din față, fața dinspre habitaclu, grosimea (0 = până în cotieră), raza muchiei.
    rows = [((633, 605), (579, 604), 703, 0, 6), ((628, 622), (569, 621), 699, 0, 6), ((623, 637), (562, 635), 696, 0, 6),
            ((594, 645), (557, 645), 694, 34, 6.5), ((584, 659), (553, 656), 691.5, 23, 7), ((576, 676), (549, 667), 689.5, 19.5, 7),
            ((562.5, 706), (536.5, 696), 687.5, 18, 7), ((548.5, 737), (523.5, 727), 687, 17, 7)]
    across, depth, centers, sizes = [], [], [], []
    for a, f, z, thick, r in rows:
        a, f = np.array([a[0]+s, a[1]], float), np.array([f[0]+s, f[1]], float)
        if not thick:
            line = a+(f-a)*np.linspace(0, 1, 9)[:, None]
            thick = min(card.height(*line.T).max()+2, 744)-z
        across.append([*(a-f)/np.linalg.norm(a-f), 0])
        depth.append([0, 0, 1])
        centers.append([*(a+f)/2, z+thick/2])
        sizes.append((np.linalg.norm(a-f), thick, r))
    # Cotul de sus: racord între direcția lamei și intrarea în ramă.
    first = np.array(centers[-1])
    corner = target-inward*(target[2]-first[2])/inward[2]
    along = (corner-first)/np.linalg.norm(corner-first)
    side = np.cross(along, inward)
    side *= np.sign(side@np.array(across[-1]))/np.linalg.norm(side)
    a, c = corner-19*along, corner+19*inward
    for u in [*np.linspace(0, 1, 9), None]:
        centers.append(target+5*inward if u is None else (1-u)**2*a+2*u*(1-u)*corner+u*u*c)
        tangent = inward if u is None else (1-u)*along+u*inward
        flat = np.cross(tangent/np.linalg.norm(tangent), side)
        across.append(side)
        depth.append(flat*np.sign(flat@(inward-along)))
        sizes.append((21, 14, 6) if u is None else (25-3*u, 16.5-2*u, 6.8))
    data = np.c_[across, depth, centers, sizes]
    # Rânduri dese între repere, netezite ușor, ca vinilul turnat.
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(data[:, 6:9], axis=0), axis=1)+.35*np.abs(np.diff(data[:, 9])))]
    q = np.linspace(0, k[-1], 110)
    data = np.array([np.interp(q, k, c) for c in data.T]).T
    for _ in range(6):
        data[1:-1] = (data[:-2]+2*data[1:-1]+data[2:])/4
    unit = lambda v: v/np.linalg.norm(v)
    ring = lambda d, g=0: d[6:9]+(lambda o: o[:, :1]*unit(d[:3])+o[:, 1:]*unit(d[3:6]))(rounded(d[9]-2*g, d[10]-2*g, min(d[11]-g*.6, .46*min(d[9], d[10])), 7))
    down = unit(data[0, 6:9]-data[3, 6:9])*[1, 1, 0]
    rings = [ring(data[0], g)+down*h for g, h in [(9, 5), (5, 4.6), (2.6, 3.6), (1, 2), (.25, .8)]]
    return loft(rings+[ring(d) for d in data])


def lock(card):
    """Buton cu striuri, la capătul dinspre spate la ușa față și spre balamale la ușa spate."""
    x, z = (110, 734) if card.front else (371, 733)
    lo = 862
    grommet = cylinder([x, lo-3, z], [x, 867.6, z], 9.5, 8.5, 32)+cylinder([x, 867.5, z], [x, 868.6, z], 8.5, 7, 32)
    a = np.linspace(0, 2*np.pi, 60, endpoint=False)
    rings = [np.c_[x+r*np.cos(a), np.full(60, y), z+r*np.sin(a)] for y, r in
             [(846, 3.4), (868, 3.4), (869, 3.6)]+[(y+d, 4.9-(y-870)*.02-g) for y in np.arange(870, 890, 2.) for d, g in ((0, .5), (.5, 0), (1.5, 0))]+[(891, 4.3), (894, 4.1), (895.4, 3.2), (896, 1.6)]]
    return {BLACK: [grommet, loft(rings)]}


def switch(card):
    """Comutator basculant montat vertical, cu simbol de geam, după ușa spate fotografiată."""
    x, y = 428, 612
    dz = float(card.plane(np.array(x), np.array(y+25))-card.plane(np.array(x), np.array(y-25)))/50
    b = np.array([0, 1, dz])/np.hypot(1, dz)
    m = np.c_[[1., 0, 0], b, [0, b[2], -b[1]], [x, y, float(card.plane(np.array(x), np.array(y)))]]
    outer, hole = poly([(-17, -31), (17, -31), (17, 31), (-17, 31)], 4), poly([(-10.5, -23), (10.5, -23), (10.5, 23), (-10.5, 23)], 2)
    frame = slab2(outer, -2, 5, 2)-slab2(hole, 1, 9)
    # Clapa basculantă este concavă: capetele ies, mijlocul coboară.
    rows = []
    for v in np.linspace(-22.2, 22.2, 13):
        top = 4.2+3.2*(v/22.2)**2
        rows.append([(-10, v, 0), (10, v, 0), (10, v, top-.7), (9.3, v, top), (-9.3, v, top), (-10, v, top-.7)])
    rocker = loft(rows)
    level = lambda v: 4.2+3.2*(v/22.2)**2
    marks = []
    for sign in (1, -1):
        for e in (1, -1):
            p, q = np.array([0, sign*16.2]), np.array([e*4, sign*12.6])
            d = (q-p)/np.linalg.norm(q-p)
            n = np.array([-d[1], d[0]])*.55
            marks.append(hull([[*(c+k*n), level(c[1])+h] for c in (p, q) for k in (1, -1) for h in (-.6, .15)]))
    window = np.array([(-4.4, -4.4), (4.4, -4.4), (4.4, 2), (1, 4.4), (-4.4, 4.4)])
    s = section(window)
    marks.append((s-s.offset(-1, JoinType.Miter)).extrude(.9).translate([0, 0, level(0)-.6]))
    return {BLACK: [lay(frame, m), lay(rocker, m)], WHITE: [lay(k, m) for k in marks]}


def pocket(card):
    """Buzunar în L, gol, după 10323 și 36589. Fața continuă câmpul jos al panoului."""
    edge = [(-390.5, 452), (-690, 471), (-728, 482), (-752, 506), (-764, 552), (-794, 552), (-790, 440, 200), (-764, 311, 40), (-413.5, 311)]
    outer = round_poly(edge, 5)

    def face(x, y, inset=0):
        end = inside([(-300, 700), (-300, 311), *[p for p in [(-764, 311), (-790, 440), (-794, 552)]], (-795, 700)], x, y)-inset
        d = curve(y, [300, 412, 450, 480, 552], [20, 26, 34, 33, 15])-inset
        # Muchia de jos este teșită, iar capătul dinspre balamale coboară spre panou.
        h = smin(d, 4+2.6*np.maximum(end, 0), 14)
        return card.plane(x, y)-np.maximum(h, .5)

    lo, hi = outer.min(0)-3, outer.max(0)+3
    xs, ys = np.arange(lo[0], hi[0], 4.), np.arange(lo[1], hi[1], 3.5)
    X, Y = np.meshgrid(xs, ys)

    def field(top, low):
        m, n = X.shape
        g = np.arange(m*n).reshape(m, n)
        a, b, c, d = g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel()
        up = np.vstack([np.c_[a, c, b], np.c_[a, d, c]])
        rim = np.r_[g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]
        nxt, k = np.roll(rim, -1), m*n
        f = np.vstack([up, up[:, ::-1]+k, np.c_[rim, nxt, nxt+k], np.c_[rim, nxt+k, rim+k]])
        s = Manifold(Mesh(np.vstack([np.c_[X.ravel(), Y.ravel(), q.ravel()] for q in (top, low)]).astype('f4'), f.astype('u4')))
        assert s.status().name == 'NoError' and s.volume() > 0
        return s
    solid = field(face(X, Y), card.plane(X, Y)+.4).simplify(.05) ^ column(outer)
    # Golul: pereți de 3 mm, deschis sus și în spate, unde se închide lângă cotieră.
    hollow = field(np.minimum(face(X, Y, 3)+3, card.plane(X, Y)-.2), card.plane(X, Y)+3)
    mouth = section([(-394, 700), (-770, 700), (-761, 552), (-764, 465), (-752, 380), (-742, 345), (-725, 322), (-415, 322)])
    return solid-(hollow ^ mouth.extrude(400).translate([0, 0, 500]))


def build(front):
    card = Card(front)
    body = card.slab() ^ column(card.outline)
    plate, m, _ = handle(card)
    # Decupajul din spatele ramei și trecerea butonului.
    body -= lay(plate_poly(-6).extrude(80).translate([0, 0, -50]), m)
    body -= cylinder([110 if front else 371, 840, 734], [110 if front else 371, 880, 734], 6.5, n=28)
    foot = round_poly(FOOT[front], 6)
    tool = column(foot)
    if front:
        # Tăietura urmează linia înclinată de sub cotieră.
        line = section([(-700, 487), (300, 440), (300, 900), (-700, 900)])
        tool ^= line.extrude(400).translate([0, 0, 500])
    rest = body-tool
    stuff = column(card.cloth)
    fabric, shell = rest ^ stuff, rest-stuff
    out = {}
    face, sides = card.skin(shell)
    out[0] = {LEATHER: [face, sides]}
    face, sides = card.skin(fabric)
    v, n, f = face
    out[0][CLOTH] = [face]
    out[0][LEATHER].append(sides)
    grip = pull(card, m)
    face, sides = card.skin(body ^ tool)
    out[1] = {LEATHER: [face, sides, mesh(grip, 50)]}
    # Tivul lipsește unde e acoperit de buzunar sau de talpa mânerului.
    seam = ring(card, -3.2, 7.5, 1.7)
    if front:
        cover = section([(-900, 200), (-380, 200), (-388, 440), (-900, 440)]).extrude(400).translate([0, 0, 500])
        seam -= cover
    out[0][PIPING] = [mesh(seam, 50)]
    keep = lambda x, y: (y > 446) | (not front)
    out[0][THREAD] = [stitches(card, i, 1.45, keep) for i in (-1.4, -5.)]
    k = 3 if front else 2
    out[k] = {a: [mesh(s, 40) for s in b] for a, b in plate.items()}
    out[k+1] = {a: [mesh(s, 40) for s in b] for a, b in lock(card).items()}
    if front:
        out[2] = {MATT: [mesh(pocket(card), 40)]}
    else:
        out[4] = {a: [mesh(s, 35) for s in b] for a, b in switch(card).items()}
    return out


def update(atlas):
    for front in (True, False):
        parts = build(front)
        for name, (base, sign) in SIDES.items():
            if ('față' in name) != front:
                continue
            for k, group in parts.items():
                rows = []
                for material, items in group.items():
                    v, n, f = merge(*items)
                    uv = .5+np.c_[v[:, 0]-(-330 if front else 690), 600-v[:, 1]]/1240 if material == CLOTH else None
                    if sign < 0:
                        v, n, f = v*[1, 1, -1], n*[1, 1, -1], f[:, ::-1]
                    rows.append(atlas.primitive(material, v, n, f, uv=uv))
                atlas.parts(base+k)[:] = rows
    return LABELS
