"""Consola din două piese a mașinii (EPC 68/300, planșa 85.920605): rama comenzilor și consola tunelului, cu frâna de mână prin fanta ei.

Forma vine din piesele demontate 42649 (rama), 42664 (consola), 53840 (ornamentul cu fante) și 36532 (scrumiera), toate W201.
Poziția vine din punctele triangulate în fotografiile unui 190 E Evolution I. Tunelul vechi era cu circa 40 mm mai sus decât placa de lemn reală
și mult mai lat decât consola, deci tabla, izolația și mocheta lui se strâng sub ea.
"""
import numpy as np
import clear
import post
from dash import affine, carry, ease, look, oblong, place, step
from shop import *

SKIN, GRAIN, BLACKP, STRIPED, DIAL, CARPET = 43, 35, 30, 215, 29, 69
line = lambda *rows: (lambda v: np.interp(v, [r[0] for r in rows], [r[1] for r in rows]))

# Consola tunelului, pe X: marginea de sus, marginea de jos, jumătatea lățimii.
RIM = line((-800, 524), (-770, 541), (-735, 557), (-712, 564), (-660, 551), (-580, 531), (-500, 516), (-479, 513), (-280, 511), (-100, 506), (0, 502), (200, 498))
HEM = line((-800, 508), (-792, 482), (-775, 458), (-750, 438), (-710, 419), (-650, 404), (-560, 397), (200, 386))
HALF = line((-800, 146), (-715, 128), (-660, 116), (-600, 105), (-540, 97), (-479, 91), (-280, 87), (0, 86), (200, 84))
FLOOR = line((-720, 519), (-690, 508), (-600, 494), (-500, 485))
# Tunelul de sub ea.
ROOF = line((-960, 575), (-880, 560), (-835, 524), (-800, 508), (-740, 500), (-700, 492), (-600, 479), (-540, 473), (-480, 467), (-400, 458), (-280, 447), (-250, 440), (170, 440), (230, 452), (290, 458))
WIDE = line((-900, 400), (-850, 150), (-800, 126), (-760, 122), (-735, 119), (-700, 108), (-600, 91), (-520, 84), (-440, 76), (-400, 73), (210, 73), (300, 130), (330, 400))

# Rama comenzilor, pe Y: fața și jumătatea lățimii.
FACE = line((500, -488), (515, -492), (560, -503), (600, -513), (638, -523), (661, -529), (700, -537), (730, -542), (760, -551), (790, -562), (812, -572))
SPAN = line((500, 91), (515, 92), (560, 101), (640, 120), (700, 136), (760, 146), (812, 148))
FLARE = line((-850, 50), (-715, 23), (-600, 4), (-490, 0))


def prism_z(points, z0=-260., z1=260., r=0.):
    return up(shape(points, r), z0, z1)


def across_x(contour, x0, x1):
    """Contur (z, y) întins pe X."""
    return look(contour, x0, x1)


def body(grow=0., drop=0.):
    """Corpul plin al consolei; `grow` negativ îl micșorează pentru perete."""
    rings = []
    for x in np.unique(np.r_[np.arange(-800, 200, 20.), -792, -775, -750, -712, -479, 200]):
        t, b, h, r = RIM(x)+grow, HEM(x)-drop, HALF(x)+grow, 9.
        a = np.radians(np.linspace(0, 90, 7))
        side = np.c_[h-r+r*np.cos(a), t-r+r*np.sin(a)]
        half = np.vstack([[h+4, b], [h+2, (b+t-r)/2], side])
        rings.append(np.c_[np.full(2*len(half), x), np.r_[half[:, 1], half[::-1, 1]], np.r_[half[:, 0], -half[::-1, 0]]])
    s = loft(rings)
    return s if s.volume() > 0 else loft([q[::-1] for q in rings])


def tray(outline, floor, slope=7., r=12.):
    """Locaș cu pereți înclinați: conturul (x, z) la margine, `floor(x)` fundul."""
    c = shape(outline, r)
    top_ = CrossSection(c.to_polygons())
    low = c.offset(-slope, JoinType.Round, 2, 24)
    xs = np.array(c.to_polygons()[0])[:, 0]
    x0, x1 = xs.min(), xs.max()
    pieces = []
    for a, b in zip(np.linspace(x0, x1, 9), np.linspace(x0, x1, 9)[1:]):       # fundul urmează panta, pe felii convexe
        pts = []
        for q, y in ((low, None), (top_, 640.)):
            for ring in (q^CrossSection([[(a-.01, -300), (b+.01, -300), (b+.01, 300), (a-.01, 300)]])).to_polygons():
                pts += [[x, floor(x) if y is None else floor(x)+42, z] for x, z in ring]
                if y:
                    pts += [[x, y, z] for x, z in ring]
        if len(pts) > 5:
            pieces.append(hull(np.array(pts)))
    return union(pieces)


