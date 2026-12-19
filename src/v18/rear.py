"""Podeaua portbagajului 1114, pereții 1112, roata de rezervă 1013–1015 și trusa 507–511.

Forma urmează planșa EPC 61/045 (poziția 29: locaș rotund și raft ridicat pentru tobă; 44/47: pereți laterali)
și desenul cotat references/1990_Mercedes-Benz-190_W201-012.gif. Cotele fără sursă măsurată sunt estimări.
Milimetri, axe glTF. Podeaua V16 era un capac plat la Y 207–267, sub marginea panourilor Sacco.
"""
import numpy as np
from manifold3d import CrossSection, Manifold, OpType

from solid import box, cylinder, hull, merge, mesh

LINING = 135                        # Căptușeală aripă: protecție antifonică neagră, ca pe fotografiile din pasaj
WHEEL, WELL_R = (1811., -45.), 306. # axul roții de rezervă, mutat 45 mm spre dreapta ca să încapă toba
WELL_Y, WELL_TOP = 261., 459.      # fundul la 261 mm: în desen, banda închisă de sub bară coboară la circa 240–270 mm
T = 2.5                             # grosime de calcul; tabla reală are sub 1 mm
BAY = (262.5, 520.)                 # locașul tobei, între locașul roții și peretele lateral stâng
SHELF = 376.                        # fața de jos a raftului de deasupra tobei
FRONT, REAR, STEP = 1547., 2112., 1985.
# Semilățimea pereților: fața interioară a panourilor 139/140 din V17, minus 8 mm.
WIDTH = [(1522, 800), (1547, 785), (1590, 768), (1650, 752), (1710, 739), (1770, 727), (1830, 717), (1890, 708),
         (STEP, 695)]


def base(x):
    """Planul podelei laterale. Rămâne deasupra marginii panourilor (Y 252 la X 1525, 300 la X 1974)."""
    return 262+(x-1567)*.13


def prism(polygon, low, high):
    """Prismă cu baza după low(x) și fața de sus la `high`, din conturul convex pe bucăți în plan (X, Z)."""
    out = []
    for (x0, a0, b0), (x1, a1, b1) in zip(polygon, polygon[1:]):
        out.append(hull([(x, y, z) for x, a, b in ((x0, a0, b0), (x1, a1, b1)) for z in (a, b) for y in (low(x), high)]))
    return Manifold.batch_boolean(out, OpType.Add)


def tub(inset):
    """Volumul cuvei, retras cu `inset`. Peretele din față coboară înclinat de la 1113 (X 1522, Y 440)."""
    side = [(x, -w+inset, w-inset) for x, w in WIDTH]
    side[0], side[-1] = (1522+inset, *side[0][1:]), (STEP-inset, *side[-1][1:])
    body = prism(side, lambda x: base(x)+inset, 517)
    back = prism([(STEP-inset-1, -555+inset, 555-inset), (REAR-inset, -555+inset, 555-inset)],
                 lambda x: base(x)+inset, 381)
    # panta din față: tot ce e înaintea planului (1522, 440) – (1547, 262)
    k = (FRONT-1522)/(440-262)
    cut = hull([(x, y, z) for z in (-900, 900)
                for x, y in ((1522+inset, 440), (1522+inset-400, 440), (1522+inset+240*k, 200), (1522+inset-400, 200))])
    return body+back-cut


def well(inset):
    c = cylinder((WHEEL[0], WELL_Y+inset, WHEEL[1]), (WHEEL[0], WELL_TOP-inset, WHEEL[1]), WELL_R-inset, n=128)
    return c


def bay(grow):
    return box((1400, 100, BAY[0]-grow), (2300, SHELF+grow, BAY[1]+grow))


