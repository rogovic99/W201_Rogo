"""Farul Bosch: 635–645 și 649 (stânga), 619–629 și 633 (dreapta). Planșa EPC 82/180.

Fotografii: classicmercedesparts.co.uk 53875 și 53874 (Bosch 0 301 067 721/722, întregi, din toate părțile și cu capacul scos)
și 10506 (0 301 067 725, fără sticlă, cu reflectoarele la vedere); 190 E Evolution I (The MB Market) pentru sticla montată.
Pozițiile sunt citite din pixeli și aduse la lățimea de 340 mm a locașului. Adâncimea totală, circa 150 mm, este estimată din
fotografia laterală 53875/6; razele, grosimile și prismele sunt estimate.
"""
from materials import *
from glass import *

GLASS, FRAME, MIRROR, BULB, BULBGLASS, WIRE, LABELY = 87, 88, 90, 91, 92, 17, 226


def pane():
    """635: sticla cu marginea întoarsă și prismele de pe fața din spate."""
    out = body([(0, outline(-6, 9)), (.7, outline(-2.6, 10)), (3.2, outline(-.6, 11)), (6, outline(0, 11)), (21, outline(0, 11))])
    hollow = body([(4, outline(-8, 6)), (6.5, outline(-3.8, 8)), (22, outline(-3.4, 8))])
    groups = {GLASS: [bent(out-hollow, 20, False)]}
    split = lambda v: .42-.03*v
    top, line = lambda u: np.full(len(u), .965), lambda k, m: lambda u: np.interp(u, k, m)
    sheets = [flutes((.018, .4, line((0, 1), (.03, .03)), top), 3., .75, 4.6, 6)]
    # fluturii benzii de ceață urmează linia despărțitoare, care se apleacă puțin spre grilă
    upper = line((.41, .64, .6401, .748, .7481, .87, .985), (.56, .53, .32, .32, .535, .54, .57))
    sheets += [flutes((.412, .64, upper, top), 3.6, .7, 4.6, 3), flutes((.64, .748, upper, top), 2.5, .6, 4.6, 3), flutes((.748, .985, upper, top), 3.9, .7, 4.6, 3),
               flutes((.415, .655, line((0, 1), (.455, .455)), line((.41, .64), (.557, .527))), 5.2, .55, 4.6),
               flutes((.405, .625, line((.40, .655), (.19, .325)), line((0, 1), (.45, .45))), 6.4, 1.0, 5., 3, .03),
               flutes((.75, .985, line((0, 1), (.315, .3)), line((.748, .87, .985), (.53, .535, .565))), 7.6, .8, 4.8),
               flutes((.50, .97, line((.48, .56, 1), (.15, .145, .14)), line((.42, .655, .75, 1), (.2, .315, .31, .29))), 4.2, .9, 4.8, 3),
               flutes((.45, .975, line((0, 1), (.115, .115)), line((0, 1), (.14, .14))), 3.6, .7, 4.8)]
    marks = []
    def write(text, u, v, size, width=.13):
        z, y = spot(u, v)
        marks.append(bent(letters(text, [[0, 0, -1, 0], [0, 1, 0, float(y)], [1, 0, 0, float(z)]], size, .35, width), 0, False))
    write('BOSCH', .665, .045, 7.5, .17)
    write('HCR', .80, .285, 4)
    write('20', .845, .235, 4)
    write('34442 R20', .757, .165, 4)
    write('34442 R19', .408, .035, 4)
    write('1 305 620 536', .865, .05, 3)
    for u, v, r in ((.815, .25, 5.2), (.445, .095, 6), (.925, .235, 4)):
        z, y = spot(u, v)
        circle_ = CrossSection.circle(r, 32)-CrossSection.circle(r-.7, 32)
        marks.append(bent(flat(circle_.translate([float(z), float(y)]), -.35, .3), 0, False))
        marks.append(bent(letters('E1', [[0, 0, -1, 0], [0, 1, 0, float(y)-r*.4], [1, 0, 0, float(z)-r*.6]], r*.85, .35), 0, False))
    groups[FLUTE] = [*(q[0] for q in sheets), union(marks)]
    groups[GROOVE] = [q[1] for q in sheets]
    return groups


def seal():
    """636: cordonul negru din jurul sticlei, între ea și carcasă."""
    return {14: [bent(body([(9, outline(1.6, 11)), (10, outline(2.6, 12)), (24, outline(2.6, 12))])-body([(8, outline(-.3, 11)), (25, outline(-.3, 11))]), 25, False)]}


H4 = np.array([585., 654.])                                # centrul reflectorului mare (z, y)
FOG = np.array([425., 652.])


