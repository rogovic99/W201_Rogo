"""Torpedoul 1149–1162 și deschiderea lui din planșa 203.

Capac după 25168 (190 D 1991, albastru), cutie după 42676, lampă 14727, comutator 33875, planșa 68/210.
Piesele fotografiate vin de pe mașini cu volan pe dreapta; aici sunt oglindite.
"""
import numpy as np
from forms import *

RIGHT, LEFT = -589., -169.                    # capetele capacului: spre ușa din dreapta și spre consolă
MID = (RIGHT+LEFT)/2
# Secțiunea feței capitonate: nas rotunjit sub bandă, câmp plan, frângere, buza de jos.
FACE = [(-637, 777.5, 1), (-620, 778, 11), (-621.5, 756, 14), (-638, 694, 30), (-661, 648.5, 3), (-670, 652, 2), (-648, 699, 20), (-634, 752, 6)]
# Peretele interior: panou, treaptă, panoul paharelor, buzunarul de jos.
BACK = [(-638, 839), (-655, 839), (-655, 806), (-664, 796), (-664, 779), (-657, 769), (-664, 712), (-680, 668), (-674, 653)]
CHEEK = [(-638, 839, 1), (-668, 839, 6), (-676, 806, 12), (-692, 772, 20), (-701, 726, 20), (-696, 684, 12), (-677, 652, 3), (-671, 653, 1),
         (-648, 700, 10), (-635, 752, 4), (-638, 778, 1)]
HANDLE, LOCK = -213., -270.


def solid_of(atlas, p):
    """Corp închis dintr-o primitivă a planșei."""
    from manifold3d import Mesh
    v, _, f, *_ = atlas.data_of(p)
    u, k = np.unique(v.round(3), axis=0, return_inverse=True)
    f = k.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    s = Manifold(Mesh(u.astype('f4'), f.astype('u4')))
    assert s.status().name == 'NoError', s.status()
    return s


def dashboard(atlas):
    """Fața torpedoului trece din planșă în piesele lui; în loc rămâne deschiderea."""
    parts, keep = atlas.parts(203), []
    opening = box((-960, 641, RIGHT-2), (-600, 779, LEFT+2))
    seen = set()
    for p in parts:
        v = atlas.data_of(p)[0]
        a, b = v.min(0), v.max(0)
        inside = a[2] > -593 and b[2] < -163 and a[0] > -680
        if inside:
            seen.add('fata')
            continue                                        # rama, capacul, mânerul și încuietoarea desenate în V23–V24
        if p['material'] == 44 and b[2]-a[2] > 1400 or p['material'] == 43 and abs(a[1]-757) < 1.5 and b[2] < -150:
            v, n, f = mesh(solid_of(atlas, p)-opening, 30)
            p = atlas.primitive(p['material'], v, n, f)
            seen.add('decupaj')
        keep.append(p)
    assert seen == {'fata', 'decupaj'} and len(parts)-len(keep) == 9, (seen, len(parts)-len(keep))
    atlas.parts(203)[:] = keep
    assert punch(atlas, 203, slot((-960, 645, RIGHT-2), (-600, 762, LEFT+2))) == 1
    # Golul de sub planșă în care stă pedalierul.
    assert punch(atlas, 203, slot((-950, 630, 385), (-838, 642, 531))) == 1
    side = [(-705, 645, 0), (-672, 645, 2), (-650, 692, 4), (-641, 746, 3), (-641, 776, 0), (-705, 776, 0)]
    trim = [box((-706, 643, RIGHT-4), (-673, 645, LEFT+4)), prism(side, RIGHT-4, RIGHT-2, 1), prism(side, LEFT+2, LEFT+4, 1)]
    # Colțul fix de sub duza laterală și fâșia de lângă consolă au aceeași secțiune ca fața capacului.
    trim += [soft(FACE, -716, RIGHT-3, 2.2), soft(FACE, LEFT+3, -154.5, 2.2)]
    put(atlas, 203, {BLUE: trim}, atlas.parts(203))


