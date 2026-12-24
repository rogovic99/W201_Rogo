"""Cutia de siguranțe 542–546, releul de bujii 983–985 și ramificația 288.

Surse: 53925 (cutie 190 E 1989, 201 540 03 82), 25357, 25247 (releu 190 D, 000 545 41 45) și fotografiile montajului. Cote estimate.
"""
from bay import *
from hydraulics import loom
import brakes

CLEAR = dict(name='Plastic albăstrui transparent (capac siguranțe)', doubleSided=True, alphaMode='BLEND',
             pbrMetallicRoughness=dict(baseColorFactor=[.16, .42, .55, .2], metallicFactor=0, roughnessFactor=.12))
XF, XR, ZI, ZO, RIM = -1216., -988., 471., 581., 800.
FUSE, CARRIER, RELAY = 78, 6, 165


def around(x0, x1, z0, z1, y0, y1, r=9):
    return rbox((x0, y0, z0), (x1, y1, z1), r)


def base():
    deep = Manifold.batch_hull([around(XF+4, -1112, ZI+3, ZO-3, 770, RIM), around(XF+10, -1120, ZI+6, ZO-6, 727, 740)])
    shallow = around(-1130, XR-4, ZI+3, ZO-3, 786, RIM, 8)
    rim = around(XF, XR, ZI, ZO, RIM-3, RIM+2, 11)
    cavity = around(XF+7, XR-7, ZI+6, ZO-6, 789, 810, 7)+around(XF+13, -1124, ZI+9, ZO-9, 731, 800, 6)
    tunnel = lambda r: cylinder((XF-20, brakes.Y, brakes.Z), (-1086, brakes.Y, brakes.Z), r, n=96)   # locașul servofrânei
    solid = (deep+shallow-tunnel(129))+rim-(cavity-tunnel(131.5))
    # Nervura oblică de pe laterale și urechile din spate.
    for z in (ZI-1, ZO-1.5):
        solid += prism([(-1124, 730), (-1116, 730), (-1012, 787), (-1012, 792), (-1022, 792)], z, z+2.5)-box((-1111, 700, z-1), (-1000, 785.5, z+4))
    ears, brass = [], []
    for z in (ZI-4, ZO+3):
        ears.append(cylinder((-1006, 787, z), (-1006, 794, z), 8, n=28))
        brass.append(cylinder((-1006, 786.4, z), (-1006, 794.6, z), 5.6, n=24)-cylinder((-1006, 780, z), (-1006, 800, z), 3.4, n=20))
    solid = union([solid, *ears])-union([cylinder((-1006, 780, z), (-1006, 800, z), 5.5, n=24) for z in (ZI-4, ZO+3)])
    return {BLACK: [solid], 117: brass}


ROWS = (-1186., -1153., -1120.)


def fuses():
    fuse, red, clips = [], [], []
    for r, x in enumerate(ROWS):
        clips.append(box((x-15, 798, 480), (x+15, 804, 572)))
        for k in range(8):
            z = 485+k*11.7
            body = cylinder((x-9, 810, z), (x+9, 810, z), 2.9, n=12)
            for s in (1, -1):
                body += cylinder((x+s*9, 810, z), (x+s*12.5, 810, z), 2.9, .8, 12)
                clips.append(box((x+s*11-1, 803, z-3), (x+s*11+1, 813, z+3)))
            (red if (k*3+r*2) % 5 < 2 else fuse).append(body)
    return {FUSE: fuse, RED: red, CARRIER: clips}


