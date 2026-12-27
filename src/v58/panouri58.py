"""Izolația capotei (68/055:5), panourile laterale de sub planșă (68/420:23, 32), capacele stopurilor (69/045:20, 23) și șuruburile aripilor (88/015:17, 26).

Izolația urmează fotografiile 27 și 30 ale unui 190 D 2.5 din 1986 (The MB Market): saltea maronie cu pernițe, margini netede, câte un oval și câte un câmp mic
pe fiecare parte, tăiată în arc deasupra grilei. Capacele stopurilor vin din classicmercedesparts 42644 și fotografiile 117, 123 și 124 ale aceleiași mașini.
Panourile laterale au numai planșa, iar în fotografiile 104 și 105 se văd îmbrăcate în mochetă. Toate cotele sunt estimate.
"""
from copy import deepcopy
import numpy as np
from bay import rbox
from forms import rod
from kit import A, cylinder, nut, raised, bead, sheet, trail, union
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from skin import mirror
from tabla import *

STEEL, BLACK, PP, BLUE, BLACKSCREW = 3, 2, 82, 35, 21
FOAM = 282
_skin = {}


def before(atlas):
    """Materialul saltelei și fața de jos a capotei, luată din izolația veche, care îi era copia coborâtă."""
    m = atlas.g['materials']
    assert len(m) == FOAM, len(m)
    new = deepcopy(m[143])
    new['name'] = 'Spumă și pâslă maronie'
    new['pbrMetallicRoughness'].update(baseColorFactor=[.105, .088, .066, 1.], metallicFactor=0., roughnessFactor=.96)
    m.append(new)
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(718)]).astype(float)
    v = np.unique(v.round(1), axis=0)
    _skin['near'] = NearestNDInterpolator(v[:, [0, 2]], v[:, 1])
    _skin['line'] = LinearNDInterpolator(v[:, [0, 2]], v[:, 1])


def under(x, z):
    a = _skin['line'](x, z)
    return np.where(np.isnan(a), _skin['near'](x, z), a)


# ---------------------------------------------------------------- izolația capotei
def bonnet():
    half = [(-1906, 0), (-1904, 200), (-1893, 400), (-1884, 470), (-1868, 494), (-1868, 548), (-1846, 566), (-1500, 584), (-1200, 592), (-1066, 590), (-1056, 566),
            (-1078, 470), (-1112, 360), (-1142, 220), (-1156, 90), (-1158, 0)]
    notch = [(-1905, 170), (-1903, 250), (-1866, 276), (-1868, 292), (-1897, 330)]              # crestătura din marginea din față, numai în stânga
    c = poly([half[0], *notch, *half[2:], *[(x, -z) for x, z in half[-2:0:-1]]], 7)
    from kit import Field
    edge = Field(c, 2.)
    # câmpul cu pernițe se oprește înaintea arcului din spate și ocolește ovalele; în ele și într-un petic din colț pernițele reapar
    side = [(-1950, 0), (-1950, 600), (-1428, 600), (-1424, 450), (-1385, 424), (-1310, 418), (-1262, 372), (-1222, 290), (-1212, 170), (-1220, 0)]
    main = poly(side+[(x, -z) for x, z in side[-2:0:-1]], 14)
    waffle = [main]+[plate2((-1326, s*506), 66, 44) for s in (-1, 1)]+[poly([(-1226, s*398), (-1158, s*392), (-1130, s*462), (-1206, s*474)], 9) for s in (-1, 1)]
    waffle = [Field(w, 2.) for w in waffle]
    ease = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
    P = 21.                                                 # pasul pernițelor, numărat pe lățimea capotei

    def low(x, z):
        """Cât coboară fața de jos: pernițe de 5 mm, stinse spre margini și în banda netedă din spate."""
        pillow = np.abs(np.sin(np.pi*x/P)*np.sin(np.pi*z/P))**.55
        on = ease(12, 26, edge(x, z))
        on = on*np.max([ease(2, 12, w(x, z)) for w in waffle], axis=0)
        return 1.5+2*ease(0, 12, edge(x, z))+5*pillow*on
    size = P/4
    x0, y0, x1, y1 = c.bounds()
    base = lambda x, z: under(x, z)+5.5
    x = np.arange(x0-size, x1+2*size, size)
    z = np.arange(-600.6, 601, size)
    X, Z = np.meshgrid(x, z, indexing='ij')
    top = base(X, Z)
    bottom = top-1.2-low(X, Z)*1.35
    n, m = X.shape
    k = n*m
    p = np.vstack([np.c_[X.ravel(), bottom.ravel(), Z.ravel()], np.c_[X.ravel(), top.ravel(), Z.ravel()]])
    i = np.arange(k).reshape(n, m)
    a, b, cc, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = [np.c_[a, b, cc], np.c_[a, cc, d], np.c_[a, cc, b]+k, np.c_[a, d, cc]+k]
    rim = np.r_[i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]
    q = np.roll(rim, -1)
    f += [np.c_[rim, q+k, q], np.c_[rim, rim+k, q+k]]
    from manifold3d import Mesh
    s = Manifold(Mesh(p.astype('f4'), np.vstack(f).astype('u4')))
    assert s.status().name == 'NoError' and s.volume() > 0, (s.status(), s.volume())
    cut = c.extrude(400).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 650], [0, 1, 0, 0]], float))
    return {FOAM: [(s ^ cut).simplify(.12)]}


