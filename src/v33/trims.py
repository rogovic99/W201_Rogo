"""Ornamentele montanților B și ghidajele centurilor. Estimări în mm glTF, după 38711, 25335, 30588 și 39055."""
import numpy as np
from manifold3d import Manifold, Mesh
from solid import loft, rounded, mesh
from profiles import rim, cylinder, pose, packed
import belts
import hardware
from hardware import pin

LABELS = {}
for k, side in [(0, 'stânga'), (1, 'dreapta')]:
    LABELS.update({
        404+8*k: f'Chingă {side} trecută pe sub cupola glisorului, limbă și pliu cusut',
        405+8*k: f'Ghidaj {side} ascuns sub glisor, cu rolă, piuliță și șină perforată',
        861+5*k: f'Ornament lung montant B {side}, de la plafon la capacul de prag, evazat jos',
        862+5*k: f'Capac inferior montant B {side} cu aripi peste praguri și două șuruburi',
        864+5*k: f'Glisor {side} cu placă, cupolă nervurată și buton de reglaj. Inel spate păstrat',
    })

FACE, WALL = 1078, 3.5          # reperul glisorului pe înălțime și grosimea ornamentelor


def lift(x, y, z):
    """Reperul glisorului: x față de axa chingii, y în sus, z de la fața ornamentului spre montant."""
    return [x+218, y+FACE, 548-.39*y+z]


def slope(solid):
    return solid.transform([[1, 0, 0, 218], [0, 1, 0, FACE], [0, -.39, 1, 548]])