def dish(centre, contour, focus, vertex, rim, hole, rows=20):
    """Reflector: paraboloid tăiat de contur, cu pereți drepți până la ramă și ramă lucioasă întoarsă."""
    c = np.asarray(contour)-centre
    def depth(q):
        return vertex-(q**2).sum(1)/(4*focus)
    edge = lens(contour[:, 0], contour[:, 1])+rim
    size = np.linalg.norm(c, axis=1)
    def at(k):
        q = c*k[:, None]
        return q, depth(q), lens(q[:, 0]+centre[0], q[:, 1]+centre[1])+rim+1
    # partea de rază la care paraboloidul ajunge la nivelul ramei; un inel al rețelei stă exact pe această muchie
    low, high = hole/size, np.ones(len(c))
    for _ in range(40):
        half = (low+high)/2
        _, x, limit = at(half)
        low, high = np.where(x > limit, half, low), np.where(x > limit, high, half)
    grid, back = [], []
    for t in (*np.linspace(0, 1, rows), 1.34, 1.67, 2):
        q, x, limit = at(hole/size+(low-hole/size)*t if t <= 1 else low+(1-low)*(t-1))
        x = np.maximum(x, limit)
        grid.append(np.c_[x, q[:, 1]+centre[1], q[:, 0]+centre[0]])
        o = q*(1+2/np.linalg.norm(q, axis=1))[:, None]
        back.append(np.c_[x+1.8, o[:, 1]+centre[1], o[:, 0]+centre[0]])
    n = c/np.linalg.norm(c, axis=1)[:, None]
    wall = grid[-1][:, 0]
    row = lambda x, g: np.c_[x, contour[:, 1]+n[:, 1]*g, contour[:, 0]+n[:, 0]*g]
    front = [*grid, row((wall+edge)/2, .3), row(edge+1.2, .6), row(edge, 1.6), row(edge, 3.2), row(edge+1.5, 4.2), row(edge+5, 4.4)]
    back = [*back, row(np.maximum(wall+1, edge+5), 3.4), row(edge+5, 4.4)]
    close = lambda g: np.concatenate([g, g[:, :1]], 1)
    return surface(close(np.array(front)), 34), surface(close(np.array(back))[:, ::-1], 34)


def reflectors():
    """638 și 639."""
    a = np.radians(np.linspace(0, 360, 72, endpoint=False))
    w, h, e = 102., 72., 3.4                                # 204 × 144 mm, cu colțuri larg rotunjite
    big = H4+np.c_[w*np.sign(np.cos(a))*abs(np.cos(a))**(2/e), h*np.sign(np.sin(a))*abs(np.sin(a))**(2/e)]
    r, half = 65., 46.                                      # cerc tăiat drept pe laturi
    k = np.arccos(half/r)
    arc = np.linspace(k, np.pi-k, 19)
    side = np.linspace(-1, 1, 11)[1:-1]*r*np.sin(k)
    tall = FOG+np.vstack([np.c_[r*np.cos(arc), r*np.sin(arc)], np.c_[np.full(9, -half), side[::-1]],
                          np.c_[r*np.cos(arc+np.pi), r*np.sin(arc+np.pi)], np.c_[np.full(9, half), side]])
    f1, b1 = dish(H4, big, 27., -1916., 27., 15.)
    f2, b2 = dish(FOG, tall, 21., -1960., 30., 11.)
    n = (H4+(0, 0))
    big_ring = cylinder((-1919, n[1], n[0]), (-1908, n[1], n[0]), 23, n=40)-cylinder((-1922, n[1], n[0]), (-1900, n[1], n[0]), 14.6, n=40)
    small = cylinder((-1963, FOG[1], FOG[0]), (-1951, FOG[1], FOG[0]), 17, n=36)-cylinder((-1970, FOG[1], FOG[0]), (-1940, FOG[1], FOG[0]), 10.6, n=36)
    # eticheta galbenă lipită pe spatele reflectorului mare; se citește din spate cu capul în jos, ca în 53875/16
    def stuck(v):
        v = np.array(v, float)
        z, y = H4[0]-45-v[:, 0]*HAND[0], H4[1]-9+v[:, 1]
        r = np.hypot(z-H4[0], y-H4[1])
        return np.c_[-1916-r**2/(4*27.)+2.1+2.05*r/54+v[:, 2], y, z]
    paper = shape([(-13, -15), (13, -15), (13, 15), (-13, 15)], 2).extrude(.5).refine_to_length(4).warp_batch(stuck)
    rows_ = [('BOSCH', 0, 11, 3.2, .24), ('0 301 067 721', 0, 7, 2, .12), ('HCR', 0, 3.4, 2.2, .12), ('E1', -1.5, -1.4, 2.4, .12), ('20', 6, -1.4, 2.4, .12), ('17060R20', 0, -7.6, 2.4, .12), ('Made in Germany', 0, -13, 1.9, .14)]
    text = union([words(t, k, w, min(.86, 22/(k*len(t)))).rotate([0, 0, 180]).translate([-u, -v, .45]) for t, u, v, k, w in rows_]).refine_to_length(3).warp_batch(stuck)
    return {MIRROR: [f1], AMBERLAC: [b1], 155: [big_ring], LABELY: [paper], INK: [text]}, {MIRROR: [f2], AMBERLAC: [b2], 21: [small]}


