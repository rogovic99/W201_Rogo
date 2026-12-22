"""Barele de protecție: înveliș, bandă în două trepte, linie cromată, spoiler cu fante înguste și bandourile din spatele roților.

Fiecare nivel Y are propriul contur în plan: linia din față, colțul (Bézier) și latura.
Coloanele nivelurilor: Y, retragerea frontală, retragerea laterală. Milimetri. Cotele X și Y sunt citite din desenul cotat
de fabrică suprapus peste model, iar retragerile benzii din fotografii laterale (estimat, ±5 mm).
"""
import numpy as np
from manifold3d import CrossSection, Manifold, Mesh, OpType
from sides import hem
from skin import body, ramp, warp, write
from solid import box, hull

CLADDING, BLACK, CHROME, RUBBER = 22, 185, 177, 178
OP = OpType.Add

FRONT = dict(sign=-1, nose=2209, side=lambda dx: 817-7e-4*np.maximum(dx, 0)**2, at=1780, corner=126, run=125)
REAR = dict(sign=1, nose=2217, side=lambda dx: 754-.16*dx-1.2e-4*np.maximum(dx, 0)**2, at=1970, corner=112, run=118)

BAND_F = [(533, 42, 16), (531, 28, 9), (526, 14, 4), (518, 5, 1), (508, 1, 0), (497, 0, 0), (480, 1, 0), (462, 3, 2), (447, 6, 4),
          (443.5, 8, 5), (442, 13, 8), (439.5, 18, 11), (437, 20, 12), (432, 22, 13), (420, 28, 16), (408, 38, 21), (400, 48, 26),
          (395, 58, 31), (393, 67, 35)]
LEDGE_F = [(538.5, 112, 60), (538.5, 80, 40), (537.5, 58, 28), (535, 47, 20), (530, 41, 12), (518, 40, 9)]
STRIP_F = [(530, 41, 12), (520, 40, 7), (470, 40, 7.5), (446, 42, 10), (438, 46, 17), (415, 58, 25), (400, 68, 36), (392, 74, 40)]
SPOILER = [(394, 74, 40), (382, 75, 41), (367, 79, 43), (352, 88, 46), (338, 99, 48), (325, 109, 50), (312, 121, 52), (302, 130, 54),
           (290, 141, 56), (275, 153, 59), (255, 161, 62), (240, 166, 64), (232, 170, 67), (226, 178, 74), (221, 192, 86), (219, 225, 110)]
BAND_R = [(527, 44, 16), (524.5, 28, 9), (519, 14, 4), (510, 5, 1), (498, 1, 0), (485, 0, 0), (470, 0, 0), (452, 2, 2), (439, 5, 4),
          (436.5, 7, 5), (435, 12, 8), (432.5, 17, 11), (430, 19, 12), (424, 20, 12), (410, 23, 13), (396, 29, 14), (383, 38, 15),
          (372, 51, 17), (364, 64, 19), (361, 71, 22)]
LEDGE_R = [(533.5, 118, 52), (533.5, 78, 38), (532, 58, 30), (528, 47, 24), (520, 44, 21), (510, 44, 20)]
STRIP_R = [(524, 45, 22), (515, 44, 20), (430, 44, 20), (395, 60, 21), (372, 68, 22), (359, 74, 23)]
SKIRT = [(361, 73, 23), (350, 77, 24), (335, 82, 26), (318, 87, 30), (300, 91, 35), (284, 92, 40), (272, 93, 45), (262, 94, 53),
         (256, 99, 62), (253, 110, 74), (252, 158, 120)]


def nose(z):
    """Curbura în plan a părții din față, față de vârf."""
    return .28*(np.hypot(z, 350)-350)


def tail(z):
    return 1.4e-5*z*z