def strip():
    """Banda netedă cu mânerul încastrat și încuietoarea."""
    body = soft([(-635.5, 779.5, 1), (-628, 779.5, 1), (-628, 840.5, 1), (-635.5, 840.5, 1)], RIGHT+.8, LEFT-.8, 1)
    a, b, lo, hi = HANDLE-32, HANDLE+32, 786.5, 833.5
    body -= poly([(a, lo, 3), (b, lo, 3), (b, hi, 3), (a, hi, 3)], 3).extrude(30).transform([[0, 0, 1, -650], [0, 1, 0, 0], [1, 0, 0, 0]])
    # Clapeta ocupă jumătatea de sus, iar fundul locașului coboară în pantă spre buza de jos.
    down = lambda s: s.mirror([0, 1, 0]).translate([0, 1620, 0])
    tub = prism([(-635, 834.5), (-638, 834.5), (-651, 812), (-651, 785.5), (-635, 785.5)], a-1.5, b+1.5)
    tub -= prism([(-627, 833), (-637, 833), (-649, 811.5), (-649, 787), (-627, 787)], a, b)
    flap = soft([(-629.5, 788.5, 1), (-629.5, 807, 3), (-634, 810, 3), (-644, 808, 2), (-644, 804, 1), (-634, 803, 2), (-633, 788.5, 1)], a+1.2, b-1.2, .8)
    body = body+down(tub)+down(flap)
    ring = cylinder((-629, 811, LOCK), (-625.6, 811, LOCK), 10.4, 9.2, 40)-cylinder((-627, 811, LOCK), (-620, 811, LOCK), 6.6, n=32)
    body += ring
    core = cylinder((-650, 811, LOCK), (-626.2, 811, LOCK), 6.4, n=32)-box((-627.4, 807.6, LOCK-.9), (-620, 814.4, LOCK+.9))
    body -= cylinder((-655, 811, LOCK), (-620, 811, LOCK), 6.5, n=32)
    # Zăvorul dublu de la mijlocul muchiei de sus și tija până la mâner.
    latch = union([box((-668, 822, MID+s*10-6.5), (-656, 838.5, MID+s*10+6.5)) for s in (-1, 1)])
    latch -= box((-664, 829, MID-20), (-660, 840, MID+20))
    latch += box((-660, 822, MID-17), (-656, 828, MID+17))
    return {SATIN: [body], STEEL: [core], BLACK: [latch]}


def liner():
    """Carcasa interioară neagră, cu două locașuri pentru pahare și obrajii laterali."""
    a, b = RIGHT+8, LEFT-8
    wall = band(BACK, 1.25, a, b)
    n = np.array([-.9925, .1219])                            # normala panoului de jos, spre interiorul cutiei
    for q in (.286, .726):
        z = a+(b-a)*(1-q)
        c = np.array([-661.2, 735.5])
        p = lambda d: (c[0]+n[0]*d, c[1]+n[1]*d, z)
        wall += cylinder(p(-7), p(2.6), 37.5, n=64)
        wall -= cylinder(p(-4.6), p(9), 35.5, n=64)
    cheeks = [prism(CHEEK, z, z+2.5, 3) for z in (a, b-2.5)]
    # Buzunarul din material moale de la baza capacului, cu cele trei prinderi.
    lip = band([(-682, 670), (-672, 700), (-668.5, 706)], .8, a+4, b-4)
    dots = [cylinder((-684, 679, a+(b-a)*q), (-676, 677, a+(b-a)*q), 6, n=20) for q in (.23, .5, .77)]
    return {BLACK: [wall+cheeks[0]+cheeks[1], lip, *dots]}


def tub(grow=0.):
    """Volumul cutiei: gura largă, partea din mijloc sub canalul de aer și jumătatea adâncă spre ușă."""
    def ring(xt, yt, xb, yb, z0, z1):
        c = rounded(z1-z0+2*grow, yt-yb+2*grow, 14, 5)
        k = (c[:, 1]+(yt-yb)/2+grow)/(yt-yb+2*grow)
        return np.c_[xb+(xt-xb)*k, (yt+yb)/2+c[:, 1], c[:, 0]+(z0+z1)/2]
    front = [ring(-659, 836, -690, 658, -585, -173), ring(-699-grow, 811, -712-grow, 660, -584.5, -173.5),
             ring(-713-grow, 771, -736-grow, 662, -584, -174), ring(-772-grow, 747, -772-grow, 668, -580, -178)]
    s = Manifold.batch_boolean([loft(q) for q in zip(front, front[1:])], OpType.Add)
    deep = [ring(-745, 758, -745, 666, -571.5, -330), ring(-776, 747, -776, 670, -571.5, -345), ring(-864-grow, 735, -864-grow, 688, -568, -352)]
    return s+loft(deep)


LAMP = frame((-685, 822.6, -246), (0, 0, 1), (-.861, -.509, 0))          # reper pe panta tavanului, normala în sus