def bulbs():
    """640 bec H4 cu soclu și fișă, 641 bec H3, 642 bec de poziție."""
    z, y = H4
    c = lambda d0, d1, r, r2=None, n=32: cylinder((d0, y, z), (d1, y, z), r, r2, n)
    h4 = {BULBGLASS: [c(-1953, -1916, 8, 8.6)+c(-1957, -1953, 5, 8)], 17: [c(-1972, -1954, 17.5, 18.5)-c(-1970.6, -1940, 16.4, 17.4)+hull([(-1955, y+17, z-3), (-1955, y+18.3, z-3), (-1955, y+17, z+3), (-1955, y+18.3, z+3), (-1921, y+24, z-3), (-1921, y+25.3, z-3), (-1921, y+24, z+3), (-1921, y+25.3, z+3)])],   # ecranul din fața becului
          BULB: [c(-1919, -1912, 14.4), c(-1912, -1905, 11)],
          }
    h4.update(h4_wiring())
    z, y = FOG
    c = lambda d0, d1, r, r2=None, n=28: cylinder((d0, y, z), (d1, y, z), r, r2, n)
    h3 = {BULBGLASS: [c(-1988, -1964, 5.2, 5.8)], 93: [c(-2004, -1988, 11.5, 12.6)-c(-2002.6, -1980, 10.6, 11.7)+box((-1990, y-13.2, z-2), (-1961, y-11.8, z+2))],
          BULB: [c(-1966, -1960, 10.4)]}
    h3.update(h3_wiring())
    z, y = H4+(4, -34)
    pilot = {BULBGLASS: [cylinder((-1938, y, z), (-1926, y, z), 4.4, n=24)+Manifold.sphere(4.4, 24).translate([-1938, y, z])], 52: [cylinder((-1927, y, z), (-1916, y, z), 4.5, n=24)],
             48: [cylinder((-1920, y, z), (-1906, y, z), 7, n=24), box((-1908, y-5, z-3), (-1898, y+5, z+3))]}
    return h4, h3, pilot


def spun(points, at, turn=0.):
    """Contur (z, y) rotit cu `turn` grade în jurul lui `at`."""
    t = np.radians(turn)
    return np.asarray(points, float)@np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])+at


def across_(c, x0, x1):
    return c.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])


