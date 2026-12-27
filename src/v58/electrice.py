"""Prize, conectoare și prinderi de cablaj: planșele 54/555, 54/630, 54/045, 54/120 și 82/165.

Priza de diagnoză urmează fotografiile classicmercedesparts 38946, lampa portbagajului 53924 (A 201 820 12 11). Pentru celelalte există numai planșa;
conectoarele au contactele de 2,5 și 4 mm din catalog, iar carcasele sunt dimensionate după ele. Toate cotele sunt estimate.
"""
import numpy as np
from bay import letters, rbox
from forms import coil, rod
from kit import A, cylinder, nut, union
from tabla import *

DARK, WHITE, STEEL, ZINC, BLACK, BRASS, COPPER, RUBBER, BROWN = 6, 48, 3, 16, 4, 117, 5, 14, 49


def lug(c, axis, along, hole=4.3, t=1.1):
    """Papuc inelar cu mufa sertizată pornind spre `along`."""
    c, u, n = A(*c), unit(along), unit(axis)
    v = np.cross(n, u)
    eye = plate(circle_cs(hole+3.4)-circle_cs(hole)+strip_cs(hole+1, 12.5, 5.4), t, c, u, v)
    return eye+cylinder(c+u*11.5+n*1.2, c+u*20, 2.9, 2.7, 20)


def circle_cs(r, n=40):
    return CrossSection([[(r*np.cos(q), r*np.sin(q)) for q in np.arange(n)*2*np.pi/n]])


def strip_cs(x0, x1, w):
    return CrossSection([[(x0, -w/2), (x1, -w/2), (x1, w/2), (x0, w/2)]])


def pins(c, u, v, d, nu, nv, pitch, size, depth):
    """Locașuri dreptunghiulare de contact, de scos din fața conectorului."""
    out = []
    for i in range(nu):
        for j in range(nv):
            p = A(*c)+unit(u)*(i-(nu-1)/2)*pitch[0]+unit(v)*(j-(nv-1)/2)*pitch[1]
            out.append(plate(CrossSection([[(-size[0]/2, -size[1]/2), (size[0]/2, -size[1]/2), (size[0]/2, size[1]/2), (-size[0]/2, size[1]/2)]]), depth*2, p, u, v))
    return union(out)


# ---------------------------------------------------------------- axul vitezometrului, 54/630
def strap():
    """Reperul 50: bandă îndoită în L, cu ochi rotunjiți; brățara 80 ține cămașa axului."""
    c, d = A(-856, 518.2, 85.1), unit((-.62, .75, -.22))
    low, t = A(-866, 484, 50), 2.
    leg = [(0, 0), (30, 0), (37, 17)]
    s = fold(leg, t, 15, low, (0, 0, 1), (0, 1, 0), 4)
    s += plate(circle_cs(7.5), t, low, (0, 0, 1), (1, 0, 0))
    top = low+A(0, 17, 37)
    n = unit(A(0, -7, 17))
    s += plate(circle_cs(7.5), t, top, unit((0, 17, 7)), (1, 0, 0))
    s -= hole(low, (0, 1, 0), 3.3)+hole(top, n, 3.3, 6)
    bolt = flange_bolt(low+A(0, 1, 0), (0, 1, 0), 10, 9, 3, 4.5)
    clip = turned([(-5, 7.2), (-5, 8.6), (5, 8.6), (5, 7.2)], c, d, 40)-turned([(-7, 0), (-7, 7.25), (7, 7.25), (7, 0)], c, d, 40)
    ear = fold([(8, 0), (np.linalg.norm(top-c)+1, 0)], 1.4, 10, c, unit(top-c), np.cross(d, unit(top-c)))
    return {ZINC: [s], STEEL: [bolt, clip+ear]}