def lining(outline, floor, r, lift=.2, thick=2.6):
    c = shape(outline, r)
    s = up(c, 0, thick).transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])
    s = s.refine_to_length(18)
    return s.warp_batch(lambda v: np.c_[v[:, 0], v[:, 1]+floor(v[:, 0])+lift, v[:, 2]])


CUP = [(-268, 76), (-96, 76), (-96, -14), (-268, -14)]
LONG = [(-268, -75), (138, -74), (138, 8), (-88, 10), (-88, -24), (-268, -24)]
CROSS = [(-477, 80), (-284, 76), (-284, -76), (-477, -80)]
deep = lambda x: 465.-.012*(x+100)


def tunnel_console():
    solid, core = body(), body(-3.2, 5)
    front = [(-705, 118), (-612, 98), (-495, 82), (-495, -82), (-612, -98), (-705, -118)]
    holes = [tray(front, FLOOR, 5, 10), tray(CUP, deep, 9, 14), up(shape(LONG, 10), 0, 1)]
    long_ = tray([(-268, -75), (138, -74), (138, 8), (-268, 8)], deep, 7, 12)
    long_ -= rbox((-300, 400, -20), (-90, 700, 60), 8, 1)
    holes = [holes[0], holes[1], long_]
    thick = [tray([(-712, 121), (-612, 101.5), (-491.5, 85), (-491.5, -85), (-612, -101.5), (-712, -121)], lambda x: FLOOR(x)-3, 5, 12),
             tray([(-271.5, 79), (-92.5, 79), (-92.5, -17.5), (-271.5, -17.5)], lambda x: deep(x)-3, 9, 16),
             tray([(-271.5, -78), (141.5, -77), (141.5, 11.5), (-271.5, 11.5)], lambda x: deep(x)-3, 7, 14)-rbox((-300, 400, -16.5), (-93.5, 700, 60), 6, 1)]
    s = (solid-union(holes))-(core-union(thick)-REAR.translate([-4, 0, 0]))
    # Golul schimbătorului, cu prag pe care stă placa de lemn; fanta frânei; capătul din spate; golul din față, sub ornament.
    s -= up(shape(CROSS, 7), 480, 540).transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])-rbox((-484, 480, -92), (-276, 507.6, 92), 1, 1)
    s -= up(shape([(-466, 71), (-294, 68), (-294, -68), (-466, -71)], 6), 300, 540).transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])
    s -= rbox((-86, 420, 24), (124, 540, 57), 6, 1)
    s -= rbox((-830, 380, -116), (-707, 640, 116), 4, 1)
    s -= union(rbox((x0-2, 490, a-1.5), (x1+2, 520, b+1.5), .5, 1) for x0, x1, a, b in ((-472, -427, 24, 42), (-472, -427, -42, -24), (-474, -375, 54, 67), (-474, -375, -67, -54)))      # comutatoarele din placa de lemn
    return s-REAR-up(shape([(-64, -28), (64, -28), (64, 30), (-64, 30)], 8), -20, 20).transform(BACK)


# Capătul din spate, tăiat oblic, cu gura scrumierei pasagerilor și grinda de sub ea.
REAR = up(shape([(158, 540), (163, 494), (196, 428), (201, 380), (300, 380), (300, 540)]), -200, 200)
_v = np.array([163-196., 494-428, 0]); _v /= np.linalg.norm(_v)
BACK = np.c_[[0, 0, 1.], _v, [_v[1], -_v[0], 0], [179.5, 461, 0]]


def rear_ashtray():
    """Scrumiera pasagerilor: capac bombat în gura din capăt, șanț pentru degete, cutie."""
    lid = Manifold.batch_hull([up(oblong(-66, 66, -30, 32, 6), 0, 3), up(oblong(-60, 60, -24, 27, 6), 11, 13)])
    lid -= up(bar((-38, 16), (38, 16), 5), 8, 20)
    lid += up(oblong(-62.5, 62.5, -26.5, 28.5, 6), -3, .2)
    box_ = up(oblong(-58, 58, -4, 24, 5), -14, -3)
    return [place(lid, BACK)], [place(box_, BACK)]