def h4_wiring():
    """Soclul crem al becului H4, fișa cu trei lamele și firele ei, pe traseele din fotografia 53875/16."""
    z, y = H4
    c = lambda d0, d1, r, n=48: cylinder((d0, y, z), (d1, y, z), r, n=n)
    # inelul crem cu crestături și cu limba de jos, în care stă papucul de masă
    collar = c(-1917, -1901, 30)-c(-1920, -1899, 26.5)+c(-1914, -1909, 28)-c(-1920, -1899, 20.5)
    collar += union([across_(CrossSection([spun([(19.5, -4), (27.5, -4), (27.5, 4), (19.5, 4)], H4, t).tolist()]), -1914, -1904) for t in range(12, 360, 45)])
    collar += box((-1915, y-38, z-34), (-1903, y-22, z-15))-box((-1912, y-41, z-31), (-1900, y-25, z-18))
    base = c(-1911, -1909, 20, 36)-c(-1912, -1908, 9)
    spring = [pipe([(-1905, y+sg*12, z-27), (-1904.5, y+sg*9, z-10), (-1904, y+sg*10, z+8), (-1906, y+sg*14, z+22)], .8, 6, 8, 3) for sg in (-1, 1)]
    # fișa: bloc alb înclinat, cu locaș în T și trei papuci de cupru
    turn = 14
    block = lambda pts, x0, x1: across_(CrossSection([spun(pts, H4, turn).tolist()]), x0, x1)
    rect = lambda a, b, c_, d: [(a, b), (c_, b), (c_, d), (a, d)]
    plug = block(rect(-12.5, -15, 12.5, 15), -1903, -1884)
    plug -= block(rect(-10, 3.5, 10, 12), -1893, -1880)+block(rect(-3.5, -13, 3.5, 5), -1893, -1880)+block(rect(-14, -11, -7, -2), -1891, -1880)
    lugs = [block(rect(-7, 5.4, 2, 9.8), -1896, -1887), block(rect(-2.2, -10, 2.2, -1), -1896, -1887), block(rect(6, 5, 9.4, 11.5), -1896, -1886),
            box((-1912, y-36, z-29), (-1904, y-27.5, z-20)), box((-1911, y-37, z-7), (-1907.5, y-31, z+4))]
    collar -= cylinder((-1930, y-34, z+4), (-1890, y-34, z+4), 7.6, n=28)     # locul duliei becului de poziție, 642
    # firele: puncte citite din fotografie, în pixeli, relativ la mijlocul fișei (5,45 px pe milimetru)
    px = lambda pts: [(x, y-(b-1790)/5.45, z-(a-265)/5.45) for a, b, x in pts]
    brown = [px([(205, 1735, -1889), (203, 1690, -1882), (240, 1612, -1877), (305, 1588, -1876), (372, 1640, -1877), (408, 1750, -1879), (400, 1860, -1886), (408, 1950, -1902)]),
             px([(215, 1735, -1890), (214, 1690, -1880), (250, 1640, -1874), (305, 1637, -1873), (362, 1690, -1873), (378, 1770, -1874), (345, 1848, -1876), (260, 1888, -1878), (175, 1880, -1883), (150, 1845, -1892), (150, 1800, -1902)])]
    white = [px([(300, 1840, -1890), (240, 1835, -1884), (190, 1850, -1880), (172, 1890, -1880), (195, 1932, -1882), (250, 1945, -1888), (300, 1925, -1898)])]
    yellow = [px([(275, 1722, -1890), (318, 1728, -1883), (352, 1765, -1881), (345, 1812, -1883), (300, 1862, -1889), (240, 1860, -1893), (205, 1825, -1899)])]
    grey = [px([(255, 1972, -1901.5), (215, 2008, -1902), (155, 2022, -1898), (112, 1985, -1898), (112, 1930, -1901), (150, 1872, -1908)])]
    tube = lambda routes, r: [pipe(q, r, 7, 10, 3) for q in routes]
    return {48: [union([collar]), plug], 21: [base, *spring], 5: lugs, BROWN: tube(brown, 1.65), 152: tube(white, 1.5), 226: tube(yellow, 1.3), 213: tube(grey, 1.4)}


def h3_wiring():
    """Inelul gri al becului H3 cu cele două arcuri, fișa lui albă, firul scurt împletit și firele care pleacă pe fundul carcasei."""
    z, y = FOG
    c = lambda d0, d1, r, n=40: cylinder((d0, y, z), (d1, y, z), r, n=n)
    ring_ = c(-1959, -1949, 19)-c(-1962, -1947, 13)
    ring_ += union([across_(CrossSection([spun([(17, -3), (22, -3), (22, 3), (17, 3)], FOG, t).tolist()]), -1956, -1951) for t in range(20, 380, 45)])
    springs = [pipe([(-1948.6, y+sg*6, z+17), (-1946.5, y+sg*4.5, z+2), (-1946.5, y+sg*5, z-18), (-1945.5, y+sg*7, z-28), (-1945.5, y+sg*4, z-30), (-1945.5, y+sg*3.5, z-27)], .7, 3, 8, 2) for sg in (-1, 1)]
    plug = box((-1954, y+20, z-9), (-1945, y+28, z+12))-box((-1947, y+22, z-2), (-1943, y+26, z+6))+cylinder((-1946, y+24, z-3), (-1941, y+24, z-3), 2.6, n=16)
    lead = pipe([(-1941, y+24, z-3), (-1937, y+20, z-7), (-1938, y+8, z-9), (-1941, y-1, z-8), (-1946, y-3, z-2), (-1951, y-2, z+2)], 1.2, 5, 10, 2.5)
    lug = box((-1950, y-27, z+1), (-1947, y-18, z+7))+box((-1953, y-20, z), (-1949, y-15, z+8))
    out = {BROWN: [], 152: [], 27: []}
    for m, off in ((BROWN, 0), (152, 2.8)):
        out[m].append(pipe([(-1949, y-26, z+4+off/2), (-1944, y-32, z-1+off/2), (-1936, y-37, z-3+off), (-1927, y-42, z-1+off), (-1918, y-46.5, z+6+off)], 1.4, 7, 10, 3))
    red = pipe([(-1951, y+22, z+11), (-1951, y+18, z+20), (-1952, y+6, z+25), (-1953, y-12, z+26)], 1.3, 6, 10, 3)
    sleeve = pipe([(-1921, y-44.5, z+4), (-1914, y-47.5, z+14), (-1907, y-49, z+40), (-1901, y-50.5, z+92)], 3.6, 20, 14, 5)
    tail = {BROWN: (.4, -2.2), 152: (1.2, .3), 27: (-.6, 2.4)}
    for m, (a, b) in tail.items():
        out[m].append(pipe([(-1901.5+a, y-50.5+b, z+88), (-1897+a, y-50+b, z+118), (-1897+a*1.5, y-50+b, z+146), (-1903+a, y-48.5+b, z+171), (-1916+a, y-46.5+b, z+183)], 1.2, 14, 10, 4))
    return {52: springs, 48: [plug], GREY: [ring_], 5: [lug], 229: [lead], BROWN: out[BROWN], 152: out[152], 27: [*out[27], red], 7: [sleeve]}