def container():
    s = tub(2.2)-tub()
    # Gura rămâne deschisă.
    s -= prism([(-600, 900), (-659.3, 900), (-659.3, 836), (-690.3, 658), (-690.3, 600), (-600, 600)], -620, -140)
    s -= box((-684, 815, MID-21), (-640, 850, MID+21))                    # degajarea zăvorului
    s -= cylinder((-720, 829, -337), (-650, 829, -337), 10, n=32)         # comutatorul
    s -= Manifold.cube([53, 23, 16], True).transform(LAMP)
    for z in (-540, MID, -218):
        s -= cylinder((-700, 650, z), (-700, 668, z), 4, n=20)
    return {FELT: [s]}


def lamp():
    lens = Manifold.cube([51, 21, 2.4], True).translate([0, 0, -2.2])+Manifold.cube([48, 18, 3], True).translate([0, 0, -3.2])
    # Rețeaua de prisme de pe fața dispersorului.
    lens -= union([Manifold.cube([44, .7, 1.2], True).translate([0, y, -4.8]) for y in np.arange(-7, 7.1, 2)]
                  + [Manifold.cube([.7, 15, 1.2], True).translate([x, 0, -4.8]) for x in np.arange(-21, 21.1, 2.6)])
    shell = Manifold.cube([47, 17, 9], True).translate([0, 0, 3.4])-Manifold.cube([44.6, 14.6, 9], True).translate([0, 0, 1.8])
    tabs = [Manifold.cube([9, 5, .8], True).translate([27.5, y, 6]) for y in (-5, 5)]
    clips = [Manifold.cube([.6, 6, 7], True).translate([x, 0, 2.5]) for x in (-18, 18)]
    bulb = Manifold.cylinder(32, 3.2, 3.2, 20, True).rotate([0, 90, 0]).translate([0, 0, 2.6])
    ends = Manifold.cylinder(35, 1.6, 1.6, 12, True).rotate([0, 90, 0]).translate([0, 0, 2.6])
    t = lambda *s: [q.transform(LAMP) for q in s]
    return {LENS: t(lens+shell, bulb), STEEL: t(*tabs, *clips, ends-bulb)}


def switch():
    y, z = 829, -337
    body = box((-706, y-6, z-8.5), (-676, y+6, z+8.5))+cylinder((-677, y, z), (-669, y, z), 7.2, n=28)
    body += cylinder((-670, y, z), (-667.5, y, z), 9, n=28)
    wings = [hull([(x, y+d, z+s*w) for x, w in ((-677, 8), (-677, 13), (-680, 13), (-700, 8.3)) for d in (-4, 4)]) for s in (-1, 1)]
    plunger = cylinder((-669, y, z), (-659, y, z), 2.6, n=20)+cylinder((-660, y, z), (-656.6, y, z), 3.4, n=20)
    pins = [box((-716, y-.4, z+s*5-2.4), (-705, y+.4, z+s*5+2.4)) for s in (-1, 1)]
    return {41: [union([body, *wings, plunger])], STEEL: pins}


