"""Lămpile din spate: 1092–1096 (stânga), 1085–1089 (dreapta), cu fișa mutată pe muchia de jos: 277 și 275. Planșa EPC 82/225.

Fotografii: classicmercedesparts.co.uk 53876 (lampa stângă întreagă, din toate părțile și deschisă), 14564 (carcasa reflectoarelor)
și 51487 (suportul becurilor, pe ambele fețe). Dispersorul rămâne cel din V42. Suportul becurilor stă în planul din V46;
adâncimile cupelor, nervurile și grosimile sunt estimate.
"""
from materials import *
from glass import *

BLACK, MIRROR, STRIP, COPPER, RUBBER, BULB, HOLDER = 89, 90, 17, 117, 14, CLEARSKIN, 91
# curba dispersorului în plan, la y 680, cu 2 mm în față: (z, X, înclinarea pe milimetru de înălțime). Citită din src/v42/lamps.py
LENS = np.array([(299, 2159.4, .084), (340, 2158.8, .084), (440, 2157.4, .083), (560, 2155.4, .083), (600, 2154.5, .084), (620, 2153, .085), (640, 2150.2, .086), (650, 2147.4, .09),
                 (660, 2142.8, .097), (670, 2135.7, .115), (680, 2123.5, .15), (690, 2104.8, .205), (700, 2078.3, .265), (710, 2044.9, .3), (717, 2018.2, .3)])
LENS, SLOPE = LENS[:, :2], LENS[:, 2]
MOUTH = np.array([(616, 2010.5), (637, 2011), (676, 2024.5), (716, 2041), (737, 2051), (746, 2060)], float)   # decupajul aripii: (y, X)
LOW, HIGH = 623.4, 741.8
FIELDS = [(301, 375), (375, 445), (445, 520), (520, 592), (592, 676)]
CENTRE = [(338, 684), (410, 684), (482, 684), (556, 684), (630, 684)]
SOCKET = 2094.                                             # fundul cupelor
FLOOR = 2111.                                              # placa plată din jurul cupei din mijloc
HOLES = [(664, 732), (518.5, 733), (374.5, 734), (668, 632), (518.5, 632), (374.5, 632)]   # prinderile, din 14564/0 și 53876/12: (z, y)
TUBES = [(592, 684), (375, 684)]
PINS = [(2090, 535.8), (2090, 526.8), (2077, 535.8), (2077, 526.8), (2077, 517.8)]         # cei cinci pini rotunzi: (X, z)


def back(z):
    """Planul suportului de becuri: drept, apoi înclinat spre față lângă aripă."""
    return np.interp(z, (0, 612, 652, 690, 720), (2073, 2071, 2028, 2015, 2013))


def lean(g):
    """Partea din spate este înclinată cu 37 mm pe metru, ca tabla; spre dispersor înclinarea crește până la cea a sticlei."""
    g = np.array(g, float)
    x, y, z = g[..., 0], g[..., 1], g[..., 2]
    front = np.interp(z, LENS[:, 0], LENS[:, 1])-5
    start = np.minimum(2100, back(z)+22)
    t = np.clip((x-start)/np.maximum(front-start, 6), 0, 1)
    g[..., 0] = x+(y-680)*(.037*(1-t)+np.interp(z, LENS[:, 0], SLOPE)*t)
    return g


def tilted(s):
    return s.warp_batch(lean)


def prism_y(points, y0, y1):
    """Contur (z, X) extrudat pe Y."""
    c = CrossSection([[list(map(float, p)) for p in points]])
    c = c if c.area() > 1 else CrossSection([[list(map(float, p)) for p in points[::-1]]])
    return c


def tall(c, y0, y1):
    return c.extrude(y1-y0).transform([[0, 1, 0, 0], [0, 0, 1, y0], [1, 0, 0, 0]])


def footprint():
    z = np.r_[301, 612, np.arange(620, 653, 8), 668, 684, 700, 711]
    return prism_y([*[(a, b-5) for a, b in LENS[:-1]], *[(a, float(back(a))+2) for a in z[::-1]]], 0, 1)


