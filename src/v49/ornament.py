"""Ornamentul negru al broaștei (item 18), la toate cele patru uși, pus în nodurile broaștelor 254, 248, 265 și 260.

Planșele EPC 72/030 (reperele 29 și 32) și 73/030 (32 și 35): capac în formă de C, prins cu un șurub. Fotografiile de interior 3, 46 și
109 ale unui 190 E 2.5-16 Evolution I (thembmarket.com) arată conturul: dreptunghi cu colțuri rotunjite, ieșit peste panou, gură
dreptunghiulară cât gura broaștei și șurubul sub ea. Scara vine din gura broaștei și dă circa 73 × 48 mm; adâncimea, 48 în față și 55 în spate, este estimată.
Garnitura ușii trece pe sub el, puțin turtită, ca în fotografii. Decupajul panoului urmează conturul ornamentului.
"""
import numpy as np
from base import module
from kit import *
from forms import mesh
import clear
import bay

# marginea ușii la mijlocul gurii, direcția în sus de-a lungul ei, spre interiorul panoului; fața de sus, placa broaștei, talpa garniturii
FRONT = dict(e=(167., 675.5), t=(0., 1.), d=(-1., 0.), top=736., plate=754.5, seal=(749., .58), aside=4.6, lock=(254, 248), panel=(881, 875), strip=(117, 110), depth=48., pull=((5.5, 18), (0, 1)))
REAR = dict(e=(1066.8, 725.), t=(.852, .523), d=(-.523, .852), top=734., plate=750.6, seal=(747., .6), aside=-1., lock=(265, 260), panel=(893, 887), strip=(129, 123), depth=55., pull=((19, 70), (8, 28)))
UP, DOWN, MOUTH, IN = 34.4, -38.6, 11.2, 27.


def rect(a0, a1, b0, b1, r):
    return CrossSection.square([a1-a0-2*r, b1-b0-2*r]).translate([a0+r, b0+r]).offset(r, JoinType.Round, 2, 40) if r else CrossSection.square([a1-a0, b1-b0]).translate([a0, b0])


def frame(k):
    """(t, d, |z|) → modelul de pe stânga."""
    return np.array([[k['t'][0], k['d'][0], 0, k['e'][0]], [k['t'][1], k['d'][1], 0, k['e'][1]], [0, 0, 1, 0]], float)


def body(k, grow=0.):
    g, top, DEPTH = grow, k['top'], k['depth']
    q = rect(DOWN-g, UP+g, 1, DEPTH+g, 11)+rect(DOWN-g, UP+g, 1-g, 20, 2.5)
    if grow:
        return q.extrude(60).translate([0, 0, top-20]).transform(frame(k))
    rows = lambda o: [np.c_[r, np.full(len(r), z)] for z, i in ((top, 4.6), (top+.6, 2.6), (top+1.8, 1.1), (top+4, .1), (744, 0)) for r in (q.offset(-i-o).to_polygons()[0],)]
    shell = hull(np.vstack(rows(0)))-hull(np.vstack(rows(2.4))).translate([0, 0, 2.6])
    mouth = rect(-MOUTH, MOUTH, -5, IN, 3)
    flare = hull(np.vstack([np.c_[r, np.full(len(r), z)] for z, i in ((top-1, 3.4), (top+3.4, 0)) for r in (mouth.offset(i).to_polygons()[0],)]))
    wall = (mouth.offset(2.2)-mouth).extrude(k['plate']-.4-top-2.4).translate([0, 0, top+2.4]) ^ rect(DOWN, UP, 1, DEPTH, 0).extrude(100).translate([0, 0, top-10])
    boss = cylinder((-23.6, 15, top+2), (-23.6, 15, k['plate']-.4), 6.4, n=28)
    lip = (rect(DOWN, UP, 1, 3.4, 0)-rect(-MOUTH, MOUTH, 0, 5, 0)).extrude(k['plate']-2-744).translate([0, 0, 743.9])
    out = shell+wall+boss+lip-mouth.extrude(40).translate([0, 0, top-8])-flare
    # garnitura ușii intră și iese pe sub capetele capacului
    for a0, a1 in ((DOWN-1, DOWN+12), (UP-12, UP+1)):
        out -= box((a0, 19, top+2.6), (a1, DEPTH+1, 760))
    out -= box((-MOUTH-4, IN-.5, top+2.6), (MOUTH+4, IN+6, 760))
    out -= cylinder((-23.6, 15, top-1), (-23.6, 15, top+2.6), 5.6, n=32)
    return out


def screw(k):
    top = k['top']
    head = turned([(top+2.5, 4.8), (top+1.4, 4.6), (top+.7, 3.2)], (-23.6, 15, 0), (0, 0, 1), 28)
    for a in (0, 90):
        head -= box((-2.4, -.5, top), (2.4, .5, top+1.9)).rotate([0, 0, a+20]).translate([-23.6, 15, 0])
    return head