def update(atlas):
    dashboard(atlas)
    put(atlas, 1149, {BLUE: [soft(FACE, RIGHT, LEFT, 2.2)]})
    put(atlas, 1150, liner())
    put(atlas, 1151, strip())
    a, b = RIGHT+8, LEFT-8
    # Balamale: talpă pe planșă, ax și aripă prinsă sub capac.
    hinges, bolts = [], []
    for z in (-540, -218):
        base = box((-713, 645.1, z-23), (-675, 646.6, z+23))-box((-694, 640, z-7), (-670, 650, z+7))
        leaf = band([(-675, 649.5), (-672.6, 653), (-671, 668)], .7, z-20, z+20)
        pin = cylinder((-675, 648.4, z-23), (-675, 648.4, z+23), 2, n=16)
        for s in (-1, 1):
            q = (-703, z+s*15)
            base -= cylinder((q[0], 640, q[1]), (q[0], 650, q[1]), 2.6, n=16)
            at = lambda y: np.array([q[0], y, q[1]], float)
            bolts += [nut(at(632.5), at(636), 8)+cylinder(at(635), at(654), 2.4, n=14), nut(at(648), at(651.5), 8, 2.5),
                      cylinder(at(646.7), at(647.8), 5.6, n=9)-cylinder(at(646), at(649), 2.6, n=14)]
        hinges.append(base+leaf+pin)
    put(atlas, 1152, {DARK: hinges})
    put(atlas, 1157, {STEEL: bolts})
    corners = [(832, z) for z in (-569, -189)]
    put(atlas, 1153, {RUBBER: [cylinder((-671, y, z), (-657, y, z), 6.5, 4.6, 24)-cylinder((-660, y, z), (-650, y, z), 2.4, n=14) for y, z in corners]})
    put(atlas, 1158, {STEEL: [screw((-662, y, z), (1, 0, 0), 2.3, 1.4, 17, 1.4) for y, z in corners]})
    put(atlas, 1154, container())
    # Opritoarele cu cârlig, articulate pe obraji.
    arms, pins = [], []
    for z, s in ((a+2.8, 1), (b-5.6, -1)):
        arm = prism([(-664, 772, 4), (-657, 762, 5), (-664, 750, 4), (-742, 702, 4), (-746, 692, 3), (-757, 690, 3), (-760, 700, 3), (-753, 703, 2), (-752, 712, 4), (-744, 718, 5)], z, z+2.8, 3)
        arms.append(arm-cylinder((-664, 761, z-1), (-664, 761, z+4), 2.8, n=16))
        pins.append(cylinder((-664, 761, z-(3 if s > 0 else 1)), (-664, 761, z+(4 if s > 0 else 6)), 2.7, n=16)+cylinder((-664, 761, z+(3 if s > 0 else -1.5)), (-664, 761, z+(4.4 if s > 0 else -.1)), 4.6, n=20))
    put(atlas, 1155, {BLACK: arms, STEEL: pins})
    heads = [screw((-656.2, 832, z), (-1, 0, 0), 3.4, 1.8, 10, 1.4) for z in (a+13, b-13)]
    heads += [screw((-656.2, 814, z), (-1, 0, 0), 3.4, 1.8, 10, 1.4) for z in (a+70, MID+34, b-70)]
    heads += [screw((-650, 763, z), (0, 0, s), 5, 2, 7, 1.8) for z, s in ((a, -1), (b, 1))]
    put(atlas, 1156, {STEEL: heads})
    plate_ = box((-684, 841.2, MID-19), (-650, 842.7, MID+19))-union([cylinder((-677, 838, MID+s*11), (-677, 846, MID+s*11), 2.6, n=16) for s in (-1, 1)])
    hook = box((-663.2, 830, MID-15), (-661.6, 841.5, MID+15))
    clip = box((-682, 843.4, MID-17), (-670, 844.6, MID+17))
    put(atlas, 1159, {STEEL: [plate_+hook, clip, *(screw((-677, 841.2, MID+s*11), (0, -1, 0), 4.2, 2, 7, 1.9) for s in (-1, 1))]})
    # Dopurile care țin cutia: trei jos și patru sus, în jurul zăvorului.
    plugs = []
    for z in (-540, MID, -218):
        plugs.append(cylinder((-700, 661.6, z), (-700, 663.6, z), 6.5, n=24)+cylinder((-700, 651, z), (-700, 662, z), 3.4, n=14))
    for z in (-530, -455, -300, -205):
        d = np.array([-.503, .864, 0])
        p = np.array([-677, 825.5, z])
        plugs.append(cylinder(p-d*2, p, 6.5, n=24)+cylinder(p-d*.3, p+d*10, 3.4, n=14))
    put(atlas, 1160, {BLACK: plugs})
    put(atlas, 1161, lamp())
    put(atlas, 1162, switch())
    return {
        203: 'Planșă cu deschidere pentru torpedou, colț și fâșie cu secțiunea capacului, gol pentru pedalier',
        1149: 'Față capitonată albastră cu nas rotunjit și frângere spre buza de jos',
        1150: 'Carcasă neagră cu două locașuri pentru pahare, obraji curbați și buzunar moale',
        1151: 'Bandă netedă neagră, locaș cu clapetă, butuc cu fantă și zăvor dublu',
        1152: 'Două balamale cu talpă, ax și aripă sub capac',
        1153: 'Tampoane tronconice la colțurile de sus',
        1154: 'Cutie din fibră presată, cu gură largă, tavan în pantă și jumătate adâncă spre ușă',
        1155: 'Două brațe cu cârlig, articulate pe obrajii capacului',
        1156: 'Șuruburi în cruce pe panoul interior și pe obraji',
        1157: 'Șuruburi, șaibe dințate și piulițe pe tălpile balamalelor',
        1158: 'Șuruburi în tampoane', 1159: 'Placă de închidere cu cioc, două șuruburi și clemă',
        1160: 'Șapte dopuri expandabile pe gura cutiei',
        1161: 'Lampă cu dispersor prismatic în tavanul cutiei',
        1162: 'Comutator cu tijă, aripi elastice și doi pini',
    }
