"""Evacuarea de la cutia de viteze în spate și scuturile ei termice. EPC 49/285 și 49/300.

Fotografiile evo_2, 3, 4, 6 și 7 dau traseul: catalizatorul stă în tunel, toba din mijloc chiar în fața punții, pe dreapta,
iar țeava trece pe sub semiaxa dreaptă și traversează spre toba din spate. În V8 toba din mijloc era cu aproape 900 mm prea în față.
Catalizatorul de oxidare al dieselului și țeava simplă vin din planșa 49/285; la Evolution sunt două țevi și catalizator de benzină.
"""
from kit import *

R1, R2 = 24., 27.5
Y0 = 160.                                                  # planul de îmbinare al tobei din mijloc
JOINT = A(1076, 180, -172)
SIL = [(584, -142), (683, -60), (891, -60), (957, -124), (957, -231), (890, -309), (841, -315), (682, -316), (584, -274)]
BACK = (1560., 1885.)
CENTER, SIZE = (297., 318.), (196., 130.)
RING = [(1640., 432.), (1830., 432.)]
SHELF = 376.


def tube(points, r, wall=1.6, radius=70, n=36, step=7):
    path = curve(points, step, radius)
    t0, t1 = path[1]-path[0], path[-1]-path[-2]
    inner = np.vstack([path[0]-t0, path, path[-1]+t1])
    return sweep(path, circle(r, n)), sweep(inner, circle(r-wall, n))


def oval_x(x, z, y, w, h, r):
    p = rounded(w, h, r, 10)
    return np.c_[np.full(len(p), x), y+p[:, 1], z+p[:, 0]]


def bore(o, i):
    return o-i


def cat():
    """Partea din spate a țevii 1230: cotul în S spre tunel, conul, catalizatorul de oxidare și flanșa."""
    pipe_ = bore(*tube([(-616, 140.1, -204.8), (-545, 142, -203), (-468, 150, -158), (-405, 162, -62), (-350, 172, -10), (-262, 180, 0)], R1))
    y = 182.
    st = [(-290, 52, 52, 25.9), (-268, 60, 56, 27.9), (-232, 132, 82, 40.9), (-226, 142, 86, 42.9), (-222, 158, 92, 45.9), (-212, 164, 95, 47.4)]
    for x in (-150, -70, 10):                                # brâurile presate
        st += [(x-8, 164, 95, 47.4), (x-4, 160, 91, 45.4), (x+4, 160, 91, 45.4), (x+8, 164, 95, 47.4)]
    st += [(22, 164, 95, 47.4), (30, 150, 90, 44.9), (62, 62, 56, 27.9), (80, 51, 51, 25.4)]
    body = loft([oval_x(x, 0, y, w, h, r) for x, w, h, r in st])
    seam = loft([oval_x(x, 0, y, w, h, r) for x, w, h, r in ((-228, 140, 88, 43.9), (-227, 156, 98, 48.9), (-223, 156, 98, 48.9), (-222, 140, 88, 43.9))])
    edge = rbox([-218, y-1.6, -86], [24, y+1.6, 86], .8, 0)
    out = bore(*tube([(74, y, 0), (100, y, 0), (131, y, 0)], R1))
    fl = flange(127, 6)
    return {RUSTPIPE: [pipe_, out, fl], 160: [body-cylinder([-300, y, 0], [100, y, 0], R1-1.6, n=32), seam, edge]}


def flange(x, t):
    c = CrossSection.batch_hull([disc((42, 0), 12), disc((-42, 0), 12), disc((0, 0), 31, 48)])-disc((0, 0), R1-1.4, 40)-disc((42, 0), 5.2)-disc((-42, 0), 5.2)
    return c.extrude(t).transform([[0, 0, 1, x], [np.sin(.5), np.cos(.5), 0, 182], [np.cos(.5), -np.sin(.5), 0, 0]])


def flange_bolts():
    e = A(0, np.sin(.5), np.cos(.5))*42
    c = A(136, 182, 0)
    s = []
    for k in (-1, 1):
        q = c+e*k
        s += [bolt(q-[9, 0, 0], [-1, 0, 0], 13, 7, 34, 4, 9), nut(q+[4.4, 0, 0], q+[11.4, 0, 0], 13)]
    seal = turned([(-3, 25), (-3, 31), (1, 32), (1, 25)], c, [1, 0, 0], 48)-cylinder(c-[9, 0, 0], c+[9, 0, 0], 24.4, n=40)
    return {STEEL: s, 175: [seal]}


