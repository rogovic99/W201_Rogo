"""Conductele de aer 448–455 și pâlnia duzelor centrale, după 30611, 25139, 33584, 33580, 25136 și 33581.

Traseul respectă locul liber din model: tubul 1176, coloana de direcție, cutia torpedoului și tunelul.
Milimetri, axe glTF. Cotele sunt estimate din proporțiile fotografiilor.
"""
import numpy as np
from ducting import *
from heater import CHUTE, MOUTH, PORT, PORT_SIZE

KNEE = np.array([[170., 495.], [250., 360.], [310., 205.]])     # mocheta tunelului, Z și Y
SLOPE = [np.hypot(*(b-a)) for a, b in zip(KNEE, KNEE[1:])]


def tunnel(s, off):
    """Punct (Y, Z) la distanța s de creasta tunelului, ridicat cu off pe normală; și normala."""
    t = [(b-a)/np.hypot(*(b-a)) for a, b in zip(KNEE, KNEE[1:])]
    k = np.clip((s-SLOPE[0])/60+.5, 0, 1)
    d = t[0]*(1-k)+t[1]*k
    d /= np.hypot(*d)
    n = np.array([-d[1], d[0]])
    p = KNEE[0]+t[0]*s if s < SLOPE[0] else KNEE[1]+t[1]*(s-SLOPE[0])
    q = p+n*off
    return (q[1], q[0]), (n[1], n[0])


def funnel():
    """Legătura dintre gura carcasei și duzele centrale 493."""
    y = (MOUTH[1]+MOUTH[2])/2
    a = duct([((-795, y, 0), (0, 0, 1), 266, 47, 21), ((-778, y, 0), (0, 0, 1), 266, 47, 21), ((-735, 811, 0), (0, 0, 1), 274, 50, 23),
              ((-700, 808, 0), (0, 0, 1), 304, 62, 10), ((-669, 808, 0), (0, 0, 1), 308, 62, 8)], 4, 2)
    lip = along_x(rect(-157, 157, 776, 840, 10)-rect(-152, 152, 779, 837, 7), -678, -674)
    return {DUCT: [a+lip]}


def fan(s):
    """Evantai plat de la gura carcasei până sub duza de dezaburire."""
    def shape(d):
        low = [(x, 841-d, s*z) for x in (-942+d, -875-d) for z in (111+d, 252-d)]
        mid = [(x, 847, s*z) for x in (-942+d, -878-d) for z in (100+d, 268-d)]
        top = [(x, 861+d, s*z) for x in (-934+d, -911-d) for z in (22+d, 560-d)]
        base = [(x, 853+d, s*z) for x in (-934+d, -911-d) for z in (40+d, 520-d)]
        return hull(low+mid)+hull(mid+base+top)
    ribs = union([hull([(x, y, s*(z+q)) for x, y in ((-912, 854), (-909.6, 854), (-912, 860), (-909.6, 860)) for q in (-1, 1)]) for z in np.arange(80, 520, 55)])
    vanes = union([hull([(x, y, s*(z+q)) for x, y, z in ((-930, 860.5, b), (-915, 860.5, b), (-930, 850, a), (-915, 850, a)) for q in (-.7, .7)]) for a, b in ((150, 130), (185, 220), (215, 330), (240, 440))])
    return shape(0)-shape(1.6)+(vanes ^ shape(.8))+ribs


def mouth(s, grow=6):
    """Gura lată cu guler peste ieșirea laterală a carcasei."""
    w, h = PORT_SIZE
    z = s*193.5
    a = collar((*PORT, z), (0, 0, s), (1, 0, 0), w+7, h+7, 9, 11, 2.4, 0)
    lip = collar((*PORT, z), (0, 0, s), (1, 0, 0), w+7, h+7, 9, 2.4, 6, 0)
    tabs = [box(*np.sort([(PORT[0]+q*(w/2+6), PORT[1]+e-5, z+s*2), (PORT[0]+q*(w/2+8), PORT[1]+e+5, z+s*9)], axis=0)) for q in (-1, 1) for e in (-18, 18)]
    return [a+lip, *tabs]