def slotted():
    """Ornamentul 201 683 12 36: jgheab cu două rânduri de fante, perete la mijloc, două brațe cu locașuri pătrate de clemă."""
    plate = up(shape([(-138, -14), (-128, 38), (128, 38), (138, -14)], 3), 0, 2.2)
    slots = [bar((a, y), (b, y), 3.6) for y in (30.5, 19.5, 8.5) for a, b in ((-114, -88), (-28, -12), (12, 58), (70, 114))]
    plate -= up(joined(slots), -1, 4)
    lip = up(shape([(-138, -14), (-137, -8), (137, -8), (138, -14)]), 0, 9)+up(shape([(-128, 36.4), (-128, 38.6), (128, 38.6), (128, 36.4)]), -4, 2.2)
    wall = rbox((-1, -12, 0), (1, 38, 11), .4, 1)
    sides = union(up(shape([(k*121, -10), (k*118, 38), (k*121, 38), (k*127, -10)]), 0, 10) for k in (1, -1))
    s = plate+lip+wall+sides
    a, b = np.array([-704., 565.5]), np.array([-752., 545.])
    d = (a-b)/np.linalg.norm(a-b)
    s = s.transform([[0, d[0], -d[1], a[0]-d[0]*38], [0, d[1], d[0], a[1]-d[1]*38+1.4], [1, 0, 0, 0]])
    legs = []
    for k in (1, -1):
        pts = [[x, RIM(x)+e, k*(HALF(x)-w)] for x in (-797, -760, -716) for e in (.4, 3) for w in (-1, 27)]
        legs.append(hull(pts[:8])+hull(pts[4:]))
    legs = union(legs)-union(rbox((-790, 480, k*134-6), (-774, 580, k*134+6), .6, 1) for k in (1, -1))
    return s, legs


def flank(x, y):
    crease = -610+(y-712)*.7
    return SPAN(y)+FLARE(x)*(1-.55*ease((y-540)/270))+4*ease((min(crease, FACE(y)-46)-x)/7)


def frame_solid(inset=0.):
    """Rama plină, în U văzut de sus, pe secțiuni orizontale."""
    rings = []
    for y in np.unique(np.r_[np.arange(498, 812, 12.), 638, 730, 760, 812]):
        f, w = FACE(y), SPAN(y)
        crease = min(-610+(y-712)*.7, f-46)
        xs = np.unique(np.r_[-852, np.linspace(-800, crease-14, 4), crease-7, crease-3.5, crease])
        xs = np.r_[xs, np.linspace(crease, f-13, 5)[1:]]
        a = np.radians(np.linspace(8, 90, 8))
        half = np.vstack([np.c_[xs, [flank(x, y) for x in xs]], np.c_[f-12+12*np.sin(a), w-12+12*np.cos(a)], [[f+.0, w*.45]]])
        if inset:
            t = np.gradient(half, axis=0)
            n = np.c_[-t[:, 1], t[:, 0]]/np.linalg.norm(t, axis=1)[:, None]
            half = half+n*np.where((n*np.c_[np.zeros(len(n)), np.ones(len(n))]).sum(1, keepdims=True)+(n[:, :1]) > 0, -inset, inset)
            half[0, 0] = -900
        r = np.vstack([half, half[::-1]*[1, -1]])
        rings.append(np.c_[r[:, 0], np.full(len(r), y), r[:, 1]])
    s = loft(rings)
    return s if s.volume() > 0 else loft([q[::-1] for q in rings])


def tilted(y):
    """Reper pe fața ramei la înălțimea y: Z, în sus pe față, spre pasageri."""
    v = np.array([FACE(y+18)-FACE(y-18), 36., 0]); v /= np.linalg.norm(v)
    n = np.array([v[1], -v[0], 0])
    return np.c_[[0, 0, 1.], v, n, [FACE(y), y, 0]]


SIDE_VIEW = [(-470, 498), (-479, 515), (-580, 533), (-660, 553), (-715, 566), (-790, 592), (-848, 614), (-846, 650), (-815, 703), (-624, 712), (-604, 742), (-596, 815), (-470, 815)]
GRILLE = [(-705, 582), (-835, 622), (-831, 646), (-806, 690), (-650, 694)]


