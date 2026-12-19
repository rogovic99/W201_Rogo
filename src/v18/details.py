"""Grila stâlpului C (741), antena (12, 1111), gaura din aripa 79, piesele care străpungeau tabla și podeaua.

Surse: fotografiile 11, 15 și 16 din galeria 190 D 1992 (vezi docs/V18.md) pentru grilă și antenă; marginile
panoului se măsoară pe stâlpul 790 și pe aripile 78/79. Dimensiunile fantelor sunt estimări din fotografii.
"""
import numpy as np
from manifold3d import CrossSection, Manifold

from solid import cylinder, hull, loft, merge, mesh, ray_depth, shade

PAINT, SACCO, LINING, SATIN, RUBBER, CHROME = 15, 22, 135, 185, 14, 52
SLOTS = ((.085, .775, .17, .285), (.105, .80, .335, .45), (.125, .825, .50, .615), (.145, .85, .665, .78))


def triangles(atlas, i, material):
    return np.concatenate([atlas.mesh(p)[0][atlas.mesh(p)[1]].astype(float)*1000
                           for p in atlas.parts(i) if p['material'] == material])


def cut(t, x):
    """Punctele secțiunii la X constant."""
    s = t[:, :, 0]-x
    k = (s.min(1) < 0) & (s.max(1) >= 0)
    t, s = t[k], s[k]
    out = [t[c, a]+(t[c, b]-t[c, a])*(s[c, a]/(s[c, a]-s[c, b]))
           for c in range(len(t)) for a, b in ((0, 1), (1, 2), (2, 0)) if (s[c, a] < 0) != (s[c, b] < 0)]
    return np.array(out).reshape(-1, 3)


def vent(atlas):
    """Panou vopsit cu patru fante, între stâlpul C și aripă. 741 avea trei lamele suspendate în gol."""
    panels, blacks = [], []
    for side, wing in ((1, 79), (-1, 78)):
        # 78/79 conțineau și buzele de 1 mm ale vechilor lamele, chiar în planul panoului nou
        for k, p in enumerate(atlas.parts(wing)):
            if p['material'] == PAINT:
                v, f = atlas.mesh(p)
                q = v[f].astype(float)*1000
                line = np.interp(q[:, :, 0], [1180, 1300, 1450], [930, 941, 954])
                old = ((q[:, :, 1] > line) & (q[:, :, 0] > 1150) & (q[:, :, 0] < 1447)).all(1)
                if not old.any():
                    continue
                area = np.linalg.norm(np.cross(q[old, 1]-q[old, 0], q[old, 2]-q[old, 0]), axis=1).sum()/2
                assert area < 600, area          # doar buzele de 1 mm ale vechilor lamele
                atlas.parts(wing)[k] = atlas.keep(p, ~old)
        mirror = [1, 1, side]
        pillar, body = triangles(atlas, 790, PAINT)*mirror, triangles(atlas, wing, PAINT)*mirror
        top, low = [], []
        for x in range(1160, 1480, 20):
            q = cut(pillar, x)
            q = q[(q[:, 2] > 600) & (q[:, 1] > 960)]
            top.append(q[q[:, 1].argmin()])
        for x in range(1200, 1530, 20):
            q = cut(body, x)
            q = q[(q[:, 2] > 600) & (q[:, 1] > 880)]
            low.append(q[q[:, 1].argmax()])
        top, low = np.array(top), np.array(low)
        A = [np.polyfit(top[:, 0], top[:, j], 1) for j in (1, 2)]
        B = [np.polyfit(low[:, 0], low[:, j], 2) for j in (1, 2)]

        def place(q):
            """(u, v, w) → milimetri: u pe lung, v de la stâlp spre aripă, w spre exterior."""
            u, v, w = q.T
            xa, xb = 1156+u*(1481-1156), 1192+u*(1530-1192)
            a = np.c_[xa, np.polyval(A[0], xa), np.polyval(A[1], xa)]
            b = np.c_[xb, np.polyval(B[0], xb), np.polyval(B[1], xb)]
            d = b-a
            d /= np.linalg.norm(d, axis=1)[:, None]
            v = np.clip(v, 0, 1)
            length = np.linalg.norm(b-a, axis=1)
            p = a+d*(1.3+v*(length-2.4))[:, None]
            n = np.cross([1, 0, 0], d)
            n /= np.linalg.norm(n, axis=1)[:, None]
            n *= np.sign(n[:, 2])[:, None]
            # ușoară bombare, ca trecerea stâlp–aripă să nu fie plată
            return (p+n*(w+1.2*np.sin(np.pi*v))[:, None])*mirror

        def warp(solid):
            m = solid.refine_to_length(.035).to_mesh()
            p = place(np.asarray(m.vert_properties)[:, :3].astype(float)*[1, 1, 100])
            f = np.asarray(m.tri_verts).astype(int)
            return shade(p, f if side > 0 else f[:, ::-1], 40)

        def slot(a, b, c, d, grow=0.):
            # capete înclinate și rotunjite; v are circa 60 mm, u circa 335 mm
            e = .012
            points = [(a+e*.6, c), (b-e, c), (b-e*.2, c+.02), (b, c+.05), (b, d-.03), (b-e*.4, d), (a+e, d), (a+e*.2, d-.02),
                      (a, d-.05), (a, c+.03)]
            s = CrossSection([points])
            return s.offset(grow) if grow else s

        plate = CrossSection([[(0, 0), (1, 0), (1, 1), (0, 1)]])
        for s in SLOTS:
            plate -= slot(*s)
        # w este în sutimi de milimetru·100: grosime 1,6 mm
        panels.append(warp(plate.extrude(.016).translate([0, 0, -.016])))
        back = CrossSection([[(.06, .12), (.87, .12), (.87, .83), (.06, .83)]]).extrude(.008).translate([0, 0, -.075])
        for s in SLOTS:
            back += slot(s[0], s[1], s[3]+.005, s[3]+.03).extrude(.05).translate([0, 0, -.068])
        for u in np.linspace(.17, .76, 7):
            back += CrossSection([[(u, .15), (u+.004, .15), (u+.004, .80), (u, .80)]]).extrude(.045).translate([0, 0, -.068])
        blacks.append(warp(back))
    # 741 păstrează doar cele două triunghiuri fără legătură cu grila
    atlas.parts(741)[:] = [atlas.primitive(PAINT, *merge(*panels)), atlas.primitive(SATIN, *merge(*blacks))]