def aft():
    """Partea din spatele muchiei înclinate a aripii."""
    pts = [(MOUTH[0, 1]+3, 600), *[(x+3, y) for y, x in MOUTH], (2064, 760), (2260, 760), (2260, 600)]
    return CrossSection([[list(map(float, p)) for p in pts]]).extrude(200).translate([0, 0, 560])


def housing():
    """1093: carcasa lămpii, deschisă spre dispersor și spre suport. Pe dinafară este neagră; interiorul și muchia din față sunt aluminizate (14564)."""
    c = footprint()
    outer_ = tall(c, LOW, HIGH)
    hollow = tall(c.offset(-2.2)+c.offset(-2.2).translate([0, 30])+c.offset(-2.2).translate([0, -30])-CrossSection.square([60, 400]).translate([709, 1900]), LOW+2.2, HIGH-2.2)
    hollow ^= box((1900, 500, 303.2), (2300, 800, 709))
    s = outer_-hollow
    front = prism_y([*[(a, b-5) for a, b in LENS[:-1]], *[(a, b-14) for a, b in LENS[:-1][::-1]]], 0, 1)
    s += tall(front^c, LOW, LOW+5)+tall(front^c, HIGH-5, HIGH)
    s += tall(CrossSection.square([4.5, 12]).translate([301, 2136]), LOW, HIGH)
    s = (s^box((1900, 500, 280), (2300, 800, 694)))+(s^aft()^box((1900, 500, 694), (2300, 800, 760)))
    s += union([cylinder((SOCKET+.4, y, z), (FLOOR-1.6, y, z), 5, n=20) for z, y in HOLES+TUBES])
    # urechea de jos și rosturile din jurul mufei: tăietură în trapez, ca în 53876/10
    s += box((2098, 616.5, 440), (2124, LOW+2, 462))-box((2104, 610, 445), (2118, LOW-.5, 457))
    seam = [(303, 2084), (486, 2084), (494.5, 2099), (557, 2099), (565, 2084), (612, 2084), (636, 2070), (660, 2048)]
    s -= union([hull([(x+dx, y, z+dz) for z, x in q for y in (LOW-3, LOW+.9) for dx, dz in ((-.45, 0), (.45, 0), (0, -.45), (0, .45))]) for q in zip(seam, seam[1:])])
    s -= box((2073.5, 600, 507), (2096.5, LOW+2.4, 545))
    # închiderea de lângă aripă: urmează muchia înclinată a decupajului
    slim = tall(c.offset(-4.8)+(c^CrossSection.square([30, 40]).translate([690, 2000])).offset(-4.8), LOW, HIGH)
    s += (slim^aft()^box((1900, 500, 690.6), (2300, 800, 760)))-aft().translate([2.4, 0, 0])
    s += (slim^box((2018, LOW+2, 690.6), (2300, HIGH-2, 692.8)))-aft().translate([2.4, 0, 0])
    s -= box((2147, LOW+5.2, 290), (2300, HIGH-8.8, 306))  # marginea dinspre număr rămâne sub capătul întors al dispersorului
    core = c.offset(-1.1)
    lining = tall(core, LOW+1.1, HIGH-1.1)^box((FLOOR, 500, 302.2), (2300, 800, 760))
    lining += tall(prism_y([*[(a, b+20) for a, b in LENS], *[(a, b-6.2) for a, b in LENS[::-1]]], 0, 1), LOW-1, HIGH+1)
    return {BLACK: [tilted(s-lining)], DULL: [tilted(s^lining)]}


def octagon(z0, z1, y0, y1, low, high):
    """Contur cu colțuri teșite; `low` și `high` sunt teșiturile dinspre mijlocul mașinii și dinspre aripă."""
    a, b = low, high
    return np.array([(z0+a, y0), (z1-b, y0), (z1, y0+b), (z1, y1-b), (z1-b, y1), (z0+a, y1), (z0, y1-a), (z0, y0+a)], float)


def outlines():
    """Conturul fiecărei cupe în (z, y), din 14564/0 și 4: între cupe rămân goluri, iar cea din mijloc este mică și octogonală."""
    y0, y1 = LOW+6, HIGH-6
    return [octagon(303.8, 372, y0, y1, 5, 7), octagon(378, 442.5, y0, y1, 7, 5), octagon(452, 514, 650, 718, 14, 14),
            octagon(523, 588.5, y0, y1, 7, 8), octagon(595.5, 671, y0, y1, 5, 13)]