def left():
    """449: burduf lângă carcasă, cot și canal dreptunghiular până la duza laterală."""
    x, y = PORT
    w, h = PORT_SIZE
    up = (0, 1, 0)
    bellows = duct([((x, y, 203), (0, 1, 0), h+4, w+4, 9), ((x, y, 218), (0, 1, 0), h+3, w+4, 9), ((x+1, y+1, 234), (0, 1, 0), h+2, w+4, 9)], 6, 1.8, (.12, .96, 7, 2.6))
    body = duct([((x+1, y+1, 233), (0, 1, 0), h+3, w+5, 9), ((x+2, y+3, 242), (0, 1, 0), h+3, w+5, 10), ((x+6, y+20, 264), (0, .85, -.5), 68, 44, 11), ((x+17, y+58, 283), (.1, .5, -.8), 63, 48, 11),
                 ((-894, 784, 299), (.3, .5, -.8), 58, 50, 11),
                 ((-874, 802, 326), (.3, .9, -.4), 54, 51, 11), ((-861, 806, 378), up, 52, 52, 11), ((-861, 806, 450), up, 52, 52, 11),
                 ((-857, 808, 516), up, 52, 52, 11), ((-834, 817, 562), up, 50, 54, 11), ((-790, 819, 594), up, 52, 60, 11),
                 ((-742, 812, 628), up, 58, 76, 10), ((-700, 808, 642), up, 62, 91, 9), ((-672, 808, 642), up, 62, 91, 9)], 5, 2)
    lip = along_x(rect(642-49, 642+49, 773.5, 842.5, 10)-rect(642-44.5, 642+44.5, 778, 838, 8), -684, -679)
    return {DUCT: [bellows, body, lip, *mouth(1)]}


HOSE_A, HOSE_B = (-868, 804, -330), (-756, 817, -600)


def right():
    """450: cot neted cu două inele la gură, care trece de la oval la rotund."""
    x, y = PORT
    w, h = PORT_SIZE
    body = duct([((x, y, -203), (0, 1, 0), h+4, w+4, 9), ((x, y+1, -222), (0, 1, 0), h+6, w+6, 12), ((x+4, y+18, -250), (0, .85, .5), 76, 50, 22),
                 ((x+16, y+56, -268), (.1, .5, .8), 72, 58, 27), ((-896, 784, -284), (.4, .4, .8), 64, 60, 29), ((-880, 802, -308), (1, .3, .3), 61, 60, 29.9), (HOSE_A, (1, 0, 0), 60, 60, 29.9)], 5, 2, corner=8)
    rings = [collar((x, y, -205-k*5), (0, 0, -1), (1, 0, 0), w+4, h+4, 9, 2.2, 3.4, 0) for k in range(3)]
    return {DUCT: [body, *rings, *mouth(-1)]}


def hose():
    """451: furtun gofrat subțire, negru, cu 48 de inele."""
    path = [((-869, 803, -322), (1, 0, 0), 59, 59, 29.4), ((-863, 806, -380), (1, 0, 0), 59, 59, 29.4), ((-861, 806, -440), (1, 0, .1), 59, 59, 29.4), ((-850, 809, -500), (1, 0, .3), 59, 59, 29.4),
            ((-814, 819, -556), (.8, 0, .6), 57, 57, 28.4), (HOSE_B, (.4, 0, .9), 58, 58, 28.9)]
    return {DUCT: [duct(path, 6, 1.2, (.02, .98, 48, 1.8), 4)]}


def adapter():
    """452: trecere de la rotund la gura dreptunghiulară a duzei din dreapta."""
    a, b = np.array(HOSE_B, float), np.array([-700., 808, -642])
    d = (b-a)*[1, 0, 1]
    body = duct([(a-d*.12, (.5, 0, .86), 60, 60, 29.9), (a+d*.18, (.4, 0, .9), 62, 60, 27), (a+(b-a)*.62, (.15, 0, 1), 78, 61, 15), (b, (0, 0, 1), 90, 62, 9), ((-672, 808, -642), (0, 0, 1), 91, 62, 9)], 5, 2, corner=8)
    lip = along_x(rect(-642-49, -642+49, 773.5, 842.5, 10)-rect(-642-44.5, -642+44.5, 778, 838, 8), -684, -679)
    beads_ = [along_x(rect(-642-47.4, -642+47.4, 775, 841, 10)-rect(-642-44.5, -642+44.5, 778, 838, 8), x, x+2) for x in (-690, -695)]
    tabs = [box((-690, 840.5, -660), (-676, 843, -644)), box((-690, 773, -660), (-676, 775.5, -644))]
    return {DUCT: [union([body, lip, *beads_, *tabs])]}


# --- conductele podelei ----------------------------------------------------------------------------------
ROWS = ((-896, 38, 36, 70), (-850, 72, 30, 80), (-796, 98, 26, 90), (-745, 118, 23, 98), (-700, 143, 20, 104), (-664, 182, 16, 104), (-636, 232, 13, 110), (-614, 284, 12, 114), (-601, 334, 11, 116))      # X, distanța de la creastă, grosime, lățime