def antenna(atlas):
    """Tijă telescopică în trei trepte, cu vârf sferic, pe axul V16, și papuc de cauciuc pe aripă."""
    seat, tip = np.array([1699.7, 913., 668.]), np.array([1768., 1197., 668.])
    d = (tip-seat)/np.linalg.norm(tip-seat)
    at = lambda s: seat+d*s
    L = np.linalg.norm(tip-seat)
    mast = cylinder(at(14), at(112), 3.1, n=28)+cylinder(at(111), at(204), 2.3, n=28)+cylinder(at(203), at(L-3), 1.5, n=24)
    for s, r in ((112, 3.1), (204, 2.3)):
        mast += cylinder(at(s-.1), at(s+1.6), r, r-.7, 28)
    mast += Manifold.sphere(3.4, 32).translate(at(L-3).tolist())
    n = np.array([.15, 1., .52])
    n /= np.linalg.norm(n)
    u = np.cross(n, [0, 0, 1.])
    u /= np.linalg.norm(u)
    w = np.cross(n, u)
    a = np.linspace(0, 2*np.pi, 40, endpoint=False)
    ring = lambda c, r, q: c+np.outer(np.cos(a)*r*q, u)+np.outer(np.sin(a)*r, w)
    e1 = np.cross(d, w)
    e1 *= np.sign(e1@u)/np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    e2 *= np.sign(e2@w)
    axial = lambda s, r: at(s)+np.outer(np.cos(a)*r, e1)+np.outer(np.sin(a)*r, e2)
    base = seat-n*2
    grommet = loft([ring(base, 15.5, 1.15), ring(base+n*4.2, 15.5, 1.15), ring(base+n*5.4, 14.3, 1.13),
                    axial(11, 9.5), axial(19, 6.6), axial(26, 5.6), axial(27.2, 4.6)])
    atlas.parts(12)[:] = [atlas.primitive(CHROME, *mesh(mast, 50)), atlas.primitive(RUBBER, *mesh(grommet, 50))]
    # piulița octogonală din 1111 stătea peste aripă; suporturile amortizoarelor rămân
    p, = atlas.parts(1111)
    v, f = atlas.mesh(p)
    atlas.parts(1111)[:] = [atlas.keep(p, v[f][:, :, 0].min(1) < 1.6)]


def levers(atlas):
    """323 „Capete pârghii balama” conținea doar 8 triunghiuri din vechea bază a antenei, vizibile pe aripă.
    Primește plăcuțele dintre capetele pârghiilor 97/100 și capota portbagajului, la contactul măsurat pe V17."""
    material = atlas.parts(97)[0]['material']
    plates = []
    for side in (1, -1):
        top = lambda x: 946.1-(x-1738)*.088
        plates.append(mesh(hull([(x, top(x)+dy, side*z) for x, e in ((1742, 2), (1746, 0), (1807, 0), (1811, 2))
                                 for z in (526+e, 554-e) for dy in (.5, 1.6)])))
    atlas.parts(323)[:] = [atlas.primitive(material, *merge(*plates))]


