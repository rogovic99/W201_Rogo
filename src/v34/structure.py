"""Baza montanților B, pragurile și ce se sprijină pe ele. Estimări în mm glTF.

Forme după planșele 63/015 și 68/480, ornamentele de prag 14609, 31679 și 38714 și ornamentele 38711 și 30588.
"""
import numpy as np
from manifold3d import CrossSection, Manifold, OpType
from solid import cylinder, shade, mesh, box, hull
from profiles import rim, pose, packed
import belts
import trims
from hardware import pin

ADD = OpType.Add
SHIFT = 40                                  # cât intră pragul spre habitaclu
RAILS = {782: (-742, 88), 783: (350, 852)}  # capetele ornamentelor de prag

LABELS = {}
for side, pillar, sill, seals, strap, anchor, trim, cover, front, rear in [
        ('stânga', 308, 309, (311, 312), 404, 406, 861, 862, 782, 783),
        ('dreapta', 300, 301, (303, 304), 412, 414, 866, 867, 784, 785)]:
    LABELS.update({
        pillar: f'Montant B {side} evazat spre prag',
        sill: f'Prag {side} închis, cu perete interior',
        seals[0]: f'Garnitură față {side} racordată la baza montantului',
        seals[1]: f'Garnitură spate {side} racordată la baza montantului',
        strap: f'Chingă {side} coborâtă prin fața ornamentului',
        anchor: f'Ancoră {side} mutată pe pragul lățit',
        trim: f'Ornament lung montant B {side}, evazat până la 180 mm',
        cover: f'Capac inferior montant B {side}, cu aripi de 300 mm',
        front: f'Ornament prag față {side} cu treaptă striată și canal de cabluri',
        rear: f'Ornament prag spate {side} cu treaptă striată și canal de cabluri',
    })
LABELS.update({
    771: 'Mochetă față ridicată pe pragurile lățite și sub montanții B',
    772: 'Mochetă spate ridicată pe pragurile lățite și sub montanții B',
    773: 'Izolație adaptată la pragurile lățite',
    275: 'Cablaj spate mutat în canalul ornamentului de prag',
    1189: 'Cablu antenă mutat în canalul ornamentului de prag',
})

# Muchiile ornamentului: Y, față, spate. Evazare lină până la rost, ca în 38711.
TRIM = np.array([[405, 129, 309], [440, 137, 301], [480, 144, 294], [520, 150, 288], [555, 154.5, 283.5],
                 [600, 159, 279], [660, 163, 275], [700, 164, 273], [740, 165, 271]], float)
# Muchiile tablei de sub ornament și capac: Y, față, spate.
SHEET = np.array([[277, 112, 326], [300, 112, 326], [325, 119, 319], [360, 128, 310], [405, 137, 301], [440, 144.5, 293.5],
                  [480, 151.5, 286.5], [520, 157.5, 280.5], [560, 162.5, 275.5], [600, 166.5, 271.5], [640, 170, 268],
                  [680, 173, 263], [720, 177, 258]], float)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def normals(v, n, f, moved):
    """Reface normalele numai la vârfurile mutate, peste cusăturile UV."""
    p = v[f]
    face = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    # Fețele unui vârf se adună separat pe orientarea veche, ca muchiile vii să rămână.
    key = np.unique(np.c_[v.round(3), n.round(1)], axis=0, return_inverse=True)[1].ravel()
    total = np.zeros((key.max()+1, 3))
    for k in range(3):
        np.add.at(total, key[f[:, k]], face)
    fresh = total[key]
    size = np.linalg.norm(fresh, axis=1)
    out = n.copy()
    good = moved & (size > 1e-9)
    out[good] = fresh[good]/size[good, None]
    return out


def reshape(atlas, i, move):
    """Mută vârfurile păstrând fețele, culorile și UV-urile."""
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, uv = atlas.data_of(p)
        w = move(v.copy())
        moved = np.abs(w-v).max(1) > 1e-6
        if moved.any():
            # Vecinii unui vârf mutat își schimbă și ei fața.
            touched = np.isin(np.arange(len(v)), f[moved[f].any(1)])
            atlas.parts(i)[k] = atlas.primitive(p['material'], w, normals(w, n, f, touched), f, c, uv)


# Montant