def reach(outline, centre, a):
    """Distanța de la centru la un contur convex, pe direcțiile a."""
    p = outline-centre
    e = np.roll(p, -1, 0)-p
    n = np.c_[e[:, 1], -e[:, 0]]/np.linalg.norm(e, axis=1)[:, None]
    d = np.c_[np.cos(a), np.sin(a)]@n.T
    return np.where(d > 1e-9, (n*p).sum(1)/np.maximum(d, 1e-9), 1e9).min(1)


def bowl(r):
    return SOCKET+(r**2-11.5**2)/(4*13.5)


def rim(z):
    return np.minimum(np.interp(z+np.clip((z-640)/5, 0, 7), LENS[:, 0], LENS[:, 1])-7, 2146)


def cups():
    """1094, partea aluminizată (14564): cinci cupe separate, cu pereți până la fundul carcasei; cea din mijloc stă în placa plată."""
    bright, back_, dull, plate_ = [], [], [], flat(shape([(303.4, LOW+2.4), (640, LOW+2.4), (672, LOW+2.4), (672, HIGH-2.4), (303.4, HIGH-2.4)], 2), FLOOR-1.6, FLOOR)
    for k, (outline, centre) in enumerate(zip(outlines(), CENTRE)):
        zc, yc = centre
        hole, notch = (11.5, 3.2) if k != 2 else (8, 0)
        corner = np.arctan2(outline[:, 1]-yc, outline[:, 0]-zc)
        tab = np.radians([h+w for h in (-90, 90) for w in (-10.5, -10, 10, 10.5)])
        a = np.unique(np.round(np.r_[np.linspace(-np.pi, np.pi, 73), corner, tab], 6))
        c, s = np.cos(a), np.sin(a)
        ray = reach(outline, np.array(centre, float), a)
        start = hole+notch*(abs(abs(np.degrees(a))-90) < 10.2)
        low, high = start.copy(), ray.copy()               # inelul pe care cupa atinge planul dispersorului
        for _ in range(40):
            half = (low+high)/2
            inside = bowl(half) < rim(zc+half*c)
            low, high = np.where(inside, half, low), np.where(inside, high, half)
        rows = []
        for q in (-1, *np.linspace(0, 1, 15), 1.5, 2):     # primul inel urmează crestăturile, al doilea este rotund
            r = start if q < 0 else hole+notch+.3+(low-hole-notch-.3)*q if q <= 1 else low+(ray-low)*(q-1)
            rows.append(np.c_[np.minimum(bowl(r), rim(zc+r*c)), yc+r*s, zc+r*c])
        g = np.array(rows)
        bright.append(surface(lean(g)[:, ::-1], 40))
        back_.append(surface(lean(g-[1.8, 0, 0]), 40))
        edge = g[-1]
        dull.append(surface(lean([edge, np.c_[np.full(len(edge), FLOOR-1.), edge[:, 1:]]]), 40))
        plate_ -= flat(CrossSection([outline[::-1].tolist()]) if CrossSection([outline.tolist()]).area() < 0 else CrossSection([outline.tolist()]), 2000, 2200)
    # cele două buzunare de lângă cupa din mijloc și tubulețele de prindere
    for y0, y1 in ((721, 735.5), (632, 647)):
        plate_ -= box((2000, y0, 469), (2200, y1, 497))
        plate_ += box((SOCKET+6, y0-1, 468), (FLOOR, y1+1, 498))-box((2000, y0, 469), (2200, y1, 497))
    plate_ += cylinder((SOCKET+6, 647, 483), (FLOOR+3, 647, 483), 5, n=28)^box((2000, 600, 470), (2200, 647.5, 496))
    for z, y in HOLES:
        plate_ += cylinder((FLOOR-1.6, y, z), (FLOOR+4, y, z), 6.6, n=28)
    for z, y in TUBES:
        plate_ += cylinder((FLOOR-1.6, y, z), (FLOOR+9, y, z), 6.2, n=28)+box((FLOOR-1.6, y-46, z-.8), (FLOOR+6, y+46, z+.8))
    plate_ -= union([cylinder((2000, y, z), (2200, y, z), 3.4, n=20) for z, y in HOLES+TUBES])
    plate_ = max(plate_.decompose(), key=lambda q: q.volume())
    bright.extend(prisms())
    # peretele lis dinspre aripă, curbat, de la muchia cupei mari până la capătul carcasei
    wing = [np.c_[np.full(2, x), (LOW+3, HIGH-3), np.full(2, z)] for x, z in ((2116, 671), (2104, 675), (2088, 678.5), (2070, 681), (2050, 683), (2036, 684.5))]
    dull.append(surface(lean(wing), 30))
    return bright, back_, [tilted(plate_), *dull]