def drop():
    """Bucata de pe tunel, din stânga: gură cu pâslă sus, canal care se lățește și se subțiază, tăietură oblică jos."""
    st = [((-911, 561, 144), (1, 0, 0), 66, 58, 8), ((-910, 540, 158), (1, 0, 0), 66, 50, 8)]
    for x, s, th, w in ROWS:
        (y, z), _ = tunnel(s, th/2+(9 if x < -880 else 2.5))
        st.append(((x, y, z), (1, 0, 0), w, th, min(8, th/2.6)))
    # Lățimea stă în planul tunelului, perpendicular pe traseu.
    c = np.array([q[0] for q in st], float)
    d = np.gradient(c, axis=0)
    for k in range(2, len(st)):
        n = tunnel(ROWS[k-2][1], 0)[1]
        u = np.cross(d[k], [0, *n])
        u *= np.sign(u[0])
        st[k] = (st[k][0], u, *st[k][2:])
    body = duct(st, 5, 2)
    body = body.trim_by_plane([0, 1, 0], 213)
    solid = duct(st, 5, solid=True)
    # Nervura lungă și scobitura cu șurub din fotografie.
    def on(x, s, th):
        (y, z), n = tunnel(s, th+3.2)
        return np.array([x, y, z]), np.array([0, *n])
    cuts = []
    p, n = on(-706, 142, 20)
    q, m = on(-644, 220, 16)
    cuts.append(hull([a+e*2.4+f*3 for a, f in ((p, n), (q, m)) for e in np.eye(3) for f in (f, -f*.4)]))
    p, n = on(-790, 101, 26)
    cuts.append(cylinder(p-n*9, p+n*6, 9, 12, 28))
    body -= union(cuts)
    cup = cylinder(p-n*10.5, p-n*8.5, 10, n=28)
    head = cylinder(p-n*8.6, p-n*6, 5, 4, 20)
    ear = box((-956, 530, 150), (-944, 532, 170))
    felt = hull([(x, y, z) for x in (-946.5, -875.5) for y in (557, 565) for z in (112.5, 175.5)])-hull([(x, y, z) for x in (-943, -879) for y in (550, 570) for z in (116, 172)])
    return {DUCT: [body, cup, ear], 104: [felt], STEEL: [head]}, solid


def arc(x0, x1, z0, z1, n=9):
    """Marginea exterioară a cotului: sfert de elipsă dinspre gură spre porțiunea dreaptă."""
    t = np.linspace(0, np.pi/2, n)[::-1]
    return [(x1-(x1-x0)*np.cos(q), z0+(z1-z0)*np.sin(q), 0) for q in t]


PLAN = {
    1: [(-662, 316, 3), (-520, 316, 3), (-516, 350, 60), (-484, 392, 50), (-430, 402, 40), (-380, 404, 3), (-205, 410, 4), (-205, 512, 4), (-400, 517, 0), *arc(-662, -440, 322, 517)],
    -1: [(-662, 316, 3), (-505, 316, 4), (-505, 336, 5), (-409, 352, 10), (-406, 408, 8), (-205, 404, 4), (-205, 512, 4), (-404, 520, 6), *arc(-662, -440, 322, 520)],
}
GROOVES = {
    1: [((-600, 345), (-580, 392)), ((-556, 345), (-552, 368)), ((-560, 440), (-505, 474)), ((-528, 398), (-494, 426)), ((-452, 446), (-414, 447)), ((-452, 480), (-414, 481)), ((-330, 462), (-240, 464))],
    -1: [((-600, 352), (-560, 412)), ((-540, 354), (-512, 396)), ((-350, 464), (-225, 460))],
}
LOW_Y, TURN_Y, RUN_Y = 197.4, 209.6, 206.4      # sub mochetă; canalul real are circa 20 mm


def lay(cs, y0, y1, s):
    """Extrudează un contur X, Z pe verticală."""
    m = cs.extrude(y1-y0).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])
    return m if s > 0 else flip(m)