def edges(y):
    return [np.interp(y, SHEET[:, 0], c) for c in SHEET.T[1:]]


def pillar(atlas, i, sign, seam=760):
    p, back = atlas.parts(i)
    v, n, f, c, _ = atlas.data_of(p)
    v, n = v*[1, 1, sign], n*[1, 1, sign]
    f = f[:, ::sign]
    def ring(y):
        q = v[np.abs(v[:, 1]-y) < .3]
        q = q[np.unique(q.round(2), axis=0, return_index=True)[1]]
        m = (q.min(0)+q.max(0))/2
        return q[np.argsort(np.arctan2(q[:, 2]-m[2], q[:, 0]-m[0]))]
    top = ring(seam)
    assert len(top) == 12, len(top)
    rows = np.array([[y, ring(y)[:, 2].min(), ring(y)[:, 2].max()] for y in (277, 300, 320, 340, 360, 380, 400, 420, 460, 480, 560, 600, 640, 680, 720, 760)])
    front = top[:, 0] < top[:, 0].mean()
    inner = top[:, 2] < top[:, 2].mean()
    x0, x1, z0, z1 = top[:, 0].min(), top[:, 0].max(), top[:, 2].min(), top[:, 2].max()
    fine = np.arange(237, 801, 1.)
    kernel = np.exp(-.5*(np.arange(-40, 41)/14)**2)
    kernel /= kernel.sum()
    table = np.vstack([SHEET, [seam, x0, x1], [900, x0, x1]])
    sides = [np.convolve(np.interp(np.r_[np.arange(197, 237), fine, np.arange(801, 841)], table[:, 0], q), kernel, 'valid')
             for q in table.T[1:]]
    ys = np.r_[277, np.arange(285, 400, 6), np.arange(400, seam, 12)]
    rings = []
    for y in ys:
        a, b = [np.interp(y, fine, s) for s in sides]
        lo, hi = [np.interp(y, rows[:, 0], q) for q in rows.T[1:]]
        w = smooth((seam-y)/40)
        a, b, lo, hi = a*w+x0*(1-w), b*w+x1*(1-w), lo, hi
        rings.append(np.c_[np.where(front, top[:, 0]-x0+a, top[:, 0]-x1+b), np.full(12, y),
                           np.where(inner, top[:, 2]-z0+lo, top[:, 2]-z1+hi)])
    rings = np.array([*rings, top])
    a = np.arange(rings.shape[0]*12).reshape(-1, 12)
    b, d = np.roll(a, -1, 1), slice(None, -1)
    u = slice(1, None)
    faces = np.vstack([np.c_[a[d].ravel(), b[d].ravel(), b[u].ravel()], np.c_[a[d].ravel(), b[u].ravel(), a[u].ravel()],
                       [[a[0, 0], a[0, k+1], a[0, k]] for k in range(1, 11)]])
    pts = rings.reshape(-1, 3)
    q = pts[faces[:len(faces)-10]]
    out = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
    if (out*(q.mean(1)-pts.mean(0))*[1, 0, 1]).sum() < 0:
        faces = faces[:, ::-1]
    nv, nn, nf = shade(pts, faces, 38)
    keep = f[(v[f, 1] > seam-.3).all(1)]
    dropped = f[~(v[f, 1] > seam-.3).all(1)]
    assert v[dropped, 1].max() < seam+.3, v[dropped, 1].max()
    used, keep = np.unique(keep, return_inverse=True)
    keep = keep.reshape(-1, 3)
    vv, nm = np.vstack([v[used], nv]), np.vstack([n[used], nn])
    ff = np.vstack([keep, nf+len(used)])
    cc = np.vstack([c[used], np.ones((len(nv), 4))*c[used].mean(0)])
    atlas.parts(i)[:] = [atlas.primitive(p['material'], vv*[1, 1, sign], nm*[1, 1, sign], ff[:, ::sign], cc), back]


# Garnituri