def outline(spec, y, d, e, end, n=(30, 16, 14)):
    """Jumătatea stângă a unui contur de nivel, de la axă la capătul laturii. Întoarce (|X|, Z)."""
    bow = nose if spec['sign'] < 0 else tail
    flat = ramp(y, (232, .25), (394, 1)) if spec['sign'] < 0 else 1   # jos, spoilerul este mai drept în plan decât banda
    front = lambda z: spec['nose']-d-bow(z)*flat
    side = lambda x: spec['side'](x-spec['at'])-e
    z0 = side(spec['nose']-150)-spec['corner']
    x1 = front(z0)-spec['run']
    A, D = np.array([front(z0), z0]), np.array([x1, side(x1)])
    ta, td = np.array([front(z0+1)-front(z0), 1.]), np.array([-1., side(x1-1)-side(x1)])
    s, t = np.linalg.solve(np.c_[ta, -(-td)], D-A)               # intersecția tangentelor
    B, C = A+ta*s*.62, D-td*abs(t)*.62
    q = np.linspace(0, 1, n[1])[:, None]
    corner = (1-q)**3*A+3*q*(1-q)**2*B+3*q*q*(1-q)*C+q**3*D
    z = np.linspace(0, z0, n[0])[:-1]
    x = np.linspace(x1, end, n[2])[1:]
    return np.vstack([np.c_[front(z), z], corner, np.c_[x, side(x)]])


def grid(spec, levels, end, **k):
    """Rețea completă: coloane de la capătul drept la cel stâng, rânduri pe niveluri."""
    rows = []
    for y, d, e in levels:
        p = outline(spec, y, d, e, float(ramp(y, *end)), **k)
        q = np.vstack([p[:0:-1]*[1, -1], p])
        rows.append(np.c_[spec['sign']*q[:, 0], np.full(len(q), y), q[:, 1]])
    return np.array(rows).transpose(1, 0, 2)


def normals(g):
    n = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    m = g.shape[0]//2, g.shape[1]//2
    return n if n[m][0]*np.sign(g[m][0]) > 0 else -n


def sheet(g, t=3., offset=0.):
    """Placă de grosime t sub o rețea de puncte."""
    n = normals(g)
    a, b = g-n*offset, g-n*(offset+t)
    m, k = g.shape[:2]
    i = np.arange(m*k).reshape(m, k)
    p, q, r, s = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    top = np.vstack([np.c_[p, q, r], np.c_[p, r, s]])
    loop = np.r_[i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]]
    u, w = loop, np.roll(loop, -1)
    wall = np.vstack([np.c_[w, u, u+m*k], np.c_[w, u+m*k, w+m*k]])
    f = np.vstack([top, top[:, ::-1]+m*k, wall])
    v = np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)])
    solid = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    if solid.volume() < 0:
        solid = Manifold(Mesh(v.astype('f4'), f[:, ::-1].astype('u4')))
    assert solid.status().name == 'NoError' and solid.volume() > 0, solid.status()
    return solid


def bevel(g, size=5):
    """Capătul benzii coboară spre înveliș cu o teșitură."""
    first, last = g[0].copy(), g[-1].copy()
    for end, j, sg in ((first, 1, -1), (last, -2, 1)):
        k = 0 if j == 1 else len(g)-1
        g[j] = end+(g[j]-end)*(6/np.linalg.norm(g[j]-end, axis=1))[:, None]
        g[k, :, 2] -= sg*size
    return g


def ends(solid, limit):
    """Doar laturile, dincolo de planul X = limit."""
    s = np.sign(limit)
    return solid.trim_by_plane([-s, 0, 0], -abs(limit))


def line(spec, y, span):
    """Bagheta barei: suport negru în relief și listel cromat în jumătatea de jos."""
    e = lambda gap: tuple((a, b+gap) for a, b in span)
    base = [(y+9, 2.5), (y+8, -1), (y+6.5, -2.2), (y-6.5, -2.2), (y-8, -1), (y-9, 2.5)]
    chrome = [(y+1.8, 0), (y+1, -3.2), (y-.5, -4), (y-3.5, -4), (y-5, -3.2), (y-5.8, 0)]
    level = lambda rows: [(q, d, d) for q, d in rows]
    return sheet(grid(spec, level(base), e(0)), 2.5), sheet(grid(spec, level(chrome), e(3)), 2)


ROWS = ((335, 325), (320.5, 310.5), (306, 297))                  # fantele înguste din fotografia mașinii proprietarului