def hall():
    """Traductorul 5: placă cu două urechi, soclu rotund cu doi pini și ștecher canelat spre vitezometru."""
    c = A(-731, 857, 370)
    body = plate(poly([(-11, -11), (9, -11), (11, -3), (11, 8), (3, 11), (-11, 11)], 3), 6, c, (0, 0, 1), (0, 1, 0))
    body += plate(circle_cs(4.6), 3, c+A(-1.5, 11, 9), (0, 0, 1), (0, 1, 0))+plate(circle_cs(4.6), 3, c+A(-1.5, -11, -9), (0, 0, 1), (0, 1, 0))
    body += cylinder(c+A(-3, 1, 1), c+A(-11, 1, 1), 8.4, 7.6, 40)
    for k in range(4):                                      # ștecherul cu patru lame, împins în spatele instrumentului
        body += rbox(c+A(2.5, -7+k*4.2, -6), c+A(13, -4.6+k*4.2, 7), .7, 0)
    body += rbox(c+A(2.5, -7.4, -2.2), c+A(12, 8.2, 2.2), .8, 0)
    body += cylinder(c+A(-6, -1, -4), c+A(-6, -1, -11), 5.2, n=32)-cylinder(c+A(-6, -1, -7), c+A(-6, -1, -12), 4, n=28)
    for p in ((-1.5, 11, 9), (-1.5, -11, -9)):
        body -= hole(c+A(*p), (1, 0, 0), 2)
    contact = [cylinder(c+A(-6, -1+s*1.8, -6), c+A(-6, -1+s*1.8, -11), .7, n=10) for s in (-1, 1)]
    heads = [cylinder(c+A(-3, *p), c+A(-5, *p), 3.6, n=24)-hole(c+A(-5, *p), (1, 0, 0), 1.6, .9) for p in ((11, 9), (-11, -9))]
    return {BLACK: [body], STEEL: [*contact, *heads]}


def hall_cable():
    """Cablul 8 cu mufa 11: două fire în manta, manșon la traductor și carcasă de doi poli la celălalt capăt."""
    a = A(-737, 856, 359)
    way = [a, a-A(0, 0, 14), (-734, 850, 328), (-734, 836, 303), (-735, 833.5, 294)]
    sheath = rod(way, 2.5, 14, 16, 3)
    boot = turned([(0, 3.4), (0, 5.4), (4, 5.4), (4, 4.6), (12, 3.2), (12, 2.5)], a+A(0, 0, 3), (0, 0, -1), 32)
    shell = rbox((-741.5, 827.5, 275), (-728.5, 839.5, 291), 1.4, 2)
    shell += rbox((-739, 839, 277), (-731, 842.4, 288), .8, 2)-rbox((-737.4, 838, 274), (-732.6, 841.2, 286), .3, 2)
    shell += cylinder((-735, 833.5, 290), (-735, 833.5, 296), 4, 3, 24)
    shell -= pins((-735, 833.5, 275), (1, 0, 0), (0, 1, 0), (0, 0, 1), 2, 1, (5.4, 1), (3.6, 5.4), 7)
    return {BLACK: [sheath, boot], DARK: [shell]}


# ---------------------------------------------------------------- cablajul lămpilor din spate, 54/555
def central():
    """Reperul 8: carcasă de 16 poli pe două rânduri, cu guler de cuplare și clichet; contactele 14 au 2,5 și 4 mm."""
    c = A(-778, 252, 745)
    s = rbox(c-A(15, 8.4, 14.6), c+A(4, 8.4, 14.6), 1.6, 0)+rbox(c-A(2, 10.6, 16.6), c+A(3, 10.6, 16.6), 1.2, 0)
    s += rbox(c+A(2, -7.4, -13), c+A(15, 7.4, 13), 1.4, 0)
    s += rbox(c+A(-13, 8, -5), c+A(-1, 11.6, 5), 1, 0)-rbox(c+A(-14, 7, -3.4), c+A(-3, 10.2, 3.4), .3, 0)
    for z in (-15.4, 15.4):
        s += rbox(c+A(-13, -3, z-1.4), c+A(3, 3, z+1.4), .7, 0)
    s -= pins(c-A(15, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), 8, 2, (3.4, 7), (2.4, 4.6), 9)
    brass = [rbox(c+A(-11, y-1.7, (k-3.5)*3.4-.4), c+A(-6, y+1.7, (k-3.5)*3.4+.4), .15, 0) for k in range(8) for y in (-3.5, 3.5)]
    return {WHITE: [s], BRASS: [union(brass)]}


