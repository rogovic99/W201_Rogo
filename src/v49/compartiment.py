"""Mecanismul accelerației 1134–1136 și burduful supapei EGR din 821 (itemele 11 și 12); conducta 1328 ocolește mecanismul.

Surse: fotografiile 0009 și 0030 ale unui 190 D din 1992 (Anglia Car Auctions, OM601), unde grupul ocupă cu circa 25% mai mult decât în V48,
iar placa stă în spatele urechii de pe tub; planșa EPC 30/015; pentru EGR, diferența notată în V45 după fotografiile proprietarului.
Cotele sunt estimate. Tijele 1137–1139 au rămas la mărimea lor: sfera, tija și pârghia se potrivesc cu fotografia.
"""
import numpy as np
from base import module
from kit import *
from forms import mesh
import bay
from bay import turned, rbox, area, box, flat
from ducting import *
from bay import *
from vecini import solid, swap

injection = module('injection', 'v45')
intake = module('intake', 'v45')
from engine import tilted

EAR = np.array(intake.BOSS[2], float)                     # urechea turnată pe tubul 4
AX = np.array([-1314., 0, -20])                           # axul pârghiei, neschimbat
hole, upright = injection.hole, injection.upright


def bracket():
    """1135: placa stă în spatele urechii, cu talpa trasă înainte pe ea; ramă pentru cablu, microîntrerupător și mufa lui."""
    x, y, z = EAR
    outline = area([(-32, 762), (12, 762), (28, 779), (46, 779), (48, 806), (74, 806), (74, 845), (38, 845), (14, 818), (-4, 808), (-24, 794), (-32, 784)],
                   [hole(-14, 780, 3.2), hole(36, 832, 3.2), hole(16, 800, 3.2)])
    plate = upright(outline.offset(-3).offset(3), -1333, -1330.5)
    frame = area([(-1390, 806), (-1331, 806), (-1331, 845), (-1382, 845), (-1390, 837)], [area([(-1378, 814), (-1358, 814), (-1358, 834), (-1378, 834)])])
    flange = frame.extrude(2.6).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 71.4]], float))
    foot = flat(CrossSection.batch_hull([CrossSection.circle(13, 32).translate([x, z]), area([(-1333, 32), (-1330.5, 32), (-1330.5, 58), (-1333, 58)])]), y, y+2.6)
    seat = flat(CrossSection.batch_hull([CrossSection.circle(15, 32).translate([AX[0], AX[2]]), area([(-1333, -34), (-1330.5, -34), (-1330.5, -6), (-1333, -6)])]), 764, 766.6)
    gusset = upright(area([(30, y), (60, y), (60, 790), (30, 790)]), -1333, -1330.5)
    bolt = cylinder((x, y+2.4, z), (x, y+4.4, z), 10, n=28)+nut((x, y+4, z), (x, y+11, z), 14)
    rivets = [cylinder((-1335.6, yy, zz), (-1328, yy, zz), 4.2, n=18) for zz, yy in ((-14, 780), (36, 832))]
    switch = rbox((-1331, 818, 18), (-1307, 838, 62), 1.8)
    plug = rbox((-1328, 837, 28), (-1310, 856, 54), 1.8)+rbox((-1326, 854, 33), (-1312, 862, 49), 1.2)
    return {bay.GALV: [union([plate, flange, foot, seat, gusset]), bolt]+rivets, bay.PLASTIC: [plug], bay.CAST: [switch]}


def lever():
    """1136: bucșa crem, axul, brațul de jos (neschimbat) și pârghia de tablă cu arc."""
    c = AX+[0, 767, 0]
    sleeve = turned([(0, 15), (7, 15), (10, 12), (52, 10), (54, 13.5)], c, (0, 1, 0), 40)
    head = rbox((c[0]-17, 819, -41), (c[0]+17, 837, 1), 6)+rbox((c[0]-13.5, 836, -37), (c[0]+13.5, 841, -3), 6)
    for zz in (-31, -9):
        head -= box((c[0]-19, 826, zz-1.2), (c[0]+19, 830, zz+1.2))
    shaft = cylinder(AX+[0, 733, 0], AX+[0, 769, 0], 4, n=20)
    low = flat(CrossSection.batch_hull([CrossSection.circle(8, 28).translate([AX[0], AX[2]]), CrossSection.circle(6, 28).translate([AX[0], 12])]), 731, 734.5)
    blade = area([(-86, 804), (-70, 800), (-50, 814), (-32, 818), (-32, 845), (-50, 853), (-64, 850), (-78, 832), (-86, 824)], [hole(-57, 838, 3.4), hole(-74, 812, 3.4), hole(-44, 828, 3)])
    blade = upright(blade.offset(-3).offset(3), -1337.5, -1335)
    lip = box((-1364, 806, -86), (-1335, 823, -83.6))-cylinder((-1351, 812, -90), (-1351, 812, -80), 3, n=16)
    top = rbox((-1337.5, 843, -52), (-1304, 846, -32), 1)
    neck = box((-1322, 840, -46), (-1306, 844, -34))
    a = np.linspace(0, 2*np.pi*6, 97)
    spring = sweep(np.c_[-1358+5*np.cos(a), 817+5*np.sin(a), np.linspace(-103, -87, len(a))], circle(1, 8))
    return {bay.GALV: [union([blade, lip, top])], bay.STEEL: [shaft, low, spring], injection.BRAID: [union([sleeve, head, neck])]}