def prisms():
    """Colțul de jos al cupei mari, spre aripă: fațete în trepte, separate de muchii (14564/0 și 1)."""
    centre, outline, out = np.array(CENTRE[4], float), outlines()[4], []
    for k, t in enumerate(np.arange(-88, -21, 11.)):
        for r in np.arange((46, 38, 28, 21, 21, 26, 31)[k], 70, 4.6):
            u, w = np.meshgrid(np.r_[0, np.linspace(0, 1, 5), 1], np.r_[0, np.linspace(0, 1, 4), 1], indexing='ij')
            a = np.radians(t+.4+10.2*u)
            end = np.minimum(reach(outline, centre, a.ravel()).reshape(a.shape)-.5, 200)
            rr = np.minimum(r+.25+4.1*w, end)
            if np.ptp(rr, axis=1).max() < 1.5:
                break
            foot = np.ones(a.shape, bool)
            foot[1:-1, 1:-1] = False
            z = centre[0]+rr*np.cos(a)
            g = np.stack([np.minimum(bowl(rr), rim(z))+np.where(foot, -.5, .3+.35*w), centre[1]+rr*np.sin(a), z], -1)
            out.append(surface(lean(g), 30))
    return out


def carrier():
    """Suportul negru al becurilor: tavă cu nervuri în zigzag, două zăvoare rotunde, fișa de jos și lamela zincată."""
    c = lambda g: prism_y(ring([(304+g, 2071+g*0), (612, 2071), (650, 2029), (690-g*.6, 2016.5), (690-g*.6, 2020), (651, 2032.6), (613.5, 2073.6), (304+g, 2073.6)], .5, 2), 0, 1)
    plate_ = tall(c(0), 627, 739)
    a = shape([(304, 627), (692, 627), (692, 739), (304, 739)], 9)
    plate_ ^= flat(a, 1990, 2120)
    rim = flat(shape([(304, 627), (612, 627), (612, 739), (304, 739)], 9)-shape([(306, 629), (610, 629), (610, 737), (306, 737)], 7), 2071, 2081)
    s = plate_+rim
    s += union([hull([(x, y+w, z) for z, x0 in ((612, 2072), (650, 2031)) for x in (x0, x0+8) for w in (-1, 1)]) for y in (628.5, 737.5)])
    def zig(y0, y1, zs):
        pts = [(z, y0 if k % 2 else y1) for k, z in enumerate(zs)]
        return [Manifold.batch_hull([cylinder((2072, y, z), (2080, y, z), .8, n=8) for z, y in q]) for q in zip(pts, pts[1:])]
    s += union(zig(697, 737, np.linspace(318, 602, 9))+zig(629, 671, np.linspace(318, 494, 6)))
    s += union([box((2072, y-.8, 306), (2081, y+.8, 611)) for y in (672, 696)])
    knobs = []
    for z in (369, 548):                                    # zăvoarele cu sfert de tură, în locașuri rotunde
        s -= cylinder((2060, 681, z), (2073, 681, z), 17.4, n=48)
        cup = turned([(2071, 17.2), (2071, 20), (2078, 18.6), (2078, .5)], (0, 681, z), (1, 0, 0), 48)-turned([(2060, 17.4), (2071.6, 17.2), (2076.4, 16), (2076.4, .5)], (0, 681, z), (1, 0, 0), 48)
        s += cup
        knobs.append(cylinder((2071.4, 681, z), (2077, 681, z), 11.5, n=40)+hull([(x, 681+h, z+w) for x, e in ((2065.5, .8), (2072, 1.5)) for h in (-10.5, 10.5) for w in (-e, e)])
                     +cylinder((2077, 681, z), (2086, 681, z), 4, n=20)+box((2084, 680, z-7), (2086, 682, z+7)))
    s += turned([(2072, 14), (2069.4, 13), (2069, 11), (2069, .5)], (0, 681, 588), (1, 0, 0), 36)
    for z in (327, 411, 445, 506, 588):                     # orificiile de control ale becurilor
        s -= box((2060, 680.2, z-3), (2075, 681.8, z+3))+box((2060, 678, z-.8), (2075, 684, z+.8))
    # mufa: locaș cu fund negru, ramă transparentă cu muchia din față scobită, cinci pini rotunzi, unul gol pe dinăuntru, lateral, și un loc liber (53876/10)
    s += union([box((2070, 621.4, 503), (2100, 629, 549)), box((2069, 626, 503), (2072, 642, 549))])-box((2073.5, 610, 507), (2096.5, 624.6, 545))
    s -= cylinder((2090, 610, 517.8), (2090, 624.9, 517.8), 1.9, n=20)+cylinder((2083, 632, 518.5), (2102, 632, 518.5), 8.6, n=28)
    for n, z in ((5, 535.8), (3, 526.8), (1, 517.8), (6, 535.8), (4, 526.8), (2, 517.8)):
        x = 2085.4 if n % 2 else 2080
        s += letters(str(n), [[0, 1, 0, x], [0, 0, -1, 624.7], [-1, 0, 0, z+3.2]], 1.9, .3, .17)
        s += box((x-.6, 624.3, z+1.4), (x+2.5, 624.7, z+3.8))-box((x-.35, 624, z+1.65), (x+2.25, 625, z+3.55))
    marks = letters('L' if HAND[0] > 0 else 'R', frame((2071.3, 668, 338), (0, 0, 1), (0, 1, 0)), 7, .4, .16)
    marks += letters('21', frame((2071.3, 700, 500), (0, 0, 1), (0, 1, 0)), 6, .4, .16)
    strip = box((2084, 673, 312), (2085.4, 690, 612))+hull([(x+dx, y, z) for y in (673, 690) for dx in (0, 1.4) for x, z in ((2084, 611), (2076, 628))])+box((2076, 673, 627), (2077.4, 690, 652))
    strip += union([box((2078, y, 312), (2085.4, y+1.2, 612)) for y in (672.4, 689.4)])
    holes = [(z, 2090 if z < 600 else 2080) for z, _ in CENTRE]
    strip -= union([cylinder((2070, 681.5, z), (2095, 681.5, z), 7.2, n=28) for z, _ in holes])
    copper = union([box((x-9, 676.5, z-4.5), (x-8, 686.5, z+4.5)) for z, x in holes])
    pins = union([cylinder((x, 614.3, z), (x, 624.8, z), 1.6, n=16)+cylinder((x, 613.5, z), (x, 614.3, z), 1, 1.6, 16) for x, z in PINS])+cylinder((2083, 614.5, 514), (2083, 624.8, 514), 1.45, n=16)-cylinder((2083, 610, 514), (2083, 622, 514), .7, n=12)
    outer_ = shape([(2070, 502), (2100, 502), (2100, 550), (2070, 550)], 5)-CrossSection.circle(24, 96).translate([2047.6, 526])
    window = outer_-outer_.offset(-1.5)
    clear = window.extrude(3.8).transform([[1, 0, 0, 0], [0, 0, 1, 617.5], [0, 1, 0, 0]])
    return s+union(knobs)+marks, strip, copper, pins, clear