def panel_grommet():
    """Reperul 110: manșon dreptunghiular cu buză dublă prin panoul spate, membrană și guler strâns pe cablu."""
    c = A(2099, 772, 550)
    outer = lambda a, b, r: poly([(-a, -b), (a, -b), (a, b), (-a, b)], r)
    s = up_z(outer(19, 13.5, 6), 547, 549.2)+up_z(outer(16.6, 11, 5), 549, 551.4)+up_z(outer(19, 13.5, 6), 551.2, 553.4)
    s = s-up_z(outer(14.4, 9.4, 4), 540, 549)
    s = s.translate(A(c[0], c[1], 0))
    s += turned([(-9, 8.8), (-9, 10.6), (-7, 11.4), (-1, 12), (3.6, 12), (9, 10.4), (10, 8.8)], c, (0, 0, 1), 40)
    return {47: [s-cylinder(c-A(0, 0, 14), c+A(0, 0, 14), 8.85, n=40)]}


def up_z(c, a, b):
    return c.extrude(b-a).translate([0, 0, a])


def sender_branch(seat=860.4):
    """Reperele 32 și 35: carcasa rotunjită cu patru poli intră în flanșa rezervorului, peste pinii traductorului, iar capacul acoperă firele."""
    top = seat+5
    way = [(1300, 668, 678), (1322, 700, 652), (1344, 736, 627), (1349, 800, 585), (1350, 832, 570), (1350, 862, 554), (1351, 885, 530), (1351, 893, 492), (1352, 893, 400),
           (1351, 893, 307), (1349, 895, 262), (1346, 897, 236), (1340, 893, 219), (1336, 887, 209)]
    cable = rod(way, 4.4, 16, 18, 4)
    square = lambda a, r: poly([(-a, -a), (a, -a), (a, a), (-a, a)], r)
    y = lambda cs, a, b: cs.extrude(b-a).transform(frame((1335, a, 200), (0, 0, 1), (1, 0, 0)))
    s = y(square(13, 4), top-7, top+11)
    for q in (.5, 2.6, 4.7):
        s -= cylinder((1335+8*np.cos(q), top-10, 200+8*np.sin(q)), (1335+8*np.cos(q), top+3, 200+8*np.sin(q)), 2.4, n=16)
    cap = y(square(14.2, 4.6), top+10.6, top+20)+cylinder((1335, top+16, 205), (1337, top+22.5, 211), 7, 5.4, 28)
    cap += rbox((1329, top+2, 212.6), (1341, top+18, 216), 1, 1)
    return {41: [cable, cap], WHITE: [s]}


def lamp_branch():
    """Reperele 92 și 95: carcasă de doi poli, trasă pe lamela din spatele lămpii de portbagaj; a doua lamelă rămâne liberă în model."""
    way = [(1911, 592, 690), (1918, 604, 689), (1919, 640, 688), (1916, 676, 689), (1915, 700, 693), (1915, 716, 698)]
    cable = rod(way, 3.4, 18, 16, 4)
    s = rbox((1906, 710, 690.6), (1924, 730, 703.6), 1.6, 1)+cylinder((1914, 706, 697), (1915, 712, 698), 5, 5.6, 24)
    s += rbox((1910, 713, 702.6), (1920, 727, 705.6), .8, 1)
    return {41: [cable], WHITE: [s]}