def plate2(c, a, b, n=40):
    q = np.arange(n)*2*np.pi/n
    return CrossSection([[(c[0]+a*np.cos(t), c[1]+b*np.sin(t)) for t in q]])


# ---------------------------------------------------------------- panourile laterale de sub planșă
def side_panel():
    """Reperul 23: muchia dreaptă la garnitura ușii, marginea din față în trepte, locașul adâncit și nervurile."""
    c = poly([(-894, 336), (-868, 334), (-862, 420), (-864, 580), (-898, 582), (-902, 566), (-916, 566), (-920, 580), (-941, 570), (-949, 540), (-962, 528), (-964, 470),
              (-952, 462), (-950, 430), (-930, 400), (-916, 350)], 5)
    pocket = raised(poly([(-944, 452), (-900, 446), (-896, 530), (-936, 536), (-944, 510)], 18), 1., 9)
    small = raised(poly([(-893, 540), (-872, 540), (-872, 564), (-893, 564)], 7), 1., 5)
    long = bead([(-874, 350), (-871, 420), (-873, 526)], 4, 1.)
    rib = bead([(-938, 440), (-914, 420), (-904, 372)], 4, 1.)
    relief = lambda u, v: 737.4-1.6*pocket(u, v)+1.2*small(u, v)-3*long(u, v)+2*rib(u, v)
    s = sheet(c, relief, 2.4, 3.4, .05)
    s -= hole((-882.5, 552, 734), (0, 0, 1), 2.6)
    for k in range(6):                                      # fantele locașului
        s -= rbox((-934, 466+k*10, 728), (-906, 469.4+k*10, 745), 1.2, 2)
    lip = sheet(poly([(-868, 338), (-860.5, 336), (-856, 420), (-858, 576), (-866, 578), (-863, 420)], 1), lambda u, v: 737.4+(u+866)*.45, 2.2, 3, .05)
    p = A(-882.5, 552, 737.2)
    screw = turned([(0, 5.8), (.8, 6), (2, 5), (3.2, 0), (0, 0)], p, (0, 0, -1), 32)-rbox(p+A(-3.4, -.6, -5), p+A(3.4, .6, -1.6), .1, 2)
    screw += cylinder(p, p+A(0, 0, 10), 1.9, n=16)
    return {BLUE: [s+lip], BLACKSCREW: [screw]}