def lid(material):
    """Capac transparent: ramă, zonă plată peste siguranțe și pantă spre spate."""
    def shell(e):
        a = [around(XF+2+e, XR-2-e, ZI+2+e, ZO-2-e, RIM+2-(e > 0)*3, 808-e, 9)]
        a.append(Manifold.batch_hull([around(XF+7+e, XR-8-e, ZI+7+e, ZO-7-e, 804, 809-e, 7),
                                      box((XF+18+e, 826, ZI+13+e), (XF+20+e, 828-e, ZO-13-e)), box((-1094, 834, ZI+13+e), (-1090, 838-e, ZO-13-e)), box((XR-26-e, 812, ZI+15+e), (XR-24-e, 814-e, ZO-15-e))]))
        return union(a)
    clear = shell(0)-shell(1.8)
    clear += around(XF-1, XR+1, ZI-1, ZO+1, RIM+2, RIM+5, 11)-around(XF+4, XR-4, ZI+4, ZO-4, RIM, RIM+8, 8)
    wire = []
    mid = (ZI+ZO)/2
    # Etrierul din față, apoi cel lung din spate.
    wire.append(pipe([(XF-4, 790, mid-9), (XF-6, 806, mid-10), (XF+6, 826, mid-9), (XF+30, 831.6, mid-6), (XF+40, 833, mid), (XF+30, 831.6, mid+6), (XF+6, 826, mid+9), (XF-6, 806, mid+10), (XF-4, 790, mid+9)], 1.7, 5, 10, 3))
    wire.append(pipe([(XR+4, 792, mid-22), (XR+3, 808, mid-22), (XR-22, 816.5, mid-21), (-1066, 834, mid-15), (-1080, 839, mid-6), (-1080, 839, mid+6), (-1066, 834, mid+15), (XR-22, 816.5, mid+21), (XR+3, 808, mid+22), (XR+4, 792, mid+22)], 1.7, 6, 10, 3))
    hinges = [box((XF-6, 787, mid-13), (XF+1, 793, mid+13)), box((XR-1, 789, mid-26), (XR+6, 795, mid-18)), box((XR-1, 789, mid+18), (XR+6, 795, mid+26))]
    # Tabelul siguranțelor, imprimat pe zona plată: două coloane de rânduri.
    m = np.array([[1, 0, 0], [10/104, 0, -1]])      # panta zonei plate
    rows = []
    for k in range(11):
        x = -1186+k*8
        y = 828+(x-(XF+20))*10/104
        for z0, z1 in ((486, 502+(k*7) % 19), (528, 545+(k*5) % 17)):
            rows.append(hull([(a, y+(a-x)*10/104+h, z) for a in (x, x+2) for h in (-.4, .35) for z in (z0, z1)]))
    return {material: [clear], 183: wire, BLACK: hinges, WHITE: rows}


def terminals():
    """Blocul de borne 30 · 30 · 15 · 15 din fața cutiei."""
    body = rbox((XF-7, 736, 514), (XF+8, 772, 572), 3)
    studs, nuts = [], []
    for z in (521, 535, 549, 563):
        body -= box((XF-9, 748, z-5), (XF-1, 775, z+5))
        studs.append(cylinder((XF-2, 756, z), (XF-9, 756, z), 2.4, n=14))
        nuts.append(nut((XF-1.5, 756, z), (XF-5, 756, z), 8))
    return {BLACK: [body], STEEL: studs, ZINC: nuts}


def relays():
    boxes, trays = [], [around(-1101, XR-10, ZI+8, ZO-8, 788, 791, 5)]
    for x0, x1, z0, z1, h in ((-1096, -1068, 487, 515, 818), (-1096, -1068, 518, 546, 818), (-1096, -1070, 550, 571, 812), (-1064, -1034, 487, 522, 810), (-1064, -1034, 527, 566, 810), (-1030, -1004, 484, 520, 804), (-1030, -1004, 526, 568, 804)):
        boxes.append(rbox((x0, 790, z0), (x1, h, z1), 3))
    # Șina cu relee suplimentare, sub cutie, pe pasajul roții.
    rail = box((-1207, 716, 589), (-1103, 726, 592))
    for k in range(3):
        x = -1202+k*34
        boxes.append(rbox((x, 684, 566), (x+28, 716, 590), 2.5))
        trays.append(box((x-1, 714, 565), (x+29, 723, 591)))
    return {RELAY: boxes, BLACK: trays, 2: [rail]}


# Releul de bujii: pe pasajul roții, în fața turnului.
GX, GZ = -1653., 566.


def glow():
    body = Manifold.batch_hull([around(GX-39, GX+39, GZ-19, GZ+17, 648, 668, 5), around(GX-33, GX+33, GZ-17, GZ+16, 638, 641, 5)])+Manifold.batch_hull([around(GX-30, GX+30, GZ-17, GZ+16, 632, 646, 5), around(GX-23, GX+23, GZ-15, GZ+14, 618, 622, 4)])
    bolts = []
    ear = poly([(GX-51, 638, 5), (GX+51, 638, 5), (GX+51, 656, 5), (GX+30, 660, 4), (GX-30, 660, 4), (GX-51, 656, 5)], 5)
    slots = [CrossSection.batch_hull([CrossSection.circle(3.4, 16).translate([GX+s*42+d, 647]) for d in (-3, 3)]) for s in (1, -1)]
    body += (ear-slots[0]-slots[1]).extrude(4).translate([0, 0, GZ+18])+box((GX-28, 640, GZ+10), (GX+28, 658, GZ+20))
    for s in (1, -1):
        for y in (639, 653):
            body += hull([(GX+s*28, y, GZ+12), (GX+s*28, y+2, GZ+12), (GX+s*28, y, GZ+20), (GX+s*28, y+2, GZ+20), (GX+s*50, y, GZ+20), (GX+s*50, y+2, GZ+20)])
        q = np.array([GX+s*42, 647, GZ+18])
        bolts.append(cylinder(q-[0, 0, 1.2], q, 7, n=24)+nut(q-[0, 0, 6], q-[0, 0, 1], 10)+cylinder(q, q+[0, 0, 12], 3, n=12))
    bracket = box((GX-50, 604, GZ+22), (GX+50, 657, GZ+24))              # sprijin pe umărul pasajului
    return {BLACK: [body], ZINC: bolts, GALV: [bracket]}