def earth():
    """Reperele 138, 141 și 142: șurub M4 × 28, șaibă Grower și piuliță pe pasajul roții."""
    c = A(1420, 602.6, 656)
    way = [(1411, 650, 671), (1409.6, 640, 670.6), (1410, 626, 667), (1413, 612, 662), (1416.5, 604.8, 659.4)]
    wire = rod(way, 2.1, 12, 14, 3)
    ring = plate(circle_cs(7.4)-circle_cs(2.2), 1.1, c, (1, 0, 0), (0, 0, 1))+cylinder(c+A(-3.4, 1.4, 3.2), c+A(-7.4, 5, 6), 2.7, n=20)
    washer = coil(c+A(0, .7, 0), c+A(0, 2.4, 0), 3.1, .75, 1.02, 10, 24)
    head = nut(c+A(0, 2.3, 0), c+A(0, 5.4, 0), 7)+cylinder(c-A(0, 5, 0), c+A(0, 7.4, 0), 1.95, n=18)
    return {BROWN: [wire], 32: [ring], 21: [washer, head]}


def clamps():
    """Clemele 129 cuprind cablul și se înfig cu piciorul cu aripioare; suportul 147 are două clești îndoite din tablă."""
    grip, plates = [], []
    for x, y, z in ((1780, 589.5, 691.4), (1890, 590.5, 686.2)):
        c = A(x, y, z)
        g = turned([(-7, 9.1), (-7, 11), (7, 11), (7, 9.1)], c, (1, 0, 0), 48)-rbox(c+A(-9, 8, -2), c+A(9, 14, 2), .1, 0)
        g += rbox(c+A(-7, 9, 2), c+A(7, 15, 3.8), .5, 0)+rbox(c+A(-7, 9, -3.8), c+A(7, 15, -2), .5, 0)+rbox(c+A(-3.4, 12.2, -5.4), c+A(3.4, 13.8, 5.4), .5, 0)
        g += rbox(c+A(-7, -13, -7), c+A(7, -10.4, 7), .8, 1)
        g += cylinder(c-A(0, 12.6, 0), c-A(0, 22, 0), 2.2, 1.6, 16)
        for k in range(3):
            g += cylinder(c-A(0, 14.4+k*2.6, 0), c-A(0, 15.8+k*2.6, 0), 4.6, 3, 20)
        grip.append(g)
    c = A(1650, 590.6, 687)
    p = fold([(-13, -13), (-13, 6), (-9.9, 10), (0, 11.5), (9.9, 7), (10.4, -2)], 1.4, 16, c, (0, 0, 1), (0, 1, 0), 4)
    p += fold([(-26, -13.7), (-12.4, -13.7)], 1.4, 24, c, (0, 0, 1), (0, 1, 0))-hole(c+A(7, -13, -20), (0, 1, 0), 2.6)
    p += fold([(-13, -13), (-13, -4)], 1.4, 24, c, (0, 0, 1), (0, 1, 0))
    grip.append(turned([(-8, 9.1), (-8, 9.7), (8, 9.7), (8, 9.1)], c, (1, 0, 0), 40))
    return {41: grip, 20: [p]}


def brake_plug():
    """Reperele 44 și 47: carcasa de doi poli de pe contactul luminii de stop."""
    c = A(-917, 545, 370)
    s = rbox(c-A(6.6, 8.4, 9.4), c+A(6.6, 8.4, 6), 1.4, 2)+rbox(c+A(-5.4, -7, 5), c+A(5.4, 7, 9.4), 1.2, 2)
    s += rbox(c+A(6, -3.4, -7), c+A(8.6, 3.4, 4), .7, 2)-rbox(c+A(5.4, -2, -9), c+A(7.8, 2, 1), .2, 2)
    s -= pins(c-A(0, 0, 9.4), (0, 1, 0), (1, 0, 0), (0, 0, 1), 2, 1, (7.6, 1), (4.8, 1.8), 8)
    return {WHITE: [s], BRASS: [rbox(c+A(-.4, k*3.8-2.2, -7.4), c+A(.4, k*3.8+2.2, -3), .15, 2) for k in (-1, 1)]}