def patch(atlas):
    """Triunghiul lipsă din aripa 79, între cele trei vârfuri existente ale conturului."""
    k = next(k for k, p in enumerate(atlas.parts(79)) if p['material'] == PAINT)
    v, n, f, color, _ = atlas.data_of(atlas.parts(79)[k])
    corners = np.array([[1550.5, 896.7, 737.2], [1481.7, 900.8, 743.3], [1547.6, 908.9, 722.8]])
    index = []
    for c in corners:
        near = np.where(np.linalg.norm(v-c, axis=1) < .3)[0]
        index.append(near[np.argmax(n[near]@[0, .62, .78])])
    t = v[index]
    cross = np.cross(t[1]-t[0], t[2]-t[0])
    order = [0, 1, 2] if cross[2] > 0 else [0, 2, 1]
    index = np.array(index)[order]
    atlas.parts(79).append(atlas.primitive(PAINT, v[index], n[index], [[0, 1, 2]], color[index]))


def inside(atlas):
    """Piese interioare care ieșeau prin caroserie. Mutări mici, fără schimbarea formei."""
    eye = np.eye(3)
    for i, side in ((408, 1), (416, -1)):
        atlas.parts(i)[:] = [atlas.move(p, eye, np.array([0, -22, -14*side])) for p in atlas.parts(i)]
    for k, p in enumerate(atlas.parts(910)):
        v = atlas.data_of(p)[0]
        for side in (1, -1):
            p = atlas.move(p, eye, np.array([0, -1, -7*side]), (v[:, 0] > 950) & (v[:, 2]*side > 500))
        atlas.parts(910)[k] = p
    for k, p in enumerate(atlas.parts(204)):
        v, n, f, color, uv = atlas.data_of(p)
        far = np.abs(v[:, 2]) > 604
        v[far, 2] = np.sign(v[far, 2])*(605+(np.abs(v[far, 2])-605)*.68)
        atlas.parts(204)[k] = atlas.place(p, v)


def pillars(atlas):
    """Fețele 306/298 ale montantului A ieșeau cu 3–7 mm prin rama ușii. Se retrag sub tablă."""
    for i, doors, side in ((306, (1201, 788, 936), 1), (298, (1200, 788, 936), -1)):
        skin = np.concatenate([triangles(atlas, d, PAINT) for d in doors])*[1, 1, side]
        skin = skin[(skin[:, :, 1].max(1) > 860) & (skin[:, :, 0].min(1) < 260) & (skin[:, :, 2].min(1) > 450)]
        edge = np.unique(skin.reshape(-1, 3).round(2), axis=0)
        for k, p in enumerate(atlas.parts(i)):
            v = atlas.data_of(p)[0]
            moved = 0
            for a in np.where((v[:, 1] > 862) & (v[:, 0] < 230))[0]:
                z = ray_depth(skin, 2, v[a, 0], v[a, 1], 1)
                if np.isnan(z):          # în rostul de lângă ramă: cea mai apropiată tablă, până la 25 mm
                    d = np.hypot(*(edge[:, :2]-v[a, :2]).T)
                    z = edge[d < 30, 2].min()-5 if d.min() < 25 else np.nan
                if np.isfinite(z) and v[a, 2]*side > z-2.5:
                    v[a, 2], moved = side*(z-2.5), moved+1
            if moved:
                atlas.parts(i)[k] = atlas.place(p, v)


def dashboard(atlas):
    """Colțurile planșei de bord 203 treceau prin aripi la baza parbrizului."""
    for k, p in enumerate(atlas.parts(203)):
        v = atlas.data_of(p)[0]
        out = (v[:, 0] < -870) & (np.abs(v[:, 2]) > 694) & (v[:, 1] > 840)
        if out.any():
            v[out, 2] = np.sign(v[out, 2])*694
            atlas.parts(203)[k] = atlas.place(p, v)


def lining(atlas):
    """Podeaua avea pete Sacco zimțate printre triunghiurile negre. Dedesubt e protecție antifonică."""
    for i in (956, 957, 958, 960, 961, 1103):
        for p in atlas.parts(i):
            if p['material'] == SACCO:
                p['material'] = LINING


def update(atlas):
    patch(atlas)
    vent(atlas)
    antenna(atlas)
    levers(atlas)
    inside(atlas)
    pillars(atlas)
    dashboard(atlas)
    lining(atlas)
    out = {741: 'Panou cu patru fante la baza stâlpului C, cu grilă neagră în spate', 12: 'Antenă telescopică cu papuc de cauciuc pe aripă',
           1111: 'Suporturi fără piulița care acoperea baza antenei', 79: 'Tabla completată lângă antenă, fără fâșia vechii grile',
           78: 'Fără fâșia vechii grile de la stâlpul C', 408: 'Retractor retras sub stâlpul C', 416: 'Retractor retras sub stâlpul C',
           910: 'Capace retrase sub lonjeronul plafonului', 204: 'Duze laterale scurtate sub capotă',
           306: 'Fața montantului A retrasă sub rama ușii', 298: 'Fața montantului A retrasă sub rama ușii',
           323: 'Plăcuțe între capetele pârghiilor și capotă; resturile bazei de antenă au fost scoase',
           203: 'Colțurile planșei retrase sub aripi'}
    out.update({i: 'Protecție antifonică uniformă, fără pete în nuanța Sacco' for i in (956, 957, 958, 960, 961, 1103)})
    return out