# ---------------------------------------------------------------- capacele stopurilor
def lamp_cover():
    """Fața turnată din dreptul stopului: clapeta cu locaș de deget, treapta din jurul ei, bordura și pereții care o închid spre panou."""
    c = poly([(292, 2), (642, 2), (642, 236), (292, 236)], 5)
    frame_ = raised(poly([(398, 62), (560, 62), (590, 100), (590, 226), (398, 226)], 12), 1., 14)
    door = poly([(424, 92), (540, 92), (540, 196), (424, 196)], 9)
    leaf = raised(door, 1., 3)
    groove = bead([(424, 92), (540, 92), (540, 196), (424, 196), (424, 92)], 1.2, 1.)
    finger = raised(plate2((482, 184), 22, 13), 1., 9)
    ledge = bead([(296, 34), (392, 34), (600, 34), (640, 34)], 3.4, 1.)
    rib = [bead([(z, 52), (z, 220)], 4, 1.) for z in (322, 350)]+[bead([(618, 60), (618, 226)], 4, 1.)]
    relief = lambda u, v: 9*frame_(u, v)+2.4*leaf(u, v)-2.6*groove(u, v)-9*finger(u, v)+3*ledge(u, v)+sum(3*r(u, v) for r in rib)
    s = sheet(c, relief, 2.6, 2.6, .05)
    for z in (452, 512):                                    # balamalele clapetei
        s += cylinder((z-9, 91, 11.6), (z+9, 91, 11.6), 2.6, n=14)
    e = unit(A(9, 235, 0))                                  # fața se înclină puțin spre spate
    s = s.transform(frame((1990.6, 521, 0), (0, 0, 1), e))  # h = z × e = −X
    top = fold([(1999.6, 755), (2002, 768), (2014, 773.4), (2074, 786)], 2.6, 350, (0, 0, 467), (1, 0, 0), (0, 1, 0), 9)
    side = plate(poly([(1992, 523), (2072, 523), (2074, 785), (2014, 772), (2003, 766), (2000, 755)], 3), 2.4, (0, 0, 293.4), (1, 0, 0), (0, 1, 0))
    side -= plate(poly([(2016, 560), (2050, 560), (2050, 610), (2016, 610)], 10), 9, (0, 0, 293.4), (1, 0, 0), (0, 1, 0))
    hem = fold([(1991.2, 526), (1991.2, 522.4), (2006, 522.4)], 2.4, 346, (0, 0, 467), (1, 0, 0), (0, 1, 0), 2)
    return {PP: [s+top+side+hem]}


# ---------------------------------------------------------------- șuruburile aripilor
def wing_screw(p, d, flat=10., length=14.):
    """Șurub autofiletant cu cap hexagonal și guler; piulița-clemă stă de cealaltă parte a tablei."""
    p, d = A(*p), unit(d)
    s = turned([(0, 7.2), (.9, 7.4), (1.5, 6.4), (1.6, 0), (0, 0)], p, d, 36)+nut(p+d*1.4, p+d*6, flat)-cylinder(p+d*5.2, p+d*9, 3.2, n=20)
    return s+cylinder(p-d*(length-3), p+d*.4, 2.4, n=16)+cylinder(p-d*length, p-d*(length-3), .5, 2.4, 16)


def wing_screws():
    top = union([wing_screw((x, y, z), (0, 0, -1), length=5.4) for x, y, z in
                 ((-1840, 772, 689.2), (-1660, 792, 692.5), (-1460, 812, 696.2), (-1260, 828, 700.2), (-1060, 842, 702.9))])
    pillar = union([wing_screw((-902.6, y, 808), (1, 0, 0)) for y in (360, 600)])
    return top, pillar


def parts():
    top, pillar = wing_screws()
    side, cover = side_panel(), lamp_cover()
    return {718: bonnet(), 213: {m: [*q, *[mirror(s) for s in q]] for m, q in side.items()}, 551: cover, 553: {m: [mirror(s) for s in q] for m, q in cover.items()},
            560: {BLACK: [mirror(top)]}, 565: {BLACK: [top]}, 561: {BLACK: [mirror(pillar)]}, 566: {BLACK: [pillar]}}