def floor():
    shell = (tub(0)+well(0)-bay(0)) - (tub(T)+well(T)-bay(T))
    # nervuri presate: inel pe fundul locașului și patru raze, ca pe EPC 61/045:29
    x, z = WHEEL
    for r in (120, 215):
        shell += (cylinder((x, WELL_Y-3, z), (x, WELL_Y+1, z), r+7, r+9, 96)
                  - cylinder((x, WELL_Y-4, z), (x, WELL_Y+2, z), r-7, n=96))
    # nervuri longitudinale pe raftul tobei
    for q in (330, 400, 470):
        shell += box((1600, SHELF+T-.5, q-6), (2080, SHELF+T+3, q+6))
    # suportul filetat al roții, sub butucul jantei (gaura jantei are raza de 35 mm)
    shell += cylinder((x, WELL_Y+1, z), (x, WELL_Y+95, z), 16, 11, 32)
    # loc pentru capacul 549 și trecerea furtunurilor 459/460 prin peretele din față
# treapta de la X 1985 rămâne doar la colțuri, iar spațiul din jurul roții e liber
    for low, z0, z1 in ((base(STEP)+T+.6, -552, BAY[0]-T-2), (SHELF+T+.7, BAY[0]-T-2, BAY[1]+T+1), (base(STEP)+T+.6, BAY[1]+T+1, 552)):
        shell -= box((STEP-T-2, low, z0), (STEP+2, 530, z1))
    room = lambda top: cylinder((x, 430, z), (x, top, z), WELL_R-T, n=128)
    shell -= room(WELL_TOP-T)+(room(540) ^ box((1560, 400, -600), (2200, 560, 600)))
    shell -= box((1500, 490, -650), (2105, 530, 650))+box((1400, 150, 236), (1556, 516, 312))
    parts = [m for m in shell.decompose() if m.volume() > 500]
    return max(parts, key=lambda m: m.volume())


def wheelhouse(atlas, side):
    """Peretele interior al pasajului, 61/045:44 și 47. Fără el se vedea prin mașină, pe deasupra roților."""
    arch = np.concatenate([atlas.mesh(p)[0][atlas.mesh(p)[1]].astype(float)*1000 for p in atlas.parts(1112)])
    top = []
    for x in np.arange(945, 1520, 12.):
        s = arch[:, :, 0]-x
        k = (s.min(1) < 0) & (s.max(1) >= 0) & (np.abs(arch[:, :, 2]-side*650).min(1) < 160)
        y = [t[a, 1]+(t[b, 1]-t[a, 1])*q[a]/(q[a]-q[b]) for t, q in zip(arch[k], s[k])
             for a, b in ((0, 1), (1, 2), (2, 0)) if (q[a] < 0) != (q[b] < 0)]
        if y:
            top.append((x, max(y)-.5))
    ring = [(886, 412), (927, 513), *top, (1524, 440), (1526, 412)]
    hole = [(1209+262*np.cos(a), 305+262*np.sin(a)) for a in np.linspace(np.radians(24), np.radians(156), 60)]
    plate = CrossSection([[*map(tuple, ring), *hole]])
    if plate.area() < 1000:
        plate = CrossSection([[*map(tuple, ring), *hole][::-1]])
    z = 594 if side > 0 else -596
    return plate.extrude(2).translate([0, 0, z])


def lip(atlas):
    """Returul inferior al barei 153 intra 150 mm sub mașină, prin locul roții de rezervă și al țevii.
    În zona centrală rămân 30 mm, ca muchia îndoită din EPC 88/075:5. Colțurile și fața barei nu se schimbă."""
    parts = atlas.parts(153)
    for k, p in enumerate(parts):
        v, n, f, color, uv = atlas.data_of(p)
        assert color is None and uv is None
        data, out = np.c_[v, n], []
        low = v[f][:, :, 1].max(1) < 332
        for t in data[f[low]]:
            keep, rest = cut(list(t), 0, 2122., 1)
            pieces = [keep]
            a, rest = cut(rest, 2, 600., 1)
            b, rest = cut(rest, 2, -600., -1)
            for q in (*pieces, a, b):
                out += [(q[0], q[j], q[j+1]) for j in range(1, len(q)-1)]
        if not low.any():
            continue
        soup = np.concatenate([data[f[~low]], np.array(out).reshape(-1, 3, 6)]).reshape(-1, 6)
        soup, index = np.unique(soup.round(5), axis=0, return_inverse=True)
        normal = soup[:, 3:]/np.linalg.norm(soup[:, 3:], axis=1)[:, None]
        parts[k] = atlas.primitive(p['material'], soup[:, :3], normal, index.reshape(-1, 3))