def cap():
    top = Manifold.batch_hull([around(GX-45, GX+45, GZ-25, GZ+20, 696, 700, 5), around(GX-43, GX+43, GZ-23, GZ+19, 664, 667, 5)])
    top -= around(GX-41, GX+41, GZ-21, GZ+17, 650, 674, 4)
    tab = box((GX-49, 690, GZ-6), (GX-43, 697, GZ+12))+box((GX+32, 659, GZ-24.5), (GX+43, 672, GZ-21))
    text = [box((GX-30+6.2*k, 699.6, GZ-5), (GX-26+6.2*k, 700.4, GZ+1)) for k in range(10)]
    return {BLACK: [top+tab]+text}


def wires(atlas):
    old = cut_start(atlas, 985, lambda c, m: (c[:, 0] < -1512) & (m == 7))
    run = [(-1509, 613.5, 230), (-1522, 606, 238), (-1552, 592, 268), (-1600, 588, 330), (-1634, 587, 400), (-1650, 588, 470), (-1656, 596, 538), (-1656, 606, 558), (-1656, 622, 564)]
    boot = rbox((-1672, 608, 552), (-1640, 621, 577), 3)
    put(atlas, 985, {7: loom(run, 5, 22), 6: [boot]}, old)
    old = cut_start(atlas, 288, lambda c, m: (c[:, 2] < 312) & (m == 7))
    a = [(-1155, 794.5, 308), (-1154, 804, 322), (-1148, 816, 342), (-1112, 819, 364), (-1066, 819, 386), (-1064, 818, 418), (-1056, 806, 446), (-1050, 793.5, 462), (-1050, 793.5, 474)]
    b = [(-1211, 776, 494), (-1232, 775.5, 494), (-1254, 784, 493), (-1286, 802, 484), (-1310, 799, 480), (-1364, 794.5, 470), (-1450, 786.5, 465), (-1566, 780, 468), (-1588, 784, 488), (-1600, 776, 530), (-1602, 735, 526), (-1604, 640, 514), (-1610, 606, 514), (-1628, 601, 536), (-1630, 603, 560), (-1630, 621, 564)]
    grommet = cylinder((-1065, 818.5, 396), (-1065, 818.5, 404), 11, 10, 28)
    put(atlas, 288, {7: loom(a, 5.4, 18, 2)+loom(b, 4.6, 18), RUBBER: [grommet], 6: [rbox((-1638, 609, 556), (-1622, 620, 575), 2)]}, old)


def update(atlas):
    atlas.g['materials'].append(CLEAR)
    put(atlas, 542, base())
    put(atlas, 543, fuses())
    put(atlas, 544, lid(len(atlas.g['materials'])-1))
    put(atlas, 545, {m: [q.translate([0, 0, 4]) for q in v] for m, v in terminals().items()})
    put(atlas, 546, relays())
    put(atlas, 983, glow())
    put(atlas, 984, cap())
    wires(atlas)
    return {
        542: 'Cutie în lungul mașinii, adâncă în față, cu ramă, nervuri laterale și două urechi cu bucșe de alamă',
        543: 'Trei rânduri de câte opt siguranțe torpilă, cu lamele de contact',
        544: 'Capac albăstrui transparent cu pantă spre spate, tabel imprimat și doi etrieri din sârmă',
        545: 'Bloc de borne 30 · 30 · 15 · 15 în fața cutiei',
        546: 'Relee în jumătatea din spate a cutiei și șină separată cu trei relee',
        983: 'Corp în trepte cu două urechi crestate, mutat pe pasajul roții, în fața turnului',
        984: 'Capac dreptunghiular cu marcaj în relief și clemă laterală',
        985: 'Traseu nou pe sub filtru până la releul mutat; capătul dinspre bujii este neschimbat',
        288: 'Ramificație prin peretele despărțitor la cutia de siguranțe și de aici la releul mutat',
    }