def rim_sections():
    """Contururile carcasei, de la ramă la peretele din spate: (adâncime, opt colțuri, raza)."""
    six = ((5, 5),)*4
    s = lambda d, z0, z1, y0, y1, low, high, cut, r: (d, ring(oct8(z0, z1, y0, y1, cut, low, high), r))
    return [s(29.8, 355, 688, 568.5, 737.5, -8, 8, six, 9), s(52, 362, 687, 569, 736, -8, 6, ((12, 8), (6, 6), (6, 6), (8, 8)), 9),
            s(76, 371, 686, 571, 732, -4, 3, ((22, 18), (7, 7), (7, 7), (14, 12)), 9), s(104, 384, 685, 576, 727, 0, 0, ((34, 34), (12, 12), (8, 8), (26, 22)), 9),
            s(118, 388, 684, 582, 724, 0, 0, ((40, 36), (18, 14), (8, 8), (36, 28)), 9)]


def lid(grow=0., r=12):
    """Conturul capacului din spate, opt colțuri citite din 53875/7."""
    g = grow
    return ring(oct8(389-g, 634+g, 592-g, 720+g, ((36, 34), (40, 26), (46, 42), (44, 30))), r)


def knob(z, y, start, stem, tip):
    """645: reglaj negru cu locaș hexagonal și cap zimțat, perpendicular pe sticlă."""
    s = cylinder((start, y, z), (stem, y, z), 6.2, n=20)+cylinder((stem-2, y, z), (tip, y, z), 7.4, n=36)
    s += union([box((stem, -.8, 6.6), (tip-3, .8, 8.3)).rotate([k*20, 0, 0]).translate([0, y, z]) for k in range(18)])
    return s-nut((tip-8, y, z), (tip+1, y, z), 9)


KNOBS = [(671, 716), (478, 731), (434, 731)]