def cut(poly, axis, at, sign):
    """Împarte un poligon cu planul axei; prima parte e cea cu sign·(coordonată − at) ≥ 0."""
    keep, rest = [], []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        da, db = sign*(a[axis]-at), sign*(b[axis]-at)
        if da >= 0:
            keep.append(a)
        if da <= 0:
            rest.append(a)
        if da*db < 0:
            q = a+(b-a)*(da/(da-db))
            keep.append(q)
            rest.append(q)
    return keep, rest


def flatten(atlas, ids):
    """Roata de rezervă: V16 o înclina cu circa 6° și trecea prin bara 153 și traversa 1127."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1013)])
    c = (v.min(0)+v.max(0))/2
    axis = np.linalg.eigh(np.cov((v-c).T))[1][:, 0]
    axis *= np.sign(axis[1])
    up = np.array([0, 1., 0])
    k = np.cross(axis, up)
    s, cos = np.linalg.norm(k), axis@up
    k /= s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3)+s*K+(1-cos)*K@K
    w = (v-c)@R.T
    shift = np.array([WHEEL[0], WELL_Y+T+2-w[:, 1].min(), WHEEL[1]])-(R@c)
    for i in ids:
        parts = atlas.parts(i)
        parts[:] = [atlas.move(p, R, shift) for p in parts]
    return np.degrees(np.arcsin(s))


def update(atlas):
    """Întoarce {id: descriere} pentru piesele refăcute."""
    atlas.parts(1114)[:] = [atlas.primitive(LINING, *mesh(floor()))]
    # Din 1112/1113 rămân pasajele roților; capacul de sub panouri dispare, iar petele Sacco zimțate devin căptușeală.
    for i in (1112, 1113):
        out = []
        for p in atlas.parts(i):
            v, f = atlas.mesh(p)
            q = v[f].astype(float)*1000
            keep = ~((q[:, :, 0].max(1) > 1524) | ((q[:, :, 0].max(1) > 1500) & (q[:, :, 1].min(1) < 436)))
            if keep.any():
                out.append(atlas.keep(p, keep, LINING if p['material'] == 22 else None))
        atlas.parts(i)[:] = out
    atlas.parts(1112).append(atlas.primitive(LINING, *merge(*[mesh(wheelhouse(atlas, s)) for s in (1, -1)])))
    lip(atlas)
    tilt = flatten(atlas, (1013, 1014, 1015))
    for i, dy in ((507, 72), (508, 72), (509, 72), (510, 146), (511, 102)):
        parts = atlas.parts(i)
        parts[:] = [atlas.move(p, np.eye(3), np.array([0, dy, 0])) for p in parts]
    return {1114: 'Podea cu locaș rotund pentru roata de rezervă și raft ridicat deasupra tobei',
            1112: 'Pasaje cu perete interior, fără capacul plat de sub panouri', 153: 'Retur inferior scurtat la 30 mm în zona centrală; fața barei neschimbată', 1113: 'Podea peste punte cu protecție antifonică uniformă',
            1013: f'Roata de rezervă așezată orizontal în locaș (înclinare V16 {tilt:.1f}°)',
            1014: 'Janta roții de rezervă, aliniată cu locașul', 1015: 'Șurub aliniat cu noul ax al roții',
            507: 'Cric ridicat pe noua podea', 508: 'Arc și bandă ridicate pe noua podea',
            509: 'Cheie de roți ridicată pe noua podea', 510: 'Trusă așezată pe raftul de deasupra tobei',
            511: 'Scule așezate pe raftul de deasupra tobei'}