def silencer():
    """1146: țeava cu flanșă și toba din mijloc: două cochilii presate, îmbinate pe o bordură de 8 mm."""
    fl = flange(136.5, 6)
    outer, inner = tube([(137, 182, 0), (300, 180, -2), (438, 176, -6), (520, 172, -28), (580, 166, -78), (646, 160, -118)], R1, radius=90)
    base = curve([(*p, 0) for p in SIL+[SIL[0]]], 4, 34)[:-1, :2]
    rim = area(base)
    # conturul este convex, deci fiecare cochilie este învelișul inelelor ei retrase
    inset = lambda o: rim.offset(-o, JoinType.Round, 2, 48).to_polygons()[0]
    dome = lambda k, g=0: [(8+g, 0), (8.6+g, 14), *[(8.6+g+34*(1-np.cos(q)), 14-g+44*np.sin(q)) for q in np.linspace(.15, np.pi/2, 11)], (70, 59.4-g), (74, 59.8-g)]
    shell = lambda k, g=0: hull(np.vstack([np.c_[c[:, 0], np.full(len(c), Y0+k*h), c[:, 1]] for o, h in dome(k, g) for c in [inset(o)]]))
    up_, low = [shell(1)], [shell(-1)]
    for k, out in ((1, up_), (-1, low)):
        for x in (714, 832):                                # brâurile transversale
            t = np.linspace(.13, .13+2*np.pi, 28, endpoint=False)
            out.append(hull(np.vstack([np.c_[x+w*np.cos(t), np.full(28, Y0+k*h), -188+82*np.sign(np.sin(t))+w*np.sin(t)] for w, h in ((9, 54), (8.4, 59.8), (5.6, 61.8), (2.4, 62.4))])))
    seam = rim.extrude(3.2)
    up_.append(level(seam.translate([0, 0, Y0-1.6])))
    cavity = union([shell(1, 2), shell(-1, 2)])
    star = A(772, Y0-59.2, -205)                             # steaua ambutisată pe cochilia de jos
    ring = cylinder(star, star-[0, 1.8, 0], 15, n=40)-cylinder(star+[0, 1, 0], star-[0, 3, 0], 13, n=40)
    rays = [hull([star+A(np.cos(q), 0, np.sin(q))*13.4+A(0, y, 0) for y in (0, -1.6)]+[star+A(np.cos(q+1.57), 0, np.sin(q+1.57))*w+A(0, y, 0) for y in (0, -1.6) for w in (-2, 2)]) for q in (np.pi, np.pi/3, -np.pi/3)]
    mouth = cylinder([628, 161, -106], [656, 160, -126], 28, n=36)
    s = (outer-inner)+fl
    return {MUFFLER: [union(up_+low)-cavity-inner, ring, *rays], RUSTPIPE: [s+(mouth-inner)]}


def stub():
    """1236: ștuțul de ieșire, până la clemă."""
    o, i = tube([(946, 164, -177), (985, 168, -176), (1084, 180, -172)], 25.4)
    collar = turned([(0, 27), (4, 33), (12, 33), (16, 27)], [950, 164.5, -177], [1, 0, 0], 40)
    return {RUSTPIPE: [o-i, collar-i]}


def tail():
    """1141: țeava lungă peste punte și toba din spate, cu capăt simplu."""
    way = [(1056, 179, -173), (1168, 186, -172), (1296, 182, -134), (1384, 172, -72), (1436, 170, 30), (1470, 180, 200), (1500, 236, 292), (1556, 286, 318), (1586, 290, 318)]
    o, i = tube(way, R2, 1.8, 80)
    a, b = BACK
    ring = lambda x, g: oval_x(x, CENTER[1], CENTER[0], SIZE[0]+2*g, SIZE[1]+2*g, 60+g)
    rings = [ring(x, g) for x, g in ((a+8, -9), (a+1, -4), (a, 3), (a+7, 3), (a+8, 0), (a+90, 0), (a+95, 1.6), (a+103, 1.6), (a+108, 0), (b-108, 0), (b-103, 1.6), (b-95, 1.6), (b-90, 0), (b-8, 0), (b-7, 3), (b, 3), (b-1, -4), (b-8, -9))]
    body = loft(rings)
    seam = rbox([a+9, CENTER[0]+SIZE[1]/2-1, 330], [b-9, CENTER[0]+SIZE[1]/2+2, 342], .8, 0)
    end, hole = tube([(b-14, 284, 366), (b+48, 270, 384), (1992, 267, 388), (2040, 243, 390)], 21, 1.8, 60)
    end -= box((2046, 150, 300), (2200, 350, 480))
    end += turned([(0, 23), (3, 27), (9, 26), (14, 22)], [b-3, 283, 366.4], [1, 0, 0], 36)-hole
    hooks = []
    for x, z in RING:
        path = smooth_path([(x+26, 300, CENTER[1]+SIZE[0]/2-4), (x+26, 300, z), (x+26, 323, z), (x-12, 323, z)], 4, 8)
        hooks.append(sweep(path, circle(4.2, 20), up=(.2, 1, 0)))
    front = turned([(-4, 29), (0, 34), (8, 34)], [a-6, 288, 318], [1, 0, 0], 40)-i
    return {RUSTPIPE: [o-i, end-hole, front], MUFFLER: [body-cylinder([a-20, 290, 318], [a+20, 290, 318], R2-1.8, n=32)-hole, seam, *hooks]}