def frame():
    outline = prism_z(SIDE_VIEW)
    s = (frame_solid()-frame_solid(3.4))^outline
    s = s^rbox((-860, 490, -220), (-460, 811.8, 220), .5, 1)
    m, mk = tilted(692), tilted(758)
    s -= place(union([pin((71*k, 0), -30, 20, 30.8, 48) for k in (-1, 0, 1)]), mk)
    strip = place(rbox((-122, 32, -20), (122, 50.5, 20), 2, 2), mk)
    s -= strip
    window = place(up(oblong(-112, 112, -33, 33, 7), -60, 30), m)
    s -= window
    ring = Manifold.batch_hull([up(oblong(-115.5, 115.5, -36, 36, 8), -.8, -.4), up(oblong(-98, 98, -30, 30, 5), -17, -16.6)])-Manifold.batch_hull([up(oblong(-112, 112, -33, 33, 6), -.4, 1), up(oblong(-94.5, 94.5, -27, 27, 3), -18, -16)])
    s += place(ring-up(oblong(-90.6, 90.6, -25.6, 25.6, 2), -30, 0), m)
    s -= prism_z([(-470, 470), (-470, 638), (-560, 638), (-560, 470)], -84, 84, 0)
    for k in (1, -1):                                     # buza piciorului, îndoită spre interior, cu bosaj de șurub
        s += (hull([[FACE(y)+e, y, k*w] for y in (505, 637) for e in (-20, -.6) for w in (83.8, 86.4)])^outline)
    s += hull([[FACE(638)+e, y, k*85] for e in (-26, -.5) for y in (637, 639.4) for k in (1, -1)])
    # Locașul puțin adânc al scrumierei: fund plat pe picioare și sub radio, cu două bosaje de șurub.
    ma = tilted(ASH_Y)
    seat = oblong(-97, 97, -90, 60.5, 5)
    s -= place(up(seat, -7, 40), ma)
    floor = up(seat-oblong(-84, 84, -90, 55, 3), -9.4, -7)
    floor += union(pin((90*k, 44), -9, -4.4, 5.4, 24) for k in (1, -1))
    floor -= union(pin((90*k, 44), -14, 0, 2.2, 20) for k in (1, -1))
    s += place(floor, ma)^outline^rbox((-860, 505, -220), (-460, 811, 220), .5, 1)
    # Golul triunghiular al grilei de aer pentru picioare, în partea din față a flancului.
    s -= prism_z(GRILLE, 118, 260, 8)+prism_z(GRILLE, -260, -118, 8)
    face = place(rbox((-121, 32.8, -3.6), (121, 49.6, -1.5), 1.6, 2)-rbox((-70, 40, -8), (72, 44, 3), .5, 2), mk)
    dark = place(rbox((-125, 30, -7.4), (125, 52, -6), 1, 1)-rbox((-72, 38, -9), (74, 46, 0), .5, 1), mk)          # fundul benzii
    dark += place(up(oblong(-93, 93, -28, 28, 2)-oblong(-87.5, 87.5, -23.5, 23.5, 1), -20.4, -18.4), m)      # caseta neagră a radioului
    return s, face+dark


def grilles():
    """Grile triunghiulare cu lamele, pe flancuri (EPC 68/300:11 și 17)."""
    c = shape(GRILLE, 8)
    out = []
    for k in (1, -1):
        rim = up(c.offset(3, JoinType.Round, 2, 24)-c.offset(-3), -4, 1)
        slats = up((joined(bar((x-13, 560), (x+17, 720), 1.5) for x in range(-836, -640, 11)))^c, -7, 0)
        s = (rim+slats).refine_to_length(24)
        out.append(s.warp_batch(lambda v, k=k: np.c_[v[:, 0], v[:, 1], k*(v[:, 2]+np.array([flank(x, y) for x, y in v[:, :2]])+.4)]))
    return [out[0], out[1] if out[1].volume() > 0 else out[1]]


def carrier():
    """Suportul alb al comenzilor, prins cu patru șuruburi în spatele ramei (42649)."""
    plate = oblong(-104, 104, -29, 40, 5)+oblong(-84, 80, 30, 53, 3)
    keys = joined([disc((71*k, 0), 30.8)+oblong(71*k-9, 71*k+9, 0, 26, 8) for k in (-1, 0, 1)])
    s = up(plate-keys-oblong(-72, 74, 40, 44, .5), -12.5, -10.5)
    s += union(pin((71*k, 0), -12.5, -5, 33, 48)-pin((71*k, 0), -14, -4, 30.8, 48) for k in (-1, 0, 1))
    pts = [(-46, 49), (52, 49), (-38, -31), (52, -31)]
    screws = [pin(p, -14.6, -12.2, 4.4, 20)-rbox((p[0]-3, p[1]-.5, -16), (p[0]+3, p[1]+.5, -13.8), .1, 2)-rbox((p[0]-.5, p[1]-3, -16), (p[0]+.5, p[1]+3, -13.8), .1, 2) for p in pts]
    mk = tilted(758)
    return place(s, mk), [place(q, mk) for q in screws]