def housing():
    """637: carcasa gri, cu ramă dublă, cleme, urechi, braț cu fantă și fișa albă."""
    cs = CrossSection
    shell = body(rim_sections())-body([(d-2.2 if k else d-1, ring_in(p, 2.2)) for k, (d, p) in enumerate(rim_sections())])
    mouth = lid(-3)
    shell -= body([(108, mouth), (125, mouth)])
    flange = body([(22, outline(2.8, 12)), (30.5, outline(2.8, 12))])-body([(21, outline(-1.4, 10)), (32, outline(-1.4, 10))])
    collar = body([(112, lid(0)), (131, lid(1.5))])-body([(110, lid(-3)), (133, lid(-1.8))])
    lip = body([(126, lid(4)), (129, lid(4.4))])-body([(125, lid(-1)), (131, lid(-1))])
    solid = [shell, flange, collar, lip]
    for z, y in KNOBS:                                      # turnuri rotunde pentru reglaje
        solid.append(cylinder((70, y-4, z), (108 if z < 600 else 122, y, z), 13, 9.5, 28))
    solid.append(flat(shape([(664, 700), (686, 700), (686, 727), (664, 727)], 5), 70, 112))
    for z, y0, y1 in ((668, 722, 737), (404, 722, 737)):   # urechile de prindere de sus
        solid.append(flat(shape([(z-13, y0), (z+13, y0), (z+13, y1), (z-13, y1)], 2), 52, 82)-box((55, y0-2, z-10.5), (85, y1-2.5, z+10.5))-cylinder((70, 700, z), (70, 760, z), 3.4, n=20))
    for z in (445, 512, 552, 606):                         # nervuri pe spate, sus
        solid.append(hull([(d, y, z+w) for d, y in ((76, 731), (112, 723.5), (112, 720), (76, 722)) for w in (-.9, .9)]))
    solid.append(flat(area([(360, 735.4), (684, 735.4), (684, 737.6), (360, 737.6)]), 32, 46))
    # brațul cu fantă: iese din colțul de jos spre aripă și coboară spre spate
    arm = CrossSection.batch_hull([disc((100, 590), 11, 24), disc((180, 562), 9, 24)])-CrossSection.batch_hull([disc((138, 576.7), 3.6, 16), disc((178, 562.7), 3.6, 16)])
    arm = arm.extrude(3).translate([0, 0, 0])+(arm-arm.offset(-2.2)).extrude(8)
    turn = lambda s: s.rotate([0, 0, 0]).warp_batch(lambda v: np.c_[v[:, 0], v[:, 1], np.array(v)[:, 2]+684+np.clip(np.array(v)[:, 0]-108, 0, None)*.34])
    solid.append(turn(arm.refine_to_length(8)))
    # picioarele de jos, în care se agață capacul
    for z0, z1 in ((532, 582), (440, 474)):
        n = 4 if z1-z0 > 40 else 3
        for z in np.linspace(z0, z1, n):
            solid.append(hull([(d, y, z+w) for d, y in ((78, 572), (118, 584), (127, 590), (142, 566), (142, 561), (124, 561)) for w in (-1, 1)]))
        solid.append(box((122, 559.5, z0-1), (146, 562, z1+1))+box((143.5, 559.5, z0-1), (146, 569, z1+1)))
    plug = flat(shape([(643, 644), (670, 644), (670, 699), (643, 699)], 2), 112, 119.5)
    grey = [bent(union(solid)-plug.scale([1, 1, 1]))]
    white = flat(shape([(643.3, 644.3), (669.7, 644.3), (669.7, 698.7), (643.3, 698.7)], 2), 113, 121)
    white -= flat(shape([(645.5, 646.5), (667.5, 646.5), (667.5, 672), (645.5, 672)], 1), 116, 122)
    white += union([box((119, 640.5, z-1.2), (129, 647, z+1.2)) for z in (646, 667)]+[cylinder((118, 687, 656.5), (130, 687, 656.5), 2.3, n=16)])
    pins = [cylinder((114, y, z), (131, y, z), 1.75, n=16)+Manifold.sphere(1.75, 12).translate([131, y, z]) for z, y in ((651.5, 651.5), (661.5, 651.5), (651.5, 660), (661.5, 660), (651.5, 668.5))]
    clips = []
    for z, sg in [(z, 1) for z in (644, 599, 475, 427)]+[(z, -1) for z in (640, 599, 454, 411)]:
        y = HIGH+1.2 if sg > 0 else LOW-1.2                # clemele elastice care strâng rama pe carcasă
        plate_ = shape([(20, z-15), (45, z-15), (45, z+15), (20, z+15)], 4)-area([(29, z-7), (40, z-7), (40, z+7), (29, z+7)])
        clips.append(plate_.extrude(1.3).transform([[1, 0, 0, 0], [0, 0, 1, y-.65], [0, 1, 0, 0]])+hull([(d, y+sg*h, z+w) for d, h in ((30, -1.5), (39, -1.5), (39, 1.6), (31, .2)) for w in (-6.6, 6.6)]))
    grey.append(bent(union(clips), 0))
    tag = [flat(shape([(548, 712), (574, 712), (574, 733), (548, 733)], 2).translate([0, 0]), 0, .5)]
    label = hull([(d, y, z) for d, y in ((62, 735.6), (62, 736.2), (104, 727.6), (104, 728.2)) for z in (548, 572)])
    ink = [letters('BOSCH', frame((101, 728.5, 552), (0, 0, 1), (-1, .2, 0)), 3.6, .35, .2), letters('L' if HAND[0] > 0 else 'R', frame((76, 733.6, 552), (0, 0, 1), (-1, .2, 0)), 8, .35, .24)]
    return {GREY: grey, 155: [bent(union([white]), 0)], 52: [bent(union(pins), 0)], LABELY: [bent(label, 0)], INK: [bent(union(ink), 0)]}


def ring_in(p, t):
    """Conturul strâns cu t spre centru, cu același număr de puncte."""
    c = (p.min(0)+p.max(0))/2
    return c+(p-c)*(1-2*t/np.ptp(p, axis=0))


