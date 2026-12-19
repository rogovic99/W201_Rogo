"""Panouri 741. Secțiunile stâlpului și aripilor sunt preluate prin metoda V18."""
import numpy as np
from manifold3d import CrossSection
from details import cut, triangles, PAINT, SATIN, SLOTS
from solid import merge, shade, rounded


def update(atlas):
    panels, blacks = [], []
    for side, wing in ((1, 79), (-1, 78)):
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
            xa, xb = 1153+u*(1481-1153), 1185+u*(1530-1185)
            a = np.c_[xa, np.polyval(A[0], xa), np.polyval(A[1], xa)]
            b = np.c_[xb, np.polyval(B[0], xb), np.polyval(B[1], xb)]
            d = b-a
            d /= np.linalg.norm(d, axis=1)[:, None]
            v = np.clip(v, -.04, 1.04)
            length = np.linalg.norm(b-a, axis=1)
            p = a+d*(2.3+v*(length-5.0))[:, None]
            n = np.cross([1, 0, 0], d)
            n /= np.linalg.norm(n, axis=1)[:, None]
            n *= np.sign(n[:, 2])[:, None]
            # ușoară bombare, ca trecerea stâlp–aripă să nu fie plată
            shoulder = (5+6*np.sin(np.pi*v))*np.clip(1-u/.24, 0, 1)**2
            return (p+n*(w+shoulder+1.85*np.sin(np.pi*v))[:, None])*mirror

        def warp(solid):
            m = solid.refine_to_length(.035).to_mesh()
            p = place(np.asarray(m.vert_properties)[:, :3].astype(float)*[1, 1, 100])
            f = np.asarray(m.tri_verts).astype(int)
            return shade(p, f if side > 0 else f[:, ::-1], 40)

        def shape(x, y, w, h, radius):
            # Desen în mm, normalizat la parametrizarea curbată V18.
            outline = rounded(w, h, radius, 6)+[x+w/2, y+h/2]
            return CrossSection([outline/[330, 55]])

        plate = shape(0, 0, 330, 55, 3)
        frame = shape(-2, -.9, 334, 56.8, 4)-shape(2, 2, 326, 51, 2)
        back = shape(27, 5, 270, 42, 3).extrude(.012).translate([0, 0, -.075])
        lips = []
        for a, b, c, d in SLOTS:
            x, y, w, h = a*330, c*55, (b-a)*330, (d-c)*55
            plate -= shape(x, y, w, h, 2.85)
            # Deflector interior la baza fiecărei fante, cu muchie vopsită.
            lip = shape(x+2, y+h-1.6, w-4, 2.4, 1.1).extrude(.039).translate([0, 0, -.058])
            lips.append(lip)
            back += shape(x+1, y+h+1.15, w-2, 1.05, .5).extrude(.042).translate([0, 0, -.067])
        for x in np.linspace(58, 252, 7):
            rib = shape(x, 7, 1.2, 37, .5)
            for _, _, _, d in SLOTS:
                rib -= shape(x-1, d*55-1.9, 3.2, 3, .2)
            back += rib.extrude(.045).translate([0, 0, -.075])
        # Un singur solid vopsit. Nervurile se opresc înaintea deflectoarelor.
        panel = plate.extrude(.02).translate([0, 0, -.02])
        for lip in lips:
            panel += lip
        panels.append(warp(panel))
        blacks.extend([warp(back), warp(frame.extrude(.012).translate([0, 0, -.035]))])
    atlas.parts(741)[:] = [atlas.primitive(PAINT, *merge(*panels)), atlas.primitive(SATIN, *merge(*blacks))]
    # Două fâșii de la grila veche, izolate complet de suprafața vitrată.
    glass = atlas.parts(740)[0]
    v, _, f, _, _ = atlas.data_of(glass)
    stray = abs(v[f, 2]) > 640
    assert stray.all(1).sum() == 20 and np.array_equal(stray.any(1), stray.all(1))
    atlas.parts(740)[0] = atlas.keep(glass, ~stray.all(1))
    return {740: 'Lunetă fără fâșiile izolate din dreptul fantelor laterale',
            741: 'Panouri curbate cu patru fante rotunjite, deflectoare și garnitură perimetrală'}
