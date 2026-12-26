"""Punctele 29, 31 și 32 din GRESELI.md: elementul filtrului de aer, șuruburile consolei și marginile întoarse ale aripilor.

654: elementul motorului OM 602.911 este o placă dreptunghiulară, cu ramă de cauciuc, plasă metalică cu o cută pe mijloc și hârtie pliată.
Fotografia și cotele: Mecatechnic MB00168 (Bosch, 602 094 01 04, „190 D 2.5 Diesel 94hp (201 126)”, 379 × 170 × 50 mm). În model are aceeași
construcție și aceeași înălțime, dar 342 × 126 mm și un colț tăiat, cât lasă carcasa din V45, care este deci prea mică (V51.md, limite).
487, 489: planșa EPC 68/300 dă reperul 158, două șuruburi „Housing To Tunnel”, în spatele consolei 131, lângă piulița 161. În V46 capetele lor
rămăseseră în aer lângă scrumiera din față. Locul exact pe peretele din spate este estimat din planșă.
76–79, 1200–1203: marginile întoarse ale aripilor și ale montanților A și C erau desenate în nodurile ușilor, deci dispăreau odată cu ele:
de aici fanta dintre aripă și montant. Fața ușii din spate avea aceeași problemă, cu marginea în nodul ușii din față.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from manifold3d import CrossSection, JoinType, Manifold
from base import module
from kit import mesh, turned
import clear

airbox = module('airbox', 'v45', 'airbox_v51')
RUBBER, PAPER, WIRE, SCREW = 14, 97, 17, 21
SEAT = (742.8, 754.2)                                      # buza carcasei și fundul capacului
HEIGHT = 50.


def element():
    flat = airbox.level
    plan = airbox.plan
    y0, y1 = SEAT
    outer = plan(-7.2, r=4)
    frame = flat(outer, y0, y1-1)-flat(outer.offset(-9), y0-1, y1+1)
    lip = flat(outer.offset(-1.5)-outer.offset(-4.5), y1-1.2, y1)         # buza de etanșare de pe ramă
    net = outer.offset(-8.5)
    x0, z0, x1, z1 = net.bounds()
    holes = []
    for i, x in enumerate(np.arange(x0+4, x1, 6.9)):
        for z in np.arange(z0+4+(i % 2)*4, z1, 8.):
            holes.append(CrossSection.circle(3.1, 12).translate([x, z]))
    solid = net.offset(-1.5)
    plate = net-(CrossSection.batch_boolean(holes, airbox.OpType.Add) ^ solid)
    mid = (z0+z1)/2-4
    fold = CrossSection([[(mid-9, y0+4), (mid-1.6, y0+9.4), (mid+1.6, y0+9.4), (mid+9, y0+4), (mid+7.6, y0+4), (mid+1.2, y0+8.6), (mid-1.2, y0+8.6), (mid-7.6, y0+4)]])
    fold = fold if fold.area() > 0 else CrossSection([[(mid-7.6, y0+4), (mid-1.2, y0+8.6), (mid+1.2, y0+8.6), (mid+7.6, y0+4), (mid+9, y0+4), (mid+1.6, y0+9.4), (mid-1.6, y0+9.4), (mid-9, y0+4)]])
    ridge = fold.extrude(x1-x0).transform(np.array([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]], float)) ^ flat(net, y0, y1)
    mesh_ = flat(plate, y0+3.4, y0+4.2)+ridge
    # hârtia: pliuri de-a curmezișul, la 4 mm, cu muchiile rotunjite de grosimea ei
    core = outer.offset(-8.2)
    a0, _, a1, _ = core.bounds()
    top, low = y0+2.6, y1-HEIGHT
    n = int((a1-a0)/4)
    xs = np.linspace(a0, a1, n+1)
    line = np.array([(x, top if k % 2 else low) for k, x in enumerate(xs)])
    zig = np.vstack([line+[.55, 0], (line-[.55, 0])[::-1]])
    band = CrossSection([[tuple(p) for p in zig]])
    band = band if band.area() > 0 else CrossSection([[tuple(p) for p in zig[::-1]]])
    folds = band.extrude(200).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 270]], float)) ^ flat(core, low-1, top+1)
    ends = flat(core-core.offset(-.7), low, y0+1)                          # hârtia netedă de pe margine
    return {RUBBER: [frame+lip], WIRE: [mesh_], PAPER: [folds+ends]}


def components(v, f):
    key = np.unique(v.round(2), axis=0, return_inverse=True)[1].ravel()[f]
    m = key.max()+1
    g = coo_matrix((np.ones(2*len(key)), (np.r_[key[:, 0], key[:, 1]], np.r_[key[:, 1], key[:, 2]])), (m, m))
    return connected_components(g, False)[1][key[:, 0]]


def subset(atlas, p, mask):
    v, n, f, c, uv = atlas.data_of(p)
    f = f[mask]
    used, idx = np.unique(f, return_inverse=True)
    return atlas.primitive(p['material'], v[used], n[used], idx.reshape(-1, 3), None if c is None else c[used], None if uv is None else uv[used])


def hand_over(atlas, door, rule):
    """Mută bucăți întregi din nodul ușii în nodul căruia îi aparțin. rule(lo, hi, centrul triunghiurilor) → nodul nou sau 0."""
    keep, moved = [], {}
    for p in atlas.parts(door):
        v, _, f, *_ = atlas.data_of(p)
        to = np.zeros(len(f), int)
        if p['material'] == 15 and len(f) < 5000:
            lab = components(v, f)
            for k in np.unique(lab):
                m = lab == k
                t = v[f[m]]
                to[m] = rule(t.min((0, 1)), t.max((0, 1)), t.mean(1))
        if not to.any():
            keep.append(p)
            continue
        for q in np.unique(to):
            (keep if q == 0 else moved.setdefault(int(q), [])).append(subset(atlas, p, to == q))
    atlas.parts(door)[:] = keep
    for q, items in moved.items():
        atlas.parts(q).extend(items)
    return {q: sum(len(atlas.data_of(p)[2]) for p in items) for q, items in moved.items()}


def front_rule(wing, rear):
    def rule(lo, hi, c):
        if lo[0] < -860:
            return np.where(c[:, 1] < 885, wing, 789)
        return rear if lo[0] > 176 and hi[1] < 905 and hi[0] < 206 else 0
    return rule


def rear_rule(wing):
    def rule(lo, hi, c):
        if lo[0] > 860 and hi[1] < 926 and hi[0] > 1172 and lo[1] < 600 or lo[0] >= 1171.5:
            return wing
        # așchiile de pe marginea montantului C: dincolo de cantul ferestrei, linia (1050, 1043)–(1147, 949)
        if len(c) <= 6 and lo[0] > 1040 and lo[1] > 923 and (lo[0] > 1160 or ((c[:, 0]-1103)*.7+(c[:, 1]-992)*.72 > 2).all()):
            return 790
        return 790 if 850 < lo[0] < 870 and lo[1] > 900 and hi[1] > 1000 else 0
    return rule


def rear_face(atlas, y, z, x0=60.):
    """Peretele din spate al consolei la (y, z): x maxim pe raza paralelă cu X."""
    best = -np.inf
    for p in atlas.parts(481):
        v, _, f, *_ = atlas.data_of(p)
        t = v[f][:, :, [1, 2, 0]]
        A, B, C = t[:, 0], t[:, 1], t[:, 2]
        d = (B[:, 0]-A[:, 0])*(C[:, 1]-A[:, 1])-(B[:, 1]-A[:, 1])*(C[:, 0]-A[:, 0])
        ok = abs(d) > 1e-6
        A, B, C, d = A[ok], B[ok], C[ok], d[ok]
        m = ((y-A[:, 0])*(C[:, 1]-A[:, 1])-(z-A[:, 1])*(C[:, 0]-A[:, 0]))/d
        n = ((z-A[:, 1])*(B[:, 0]-A[:, 0])-(y-A[:, 0])*(B[:, 1]-A[:, 1]))/d
        hit = (m >= 0) & (n >= 0) & (m+n <= 1)
        if hit.any():
            best = max(best, (A[hit, 2]+m[hit]*(B[hit, 2]-A[hit, 2])+n[hit]*(C[hit, 2]-A[hit, 2])).max())
    assert best > x0, (y, z, best)
    return best


SPOT = (449., 74.)                                         # înălțimea și distanța față de axa mașinii


def housing_screw(atlas, s):
    """N 914031 4,2: cap hexagonal cu guler, crestat în cruce."""
    y, z = SPOT[0], s*SPOT[1]
    x = rear_face(atlas, y, z)
    d = np.array([1, (rear_face(atlas, y-3, z)-rear_face(atlas, y+3, z))/6, -(rear_face(atlas, y, z+3)-rear_face(atlas, y, z-3))/6])
    d /= np.linalg.norm(d)
    p = np.array([x, y, z])
    body = turned([(0, 5.6), (1.1, 5.4), (1.5, 4.6)], p-d*.1, d, 28)
    u = np.cross(d, [0, 0, 1.])
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    frame = np.c_[u, w, d, p]
    hexa = CrossSection.circle(4.05, 6).extrude(4.2).translate([0, 0, 1])
    for a in (0, 90):
        hexa -= CrossSection.square([4.6, .9], True).extrude(3).translate([0, 0, 3]).rotate([0, 0, a+15])
    shank = turned([(0, 2.1), (11, 2.1), (14, .5)], p, -d, 16)
    return body+hexa.transform(frame)+shank


def patch(atlas):
    atlas.parts(654)[:] = [atlas.primitive(m, *mesh(sum(s[1:], s[0]), 32)) for m, s in element().items()]
    # tubul de admisie și furtunul aerisirii intrau adânc în carcasă, prin element; acum se opresc la peretele ei
    clear.carve(atlas, 656, [clear.frame_box((-1674.5, 600, 372), (-1600, 760, 447))])
    clear.carve(atlas, 657, [clear.frame_box((-1345, 705, 303), (-1318, 745, 335))])
    for i, s in ((487, 1), (489, -1)):
        p, = atlas.parts(i)
        v, _, f, *_ = atlas.data_of(p)
        low = v[f][:, :, 1].mean(1) < 450
        assert low.any() and not low.all()
        atlas.parts(i)[:] = [subset(atlas, p, low), atlas.primitive(SCREW, *mesh(housing_screw(atlas, s), 32))]
    for wing_f, front, rear, wing_r in ((77, 1201, 1203, 79), (76, 1200, 1202, 78)):
        done = hand_over(atlas, rear, rear_rule(wing_r))
        done.update(hand_over(atlas, front, front_rule(wing_f, rear)))
        assert set(done) == {wing_f, rear, wing_r, 789, 790}, done


def parts():
    return {}