def cover():
    """643: capacul din spate, cu corpul rotund, cutia înaltă, bara verticală, nervuri, garnitură și două arcuri de sârmă."""
    base = body([(131.5, lid(3.4)), (134, lid(3.4)), (138, lid(0)), (138.5, lid(-6))])
    tall = body([(134, ring([(536, 595), (622, 598), (627, 612), (627, 676), (612, 694), (604, 707), (548, 711), (536, 704)], 8)),
                 (155, ring([(541, 602), (610, 604), (616, 616), (617, 668), (604, 686), (598, 696), (556, 700), (545, 694)], 8))])
    flat_box = body([(134, ring([(460, 595), (550, 595), (552, 600), (552, 668), (548, 676), (500, 664), (470, 672), (458, 660)], 6)), (149, ring([(462, 599), (548, 599), (550, 604), (550, 662), (544, 670), (500, 660), (474, 666), (462, 656)], 6))])
    drum = cylinder((134, 638, 464), (149, 638, 464), 43.5, 42, 64)
    s = [base, tall, flat_box, drum]
    s.append(rbox((132, 588, 399), (152, 726, 421), 2, 1)+cylinder((134, 690, 411), (151, 690, 411), 15, 13.5, 28))
    s.append(flat(area([(470, 700), (548, 704), (548, 706.5), (470, 702.5)]), 134, 146))
    s += [cylinder((148, 645, 511), (151.2, 645, 511), 9.5, n=32)-cylinder((149.8, 645, 511), (152, 645, 511), 7.6, n=32)+cylinder((149, 645, 511), (151.4, 645, 511), 1.4, n=12)]
    star = cylinder((148, 637, 463), (150.2, 637, 463), 6, n=32)-cylinder((149.4, 637, 463), (151, 637, 463), 5.2, n=32)
    star += union([hull([(149.4, 637, 463), (150.4, 637, 463)]+[(149.6, 637+5.3*np.sin(t+e)*(1 if e == 0 else .16), 463+5.3*np.cos(t+e)*(1 if e == 0 else .16)) for e in (-1.05, 0, 1.05)]) for t in np.radians((90, 210, 330))])
    s.append(star)
    for (z0, z1), n in (((532, 580), 4), (((441, 473)), 3)):
        for z in np.linspace(z0+3, z1-3, n):
            s.append(hull([(d, y, z+w) for d, y in ((135, 622), (148, 606), (150, 590), (150, 566), (141, 566), (135, 590)) for w in (-.9, .9)]))
        s.append(box((138, 563, z0), (150, 568, z1)))
    for a, b, h in (((604, 712), (566, 716), 5), ((628, 668), (612, 700), 5), ((398, 700), (392, 676), 5)):   # praguri pentru arcuri
        s.append(hull([(d, y, z) for z, y in (a, b) for d in (134, 134+h+4)]+[(134, a[1]-6, a[0]), (134, b[1]-6, b[0])]))
    for text, z, y, size in (('L' if HAND[0] > 0 else 'R', 527, 632, 9), ('1 305 239 013', 531, 612, 4.2)):
        s.append(letters(text, frame((149, y, z), (0, 0, -1), (0, 1, 0)), size, .5, .15))
    # capacul este gol pe dinăuntru; pereții au circa 2 mm
    cavity = body([(130, ring([(539, 598), (619, 601), (624, 614), (624, 675), (610, 692), (602, 704), (549, 708), (539, 701)], 7)), (152.5, ring([(544, 605), (608, 607), (613, 618), (614, 666), (602, 683), (596, 693), (558, 697), (548, 691)], 7))])
    cavity += body([(130, ring([(463, 598), (549, 598), (549.5, 602), (549.5, 667), (546, 673), (500, 661), (471, 669), (461, 658)], 5)), (146.5, ring([(465, 602), (546, 602), (547.5, 606), (547.5, 660), (542, 667), (500, 657), (475, 663), (465, 654)], 5))])
    cavity += cylinder((130, 638, 464), (146.6, 638, 464), 41, 39.6, 64)+rbox((126, 591, 401.5), (149.5, 723, 418.5), 1.5, 1)+body([(125, lid(-3)), (135.8, lid(-3.5))])
    cavity ^= body([(125, lid(-3)), (160, lid(-3))])
    gasket = body([(129, lid(2.6)), (131.7, lid(2.6))])-body([(128, lid(-1.5)), (133, lid(-1.5))])
    springs = [[(118, 676, 640), (132, 672, 638), (146, 680, 628), (147, 700, 604), (150, 706, 596), (147, 712, 580), (132, 727, 566), (110, 733, 562), (101, 734, 570)],
               [(101, 733, 452), (118, 733, 452), (138, 726, 450), (149, 715, 446), (147, 704, 428), (152, 698, 420), (150, 693, 404), (136, 684, 389), (112, 680, 384)]]
    return {GREY: [bent(union(s)-cavity, 14)], 14: [bent(gasket, 25)], WIRE: [bent(union([pipe(p, 1.05, 4, 10, 2.5) for p in springs]), 0)]}