def clamp():
    c = JOINT-[4, 0, 0]
    ring = cylinder(c-[11, 0, 0], c+[11, 0, 0], 32, n=48)-cylinder(c-[15, 0, 0], c+[15, 0, 0], 27.8, n=48)
    ears = rbox([c[0]-11, c[1]+26, c[2]-10], [c[0]+11, c[1]+54, c[2]-5], 1.5, 2)+rbox([c[0]-11, c[1]+26, c[2]+5], [c[0]+11, c[1]+54, c[2]+10], 1.5, 2)
    slot = box((c[0]-14, c[1]+10, c[2]-5), (c[0]+14, c[1]+60, c[2]+5))
    turnm = lambda s: s.translate((-c).tolist()).rotate([-62, 0, 0]).translate(c.tolist())
    q = c+[0, 42, 0]
    screw_ = cylinder(q-[0, 0, 24], q+[0, 0, 20], 4, n=18)+cylinder(q-[0, 0, 17], q-[0, 0, 10.4], 7.5, n=6)+cylinder(q+[0, 0, 10.4], q+[0, 0, 17], 7.5, n=6)
    return {18: [turnm((ring-slot)+ears), turnm(screw_)]}


def hanger():
    """1147: consola de pe spatele tobei și tamponul rotund de cauciuc, atârnat de traversa cadrului (evo_4 și evo_6)."""
    c = A(1050, 205, -240)
    pad = turned([(-13, 9), (-13, 25), (-10, 29), (10, 29), (13, 25), (13, 9)], c, [1, 0, 0], 48)-cylinder(c-[20, 0, 0], c+[20, 0, 0], 6, n=20)
    arm = joined([shape([(930, 158), (956, 158), (1026, 196), (1026, 214), (1000, 214), (930, 176)], 5)])
    plate = arm.extrude(3).transform([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -262]])
    face = rbox([1032, 180, -264], [1035, 232, -216], 1, 0)
    web = rbox([1022, 192, -263], [1035, 216, -259], 1, 0)
    up_ = rbox([1064, 190, -262], [1067, 330, -218], 1, 0)+rbox([1003, 327, -262], [1067, 330, -218], 1, 1)+rbox([1003, 327, -262], [1006, 404, -218], 1, 0)
    pin_ = cylinder(c-[24, 0, 0], c+[24, 0, 0], 5, n=20)+nut(c+[17, 0, 0], c+[25, 0, 0], 13)+nut(c-[25, 0, 0], c-[18, 0, 0], 13)
    return {RUBBER: [pad], BLK: [plate, face, web, up_-cylinder(c, c+[40, 0, 0], 5.2, n=16)], STEEL: [pin_]}