def reach(y):
    """Jumătatea lățimii fantelor. Capetele sunt înclinate, ca în desen."""
    return 594+(y-300)*46/67


def slots(grow=0.):
    out = []
    for a, b in ROWS:
        p = CrossSection([[(-reach(b), b), (reach(b), b), (reach(a), a), (-reach(a), a)]])
        if p.area() < 1:
            p = CrossSection([[(-reach(a), a), (reach(a), a), (reach(b), b), (-reach(b), b)]])
        p = p.offset(-3).offset(3+grow)
        out.append(p.extrude(260).transform([[0, 0, 1, -2230], [0, 1, 0, 0], [1, 0, 0, 0]]))
    return out


def front(atlas):
    end = ((219, 1812), (240, 1813), (300, 1805), (380, 1786), (440, 1765), (500, 1742), (541, 1727))
    inner = ((393, 1799), (440, 1784), (497, 1765), (533, 1753))
    band = sheet(bevel(grid(FRONT, BAND_F, inner)))
    strip = ends(sheet(grid(FRONT, STRIP_F, end), 2.5), -1880)
    ledge = sheet(grid(FRONT, LEDGE_F, end), 2.5)
    skirt = grid(FRONT, SPOILER, end)
    skin = sheet(skirt)
    for s in slots():
        skin -= s
    low = [r for r in SPOILER if 275 <= r[0] <= 352]
    back = sheet(grid(FRONT, low, end), 2, 7.5) ^ box((-2230, 293, -642), (-1950, 341, 642))
    ribs = sheet(grid(FRONT, low, end), 4.8, 3.)
    posts = Manifold.batch_boolean([box((-2230, 293, z-2.5), (-1950, 341, z+2.5)) for z in (-440, 0, 440)], OP)
    lips = Manifold.batch_boolean([box((-2230, y-1, -640), (-1950, y+1, 640)) for a, b in ROWS for y in (a+2, b-2)], OP)
    insert = back+(ribs ^ (posts+lips))
    seat, chrome = line(FRONT, 466, tuple((a, b+16) for a, b in inner))
    write(atlas, 150, {CLADDING: [ledge, strip], BLACK: [band], RUBBER: [seat], CHROME: [chrome]})
    write(atlas, 149, {BLACK: [skin, insert]})               # pe mașina proprietarului, partea de jos este închisă la culoare

    # suportul numărului: aceeași formă, așezat sub buza benzii; umărul din spate îl leagă de treapta de jos
    old = atlas.parts(148)
    moved = [atlas.move(p, np.eye(3), [24, -36, 0]) for p in old]   # numărul stă sub linia cromată
    arm = CrossSection([[(-2182, 452), (-2182, 352), (-2122, 356), (-2122, 387), (-2146, 388), (-2166, 398), (-2178, 414)]])
    write(atlas, 148, {BLACK: [arm.extrude(400).translate([0, 0, -200])]}, moved)

    # armătura și absorbantul stau în spatele benzii și al inserției
    parts = [atlas.move(p, np.eye(3), np.array([13, 60., 0])) for p in atlas.parts(1121)]
    atlas.g['meshes'][atlas.g['nodes'][1121]['mesh']]['primitives'] = parts
    parts = []
    for p in atlas.parts(1120):                                  # sub claxoane (Y 403) și în spatele inserției spoilerului
        v, n, f, c, t = atlas.data_of(p)
        rear = ramp(abs(v[:, 2]), (0, -2076), (150, -2067), (300, -2052), (450, -2030), (480, -2030), (640, -1992))
        v[:, 0] = rear-(rear-v[:, 0])*.6
        v[:, 1] = 338+(v[:, 1]-304)*62/92
        n = n/[.6, 62/92, 1]
        parts.append(atlas.primitive(p['material'], v, n/np.linalg.norm(n, axis=1)[:, None], f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][1120]['mesh']]['primitives'] = parts

    # traversa radiatorului rămâne în spatele spoilerului: muchia din față urmează curbura lui
    parts = []
    for p in atlas.parts(1172):
        v, n, f, c, t = atlas.data_of(p)
        limit = -(FRONT['nose']-ramp(v[:, 1], *[(y, d) for y, d, e in SPOILER[::-1]])-nose(v[:, 2])*ramp(v[:, 1], (232, .25), (394, 1)))+9
        depth = np.clip((-1970-v[:, 0])/50, 0, 1)
        v[:, 0] = np.maximum(v[:, 0], np.where(depth > 0, np.minimum(limit+(1-depth)*20, -1970), -1e9))
        parts.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][1172]['mesh']]['primitives'] = parts