ASH_Y = 577.


def shell_lid(front, rear, grow=0.):
    """Foaia bombată a capacului scrumierei, între două adâncimi. Marginile stau cu 19 mm în spatele mijlocului (36532)."""
    back = lambda z: -19*ease((np.abs(z)-52)/50)**.9
    zs = np.r_[np.linspace(-95-grow, -56, 10), 0, np.linspace(56, 95+grow, 10)]
    rings = []
    for v, d in ((-59-grow, -1.5), (-57, 0), (40, 0), (50, -2.2), (56, -6.5), (59+grow, -13)):
        a = np.c_[zs, np.full(len(zs), v), back(zs)+d]
        rings.append(np.vstack([a+[0, 0, front], (a+[0, 0, rear])[::-1]]))
    s = loft(rings)
    s = s if s.volume() > 0 else loft([r[::-1] for r in rings])
    return s^rbox((-200, -58.6-grow, -200), (200, 58.6+grow, 200), .1, 1)


def ash_place():
    m = tilted(ASH_Y).copy()
    m[:, 3] += m[:, 2]*13                                # marginile capacului ajung la fața ramei
    return m


def ashtray():
    """Scrumiera din față (36532): capac bombat de 190 × 118 mm cu locaș pentru degete, corp cu perete dublu, bricheta în dreapta jos."""
    lid = shell_lid(0, -2.6)
    pocket = up(oblong(-61, 19, -22, 4, 3), -8, 5)
    lid -= pocket
    well = up(oblong(-63.5, 21.5, -24.5, 6.5, 5)-oblong(-61, 19, -22, 4, 3), -13, -2.2)+up(oblong(-62, 20, -23, 5, 3), -14, -12.4)
    box_ = up(oblong(-82, 82, -54, 46, 6)-oblong(-79.5, 79.5, -51.5, 43.5, 5), -70, -17)+up(oblong(-82, 82, -54, 46, 6), -72, -69)
    box_ -= pin((-60, -34), -80, -60, 11)
    m = ash_place()                                     # sub radio, peste picioarele ramei
    lighter = [pin((-60, -34), -108, -64, 10, 32), pin((-60, -34), -67, -61, 13.5, 32)-pin((-60, -34), -70, -60, 10.4, 32)]
    knob = pin((-60, -34), -66, -52, 9, 32)
    return {k: [place(s, m) for s in items] for k, items in (('lid', [lid]), ('dark', [well, box_]), ('steel', lighter[:1]), ('ring', lighter[1:]), ('knob', [knob]))}


def handbrake():
    """Maneta în dreapta axului șoferului, prin fanta consolei (EPC 42/130): tijă, mâner, capac, consolă cu sector dințat."""
    z = 40.5
    tip, grip = np.array([-172., 613.]), np.array([-46., 574.])
    d = (grip-tip)/np.linalg.norm(grip-tip); q = np.array([-d[1], d[0]])
    pt = lambda t, e=0.: tip+d*t+q*e
    at_ = lambda p, w=0.: [p[0], p[1], z+w]
    rod_ = cylinder(at_(pt(6)), at_(pt(150)), 8.5)
    arm = [(-62, 591), (-50, 566), (18, 517), (60, 470), (84, 452), (100, 452), (112, 470), (108, 489), (60, 499), (-20, 552), (-40, 580)]
    plates = up(shape(arm, 5)-disc((92, 466), 5)-disc((40, 500), 6), z+7, z+9.5)+up(shape(arm, 5)-disc((92, 466), 5)-disc((40, 500), 6), z-9.5, z-7)
    sector = up(shape([(70, 452), (128, 452), (128, 474), (112, 491), (88, 493), (72, 476)], 3)-disc((92, 466), 5), z-2.5, z+2.5)
    teeth = up(joined(bar((92+22*np.cos(w), 466+22*np.sin(w)), (92+27*np.cos(w), 466+27*np.sin(w)), 1.3) for w in np.radians(np.arange(40, 140, 9))), z-2.5, z+2.5)
    foot = rbox((66, 449.6, z-13.4), (132, 453, z+15), 2, 1)+rbox((70, 450, z-13.4), (128, 474, z-11), 2, 2)+rbox((70, 450, z+12), (128, 474, z+14.5), 2, 2)
    pivot = cylinder([92, 466, z-17], [92, 466, z+15.4], 4.8)+nut([92, 466, z+14.5], [92, 466, z+20], 13)
    # Mânerul: secțiune ovală, ușor îngroșat la mijloc, capăt rotunjit.
    rings = []
    for t, h, w in ((9, 11, 10), (10.5, 13.5, 12), (16, 15, 13), (50, 16.5, 14), (90, 16.5, 14), (118, 15.5, 13.5), (128, 15.2, 13.2)):
        a = np.radians(np.arange(0, 360, 12))
        c = np.c_[h*np.sign(np.cos(a))*np.abs(np.cos(a))**.85, w*np.sign(np.sin(a))*np.abs(np.sin(a))**.85]
        rings.append([[*pt(t, e), z+w_] for e, w_ in c])
    handle = loft(rings)
    handle = handle if handle.volume() > 0 else loft([r[::-1] for r in rings])
    handle -= cylinder(at_(pt(0)), at_(pt(12)), 7.4)
    button = cylinder(at_(pt(-1)), at_(pt(14)), 6.6)+cylinder(at_(pt(-2.4)), at_(pt(-.9)), 5.4, 6.6)
    # Capacul lung de plastic de sub mâner, cu gură în față.
    cov = [(-49, 592), (-42, 562), (8, 523), (30, 489), (98, 489), (112, 495), (104, 502), (70, 512), (0, 556)]
    cover = up(shape(cov, 6), z-12.6, z+12.6)-up(shape(cov, 6).offset(-2), z-10.6, z+10.6)-cylinder(at_(pt(100)), at_(pt(150)), 9.2)-rbox((26, 480, z-10), (104, 491.4, z+10), 1, 1)
    switch = rbox((112, 456, z+20.5), (128, 470, z+34), 2, 1)+cylinder([110, 463, z+27], [113, 463, z+27], 3)
    tab = rbox((108, 469, z+22), (132, 471, z+31), .8, 1)
    return {660: {BLACKST: [rod_, plates], 18: [sector, teeth, foot], 182: [pivot]}, 661: {30: [handle], 32: [button]}, 662: {30: [cover]}, 664: {41: [switch], 21: [tab]}}