def cable():
    """1134: ca în V45, cu dopul, reglajul alb și capătul mai mari; traseul spre peretele despărțitor rămâne."""
    a = np.array([-1368., 824, 72.6])
    grommet = rbox(a-[9.6, 9.6, 14], a+[9.6, 9.6, -1.6], 2.4, axis=2)+rbox(a-[6.4, 6.4, 2.4], a+[6.4, 6.4, 6], 2, axis=2)
    white = turned([(0, 3.6), (0, 5.2), (11, 5.2), (11, 3.6)], a-[0, 0, 25], (0, 0, 1), 20)
    grip = turned([(5.6, 6), (18, 6), (19.4, 9), (36, 9), (39, 6)], a, (0, 0, 1), 6)
    hook = np.array([-1351., 812, -74])
    core = pipe_([a-[0, 0, 22], (a*.5+hook*.5), hook], 1.5, 30, 10, 8)
    end = turned([(0, 3), (1.2, 5.4), (9, 5.4), (11.5, 3.6), (19, 2.6)], hook+[0, 0, 9], (0, .02, -1), 20)
    outer = [a+[0, 0, 37], a+[3, 4, 74], (-1330, 829, 190), (-1262, 818, 250), (-1196, 782, 292), (-1120, 757, 303), (-1050, 737, 304), (-994, 727, 304)]
    jacket = pipe_(outer, 3.6, 30, 14, 6)
    path = smooth_path(outer, 6, 30)
    m = (path[:, 2] > 140) & (path[:, 0] < -1140)
    sleeve = sweep(path[m], circle(6.5, 18))
    tie = turned([(-2, 6.3), (-2, 7.6), (2, 7.6), (2, 6.3)], path[m][3], path[m][4]-path[m][3], 24)
    return {bay.BLACK: [grommet, end], bay.WHITE: [white, grip], injection.BRAID: [core], bay.RUBBER: [jacket, sleeve], bay.PLASTIC: [tie]}


pipe_ = bay.pipe


def bellows(atlas):
    """821: burduful EGR are unsprezece pliuri și ocupă aproape toată conducta; tubul neted rămâne scurt, spre supapă."""
    p = smooth_path([(-1437, 634, -190), (-1441, 664, -190), (-1464, 704, -186), (-1470, 736, -180), (-1446, 748, -174.5), (-1395, 749.5, -164.5)], 1.2, 24)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    m = t < 158
    r = np.where((t > 20) & (t < 146), 15+2.6*np.sin(2*np.pi*(t-20)/11.455), 14)
    new = [tilted(intake.swept(p[m], r[m], 28)), tilted(intake.swept(p[t > 152], np.full((t > 152).sum(), 12.6), 28))]
    q = next(p for p in atlas.parts(821) if atlas.data_of(p)[0][:, 1].max() > 720 and p['material'] == intake.MACHINED)
    pieces = solid(atlas, q).decompose()
    old = [s for s in pieces if any(np.abs(np.array(s.bounding_box())-b).max() < 2 for b in ((-1485, 572.3, -281.8, -1423.1, 698.1, -234.7), (-1465.3, 672.5, -276.5, -1392.6, 707, -241.2)))]
    assert len(old) == 2, [np.round(s.bounding_box()) for s in pieces]
    k = atlas.parts(821).index(q)
    atlas.parts(821)[k] = atlas.primitive(q['material'], *mesh(union([s for s in pieces if s not in old]+new), 34))


def parts():
    return {1134: cable(), 1135: bracket(), 1136: lever()}


def patch(atlas):
    bellows(atlas)
    # două cleme ale cablajului se sprijineau pe scutul termic 822, scos acum; talpa lor ajunge până la chiulasă
    p = atlas.parts(289)[0]
    v = atlas.data_of(p)[0]
    foot = (np.minimum(abs(v[:, 0]+1550), abs(v[:, 0]+1290)) < 8) & (v[:, 1] > 690) & (v[:, 1] < 706) & (v[:, 2] > -187) & (v[:, 2] < -184)
    assert foot.sum() >= 16, foot.sum()
    atlas.parts(289)[0] = dict(p, attributes=dict(p['attributes'], POSITION=atlas.append((v+np.c_[0*v[:, :2], 6.*foot])/1000)))
    # conducta de presiune 5 trece pe lângă bucșa mărită, nu prin ea
    swap(atlas, 1328, lambda v: v+np.c_[15*ease(712, 752, v[:, 1])*(v[:, 0] > -1330), 0*v[:, 1:]])
    # două plăcuțe de 13 mm pluteau în aer lângă tava cutiei de siguranțe
    for j, p in enumerate(atlas.parts(542)):
        v, _, f, *_ = atlas.data_of(p)
        q = v[f].mean(1)
        loose = (q[:, 0] < -1110) & (q[:, 1] > 729.5) & (q[:, 1] < 738) & (((q[:, 2] > 469.5) & (q[:, 2] < 473)) | ((q[:, 2] > 579) & (q[:, 2] < 582.5)))
        whole = ((v[f][:, :, 0] > -1124.2) & (v[f][:, :, 0] < -1110.8)).all(1)
        if (loose & whole).any():
            assert (loose & whole).sum() == 24, (loose & whole).sum()
            atlas.parts(542)[j] = atlas.keep(p, ~(loose & whole))