# ---------------------------------------------------------------- trecerea prin perete, 54/120
def bulkhead():
    """Tubul riflat 152 și manșonul lui: guler cu șanț pe marginea găurii și con cu trei inele spre motor."""
    c, d = A(-974.5, 770, -360), A(1, 0, 0)
    sleeve = turned([(-21, 10.6), (-21, 13.4), (-18.6, 14), (-17.4, 12.8), (-15.4, 14.6), (-14, 13.4), (-12, 15.6), (-10.6, 14.6), (-7, 19.5), (-3, 19.5), (-1.6, 17.2), (1.2, 17.2), (2.6, 19.5), (5, 19), (6.4, 13), (6.4, 10.6)], c, d, 64)
    n = 15
    wave = [(-46+k*2.2, 12.2 if k % 2 else 10.4) for k in range(n)]
    tube = turned([*wave, *[(x, r-1) for x, r in wave[::-1]]], c, d, 48)
    return {RUBBER: [sleeve], 7: [tube]}


# ---------------------------------------------------------------- priza de diagnoză, 54/045:83
def test_socket():
    """38946: carcasă cu capac glisant, mâner și fețe numerotate, pe o placă zincată cu două urechi; colierul strânge capacul."""
    O = A(-977, 822, 429)                                   # u de-a lungul prizei (Z), v în sus (Y), w spre motor (−X)
    m = lambda lo, hi, r=1., ax=2: rbox(lo, hi, r, ax)
    body = m((-37, -14, 0), (37, 14, 15), 1.2)+m((-46, -9, 0), (46, 9, 7), 1.6)
    for u in (-41.5, 41.5):
        body += cylinder((u, 0, 7), (u, 0, 9.6), 5, 3.4, 28)
    for k in range(8):                                      # nervurile corpului, văzute din lateral
        body += m((-33+k*9, -15, 1), (-31.4+k*9, 15, 11), .3)
    track = m((-36, 4, 14), (36, 11.6, 20), .8)+m((-36, -11.6, 14), (36, -4.4, 17.6), .8)
    slot = [m((-20+k*9.6, -4, 13), (-13+k*9.6, 3.6, 18), .5) for k in range(4)]
    slide = m((12, -15, 9), (39, 15, 22), 1.4)-m((10, -9.4, 5), (41, 12.4, 18.4), .4)+m((16, -3, 21), (35, 2, 23), .8)
    handle = m((-16, 14.4, 4), (16, 22, 8), 1)-m((-12.6, 15.6, 2), (12.6, 19.4, 10), .8)
    tie = m((-20.6, -16.4, -3), (-18.2, 16.4, 23), .6)-m((-24, -15.4, -2), (-14, 15.4, 22), .5)+m((-21.6, 14, 21), (-17.2, 20, 27), .8)
    digits = union([letters(str(k+1), frame((-16.5+k*9.6, 7.8, 20), (1, 0, 0), (0, 1, 0)), 4, .3, .14) for k in range(4)])
    base = poly([(-46, -9), (46, -9), (48, 0), (46, 9), (-46, 9), (-48, 0)], 4).extrude(1.6).translate([0, 0, -1.7])
    base += poly([(26, -8), (44, -8), (41, -26), (29, -26)], 4).extrude(1.6).translate([0, 0, -1.7])
    base += poly([(-47, -8), (-47, 8), (-68, 7), (-68, -7)], 5).extrude(1.6).translate([0, 0, -1.7])
    base -= cylinder((35, -20, -4), (35, -20, 4), 3.2, n=24)+cylinder((-61, 0, -4), (-61, 0, 4), 3.2, n=24)
    rivet = union([cylinder((u, 0, -3), (u, 0, 0), 3, n=20) for u in (-41.5, 41.5)])
    wire = rod([(30, -10, 5), (36, -19, 8), (20, -30, 12), (-10, -29, 11), (-24, -21, 8), (-36, -16.6, 3.4), (-50, -13.5, 2)], 1.7, 10, 14, 3)
    eye = lug((-61, 0, 0), (0, 0, 1), (.62, -.78, .1), 3.2)
    T = frame(O, (0, 0, 1), (0, 1, 0))                      # w = u × v = −X
    to = lambda s: s.transform(T)
    return {DARK: [to(body+track+union(slot)), to(slide+handle), to(tie)], WHITE: [to(digits)], ZINC: [to(base+rivet)], RUBBER: [to(wire)], STEEL: [to(eye)]}