def joint(y):
    """Linia rostului dintre bandoul aripii spate și bară."""
    return 1974-.35*(533-y)


def rear(atlas):
    span = lambda gap: ((250, joint(250)+gap), (533.5, joint(533.5)+gap))
    band = sheet(bevel(grid(REAR, BAND_R, span(19))))
    strip = ends(sheet(grid(REAR, STRIP_R, span(6)), 2.5), 2070)
    ledge = sheet(grid(REAR, LEDGE_R, span(6)), 2.5)
    skin = sheet(grid(REAR, SKIRT, span(6)))
    seat, chrome = line(REAR, 455, span(28))
    write(atlas, 153, {CLADDING: [ledge, strip], BLACK: [band, skin], RUBBER: [seat], CHROME: [chrome]})

    def drop(v):
        """Bandoul coboară până la linia de jos din desen; capetele urmează rostul și pasajul."""
        x, y = v[:, 0].copy(), v[:, 1].copy()
        low = np.clip(480-y, 0, None)
        dy = -low*(ramp(x, (1630, .148), (1890, .243)))
        v[:, 1] = y+dy
        v[:, 0] = x+dy*ramp(x, (1640, -.27), (1760, 0), (1800, 0), (1885, .35))
        return v
    for i in (139, 140):
        keep = [atlas.parts(i)[k] for k in range(1, len(atlas.parts(i)))]
        items = []
        for s in body(atlas, i, 0).decompose():
            lo, hi = np.reshape(s.bounding_box(), (2, 3))
            items.append(warp(s, drop) if hi[0] > 1000 else hem(s))
        write(atlas, i, {CLADDING: items}, keep)
    for i in (1127, 1128):
        parts = [atlas.move(p, np.eye(3), np.array([-7., 0, 0])) for p in atlas.parts(i)]
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts
    for i in (1129, 1131):                                        # suporții laterali se opresc sub înveliș
        parts = []
        for p in atlas.parts(i):
            v, n, f, c, t = atlas.data_of(p)
            v[:, 0] = np.where(v[:, 0] > 2060, 2060+(v[:, 0]-2060)*48/71, v[:, 0]) if v[:, 0].max() > 2100 else v[:, 0]
            parts.append(atlas.primitive(p['material'], v, n, f, c, t))
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts


def update(atlas):
    front(atlas)
    rear(atlas)
    lateral = 'Partea de jos coboară la linia din desen și urmează rostul barei. Segmentul din fața roții se oprește la rostul pragului.'
    return {
        148: 'Coborât sub linia cromată, cu suport scurt în spatele numărului.',
        149: 'Spoiler înclinat spre spate, cu trei fante late cu capete oblice și inserție neagră cu nervuri.',
        150: 'Bandă în două trepte, cu șanț la Y ≈ 441 mm, capăt teșit și înveliș vizibil deasupra și în spatele ei.',
        153: 'Bandă în două trepte, cu șanț la Y ≈ 435 mm. Învelișul continuă până la linia de jos a bandourilor.',
        139: lateral, 140: lateral,
        1120: 'Secțiune mai scundă, așezată între spoiler și claxoane.',
        1121: 'Ridicat cu 60 mm, în spatele benzii.',
        1172: 'Muchia din față urmează curbura spoilerului.',
        1129: 'Brațul se oprește sub învelișul nou.', 1131: 'Brațul se oprește sub învelișul nou.',
        1127: 'Apropiată de caroserie cu 7 mm, ca să încapă în banda nouă.', 1128: 'Mutat cu 7 mm, odată cu traversa.',
    }