turned = bay.turned


def flip(m):
    return m.mirror([0, 0, 1])


def notch(atlas, i, k):
    """Decupajul din panou: conturul ornamentului, cu colțurile rotunjite, la 0,4 mm de el. Triunghiurile se taie pe laturile conturului."""
    E, T, D = (np.array(k[q]) for q in 'etd')
    ring = rect(DOWN-.4, UP+.4, -30, k['depth']+.4, 11.4).to_polygons()[0]
    step = np.roll(ring, -1, axis=0)-ring
    ring, step = ring[np.hypot(*step.T) > 1e-6], step[np.hypot(*step.T) > 1e-6]
    out = np.c_[step[:, 1], -step[:, 0]]/np.hypot(*step.T)[:, None]                        # normalele spre exterior
    level = (out*ring).sum(1)
    far = lambda q: np.c_[(q[:, :2]-E)@T, (q[:, :2]-E)@D]@out.T-level
    kept = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        table = np.hstack([q for q in (v, n, c, t) if q is not None])
        d = far(v)[f]
        hit = (d.min(1) < 0).all(1)
        new = []
        for poly in table[f[hit]]:
            for j in range(len(out)):
                s = far(poly)[:, j]
                if (s <= 0).all():
                    continue
                inside, outside = [], []
                for q in range(len(poly)):
                    r = (q+1) % len(poly)
                    (outside if s[q] > 0 else inside).append(poly[q])
                    if (s[q] > 0) != (s[r] > 0):
                        m = poly[q]+(poly[r]-poly[q])*(s[q]/(s[q]-s[r]))
                        inside.append(m)
                        outside.append(m)
                new += [np.array([outside[0], outside[q], outside[q+1]]) for q in range(1, len(outside)-1)]
                poly = np.array(inside)
                if len(poly) < 3:
                    break
        rows = np.vstack([table[f[~hit]].reshape(-1, table.shape[1]), *new])
        if not len(rows):
            continue
        rows, index = np.unique(rows.round(5), axis=0, return_inverse=True)
        tri = index.ravel().reshape(-1, 3)
        q = rows[tri][:, :, :3]
        tri = tri[np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1) > 1e-4]
        g = 6+(0 if c is None else c.shape[1])
        kept.append(atlas.primitive(p['material'], rows[:, :3], rows[:, 3:6]/np.linalg.norm(rows[:, 3:6], axis=1)[:, None], tri, None if c is None else rows[:, 6:g], None if t is None else rows[:, g:]))
    atlas.parts(i)[:] = kept


def patch(atlas):
    for k in (FRONT, REAR):
        c, s = body(k).transform(frame(k)), screw(k).transform(frame(k))
        E, T, D = (np.array(k[q]) for q in 'etd')
        zb, f = k['seal']

        def squash(v, DEPTH=k['depth']):
            a, b = (v[:, :2]-E)@T, (v[:, :2]-E)@D
            m = (1-ease(UP-6, UP+22, a))*ease(DOWN-22, DOWN+6, a)*(1-ease(DEPTH-6, DEPTH+18, b))
            z = np.abs(v[:, 2])
            return np.c_[v[:, :2]+D*(k['aside']*m)[:, None], np.sign(v[:, 2])*np.where(z < zb, zb-(zb-z)*(1-(1-f)*m), z)]

        def close(v, DEPTH=k['depth']):
            """În fotografii panoul ajunge până la ornament; rostul rămas din V46 se închide."""
            a, b = (v[:, :2]-E)@T, (v[:, :2]-E)@D
            (g, far), (h, low) = k['pull']
            m = g*ease(DEPTH-12, DEPTH, b)*(1-ease(DEPTH+2, DEPTH+far, b))*ease(DOWN-18, DOWN+8, a)*(1-ease(UP-18, UP+4, a))                # sus rămâne loc garniturii
            n = h*(1-ease(DOWN, DOWN+12, a))*ease(DOWN-low, DOWN-2, a)*ease(4, 24, b)*(1-ease(DEPTH-6, DEPTH+30, b))
            return v+np.c_[T*n[:, None]-D*m[:, None], 0*m]
        for j, side in enumerate((1, -1)):
            clear.warp(atlas, k['panel'][j], close)
            put = flip if j else (lambda m: m)
            atlas.parts(k['lock'][j]).extend([atlas.primitive(bay.BLACK, *mesh(put(c), 38)), atlas.primitive(bay.STEEL, *mesh(put(s), 34))])
            notch(atlas, k['panel'][j], k)
            atlas.parts(k['strip'][j])[:] = [atlas.primitive(p['material'], squash(v), n, f, c, t) for p in atlas.parts(k['strip'][j]) for v, n, f, c, t in [atlas.data_of(p)]]


def parts():
    return {}