# ---------------------------------------------------------------- lampa portbagajului, 82/165:17, 20, 21
def boot_lamp():
    """53924: placa de 3 : 1 cu tasta întrerupătorului, carcasa în formă de trapez și lamele de cupru care țin becul sofit."""
    O = A(1941, 719, 640)                                   # u spre spate (X), v în sus (Y), w spre interiorul mașinii (−Z)
    m = lambda lo, hi, r=1., ax=2: rbox(lo, hi, r, ax)
    face = pad(poly([(-43, -14.5), (43, -14.5), (43, 14.5), (-43, 14.5)], 2.6), -1.6, 1.6, .9)
    face -= pad(poly([(-37, -11), (-15, -11), (-15, 11), (-37, 11)], 2), 1, 3, .3)
    face += m((-33, -8.6, -1), (-19, 8.6, 1.8), 1)
    u = -26.
    body = poly([(-11, 0), (11, 0), (9, 26), (4.6, 36), (-4.6, 36), (-9, 26)], 1).extrude(15).translate([0, 0, -7.5])
    body = body.transform(np.array([[1, 0, 0, u], [0, 0, 1, 0], [0, -1, 0, -1]], float))
    window = m((u-5, -12, -26), (u+5, 12, -8), 1)
    ribs = union([m((u+s*6.4-1, -8.6, -28), (u+s*6.4+1, 8.6, -2), .4) for s in (-1, 1)])
    collar = cylinder((u, 0, 1), (u, 0, 9.4), 3.9, n=28)+union([cylinder((u, 0, 2+k*1.6), (u, 0, 2.8+k*1.6), 4.5, n=28) for k in range(5)])
    key = cylinder((u, 0, 5), (u, 0, 20), 3.1, 2.7, 12)+cylinder((u, 0, -16), (u, 0, 6), 2.4, n=16)
    far = m((31, -10, -13), (39.6, 10, -1), .9)-m((33, -7, -15), (38, 7, -4), .5)
    bar = m((-15, -1, -4), (32, 1, -1), .4)
    arm = fold([(35.4, -4), (35.4, -17), (30, -21), (30, -43)], .9, 6.4, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.4)-cylinder((25, 0, -39), (35, 0, -39), 1.6, n=16)
    arm += m((37.6, -3, -23), (38.5, 3, -8), .2)
    other = fold([(u+4.6, -30), (u+4.6, -40), (u+1.4, -44), (u+1.4, -52)], .9, 6, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1)
    glass = turned([(-13, 1), (-12, 3.8), (-9, 5), (9, 5), (12, 3.8), (13, 1)], A(5, 0, -34), (1, 0, 0), 32)
    ends = [turned([(0, 1), (0, 3.9), (5, 3.9), (7.4, 1.2), (7.4, .1)], A(5+s*12, 0, -34), (s, 0, 0), 24) for s in (-1, 1)]
    flip = np.array([[1, 0, 0, O[0]], [0, 1, 0, O[1]], [0, 0, -1, O[2]]], float)
    to = lambda s: s.transform(flip)
    return {82: [to(face)], DARK: [to(body-window+ribs+collar+far+bar)], 250: [to(key)], COPPER: [to(arm), to(other)], 92: [to(glass)], STEEL: [to(e) for e in ends]}


def parts():
    return {82: strap(), 84: hall(), 85: hall_cable(), 274: central(), 276: panel_grommet(), 278: sender_branch(), 279: lamp_branch(), 280: earth(),
            281: clamps(), 282: brake_plug(), 285: bulkhead(), 547: test_socket(), 554: boot_lamp()}