def shields():
    # 1048: jgheab adânc în tunel, deasupra catalizatorului
    c = area(np.array([(-287, -112), (-262, -113), (-150, -131), (-60, -136), (60, -131), (214, -112), (214, 112), (60, 131), (-60, 136), (-150, 131), (-262, 113), (-287, 112)]))
    half = lambda u: np.interp(u, [-290, -150, -60, 60, 215], [104, 118, 122, 118, 104])
    def tun(u, v):
        w = half(u)
        h = 66*np.sqrt(np.clip(1-(np.abs(v)/w)**2.6, 0, 1))
        rib = sum(np.exp(-((u-x)/7)**2) for x in (-190, -100, -10, 80, 160))*3.5*ease(0, 20, h)
        return 187+h+rib
    front = level(sheet(c, tun, 1., 4.2)).simplify(.1)-rbox([6, 200, 70], [44, 270, 101], 6, 2)      # trecerea cablului frânei de mână
    # 1047: scutul în S de sub podeaua din dreapta; colțul din spate se oprește lângă țeava care urcă în tunel
    out = [(-1062, -339), (-960, -346), (-800, -348), (-690, -345), (-595, -334), (-510, -303), (-449, -265), (-406, -205), (-380, -160)]
    inn = [(-396, -146), (-430, -152), (-462, -146), (-500, -132), (-535, -138), (-555, -163), (-700, -166), (-900, -173), (-1062, -179)]
    q = area(np.vstack([curve([(*p, 0) for p in out], 6, 90)[:, :2], curve([(*p, 0) for p in inn], 6, 60)[:, :2]]))
    f = Field(q, 2, 20)
    s = level(sheet(q, lambda u, v: 176.5+13*ease(-801, -560, u)-9.5+5.5*ease(8, 36, f(u, v))-8*ease(-800, -900, u)+14*ease(-945, -1060, u), 1., 7.)).simplify(.12)-rbox([-670, 160, -190], [-598, 200, -157], 4, 1)-rbox([-606, 160, -191], [-569, 200, -140], 4, 1)
    # 1049: deasupra tobei din spate, cu buză spre roata de rezervă
    a, b = BACK[0]-18, BACK[1]+6
    p = shape([(a, 206), (b, 206), (b, 424), (a, 424)], 8)
    ribs = [raised(shape([(a+22, z-7), (b-22, z-7), (b-22, z+7), (a+22, z+7)], 6), -2.6, 5) for z in (250, 300, 350, 396)]
    back = level(sheet(p, lambda u, v: 368.5+sum(r(u, v) for r in ribs), 1., 4.)).simplify(.08)
    lip = rbox([a+4, 290, 205], [b-4, 369, 206.2], .5, 0)
    nose = rbox([a, 318, 214], [a+1.2, 369, 416], .5, 2)
    heads = []
    for x, z in ((-276, 104), (-276, -104), (203, 102), (203, -102)):
        heads.append(bolt([x, 185.6, z], [0, -1, 0], 10, 5, 14, 3, 9))
    for x, z in ((-1036, -324), (-1036, -196), (-630, -326), (-452, -240)):
        heads.append(bolt([x, 170+13*float(ease(-801, -560, x))-8*float(ease(-800, -900, x))+14*float(ease(-945, -1060, x)), z], [0, -1, 0], 10, 5, 10, 3, 10))
    for x in (a+30, b-30):
        for z in (220, 410):
            heads.append(bolt([x, 367.6, z], [0, -1, 0], 10, 5, 9, 3, 9))
    return {1048: {ALUSHEET: [front]}, 1047: {ALUSHEET: [s]}, 1049: {ALUSHEET: [back, lip, nose]}, 1050: {STEEL: heads}}


def hang_back():
    out, hooks = [], []
    for x, z in RING:
        hoop = [A(*[(x+dx, 330+np.sin(a)*(17.2+dr), z+np.cos(a)*(17.2+dr)) for dx, dr in circle(5.8, 20)]) for a in np.linspace(0, 2*np.pi, 40, endpoint=False)]
        out.append(loft(hoop, closed=True))
        path = smooth_path([(x-24, SHELF-2, z+13), (x-24, 337, z+13), (x-24, 337, z), (x+14, 337, z)], 4, 9)
        hooks += [sweep(path, circle(4.2, 20), up=(1, .2, 0)), box((x-38, SHELF-4, z), (x-10, SHELF-.4, z+27))]
    return {1143: {RUBBER: out}, 1144: {STEEL: hooks}}


def parts():
    return {1230: cat(), 1232: flange_bolts(), 1146: silencer(), 1236: stub(), 1141: tail(), 1142: clamp(), 1147: hanger(), **shields(), **hang_back()}



SPLIT = -600.                                              # țeava din față rămâne până aici


def before(atlas):
    """Din țeava 1230 rămâne partea din fața catalizatorului vechi."""
    p = next(q for q in atlas.parts(1230) if q['material'] == 119)
    v, n, f, color, uv = atlas.data_of(p)
    atlas.parts(1230)[:] = [atlas.keep(p, v[f][:, :, 0].max(1) < SPLIT+1)]


KEEP = {1230: {119: RUSTPIPE}}
RECOLOR = {1233: {}}