def loops(f):
    """Buclele de margine, în ordinea muchiilor."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    pairs = set(map(tuple, e))
    nxt = {a: b for a, b in pairs if (b, a) not in pairs}
    out = []
    while nxt:
        a, b = nxt.popitem()
        ring = [a]
        while b != a:
            ring.append(b)
            b = nxt.pop(b)
        out.append(ring)
    return out


def seal(atlas, i, sign, rear):
    """Refacem numai piciorul de lângă montant. Restul garniturii rămâne pe loc."""
    p, = atlas.parts(i)
    v, n, f, c, _ = atlas.data_of(p)
    v, n, f = v*[1, 1, sign], n*[1, 1, sign], f[:, ::sign]
    key, w = np.unique(v.round(2), axis=0, return_inverse=True)
    w = w.ravel()[f]
    zone = (key[:, 1] < 755) & ((key[:, 0] < 420) if rear else (key[:, 0] > 20))
    gone = zone[w].any(1)
    ends = loops(w[~gone])
    ends = [e for e in ends if len(e) == 6 and np.ptp(key[e], axis=0).max() < 40]
    ends = sorted((key[e] for e in ends), key=lambda q: -q[:, 1].mean())
    # Capătul de sus stă la montant, cel de jos pe prag.
    near = [e for e in ends if 700 < e[:, 1].mean() < 900 and abs(e[:, 0].mean()-219) < 90]
    low = [e for e in ends if e[:, 1].mean() < 330 and (e[:, 0].mean() > 300 if rear else e[:, 0].mean() < 60)]
    low = sorted(low, key=lambda e: abs(e[:, 0].mean()-219))
    assert len(near) == 1 and low, (i, [e.mean(0).round().tolist() for e in ends])
    a, b = near[0], low[0]
    old = np.array(sorted([[q[1], q[2]] for q in key[zone] if q[1] > 300]))
    ys = np.arange(330, a[:, 1].mean()-25, 20.)
    side = 1 if rear else 0
    off = 5 if rear else -5
    z = [old[np.abs(old[:, 0]-y) < 45, 1].mean() if (np.abs(old[:, 0]-y) < 45).any() else np.nan for y in ys]
    z = np.where(np.isnan(z), np.nanmean(z), z)
    leg = [[edges(y)[side]+off, y, q] for y, q in zip(ys, z)][::-1]
    end = b.mean(0)
    mirror = (lambda x: 438-x) if rear else (lambda x: x)
    corner = [[mirror(110), 312, 763], [mirror(104), 296, 761], [mirror(93), 286, 760], [mirror(78), 281.5, 759.5],
              [mirror(60), 281, 759.3], [mirror(40), 281, 759.2]]
    path = np.array([a.mean(0), *leg, *corner, end])
    # Netezire Chaikin, cu capetele fixe.
    for _ in range(2):
        s, t = path[:-1], path[1:]
        path = np.vstack([path[0], np.stack([.75*s+.25*t, .25*s+.75*t], 1).reshape(-1, 3)[1:-1], path[-1]])
    tang = np.gradient(path, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    off0 = a-a.mean(0)
    radius = np.linalg.norm(off0, axis=1).mean()
    rings, frame = [a], off0
    for t, q in zip(tang[1:-1], path[1:-1]):
        frame = frame-np.outer(frame@t, t)
        frame *= radius/np.linalg.norm(frame, axis=1)[:, None]
        rings.append(q+frame)
    # Ultimul inel este chiar marginea păstrată, rotită la potrivirea cea mai bună.
    options = [np.roll(o, k, 0) for o in (b, b[::-1]) for k in range(6)]
    rings.append(min(options, key=lambda o: ((o-o.mean(0)-frame)**2).sum()))
    pts = np.vstack(rings)
    g = np.arange(len(pts)).reshape(-1, 6)
    h = np.roll(g, -1, 1)
    faces = np.vstack([np.c_[g[:-1].ravel(), h[:-1].ravel(), h[1:].ravel()], np.c_[g[:-1].ravel(), h[1:].ravel(), g[1:].ravel()]])
    q = pts[faces]
    out = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
    core = np.repeat(np.array([r.mean(0) for r in rings[:-1]]), 6, 0)
    if (out*(q.mean(1)-np.vstack([core, core]))).sum() < 0:
        faces = faces[:, ::-1]
    nv, nn, nf = shade(pts, faces, 75)
    # Rămân ambele jumătăți neatinse, iar resturile izolate dintre ele dispar.
    keep = f[~gone]
    used, keep = np.unique(keep, return_inverse=True)
    keep = keep.reshape(-1, 3)
    vv, nm = np.vstack([v[used], nv]), np.vstack([n[used], nn])
    cc = np.vstack([c[used], np.ones((len(nv), 4))*c[used].mean(0)])
    atlas.parts(i)[:] = [atlas.primitive(p['material'], vv*[1, 1, sign], nm*[1, 1, sign],
                                         np.vstack([keep, nf+len(used)])[:, ::sign], cc)]


# Prag și ornamentul lui. Secțiunile sunt în planul (z, y), extrudate pe X.

def extrude(section, x0, x1):
    # (z, y, h) devine (x, y, z) fără răsturnarea volumului.
    return section.extrude(x1-x0).transform([[0, 0, -1, x1], [0, 1, 0, 0], [1, 0, 0, 0]])


def sill():
    outer = CrossSection([[(745, 272), (770, 272), (770, 201), (776, 201), (776, 273), (773, 276), (745, 276)]])
    if outer.area() < 0:
        outer = CrossSection([[(745, 276), (773, 276), (776, 273), (776, 201), (770, 201), (770, 272), (745, 272)]])
    inner = CrossSection.square((22, 4)).translate((728, 272))+CrossSection.square((4, 75)).translate((726, 201))
    return extrude(outer, -800, 790)+extrude(inner, -700, 790)


def stroke(points, r):
    pts = np.array(points, float)
    circle = lambda q: CrossSection.circle(r, 16).translate(q.tolist())
    return CrossSection.batch_boolean([CrossSection.batch_hull([circle(a), circle(b)]) for a, b in zip(pts[:-1], pts[1:])], ADD)


# Picior spre mochetă, capac de canal, contratreaptă, treaptă înclinată și buza de peste garnitură.
RAIL = [(691, 230), (691, 289.5), (692.2, 292.8), (695, 294.2), (712, 294.4), (714.5, 293.2), (720, 285.6), (722.5, 284.6),
        (765, 289.4), (770, 288.4), (772.4, 285), (772.6, 281)]


def rail(x0, x1):
    body = stroke(RAIL, .9)
    ribs = []
    tread = lambda z: 284.6+(z-722.5)*4.8/42.5
    for z in [728, 731.2, 734.4, 748.8, 752, 755.2, 758.4, 761.6]:
        ribs.append(CrossSection.circle(.8, 12).translate((z, tread(z)+.75)))
    for z in np.linspace(696.5, 711, 6):
        ribs.append(CrossSection.circle(.75, 12).translate((float(z), 294.95)))
    solid = extrude(CrossSection.batch_boolean([body, *ribs], ADD), x0, x1)
    # Capetele treptei au câte o ramă, iar buza continuă cu o limbă îngustă.
    frame = stroke([(724, tread(724)+.5), (765, 289.9), (770.4, 288.8)], 1.5)
    parts = [solid]
    for a, s in ((x0, 1), (x1, -1)):
        parts.append(extrude(frame, min(a, a+4*s), max(a, a+4*s)))
        near = extrude(stroke([(770.6, 287.6), (772.4, 285), (772.6, 281)], .9), min(a, a+s), max(a, a+s))
        tip = extrude(stroke([(773.6, 285.4), (774, 282.4)], .6), min(a-13*s, a-12*s), max(a-13*s, a-12*s))
        parts.append(Manifold.batch_hull([near, tip]))
    body = Manifold.batch_boolean(parts, ADD)
    assert len(body.decompose()) == 1
    # Clemele 65, prinse sub contratreaptă ca pe spatele lui 14609.
    count = 4 if x1-x0 > 700 else 3
    clips = [box([x-9, 281, 713], [x+9, 283, 719])+box([x-9, 281, 713], [x+9, 292, 714.2])
             for x in np.linspace(x0+90, x1-90, count)]
    return {107: [body], 200: clips}


# Chingă și ancoră

def shoulder():
    """Traseul V33, cu partea de jos adusă în fața ornamentului lățit. Pliul cusut urmează noul traseu."""
    _, y, z = trims.lift(0, -32, -11)
    turn = [[217, y+6.7*np.sin(k), z+6.7*np.cos(k)] for k in np.radians((56, 85, 114, 143, 172, 201))]
    path = [[219, 499, 762.6], [219, 531, 762], [219, 620, 749], [221, 664, 727],
            [221, 775, 699], [219, 840, 683], [214, 907, 650], [214, 980, 619],
            [218, 1018, 597], [218, 1033, 579], *turn, trims.lift(-2, -43, -18),
            [212, 1012, 550], [196, 974, 562],
            [167, 924, 579], [154, 856, 610], [151, 791, 638], [150, 755, 652.5],
            [150, 743, 653], [150, 740, 652.5], [150, 739, 649], [150, 739, 644],
            [150, 738, 641], [150, 735, 639.6], [150, 732, 641], [150, 731, 644],
            [150, 731, 650], [150, 729, 653], [150, 725, 655], [150, 716, 659], [151, 640, 670], [150, 542, 677],
            [146, 453, 680], [142, 370, 679.4], [140, 319, 676], [140, 294, 675],
            [140, 285, 676], [140, 281, 677], [140, 280, 680], [140, 281, 683],
            [140, 286, 684], [140, 294, 683], [140, 319, 679.4], [142, 362, 682.6]]
    front = np.array([[453, 680], [370, 679.4], [319, 676]])
    at = lambda h: np.interp(h, front[::-1, 0], front[::-1, 1])
    stitches = []
    for j in range(5):
        h = 326+5*j
        for k in range(9):
            x = 122+k*4.4+.046*(h-319)
            stitches.append(cylinder([x, h, at(h)-.75], [x+3.1, h, at(h)-.75], .41, n=8))
    def tongue(s):
        return pose(s, [150, 735, 648], [1, 0, 0], [0, 0, -1])
    tip = rim(20, 46, 7, 3).translate([0, 24, 0])-rim(10, 20, 3, 7).translate([0, 32, 0])
    plate = rim(60, 27, 6, 3)-rim(49, 12, 3, 8)
    grip = rim(63, 30, 6, 6)-rim(50, 13, 3, 12)
    root = rim(34, 13, 5, 5).translate([0, 16, 0])
    bar = cylinder([-27, 0, 3.8], [27, 0, 3.8], 3.4)
    label = pose(rim(40, 38, 2, 1.4), [143, 388, at(388)-1], [1, 0, 0], [0, -.01, 1])
    return {63: [belts.web(path)], 32: [tongue(tip+plate)], 20: [tongue(grip+root), tongue(bar), label],
            30: [pin(150, 719, 655, 662, 4.4), pin(150, 719, 654, 656, 5), *stitches]}


# Ornamente

def widen():
    """Lățimile noi intră în tabelul V33. Umărul retras de lângă centură nu mai este necesar."""
    table = trims.UPPER.copy()
    table[:, 5] = 0
    low = table[:, 0] <= 740
    table[low, 2] = np.interp(table[low, 0], TRIM[:, 0], TRIM[:, 1])
    table[low, 3] = np.interp(table[low, 0], TRIM[:, 0], TRIM[:, 2])
    trims.UPPER = table


def lower():
    """Capacul 201 692 01 22 la proporțiile din 30588: 180 sus, 300 la aripi, șuruburi la 126 între axe."""
    rows = np.array([[403.5, 0], [397, .8], [390, 2.4], [382, 5], [374, 8.7], [366, 13.1], [358, 18.6], [351, 24.6], [345, 30.7],
                     [340, 36.7], [336, 42.2], [333, 46.9], [330.5, 51.1], [328, 54.4], [325, 57.2], [321, 59], [316, 60], [308, 60], [297, 60]])
    _, face, front, back, edge, _ = trims.stations([405.])[0]
    skin = lambda y: face-.012*(403.5-y)
    rim_z = lambda y: edge-4*float(smooth((350-y)/20))
    body = trims.sheet(np.array([trims.section(y, skin(y), front-w, back+w, rim_z(y), 0) for y, w in rows]), 2)
    parts, heads = [], []
    for x in (156, 282):
        body -= cylinder([x, 354, 680], [x, 354, 700], 2.6, n=32)
        body -= cylinder([x, 354, 687], [x, 354, 690.4], 5.6, 4.6, n=32)
        parts.append(cylinder([x, 354, 691.2], [x, 354, 694.4], 5, n=32)-cylinder([x, 354, 680], [x, 354, 700], 2.6, n=32))
        head = cylinder([x, 354, 689.7], [x, 354, 692], 4.4, 2.4, n=32)+cylinder([x, 354, 691], [x, 354, 700], 2.1, n=24)
        for a in (0, 90):
            head -= Manifold.cube([4.6, 1, 2.4], True).rotate([0, 0, a]).translate([x, 354, 690])
        heads.append(head)
    for y, w in ((325, 190), (338, 150), (378, 130)):
        parts.append(rim(w, 1.6, .6, 3).translate([219, y, skin(y)+3]))
    # Buza de pe spate intră sub ornamentul lung și închide rostul.
    lip = []
    for y, d in [(388, 1.2), (394, 1.7), (400, 4.2), (404, 4.6), (412, 4.6)]:
        w = np.interp(-y, -rows[:, 0], rows[:, 1])
        # Peste rost, limba urmează îngustarea ornamentului lung.
        a, b = trims.stations([max(y, 405.)])[0, 2:4]
        lip.append(trims.section(y, face+d, a-w+d, b+w-d, edge-1, 0, 6))
    body = Manifold.batch_boolean([body, *parts, trims.sheet(np.array(lip), 1.4)], ADD)
    assert len(body.decompose()) == 1
    return {43: [body], 30: heads}


# Mochetă și cabluri

def carpet(v):
    """Marginile intră între piciorul ornamentului și cabluri. Sub montanți urcă în spatele capacului."""
    s, r = np.sign(v[:, 2]), np.abs(v[:, 2])
    ramp = smooth((v[:, 0]+750)/40)
    box = (r > 717) & (r < 721)                     # laturile traversei din V21
    for m, z in ((box, r-SHIFT), ((r > 735) & (r < 745), 690), ((r > 750) & (r < 758), 694), (r > 758, 694.6)):
        v[m, 2] = (s*(r+(z-r)*ramp))[m]
    top = (r > 758)
    v[top & (v[:, 0] > 100) & (v[:, 0] < 340), 1] = 299
    v[top & ((np.abs(v[:, 0]-95) < 2) | (np.abs(v[:, 0]-345) < 2)), 1] = 294
    return v


def pad(v):
    side = np.abs(v[:, 2]) > 700
    v[side, 2] -= (np.sign(v[:, 2])*SHIFT*smooth((v[:, 0]+750)/40))[side]
    return v


def cable(step):
    def move(v):
        m = (v[:, 2] > 690) & (v[:, 2] < 765) & (v[:, 1] < 330) & (np.abs(v[:, 0]) < 860)
        v[m, 2] -= (step*smooth((v[:, 0]+750)/50)*smooth((850-v[:, 0])/70))[m]
        # Colierele stau tot în spatele mochetei.
        inside = m & (v[:, 0] > -695) & (v[:, 0] < 780)
        v[inside, 2] = np.maximum(v[inside, 2], 695.6)
        return v
    return move


def update(atlas):
    widen()
    solids = {'strap': packed(shoulder()), 'trim': {43: mesh(trims.upper(), 40)}, 'cover': packed(lower()),
              'sill': {15: mesh(sill(), 30)}, **{i: packed(rail(*RAILS[i])) for i in RAILS}}
    for sign, ids in [(1, dict(strap=404, trim=861, cover=862, sill=309, front=782, rear=783, pillar=308, seals=(311, 312), anchor=406)),
                      (-1, dict(strap=412, trim=866, cover=867, sill=301, front=784, rear=785, pillar=300, seals=(303, 304), anchor=414))]:
        flip = [1, 1, sign]
        for name, key in [('strap',)*2, ('trim',)*2, ('cover',)*2, ('sill',)*2, ('front', 782), ('rear', 783)]:
            atlas.parts(ids[name])[:] = [atlas.primitive(m, v*flip, n*flip, f[:, ::sign]) for m, (v, n, f) in solids[key].items()]
        pillar(atlas, ids['pillar'], sign)
        for k, i in enumerate(ids['seals']):
            seal(atlas, i, sign, k == 1)
        reshape(atlas, ids['anchor'], lambda v: v-[0, 0, sign*SHIFT])
    for i in (771, 772):
        reshape(atlas, i, carpet)
    reshape(atlas, 773, pad)
    reshape(atlas, 275, cable(SHIFT))
    reshape(atlas, 1189, cable(26))
    return LABELS