def lamps():
    """1095: cinci becuri cu sticlă clară, soclu de alamă și filament."""
    glass_, base, wire = [], [], []
    for k, (z, _) in enumerate(CENTRE):
        x, y, r = (2088 if z < 600 else 2078), 681.5, (12 if k != 2 else 9)
        base.append(cylinder((x-9, y, z), (x+11, y, z), 7, n=28)+cylinder((x+9, y, z), (x+12, y, z), 7.6, n=28)+cylinder((x+3, y-8.4, z), (x+3, y+8.4, z), 1.1, n=10))
        glass_.append(Manifold.sphere(r, 32).translate([x+13+r*1.15, y, z])+cylinder((x+11, y, z), (x+13+r*.8, y, z), 6.6, r*.93, 32))
        top = x+13+r*1.1
        wire += [cylinder((x+10, y, z+w), (top, y, z+w*1.6), .35, n=8) for w in (-2, 2)]+[cylinder((top, y, z-3.4), (top, y, z+3.4), .5, n=8)]
        base.append(cylinder((x+11, y, z), (x+15, y, z), 2.6, 1.6, 16))
    return {BULB: glass_, HOLDER: [union(base)], STRIP: [union(wire)]}


def seal():
    """1092: garnitura groasă de deasupra și de dedesubt, care urmează dispersorul."""
    out = []
    for y0, y1, sg in ((744.6, 751.2, 1), (615.4, 622, -1)):
        ym = (y0+y1)/2
        keep_ = LENS[LENS[:, 1] > np.interp(ym, *MOUTH.T)+9]
        a = keep_+[0, 1.6]
        path = np.c_[a[:, 1]+(ym-680)*np.interp(a[:, 0], LENS[:, 0], SLOPE), np.full(len(a), ym), a[:, 0]]
        prof = ring([(-15, -2.9), (.5, -2.9), (3.6, -1.6*sg), (3.6, .6), (.5, 3.1), (-15, 3.1)], .8, 3)
        s = np.gradient(path, axis=0)
        s /= np.linalg.norm(s, axis=1)[:, None]
        out_ = np.c_[s[:, 2], 0*s[:, 0], -s[:, 0]]
        rings = [q+prof[:, :1]*o+prof[:, 1:]*[0, 1, 0] for q, o in zip(path, out_)]
        out.append(loft(rings))
    s = union(out)+tilted(box((2126, 618, 297.4), (2150, 748, 300.6)))
    return {RUBBER: [s]}