def liner():
    """Ornamentul lung al fantei, cu cleme pe laturi (EPC 68/300:137)."""
    rim = oblong(-89, 127, 21.5, 59.5, 7)-oblong(-84, 122, 26.5, 54.5, 4)
    s = up(rim, 0, 1.8)+up(oblong(-85.6, 123.6, 24.6, 56.4, 5)-oblong(-83.6, 121.6, 26.6, 54.4, 4), -22, .5)
    s += union(rbox((x-6, k, -30), (x+6, k+1.6, -20), .4, 1) for x in (-60, -5, 50, 100) for k in (24.4, 55))
    s = s.refine_to_length(20).transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]])
    s = s.warp_batch(lambda v: np.c_[v[:, 0], v[:, 1]+RIM(v[:, 0])+.2, v[:, 2]])
    return s


def squeeze(atlas, text):
    """Tunelul, izolația, mocheta și căptușelile laterale coboară și se strâng sub consolă."""
    tri = np.vstack([(lambda q: q[0][q[2]])(atlas.data_of(p)) for p in atlas.parts(1191)])
    xs, ys = np.arange(-950, 341, 15.), np.arange(200, 534, 6.)
    old = np.zeros((len(xs), len(ys)))
    peak = np.zeros(len(xs))
    for i, x in enumerate(xs+.13):
        s = tri[:, :, 0]-x
        h = (s.min(1) < 0) & (s.max(1) >= 0)
        cut = []
        for a, e in zip(tri[h], s[h]):
            r = [a[j]+(a[(j+1) % 3]-a[j])*e[j]/(e[j]-e[(j+1) % 3]) for j in range(3) if (e[j] < 0) != (e[(j+1) % 3] < 0)]
            if len(r) == 2:
                cut.append(r)
        cut = np.array(cut)
        peak[i] = cut[:, :, 1].max()
        for j, y in enumerate(ys):
            a, b = cut[:, 0], cut[:, 1]
            k = (np.minimum(a[:, 1], b[:, 1]) <= y) & (np.maximum(a[:, 1], b[:, 1]) >= y) & (np.abs(a[:, 1]-b[:, 1]) > 1e-6)
            if k.any():
                t = (y-a[k, 1])/(b[k, 1]-a[k, 1])
                old[i, j] = np.abs(a[k, 2]+(b[k, 2]-a[k, 2])*t).max()
    from scipy.interpolate import RegularGridInterpolator
    for i in range(len(xs)):                                     # deasupra tavanului lățimea rămâne cea de sub el
        last = np.nonzero(old[i])[0].max()
        old[i, last+1:] = old[i, last]
    width = RegularGridInterpolator((xs, ys), old, bounds_error=False, fill_value=None)
    height = lambda x: np.interp(x, xs, peak)

    def base(p, narrow=False, side=0.):
        x, y, z = p.T
        k = ease((y-338)/62)                                  # sub consolă tunelul rămâne lat: acolo se prind catarămile centurilor
        t0, t1 = height(x), np.minimum(ROOF(x), height(x))
        y1 = np.where(y > 330, 330+(y-330)*(t1-330)/(t0-330), y)
        y1 = np.where(y > t0, y-t0+t1, y1)
        w0 = np.maximum(width(np.c_[np.clip(x, -949, 339), np.clip(y-12, 200, 533)]), 20.)
        shoulder = np.clip(1-np.clip((y1-(t1-46))/58, 0, 1)**2.6, .03, 1)**.5
        w1 = WIDE(x)*shoulder+4
        w1 = w1 if narrow else np.minimum(w0, w1)
        ratio = 1+k*((np.minimum(np.abs(z), w1-9+.05*np.maximum(np.abs(z)-w1+9, 0))/np.maximum(np.abs(z), 1) if narrow else w1/w0)-1)
        on = ease((260-np.abs(z))/60) if narrow else ease((w0+60-np.abs(z))/40)
        on *= ease((x+960)/30)*ease((330-x)/30)
        sunk = 10*ease((y-400)/80) if narrow else 0.
        return np.c_[x, y+(y1-y)*on-sunk, z*(1+(ratio-1)*on)+np.sign(z)*side*ease((y-345)/70)*on*ease(np.abs(z)/40)]

    def under(layer, lift=0., narrow=False, side=0.):
        """`lift`: cât stă stratul deasupra tablei. Stratul urmează punctul de tablă de sub el."""
        def move(p):
            up_ = np.c_[0*p[:, 0], lift*ease((p[:, 1]-300)/110), 0*p[:, 0]]
            q = base(p-up_, narrow, side)+up_
            inside = (q[:, 0] > -790) & (q[:, 0] < 195)
            lim = HALF(q[:, 0])+4*np.clip((RIM(q[:, 0])-q[:, 1])/110, 0, 1)-3.6-layer
            cover = ease((q[:, 1]-HEM(q[:, 0])+22)/18)*inside
            a = np.abs(q[:, 2])
            soft_ = np.where((a > lim-5) & (a < lim+90), lim-5+5*(1-np.exp(-(a-lim+5)/5)), a)
            q[:, 2] = np.sign(q[:, 2])*(a+(soft_-a)*cover)
            return q
        return move
    def below(p):
        q = under(.3, 12., side=4.4)(p)
        inside = ease((q[:, 0]+800)/20)*ease((190-q[:, 0])/20)
        edge = HEM(q[:, 0])+34
        over = np.maximum(q[:, 1]-edge, 0)*inside
        lim = np.maximum(HALF(q[:, 0])-4, np.abs(q[:, 2]))                      # marginea stă lipită de peretele consolei
        q[:, 2] += np.sign(q[:, 2])*(lim-np.abs(q[:, 2]))*.94*ease((over+14)/26)*(q[:, 1] > edge-14)*inside
        q[:, 1] -= over*.94
        return q
    for i, layer, lift in ((1191, 7., 0.), (928, 10., -2.), (773, 4.5, 6.), (771, 2.4, 12.), (486, .3, 0.), (488, .3, 0.), (487, .3, 0.), (489, .3, 0.)):
        clear.warp(atlas, i, below if i in (486, 488) else under(layer, lift, i == 928, {773: 1.4, 771: 2.8}.get(i, 0.)), .6)
    for i in (487, 489):                                         # șuruburile de sus intră în fundul locașului scrumierei
        post.shifted(atlas, i, lambda v: v-np.c_[12.*(v[:, 1] > 450), np.zeros((len(v), 2))])
    text[1191] = 'Tavanul coborât cu 40–70 mm și îngustat sub consolă, după înălțimea plăcii de lemn din fotografii'
    text[773] = text[771] = 'Urmează tunelul coborât'
    text[928] = 'Urmează tunelul coborât'
    text[486] = text[488] = 'Urmează tunelul și intră sub marginea consolei'
    text[487] = text[489] = 'Urmează tunelul'
    return base