def floor(s):
    contour = poly(PLAN[s], 4)
    split = -400
    halves = lambda cs, a, b: cs ^ CrossSection.square([b-a, 600]).translate([a, 100])
    def shape(d, y0, dy):
        c = contour.offset(-d)
        return lay(halves(c, -700, split), y0, TURN_Y-dy, s)+lay(halves(c, split-4, -205-d if d == 0 else -200), y0, RUN_Y-dy, s)
    soft_ = shape(0, LOW_Y+1.2, 1.2)+shape(1.6, LOW_Y, 0)
    # Capătul din spate iese prin mochetă, sub scaun, și rămâne deschis.
    z = (461, 458)[s < 0]
    w = (102, 106)[s < 0]
    tail = [((-206, 201.9, s*z), (0, 0, 1), w, 9, 3), ((-170, 205, s*z), (0, 0, 1), w, 12, 3.5), ((-120, 215.5, s*z), (0, 0, 1), w, 16, 4), ((-70, 217, s*z), (0, 0, 1), w, 18, 4), ((-40, 217, s*z), (0, 0, 1), w, 18, 4)]
    body = soft_-shape(1.8, LOW_Y+1.6, 1.6)+duct(tail, 5, 1.6)
    # Gulerul ridicat care primește conducta de pe tunel.
    m = hull([(x, y, s*q) for x in (-663, -519 if s > 0 else -506) for y, q in ((LOW_Y, 314), (LOW_Y, 336), (222, 312), (222, 334))])
    k = hull([(x, y, s*q) for x in (-661, -521 if s > 0 else -508) for y, q in ((LOW_Y+1.6, 316), (LOW_Y+1.6, 339), (226, 313.6), (226, 332))])
    body = body-k+(m-k)
    grooves = []
    for a, b in GROOVES[s]:
        top = TURN_Y if a[0] < split else RUN_Y
        c = CrossSection.batch_hull([CrossSection.circle(5, 16).translate(a), CrossSection.circle(5, 16).translate(b)])
        body -= lay(c, top-2.6, top+2, s)
        grooves.append(lay(c.offset(1), top-3.8, top-2.4, s))
    ear = CrossSection.batch_hull([CrossSection.circle(r, 20).translate(p) for p, r in (((-600, 452), 16), ((-560, 480), 16), ((-638, 512), 7))])-CrossSection.circle(3, 16).translate((-638, 512))
    boss = [cylinder((-398, 205, s*(505, 508)[s < 0]), (-398, 209.6, s*(505, 508)[s < 0]), 8, 7, 24)]
    return [union([body, *grooves, lay(ear-contour.offset(-2), 198, 199.6, s), *boss])]


def screws():
    out = []
    for s in (1, -1):
        out.append(cylinder((-638, 197, s*512), (-638, 201.6, s*512), 5, 4, 20))
        out.append(cylinder((-398, 209, s*(505, 508)[s < 0]), (-398, 210.8, s*(505, 508)[s < 0]), 5, 4, 20))
        # Șurubul urechii de sus, pe suportul tunelului.
        out.append(cylinder((-950, 531, s*160), (-950, 535, s*160), 5, 4, 20))
    return {STEEL: out}


def footprint(s, grow):
    """Conturul în X, Z al canalului de sub mochetă, pentru ridicarea ei."""
    c = poly(PLAN[s], 4)+CrossSection.square([200, (102, 106)[s < 0]]).translate([-210, (410, 405)[s < 0]])
    return c.offset(grow)


def update(atlas):
    keep = [p for p in atlas.parts(493)]
    put(atlas, 493, funnel(), keep)
    put(atlas, 448, {DUCT: [fan(1), fan(-1)]})
    put(atlas, 449, left())
    put(atlas, 450, right())
    put(atlas, 451, hose())
    put(atlas, 452, adapter())
    d, _ = drop()
    put(atlas, 453, {DUCT: d[DUCT]+floor(1), 104: d[104], STEEL: d[STEEL]})
    put(atlas, 454, {DUCT: [flip(q) for q in d[DUCT]]+floor(-1), 104: [flip(q) for q in d[104]], STEEL: [flip(q) for q in d[STEEL]]})
    put(atlas, 455, screws())
    return {
        448: 'Două evantaie plate, de la gurile carcasei până sub duzele parbrizului', 449: 'Gură lată cu guler, burduf cu opt pliuri, cot și canal dreptunghiular până la duză',
        450: 'Cot neted cu trei inele la gură, de la oval la rotund', 451: 'Furtun negru gofrat, cu 48 de inele', 452: 'Trecere de la rotund la dreptunghi, cu buză și clichete',
        453: 'Canal pe tunel cu gură de pâslă și canal plat sub mochetă, cu cot, nervuri și ureche', 454: 'Canal pe tunel cu gură de pâslă și canal plat în trepte, forma de dreapta',
        455: 'Șuruburi la urechile și bosajele canalelor', 493: 'Pâlnia dintre carcasă și duzele centrale',
    }