def corrector():
    """644: membrana de reglaj pe înălțime, un capac crem cu ax spre reflector, și suportul ei."""
    z, y = 474., 648.
    dome_ = turned([(112, 6), (112, 30), (113.4, 36.6), (116, 38), (118, 38), (118.4, 36.8), (119.4, 36.6), (122, 33.4), (126.4, 18), (125.4, 16.6), (125.4, 2), (126.2, 1.6), (126.2, .5)], (0, y, z), (1, 0, 0), 56)
    s = [dome_, cylinder((92, y, z), (113, y, z), 7, n=24), cylinder((78, y, z), (93, y, z), 3, n=16)]
    for text, v, size in (('BOSCH', 7, 3.4), ('0 307 650 002', 2.8, 2.2), ('000 800 5175', -6.5, 2.2)):
        s.append(words(text, size, .14, min(.86, 24/(size*len(text)))).transform([[0, 0, 1, 125.4], [0, 1, 0, y+v], [-HAND[0], 0, 0, z]]))
    post = [box((100, 684, 468), (112, 724, 471))+box((100, 684, 484), (112, 724, 487))]+[hull([(d, yy, zz) for d in (100, 112) for yy, zz in ((a, 470), (a+2.5, 470), (a+14, 485), (a+16.5, 485))]) for a in (686, 704)]
    return {250: [bent(union(s), 0)], 155: [bent(union(post), 0)]}


def fixings():
    """645: cele trei reglaje cu cap zimțat și șuruburile de prindere."""
    items = [knob(671, 712.5, 118, 137, 153), knob(478, 731, 104, 121, 142), knob(434, 731, 104, 121, 142)]
    screws = [dome((70, 737.2, z), (0, 1, 0), 5.5, 3.2)+cylinder((70, 722, z), (70, 737.4, z), 2.4, n=14) for z in (668, 404)]
    return {4: [bent(union(items), 0)], 17: [bent(union(screws), 0)]}


def trim():
    """649: profilul de cauciuc de sub sticlă, cu latura scurtă dinspre grilă (poziția 68 din planșa 82/180)."""
    low = body([(1.5, ring(oct8(349, 690, 549, 563.2, ((2, 2),)*4), 1.5)), (25, ring(oct8(349, 690, 552, 563.2, ((2, 2),)*4), 1.5))])
    low -= body([(6, ring(oct8(340, 700, 550.5, 559.5, ((1, 1),)*4), .5)), (30, ring(oct8(340, 700, 553.5, 559.5, ((1, 1),)*4), .5))])
    for z0, z1 in ((556, 588), (604, 613)):
        low -= box((-2, 553, z0), (8, 559, z1))
    y = np.linspace(566, 640, 8)
    up_ = hull([(d, a, float(inner(a))-g) for a in (565, 645) for d, g in ((-6, 1.6), (-6, .6), (20, .6), (20, 3.8))])
    up_ += hull([(d, a, float(inner(a))-g) for a in (565, 645) for d, g in ((-8, 3), (-7, 3.8), (-4, 1), (-5, .6))])
    room = body([(8.8, outline(2.8, 12)), (30, outline(2.8, 12))])       # locul garniturii 636
    return {14: [bent(low-room, 25, False), bent(up_-room, 25, False)]}


def settled(v):
    """Loc în caroserie: marginea de sus sub traversa 1101, colțul de jos-spate dinspre radiator ferit de furtunul 975."""
    v = np.array(v, float)
    ease = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
    d = v[:, 0]-lens(v[:, 2], np.clip(v[:, 1], LOW, HIGH))
    v[:, 1] -= .55*np.maximum(v[:, 1]-735, 0)*ease((d-8)/8)
    v[:, 2] += 6.5*ease((d-25)/40)*ease((455-v[:, 2])/60)
    return v


def placed(groups):
    return {m: [s.warp_batch(settled) if isinstance(s, Manifold) else (settled(s[0]), *s[1:]) for s in items] for m, items in groups.items()}


def parts():
    """Toate nodurile farului stâng: {id: grupuri}."""
    big, fog = reflectors()
    h4, h3, pilot = bulbs()
    lid_ = cover()
    return {635: pane(), 636: placed(seal()), 637: placed(housing()), 638: big, 639: fog, 640: h4, 641: h3, 642: pilot, 643: placed(lid_), 644: corrector(), 645: placed(fixings()), 649: trim()}