def update(atlas, both, text):
    """Rama, consola tunelului, comenzile, schimbătorul și frâna de mână."""
    keep = {i: atlas.parts(i) for i in (481,)}
    wood = [p for p in keep[481] if atlas.g['materials'][p['material']]['name'].startswith('Furnir')]
    first = keep[481].index(wood[0])
    group = keep[481][first:first+1]+keep[481][first+2:first+12]                      # placa, joystickul și manșonul
    flat = lambda v: np.c_[-479+(v[:, 0]+526)*.892, v[:, 1]-50.4, v[:, 2]*.843]

    def lever(v):
        x, y, z = v.T
        t = np.clip((y-454)/108, 0, 1)
        y1 = np.where(y < 562, 454+(y-454)*58/108, 512+(y-562)*.70)
        return np.c_[x+(-479+(x+526)*.892-x)*t, y1, z*(1-.157*t)]
    moved = []
    for p in group:
        name = atlas.g['materials'][p['material']]['name']
        v, n, f, c, uv = atlas.data_of(p)
        soft_ = name.startswith(('Burduf', 'Piele')) or v[:, 2].max()-v[:, 2].min() > 90 and name.startswith('Plastic negru')
        moved.append(atlas.primitive(p['material'], lever(v) if soft_ else flat(v), n, f, c, uv))
    trim, legs = slotted()
    put(atlas, 481, {GRAIN: [tunnel_console()], BLACKP: [trim, legs]}, moved)
    text[481] = 'Consola 201 683 13 25: tavă, locaș, fantă pentru frână, capăt pentru scrumiera spate și ornamentul cu fante 201 683 12 36'
    for i in (1043, 1044):
        carry(atlas, i, lever)
        text[i] = 'Coborât odată cu placa: vârful nucii la 643 mm, ca în fotografii'
    for i in (494, 497, 979):
        carry(atlas, i, flat)
        text[i] = 'Coborât odată cu placa de lemn'
    s, strip = frame()
    put(atlas, 480, {SKIN: [s], BLACKP: [strip]})
    text[480] = 'Rama 201 680 10 50: flancuri evazate cu grilă, locaș de radio cu margini teșite, picioare deschise'
    put(atlas, 492, {SKIN: grilles()})
    text[492] = 'Grile triunghiulare cu lamele, ca în planșa 68/300'
    plate, screws = carrier()
    put(atlas, 438, {48: [plate], 21: screws})
    text[438] = 'Suportul alb cu trei găuri, prins în spatele ramei'
    mk = tilted(758)
    tilt = np.degrees(np.arctan2(-mk[0, 1], mk[1, 1]))
    move, m = affine(.95, (-614., 703., 0.), mk[:, 3], tilt)
    for i in (439, 440, 441, 442, 443, 444, 445, 446, 499):
        carry(atlas, i, move, m)
        text[i] = 'Adus pe rama nouă: butoanele la 71 mm unul de altul'
    mr = tilted(692)
    move, m = affine(1., (-613., 637., 0.), mr[:, 3]-mr[:, 2]*15.5, np.degrees(np.arctan2(-mr[0, 1], mr[1, 1])))
    carry(atlas, 978, move, m)
    text[978] = 'Adus în locașul nou, imediat sub comenzi'
    parts = ashtray()
    put(atlas, 495, {SKIN: parts['lid'], BLACKP: parts['dark']})
    put(atlas, 496, {21: parts['steel'], 219: parts['ring'], 30: parts['knob']})
    text[495] = 'Refăcută după scrumiera 36532: capac bombat cu locaș pentru degete, sub radio, peste picioarele ramei'
    text[496] = 'Mutată în scrumiera nouă'
    lid, inner = rear_ashtray()
    put(atlas, 485, {GRAIN: lid, BLACKP: inner})
    text[485] = 'Capac bombat cu șanț, în gura oblică din capătul consolei'
    put(atlas, 483, {CARPET: [lining([(-700, 109), (-612, 91), (-502, 75), (-502, -75), (-612, -91), (-700, -109)], FLOOR, 8)]})
    put(atlas, 484, {CARPET: [lining([(-258, -66), (129, -65), (129, 0), (-80, 1), (-80, -32), (-258, -32)], deep, 8)]})
    text[483], text[484] = 'Pe forma tăvii din față', 'În L, pe forma tăvii lungi, ca în planșa 68/300'
    put(atlas, 482, {BLACKP: [liner()]})
    text[482] = 'Ornamentul fantei frânei, cu opt cleme'
    for i, groups in handbrake().items():
        put(atlas, i, groups)
    text.update({660: 'Manetă nouă în fanta din stânga consolei, cu sector dințat și consolă', 661: 'Mâner oval cu buton', 662: 'Capac de plastic în formă de pană, ca în planșa 42/130', 664: 'Mutat lângă sectorul frânei'})
    squeeze(atlas, text)