def sheet(grid, wall=WALL):
    """Tablă închisă dintr-o grilă de puncte: fața dată, spatele deplasat pe normală și cele patru canturi."""
    m, k = grid.shape[:2]
    n = np.cross(np.gradient(grid, axis=0), np.gradient(grid, axis=1))
    n /= np.linalg.norm(n, axis=2)[..., None]
    if n[m//2, k//2, 2] < 0:
        n = -n
    v = np.vstack([grid.reshape(-1, 3), (grid+wall*n).reshape(-1, 3)])
    a = np.arange(m*k).reshape(m, k)
    def strip(p, q):
        return np.vstack([np.c_[p[:-1], p[1:], q[1:]], np.c_[p[:-1], q[1:], q[:-1]]])
    f = [strip(a[i], a[i+1]) for i in range(m-1)]
    f += [strip(a[i+1], a[i])+m*k for i in range(m-1)]
    loop = np.r_[a[0], a[1:, -1], a[-1, -2::-1], a[-2::-1, 0]]
    f.append(strip(loop[::-1], loop[::-1]+m*k))
    f = np.vstack(f)
    p = v[f]
    if np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() < 0:
        f = f[:, ::-1]
    s = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, s.status()
    return s


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def section(y, face, front, back, edge, recess, r=7):
    """Secțiune în U: canturi spre caroserie, colțuri rotunjite și umăr retras sub chingă, în față."""
    knee = max(167.5, front+r+4)          # chinga ajunge până la X 167
    span = max(16, (13*recess)**.5)        # racord destul de larg pentru grosimea peretelui
    x = np.r_[np.linspace(front+r, knee, 10), np.linspace(knee, knee+span, 15)[1:], np.linspace(knee+span, back-r, 18)[1:]]
    z = face+recess*(1-ease((x-knee)/span))
    arc = np.radians(np.linspace(0, 90, 6))[:-1]
    walls = np.linspace(0, 1, 5)[:-1, None]
    def side(edge_x, sign, z0):
        corner = np.c_[edge_x+sign*r*(1-np.cos(arc)), z0+r*(1-np.sin(arc))]
        return np.vstack([[edge_x, edge]+walls*(corner[0]-[edge_x, edge]), corner])
    ring = np.vstack([side(front, 1, z[0]), np.c_[x, z], side(back, -1, z[-1])[::-1]])
    return np.c_[ring[:, 0], np.full(len(ring), y), ring[:, 1]]


# Y, fața, muchia din față, muchia din spate, cantul spre caroserie, retragerea umărului.
UPPER = np.array([
    [405, 690, 153, 285, 752, 9], [440, 692, 155, 284, 753, 4], [480, 694, 158, 281, 754, 0],
    [520, 696, 160, 277, 754, 0], [555, 696.5, 162, 273, 754, 0], [600, 697, 163, 271, 755, 0],
    [660, 695, 163, 271, 752, 0], [700, 690.5, 164, 271, 747, 0], [740, 681, 165, 271, 737, 0],
    [780, 664, 166, 270, 726, 0], [800, 653.5, 166, 270, 719, 0], [837, 639.4, 166, 269, 706, 0],
    [874, 627, 164, 267, 686, 0], [911, 613, 161, 264, 664, 0], [948, 598.2, 161, 264, 645, 0],
    [985, 583.8, 164, 264, 627, 0], [1022, 569.6, 168, 266, 612, 0], [1060, 554.8, 171, 270, 598, 0],
    [1097, 540.4, 172, 275, 584, 0], [1134, 525.9, 173, 280, 568, 0], [1171, 510.8, 179, 286, 552, 0],
    [1208, 496.2, 186, 292, 539, 0], [1230, 487.5, 185, 297, 532, 0], [1245, 481.6, 182, 301, 527, 0]])


def stations(y):
    # Netezire locală a tranzițiilor, fără a muta capetele sau zona dreaptă a glisorului.
    fine = np.arange(365, 1286, 1.)
    cols = []
    for c in UPPER.T[1:]:
        q = np.interp(fine, UPPER[:, 0], c)
        lo, hi = fine < 405, fine > 1245
        q[lo] = c[0]+(fine[lo]-405)*(c[1]-c[0])/35
        q[hi] = c[-1]+(fine[hi]-1245)*(c[-1]-c[-2])/15
        w = np.exp(-.5*(np.arange(-20, 21)/8)**2)
        cols.append(np.interp(y, fine[20:-20], np.convolve(q, w/w.sum(), 'valid')))
    return np.c_[y, np.array(cols).T]


def upper():
    y = np.unique(np.r_[np.arange(405, 1230, 12.), 1235, 1245])
    body = sheet(np.array([section(*row) for row in stations(y)]))
    # Fereastra glisorului, cu muchia exterioară teșită.
    cut = loft([np.c_[rounded(w, h, r), np.full(24, z)]
                for z, w, h, r in [(-9, 73, 159, 9), (-.3, 73, 159, 9), (1.3, 70, 156, 7.5), (14, 70, 156, 7.5)]])
    body -= slope(cut.translate([0, -28, 0]))
    assert len(body.decompose()) == 1
    return body


def lower():
    """Capacul 201 692 01 22: față dreaptă, laturi concave și aripi așezate pe șinele pragurilor."""
    rows = np.array([
        [403.5, 0, 9], [397, .6, 10], [390, 1.7, 12], [382, 3.6, 14.5], [374, 6.2, 17.5], [366, 9.4, 20],
        [358, 13.3, 22.5], [351, 17.6, 25], [345, 22, 27], [340, 26.3, 29], [336, 30.2, 31], [333, 33.6, 32.5],
        [330.5, 36.6, 34], [328, 39, 35], [325, 41, 36], [321, 42.3, 37], [316, 43, 38], [308, 43, 39], [297, 43, 40]])
    # Primul rând continuă exact ultima secțiune a ornamentului lung.
    _, face, front, back, edge, recess = stations([405.])[0]
    rows[:, 2] += (recess-9)*np.clip((rows[:, 0]-370)/33.5, 0, 1)
    grid = np.array([section(y, face-.012*(403.5-y), front-w, back+w, edge, d) for y, w, d in rows])
    body = sheet(grid, 1.8)
    parts, heads = [], []
    for x in (192, 246):
        body -= cylinder([x, 352, 680], [x, 352, 700], 2.6, n=32)
        body -= cylinder([x, 352, 687], [x, 352, 690.4], 5.6, 4.6, n=32)
        parts.append(cylinder([x, 352, 691.2], [x, 352, 694.4], 5, n=32)-cylinder([x, 352, 680], [x, 352, 700], 2.6, n=32))
        head = cylinder([x, 352, 689.7], [x, 352, 692], 4.4, 2.4, n=32)+cylinder([x, 352, 691], [x, 352, 700], 2.1, n=24)
        for a in (0, 90):
            slot = Manifold.cube([4.6, 1, 2.4], True).rotate([0, 0, a]).translate([x, 352, 690])
            head -= slot
        heads.append(head)
    # Nervuri și limba care intră în spatele ornamentului lung.
    for y in (330, 341, 378):
        parts.append(rim(56, 1.6, .6, 3).translate([219, y, 692.4]))
    # Buza continuă de pe spate intră sub ornamentul lung și închide îmbinarea.
    lip = []
    for y, d in [(388, 1.1), (394, 1.6), (400, 4.2), (404, 4.6), (412, 4.6)]:
        w, back_off = [np.interp(-y, -rows[:, 0], c) for c in rows.T[1:]]
        lip.append(section(y, face+d, front-w+d, back+w-d, edge-1, back_off, 6))
    tab = sheet(np.array(lip), 1.4)
    body = Manifold.batch_boolean([body, *parts, tab], add())
    assert len(body.decompose()) == 1
    return {43: [body], 30: heads}


def add():
    from manifold3d import OpType
    return OpType.Add


def slider():
    """Placa trece pe sub ornament. Cupola acoperă ghidajul, iar chinga iese prin golul rotunjit."""
    plate = rim(75, 170, 5, 2.2).translate([0, -26, 6.3])
    hole = loft([np.c_[rounded(59, 62, 26, 10), np.full(40, z)] for z in (0, 12)]).translate([0, -61, 0])
    plate -= hole+rim(59, 64, 1, 14).translate([0, -29, 6])
    def dome(inset):
        lo = -42-20*(inset > 0)
        rings = []
        for z, w, top, r in [(7.3, 67, 11, 4), (-6, 66, 10.6, 5), (-16, 64, 9.4, 6), (-22, 61, 7.4, 7), (-25.4, 57, 3.6, 7), (-26.6, 52, 0, 6)]:
            p = rounded(w-2*inset, top-inset-lo, max(r-inset*.6, 1.2), 7)
            rings.append(np.c_[p[:, 0], p[:, 1]+(top-inset+lo)/2, np.full(len(p), z+inset*(z < 0)+4*(z > 0)*(inset > 0))])
        return loft(rings)
    # Fața coboară spre gol; colțurile de jos sunt teșite ca la piesa demontată.
    n = np.array([0, 4.2, 20.])
    n /= np.linalg.norm(n)
    outer = dome(0).trim_by_plane(n.tolist(), float(n@[0, -20, -26.6]))
    inner = dome(2.4).trim_by_plane(n.tolist(), float(n@[0, -20, -26.6])+2.3)
    hood = outer-inner
    for s in (-1, 1):
        c = np.array([-s, 1., 0])/2**.5
        hood = hood.trim_by_plane(c.tolist(), float(c@[s*33.5, -34, 0]))
    for k in range(6):
        y = -39.2+3*k
        z = -26.6-(y+20)*.21
        hood += rim(44+1.6*k, 1.3, .6, 1.4).translate([0, y, z-.1])
    grip = loft([np.c_[rounded(w, d, 2.4)[:, 0], rounded(w, d, 2.4)[:, 1]+y, np.full(24, z)]
                 for z, w, d, y in [(5.4, 53, 12, 17), (-8, 53, 11, 15.6), (-19, 51, 9, 13.3), (-22, 48, 6, 12.3)]])
    for k in range(5):
        z = -16.8+3.5*k
        grip += rim(43, 1.4, .6, 1.6).rotate([90, 0, 0]).translate([0, 19.7+.17*(z+16.8), z])
    body = Manifold.batch_boolean([plate, hood], add())
    assert len(body.decompose()) == 1
    return {43: [slope(body)], 30: [slope(grip-inner)]}


def guide():
    """Șina V31 rămâne pe loc. Rama coboară sub cupolă, cu piulița spre habitaclu, ca în vederea 8 din 39055."""
    base = hardware.guide()
    frame = loft([np.c_[rounded(w, d, 3)[:, 0], np.full(24, y), rounded(w, d, 3)[:, 1]-11] for y, w, d in
                  [(-38.5, 53, 6), (-35, 57, 7.6), (-28, 57, 8), (-17, 57, 11.5), (-11, 48, 12), (-4, 31, 11), (2.5, 24, 10), (4.5, 17, 8)]])
    frame -= rim(49, 13, 1.5, 40).translate([0, -24, -11])
    frame = slope(frame)-pin(216, 1074, 520, 570, 5.3)
    z = lift(0, -4, -16)[2]
    gold = base[200][:4]+[pin(216, 1074, z-3.5, 600, 5), pin(216, 1074, z-1, z+1, 10), pin(216, 1074, z-5, z-.5, 8, 6)]
    roller = cylinder(lift(-26, -32, -11), lift(26, -32, -11), 4.4)
    return {200: gold, 20: [frame], 30: [roller]}


def shoulder():
    """Traseul V31, mutat numai între montant și umăr. Cusăturile, limba și pliul de jos rămân neschimbate."""
    old = belts.web
    def web(path):
        first = path.index([214, 980, 619])
        last = path.index([167, 924, 579])
        # Arc uniform pe rolă, între tangenta dinspre montant și cea paralelă cu ornamentul.
        _, y, z = lift(0, -32, -11)
        turn = [[217, y+6.7*np.sin(k), z+6.7*np.cos(k)] for k in np.radians((56, 85, 114, 143, 172, 201))]
        middle = [[214, 980, 619], [218, 1018, 597], [218, 1033, 579], *turn, lift(-2, -43, -18),
                  [212, 1012, 550], [196, 974, 562]]
        return old(path[:first]+middle+path[last:])
    belts.web = web
    try:
        return belts.shoulder()
    finally:
        belts.web = old


def update(atlas):
    made = {404: packed(shoulder()), 405: packed(guide()), 861: {43: mesh(upper(), 40)},
            862: packed(lower()), 864: packed(slider())}
    for i, parts in made.items():
        for sign, j in [(1, i), (-1, i+(8 if i < 500 else 5))]:
            scale = [1, 1, sign]
            keep = []
            if i == 864:
                # Inelul de la polița spate stă pe același nod.
                p = atlas.parts(j)[0]
                v, _, f, *_ = atlas.data_of(p)
                assert (v[f, 0].mean(1) > 1000).all()
                keep = [p]
            atlas.parts(j)[:] = keep+[atlas.primitive(m, v*scale, n*scale, f[:, ::sign]) for m, (v, n, f) in parts.items()]
    return LABELS
