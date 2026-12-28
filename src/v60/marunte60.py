"""Piese mici: capacele șinelor de centură, supapa roții de rezervă, cheia și cutiile de rezervă.

Capacul A 124 919 35 20: classicmercedesparts 25774. Cheia 72/030:101: fotografia 60 a mașinii din 1986 (The MB Market) și classicmercedesparts 54080.
Supapa rezervei: aceeași piesă ca la roțile de pe mașină (727), așezată pe janta 1014. Cutiile 58/015:47 și 50 sunt desenate numai în planșă; locul lor, în
torpedou, este ales de noi.
"""
import numpy as np
from bay import rbox, turned
from forms import mesh, union
from kit import A, both, cylinder, frame, unit
from noduri import ID
from solid import box, hull
from tabla import poly

GRAIN, BLACK, STEEL, GLASS, BRASS, RED, CREAM, WHITE = 125, 30, 3, 92, 117, 38, 78, 48


def rail_caps():
    """Capac trapezoidal granulat peste capătul din spate al șinei, deschis spre șină; coaste pe dos."""
    c = A(93, 332, 0)

    def ring(z, grow):
        q = poly([(-25, -16.5), (22, -21.5), (27, -17), (29, 0), (27, 17), (22, 21.5), (-25, 16.5)], 4).offset(grow).to_polygons()[0]
        return q, z
    def shell(levels):
        return union([hull(np.vstack([np.c_[ring(z, g)[0]+c[:2], np.full(len(ring(z, g)[0]), z)] for z, g in pair])) for pair in zip(levels, levels[1:])])
    s = shell([(122, 0), (139, -1), (144, -3.4), (147, -8), (148, -14)])-shell([(121, -2), (138, -3), (142, -5.4), (145, -10), (146, -15)])
    s -= box((50, 322.8, 120), (74, 341.2, 135.5))                               # trecerea șinei
    ribs = [box((86+dx, 332+s1*12.4-.7, 126), (98+dx, 332+s1*12.4+.7, 143)) for dx in (-6, 8) for s1 in (-1, 1)]+[box((113, 331.3, 126), (118, 332.7, 142))]
    return both({GRAIN: [s, *ribs]})


# supapa: cadrul roții din stânga față (centrul 720…727) dus pe janta de rezervă, cu fața din afară în sus
ROAD, SPARE = A(-1456, 305, 634), A(1770, 273.5, -125)


def spare_valve(atlas):
    m = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    out = []
    for p in atlas.parts(727):
        v, n, f, c, t = atlas.data_of(p)
        out.append(atlas.primitive(p['material'], (v-ROAD)@m.T+SPARE, n@m.T, f, c, t))
    return out


def key():
    """Capul: 29 × 27 × 4,6 mm, gaură ovală și desen de împletitură; lama plată intră în butuc."""
    p = A(-585, 787, 187)
    m = frame(p, A(1, 0, 0), A(0, 1, 0))
    head = poly([(4, -13.4), (28, -14.6), (31, -12), (31, 12), (28, 14.6), (4, 13.4), (2, 11), (2, -11)], 3.2)
    eye = poly([(23+4*np.cos(t), 8*np.sin(t)) for t in np.linspace(0, 2*np.pi, 40, endpoint=False)])
    s = (head-eye).offset(-.5).extrude(4.6).translate([0, 0, -2.3])+(head-eye).extrude(3.6).translate([0, 0, -1.8])
    s += (eye.offset(1.5)-eye).extrude(5).translate([0, 0, -2.5])
    grain, clean = [], head.offset(-1.4)-eye.offset(2.2)
    for i in range(12):
        for j in range(12):
            x, y = 3+i*2.4+(j % 2)*1.2, -14+j*2.4
            q = poly([(x, y), (x+1.6, y), (x+1.6, y+1.6), (x, y+1.6)])
            if (q-clean).area() < .05:
                grain.append(q)
    from manifold3d import CrossSection, OpType
    bumps = CrossSection.batch_boolean(grain, OpType.Add)
    s += bumps.extrude(5.5).translate([0, 0, -2.75])
    blade = poly([(4, -3.7), (4, 3.7), (-40, 3.7), (-44, 1.6), (-44, -1.6), (-40, -3.7)]).extrude(2.2).translate([0, 0, -1.1])
    wave = poly([(-2, 1.4), *[(-4-k*2, -.6+1.1*np.sin(k*1.9)) for k in range(19)], (-43, -.8), (-43, -2.4), (-2, -2.2)])
    for z in (.5, -1.4):
        blade -= wave.extrude(.9).translate([0, 0, z])                            # canalul frezat pe fiecare față
    neck = poly([(-1, -4.8), (5, -4.8), (5, 4.8), (-1, 4.8)], .8).extrude(3).translate([0, 0, -1.5])
    return {GRAIN: [s.transform(m)], STEEL: [(blade+neck).transform(m)]}