def nuts():
    """1096: piulițele care strâng carcasa pe tabla din spate, adânc în colțurile carcasei (53876, imaginea 12)."""
    s = []
    for z, y in HOLES:
        s += [nut((2088, y, z), (2093, y, z), 10)+cylinder((2093, y, z), (2094.4, y, z), 8, n=28)+cylinder((2084, y, z), (2100, y, z), 2.9, n=16)]
    return {3: [union(s)]}


def parts():
    bright, dark, dull = cups()
    body_, strip, copper, pins, clear = carrier()
    return {1092: seal(), 1093: housing(), 1094: {MIRROR: bright, DULL: dull, BLACK: [*dark, tilted(body_)], STRIP: [tilted(strip), tilted(pins)], COPPER: [tilted(copper)], CLEAR: [tilted(clear)]},
            1095: {k: [tilted(s) for s in v] for k, v in lamps().items()}, 1096: {k: [tilted(s) for s in v] for k, v in nuts().items()}}


RIGHT = {i: i-7 for i in range(1092, 1097)}


def looms(atlas):
    """277: fișele intră de jos în lămpi, ca în 53876/9. 275: câte o ramură coboară până la ele."""
    plugs, wires = [], []
    for side in (1, -1):
        s = rbox((2074, 598, 509), (2093, 619.8, 543), 2)+rbox((2076, 592, 514), (2091, 600, 538), 3)+box((2071.6, 604, 520), (2075, 617, 532))
        s = tilted(s)
        plugs.append(s if side > 0 else flip(s))
        w = [(2099, 766, 572), (2099, 753, 562), (2088, 750.8, 552)] if side > 0 else [(2098, 770, 392), (2101, 764, 404), (2100, 752, 436), (2088, 750.8, 470)]
        w = pipe([*w, (2062, 751, 500 if side < 0 else 546), (2047, 744, 516 if side < 0 else 545), (2042, 700, 545), (2042, 640, 543), (2044, 600, 530), (2058, 578, 526), (2080, 577, 526), (2081.5, 594, 526)], 3.5, 11, 12, 6)
        wires.append(w if side > 0 else flip(w))
    put(atlas, 277, {48: plugs})
    put(atlas, 275, {4: wires}, atlas.parts(275))