SLOPE = unit(A(54, -15, 0))
UP = A(-SLOPE[1], SLOPE[0], 0)


def boxed(lo, hi, r=2.):
    return rbox(lo, hi, r, 1)


def bulbs():
    """Reper local: x spre ușița torpedoului, y în sus, z de-a lungul mașinii. Capac deschis, ca în planșă."""
    m = frame(A(-717, 755.6, -474), SLOPE, UP)
    base = boxed((0, 0, 0), (58, 30, 84), 3)-boxed((1.8, 1.8, 1.8), (56.2, 36, 82.2), 2)
    tray = box((1.6, 14, 1.6), (56.4, 15.6, 82.4))
    glass, brass = [], []
    spots = [(15, 14, 12, 7.5), (15, 42, 12, 7.5), (15, 70, 12, 7.5), (42, 13, 9, 7.4), (42, 35, 9, 7.4), (42, 55, 6, 4.6), (42, 70, 6, 4.6)]
    for x, z, r, b in spots:
        tray -= cylinder((x, 10, z), (x, 20, z), b+.3, n=28)
        brass.append(cylinder((x, 4, z), (x, 19, z), b, n=32)+cylinder((x, 2.4, z), (x, 4.1, z), b*.45, n=16)+(cylinder((x-b-1.6, 8, z), (x+b+1.6, 8, z), 1, n=12) if b > 5 else cylinder((x, 5, z), (x, 7, z), b+.5, n=20)))
        glass.append(turned([(18.6, b*.78), (21, b*.8), (21+r*.5, r*.96), (21+r*.9, r), (21+r*1.4, r*.84), (21+r*1.75, r*.5), (21+r*1.86, r*.12)], (x, 0, z), (0, 1, 0), 36))
    lid = boxed((0, 0, 0), (58, 18, 84), 3)-boxed((1.8, 1.8, 1.8), (56.2, 24, 82.2), 2)
    # capacul închis stă cu gura în jos peste cutie; aici este deschis cu 22°, cât lasă tavanul torpedoului, în jurul balamalei din spate
    a = np.radians(22)
    ca, sa = np.cos(a), np.sin(a)
    turn = np.array([[ca, -sa, 0, 0], [sa, ca, 0, 0], [0, 0, 1, 0]], float)
    lid = lid.transform([[1, 0, 0, .9], [0, -1, 0, 18.3], [0, 0, -1, 84]]).transform(turn).translate([-.9, 30, 0])
    hinge = cylinder((-.9, 30, 10), (-.9, 30, 74), 1.3, n=16)
    latch = box((57.6, 20, 34), (59.4, 31, 50))
    return {BLACK: [q.transform(m) for q in (base+hinge+latch, tray, lid)], GLASS: [q.transform(m) for q in glass], BRASS: [q.transform(m) for q in brass]}


def fuses():
    m = frame(A(-722, 757.4, -387), SLOPE, UP)
    sleeve = box((0, 0, 0), (30, 11, 34))-box((1.2, 1.2, -1), (28.8, 9.8, 35))
    drawer = box((1.6, 1.6, 20), (28.4, 8.8, 54))-box((2.8, 2.8, 21.2), (27.2, 12, 52.8))
    ceramic = {RED: [], WHITE: [], CREAM: []}
    metal = []
    for k, c in enumerate((RED, WHITE, CREAM, RED)):
        z = 25+k*7.4
        ceramic[c].append(cylinder((5.6, 6, z), (24.4, 6, z), 2.9, n=24))
        metal.append(cylinder((3.2, 6, z), (6, 6, z), .5, 2.9, 20)+cylinder((24, 6, z), (26.8, 6, z), 2.9, .5, 20)+box((5, 8.4, z-.7), (25, 9, z+.7)))
    return {BLACK: [q.transform(m) for q in (sleeve, drawer)], **{c: [q.transform(m) for q in v] for c, v in ceramic.items()}, STEEL: [q.transform(m) for q in metal]}


def parts():
    return {ID['capace_sina']: rail_caps(), ID['cheie']: key(), ID['cutie_becuri']: bulbs(), ID['cutie_sigurante']: fuses()}


def patch(atlas):
    i = ID['supapa_rezerva']
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = spare_valve(atlas)
