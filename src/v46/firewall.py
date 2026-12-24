"""Peretele despărțitor după planșa 62/045: panoul din mijloc (5), cele două cutii pentru picioare (8 și 11), oala de sub accelerație (14),
șaua de pe tunel (23); izolațiile mulate 68/085 (5, 8), podeaua decupată sub tunel, lonjeroanele prelungite sub podea și traversa cutiei
de viteze după 54064 (24/015:17).

În V45 cutiile erau două table plane la X = −972, deci pedalele și mocheta nu aveau loc. Adâncimea lor (până la X ≈ −1136 în stânga și
−1118 în dreapta) vine din fotografiile 190 E Evolution I și din desen; toate cotele sunt estimate. Rostul deschiderilor de pe umărul
cutiilor nu apare în surse: sunt închise cu capace.
"""
import numpy as np
import column
from dash import ease
from footwell import FOLD, RISE, TUNNEL, cut, pan, shape_of, solid, swap, tunnel
from routes import material_of, respan
from scipy.interpolate import PchipInterpolator
from shop import *

BLACK_IN, SHELL = 236, 1.6
FACE = -972.
BOSS = -1090.4                                                  # fața pe care stă servofrâna


def across(contour, z0, z1):
    """Extrudează un contur X, Y pe lățimea mașinii."""
    c = contour if isinstance(contour, CrossSection) else shape_of(contour)
    return c.extrude(z1-z0).translate([0, 0, z0])


def upright(contour, y0, y1):
    """Extrudează un contur X, Z pe verticală."""
    c = contour if isinstance(contour, CrossSection) else shape_of(contour)
    return flip3(c.extrude(y1-y0), y0)


def flip3(s, y0):
    return s.transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def facing(contour, x0, x1):
    """Extrudează un contur Z, Y în lungul mașinii."""
    c = contour if isinstance(contour, CrossSection) else shape_of(contour)
    return c.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])


LEFT_SIDE = [(-896, 489, 1), (-1016, 477, 60), (-1122, 449, 17), (-1136, 410, 24), (-918, 168, 18), (-896, 168, 1)]
RIGHT_SIDE = [(-896, 612, 1), (-972.5, 612, 1), (-984, 545, 16), (-1052, 522, 44), (-1116, 462, 46), (-1121, 395, 26), (-918, 168, 18), (-896, 168, 1)]
LEFT_PLAN = [(-896, 173, 1), (-1136.5, 173, 36), (-1136.5, 586, 44), (-1098, 586, 10), (-1098, 650, 30), (-896, 650, 1)]
RIGHT_PLAN = [(-896, 173, 1), (-985, 173, 14), (-1118, 222, 58), (-1121.5, 586, 44), (-1098, 586, 8), (-1098, 650, 30), (-896, 650, 1)]


def tub(side, plan, d=0.):
    """Volumul unei cutii, văzut din motor; `d` strânge fețele spre interior."""
    a = across(shape_of(side).offset(-d, JoinType.Round, 2, 24), 100, 700)
    b = upright(shape_of(plan).offset(-d, JoinType.Round, 2, 24), 100, 700)
    return a ^ b


def shell(side, plan, d0, d1):
    """Tablă între două distanțe de la fața dinspre motor, deschisă spre habitaclu."""
    front = box((-1300, 100, 100), (-906, 700, 700))
    body = (tub(side, plan, d0)-tub(side, plan, d1)-tub(side, plan, d1).translate([20, -6, 0])) ^ front
    # Peste planul peretelui rămâne numai marginea de jos, lipită de podea.
    return body-across([(FACE+1.7, 700, 0), (FACE+1.7, 236, 0), (-906, 176, 0), (-880, 176, 0), (-880, 700, 0)], 100, 700)


def pressed(shape2, at, n, up_, depth, r=3):
    """Amprentă: contur local extrudat după normala n."""
    m = np.c_[np.cross(up_, n), up_, n, at]
    return shape2.extrude(depth).transform(m.tolist())


def frame_on(side, x, d=0.):
    """Punctul și normala feței dinspre motor la X dat, pe partea de sus a profilului."""
    c = shape_of(side).to_polygons()[0]
    a, b = c, np.roll(c, -1, 0)
    k = (np.minimum(a[:, 0], b[:, 0]) <= x) & (np.maximum(a[:, 0], b[:, 0]) >= x) & (np.abs(a[:, 0]-b[:, 0]) > 1e-6)
    y = a[k, 1]+(b[k, 1]-a[k, 1])*(x-a[k, 0])/(b[k, 0]-a[k, 0])
    j = np.flatnonzero(k)[y.argmax()]
    t = (b[j]-a[j])/np.linalg.norm(b[j]-a[j])
    n = np.array([-t[1], t[0]])*np.sign(t[0])
    return np.array([x, y.max()]), n


def left_box():
    body = shell(LEFT_SIDE, LEFT_PLAN, 0, SHELL)
    # Deschiderea de pe umăr, cu capac presat și șase șuruburi, și nervura din spatele ei.
    p, n = frame_on(LEFT_SIDE, -1062)
    t = np.array([n[1], -n[0]])                                  # în lungul umărului, spre spate
    m = np.array([[t[0], 0, n[0], p[0]], [t[1], 0, n[1], p[1]], [0, 1, 0, 343]])
    lid = shape_of([(-46, -96, 34), (30, -100, 22), (42, -60, 20), (28, 0, 30), (42, 62, 20), (28, 100, 22), (-46, 92, 34)])
    body += lid.offset(9, JoinType.Round, 2, 24).extrude(1.6).transform(m.tolist())
    cover = lid.offset(6, JoinType.Round, 2, 24).extrude(3).transform(m.tolist())+lid.offset(-8, JoinType.Round, 2, 24).extrude(5.5).transform(m.tolist())
    bolts = []
    for a, b in ((-48, -60), (-50, 50), (33, -82), (34, 84), (30, 0)):
        q = m@[a, b, 3., 1.]
        bolts.append(bolt(q, [n[0], n[1], 0], 10, 5, 6, 2.6, 7))
    p2, n2 = frame_on(LEFT_SIDE, -1001)
    t2 = np.array([n2[1], -n2[0]])
    m2 = np.array([[t2[0], 0, n2[0], p2[0]], [t2[1], 0, n2[1], p2[1]], [0, 1, 0, 0]])
    bead = trail([(0, 286), (0, 440)], 6.5).extrude(1.8).transform(m2.tolist())
    body += bead
    # Talpa din spate, sudată de panoul din mijloc, și cea dinspre stâlp.
    body -= box((-996, 455, 246), (-880, 500, 536))              # deschis sub bosaj, pe unde coboară pedalele
    body += facing([(174, 477, 1), (646, 477, 1), (646, 503, 6), (174, 503, 6)], FACE-1.7, FACE-.1)-box((-990, 470, 246), (-940, 510, 536))
    return [body, cover], bolts


def right_box():
    body = shell(RIGHT_SIDE, RIGHT_PLAN, 0, SHELL)
    # Gulerul ridicat din jurul deschiderii, pe panta de sus.
    p, n = frame_on(RIGHT_SIDE, -1078)
    t = np.array([n[1], -n[0]])
    m = np.array([[t[0], 0, n[0], p[0]], [t[1], 0, n[1], p[1]], [0, 1, 0, 372]])
    lid = shape_of([(-48, -40, 34), (0, -74, 40), (44, -56, 26), (36, 0, 40), (44, 60, 26), (0, 78, 40), (-48, 44, 34)])
    ring = hull([*[(x, y, -14) for x, y in lid.offset(16, JoinType.Round, 2, 24).to_polygons()[0]], *[(x, y, 7) for x, y in lid.offset(3, JoinType.Round, 2, 24).to_polygons()[0]]])
    ring -= hull([*[(x, y, -16) for x, y in lid.offset(14, JoinType.Round, 2, 24).to_polygons()[0]], *[(x, y, 5.4) for x, y in lid.offset(1.4, JoinType.Round, 2, 24).to_polygons()[0]]])
    body += ring.transform(m.tolist())-tub(RIGHT_SIDE, RIGHT_PLAN, SHELL)
    cover = lid.offset(-4, JoinType.Round, 2, 24).extrude(1.6).translate([0, 0, 7]).transform(m.tolist())
    # Locașul de jos, dinspre tunel, cu gaura rotundă și dopul ei.
    mid = np.array([-1052., 318., -0.])
    k = np.array([-.744, -.668, 0.])                             # normala podelei înclinate, spre motor
    up_ = np.array([-.668, .744, 0])
    at = np.array([-1052., 318.2, 292.])
    pocket = shape_of([(-46, -52, 16), (46, -52, 16), (46, 52, 16), (-46, 52, 16)])
    w = np.c_[np.cross(up_, k), up_, k, at]
    dish = hull([*[(x, y, 1) for x, y in pocket.offset(5, JoinType.Round, 2, 16).to_polygons()[0]], *[(x, y, -13) for x, y in pocket.offset(-5, JoinType.Round, 2, 16).to_polygons()[0]]])
    body = body-dish.transform(w.tolist())+((hull([*[(x, y, 0) for x, y in pocket.offset(6.6, JoinType.Round, 2, 16).to_polygons()[0]], *[(x, y, -14.6) for x, y in pocket.offset(-3.4, JoinType.Round, 2, 16).to_polygons()[0]]])-dish)
                                             - cylinder([0, 0, -20], [0, 0, 0], 21, n=40)).transform(w.tolist())
    plug = (cylinder([0, 0, -13], [0, 0, -10], 26, n=40)+cylinder([0, 0, -17.6], [0, 0, -12], 20.6, n=40)+cylinder([0, 0, -17.6], [0, 0, -15.4], 23, n=40)).transform(w.tolist())
    body += facing([(174, 598, 1), (646, 598, 1), (646, 616, 6), (174, 616, 6)], FACE-1.7, FACE-.1)
    return [flip(body), flip(cover)], [flip(plug)]


# --- panoul din mijloc --------------------------------------------------------------------------------------
RIM = [(-722, 800, 1), (-722, 660, 40), (-656, 602, 30), (-300, 600, 40), (-222, 508, 40), (-130, 534, 30), (130, 534, 30), (190, 490, 40), (590, 486, 60), (656, 500, 40), (722, 650, 40), (722, 800, 1)]
SLOPE = np.array([column.D[0], column.D[1]])/np.hypot(*column.D[:2])
if SLOPE[0] > 0:
    SLOPE = -SLOPE                                               # spre motor, în jos


def boss_shape(d=0.):
    """Bosajul din stânga: fața servofrânei sus, fața coloanei jos."""
    c = np.array([-1058., 540.])+SLOPE*4                         # planul burdufului de pe coloană
    up_ = np.array([SLOPE[1], -SLOPE[0]])*np.sign(-SLOPE[0])
    q0 = c+up_*((BOSS-c[0])/up_[0])
    q1 = c-up_*74
    side = shape_of([(-930, 782, 1), (-985, 778, 24), (BOSS, 764, 20), (*q0, 14), (*q1, 20), (-990, 487.6, 16), (-930, 487.6, 1)])
    front = shape_of([(247, 440, 1), (247, 716, 44), (300, 786, 60), (506, 786, 50), (542, 738, 34), (542, 440, 1)])
    plan = shape_of([(-930, 236, 1), (-990, 246, 14), (BOSS, 262, 24), (BOSS, 526, 24), (-990, 544, 14), (-930, 546, 1)])
    return across(side.offset(-d, JoinType.Round, 2, 20), 200, 560) ^ facing(front.offset(-d, JoinType.Round, 2, 20), -1200, -900) ^ upright(plan.offset(-d, JoinType.Round, 2, 20), 400, 820)


def panel(atlas, gate, roof):
    old = atlas.parts(925)
    keep = [p for p in old if atlas.data_of(p)[0][:, 1].min() > 840]                      # rama de sus, din V45
    assert len(keep) == 1
    sheet = facing(RIM, FACE-SHELL, FACE)
    # Între cutii panoul coboară până la podea și se lipește de tunel.
    row = tunnel(roof, .4)[0]
    arch = [(z, y) for z, y in zip(row[:, 2], row[:, 1])]
    arch = shape_of([(z, y, 0) for z, y in arch+[(arch[-1][0], 100.), (arch[0][0], 100.)]])
    sheet += facing(shape_of([(-175, 174, 0), (175, 174, 0), (175, 545, 0), (-175, 545, 0)])-arch, FACE-SHELL, FACE)
    # Nervura lungă de sub ramă și gaura carcasei de încălzire, ca în desen.
    for z0, z1, y in ((-560, -230, 772), (-190, 190, 838)):
        if y < 800:
            sheet += hull([(FACE-SHELL-d, y+a, z) for d, a in ((0, -9), (0, 9), (3.4, -4), (3.4, 4)) for z in (z0+d*2, z1-d*2)])
    slot_ = shape_of([(-150, 640, 18), (150, 640, 18), (150, 772, 18), (-150, 772, 18)])
    sheet -= facing(slot_, -1000, -940)
    body = sheet-boss_shape(SHELL)
    skin = (boss_shape()-boss_shape(SHELL)-boss_shape(SHELL).translate([20, 0, 0])) ^ box((-1200, 400, 100), (FACE+.2, 900, 600))
    # Trecerile: coloana, tija și prezoanele servofrânei.
    t = lambda *rows: column.lathe(rows, 72)
    skin -= t((560, 56), (760, 56))
    skin -= cylinder([-1110, 668, 430], [-1060, 668, 430], 35, n=64)
    studs = [(y, z) for y in (645.8, 690.2) for z in (396, 464)]
    skin -= union([cylinder([-1110, y, z], [-1060, y, z], 4.6, n=20) for y, z in studs])
    seat = np.array([-1058., 540.])
    k = float((seat-np.array(column.SEAT[:2]))@np.array(column.D[:2]))
    s = 1 if SLOPE@np.array(column.D[:2]) > 0 else -1
    # Cablul accelerației, furtunul și conducta ambreiajului.
    skin -= union([cylinder(np.array(q)-np.array(n)*9, np.array(q)+np.array(n)*9, w, n=28) for q, n, w in gate])
    lip = t(*sorted([(k+s*1.6, 63), (k+s*4.2, 63)]))-t((k-30, 51.4), (k+30, 51.4))
    body = body+skin+lip
    grommets = []
    # Țevile caloriferului și manșonul cablajului își aduc garniturile (671, 285); aici sunt numai găurile.
    body -= union([cylinder([-990, y, z], [-950, y, z], r, n=40) for y, z, r in ((618, 208, 17), (680.6, -220, 17), (770, -360, 19))])
    body -= box((-990, 470, 246), (-940, 488.6, 536))             # sub bosaj panoul este deschis
    for y, z, r in ((664, -418, 15), (724, 200, 19)):
        body -= cylinder([-990, y, z], [-950, y, z], r-3, n=32)
        grommets.append(turned([(-3.5, r-2), (-2.5, r+3), (0, r+3), (.2, r-3), (1.9, r-3), (2, r+3), (4, r+1), (5, r-5)], (FACE, y, z), (-1, 0, 0), 32))
    grommets += [turned_ring(q, n, w-3.4-2.2, w) for q, n, w in gate[:1]+gate[2:]]
    groups = {BLACK_IN: [body], RUBBER_IN: grommets}
    put(atlas, 925, groups, keep)


RUBBER_IN = 14


def turned_ring(at_, axis, r, w):
    """Garnitură de trecere: gâtul umple gaura de rază w−1."""
    a, n = np.asarray(at_, float), np.asarray(axis, float)
    q = lambda s0, s1, r0, r1=None: cylinder(a+n*s0, a+n*s1, r0, r0 if r1 is None else r1, 28)
    return q(-3.4, -1, w+1, w+3)+q(-1.1, 1.1, w-.2)+q(1, 4, w+3, r+2.4)-q(-9, 9, r)


def pot(atlas):
    """Oala comutatorului de sub accelerație (62/045:14): cilindru scurt înfundat, în podeaua înclinată, în spatele capătului pedalei."""
    k, up_ = np.array([-.744, -.668, 0.]), np.array([-.668, .744, 0])
    at = np.array([-1048., 314.6, 212.])
    w = np.c_[np.cross(up_, k), up_, k, at].tolist()
    cup = cylinder([0, 0, -1], [0, 0, 26], 24, n=48)-cylinder([0, 0, -2], [0, 0, 24.4], 22.4, n=48)
    cup += cylinder([0, 0, .1], [0, 0, 1.7], 32, n=48)-cylinder([0, 0, -2], [0, 0, 3], 22.4, n=48)
    cup -= box((-7, -30, 8), (7, 0, 20))                         # fereastra pentru priză, din desen
    put(atlas, 931, {BLACK_IN: [cup.transform(w)]})
    return cylinder([0, 0, -30], [0, 0, 6], 22.6, n=48).transform(w)


def saddle(atlas, roof):
    """Întăritura 62/045:23: bandă peste tunel și două urechi pe flancuri, sub tablă."""
    keys = np.array(sorted(TUNNEL))
    wide = PchipInterpolator(keys, np.array([TUNNEL[k] for k in keys], float))
    a, b = tunnel(roof, -2.0), tunnel(roof, -3.8)
    k = a[:, 0, 0] < -905
    s = solid(a[k], b[k])
    side = shape_of([(-968, 700, 1), (-968, 372, 14), (-934, 356, 14), (-908, 380, 14), (-912, 492, 26), (-934, 506, 10), (-934, 700, 1)])
    put(atlas, 928, {atlas.parts(928)[0]['material']: [s ^ across(side, -300, 300)]})


# --- izolațiile mulate -----------------------------------------------------------------------------------
def liners(atlas):
    felt = atlas.parts(778)[0]['material']
    clip_ = atlas.parts(779)[0]['material']
    for i, j, side, plan, s in ((778, 779, LEFT_SIDE, LEFT_PLAN, 1), (780, 781, RIGHT_SIDE, RIGHT_PLAN, -1)):
        lo = 330 if s > 0 else 400
        body = tub(side, plan, 2.6)-tub(side, plan, 11)-tub(side, plan, 11).translate([20, -6, 0])
        body = body ^ box((-1300, 100, 100), (FACE+1, 700, 700))
        # Sub mocheta înclinată stă burete plin, până la ea.
        toe = shape_of([(-1300, 100, 0), (-900, 100, 0), (-900, 187, 0), (FOLD[s], (226 if s > 0 else 264)-26, 0), (-1130, (226 if s > 0 else 264)-26+RISE*(FOLD[s]+1130), 0), (-1300, 640, 0)])
        core = tub(side, plan, 2.6) ^ across(toe, 100, 700) ^ box((-1300, 176, 100), (-952, 700, 574 if s > 0 else 592))
        body = body+core
        # Partea de sus, pe panoul din mijloc.
        if s > 0:
            wall = facing([(206, 502, 6), (578, 502, 20), (578, 770, 20), (206, 770, 10)], FACE+.6, FACE+6.6)-boss_shape(-5)
        else:
            wall = facing([(212, 622, 6), (575, 622, 16), (575, 782, 16), (212, 782, 10)], FACE+.6, FACE+6.6)-cylinder([-990, 664, 418], [-950, 664, 418], 24, n=32)
        out = [body, wall]
        if s > 0:
            out[0] -= box((-998, 440, 246), (-900, 520, 536))
            out[1] -= cylinder([-990, 618, 208], [-940, 618, 208], 27, n=36)+cylinder([-990, 724, 200], [-940, 724, 200], 24, n=36)
        else:
            out[1] -= cylinder([-990, 680.6, 220], [-940, 680.6, 220], 27, n=36)+box((-990, 690, 200), (-940, 800, 234))
        if s > 0:
            hole = cylinder([0, 0, -40], [0, 0, 30], 34, n=40)
            k, up_ = np.array([-.744, -.668, 0.]), np.array([-.668, .744, 0])
            out[0] -= hole.transform(np.c_[np.cross(up_, k), up_, k, [-1048., 314.6, 212.]].tolist())
        put(atlas, i, {felt: out if s > 0 else [flip(q) for q in out]})
        pins = []
        for y, z in (((520, 556), (750, 225), (750, 560)) if s > 0 else ((636, 230), (636, 560), (768, 392))):
            pins.append(turned([(-1, 9), (1, 9), (2.6, 6), (3.2, 2)], (FACE+6.6, y, z), (1, 0, 0), 24))
        for x, z in ((-1030, 250), (-1030, 500)):                # sub umăr
            p, n = frame_on(side, x)
            pins.append(turned([(-1, 9), (1, 9), (2.6, 6), (3.2, 2)], (*(p-n*11), z), (-n[0], -n[1], 0), 24))
        put(atlas, j, {clip_: pins if s > 0 else [flip(q) for q in pins]})


# --- podeaua și ce stă sub ea ----------------------------------------------------------------------------
def floors(atlas):
    """Podeaua se oprește la cutii și este deschisă sub tunel, ca la caroseria reală; lângă tunel se reface după talpa lui."""
    keys = np.array(sorted(TUNNEL))
    foot = PchipInterpolator(keys, [TUNNEL[k][9]-2. for k in keys])
    metal = max(atlas.parts(956), key=lambda p: len(atlas.data_of(p)[2]))['material']

    def sheet(x0, x1, inner, outer):
        xs = np.linspace(x0, x1, max(2, round((x1-x0)/10)))
        top = np.array([[(x, pan(x)-.3, z) for z in np.linspace(inner(x), outer, 6)] for x in xs])
        return solid(top, top-[0, 1.5, 0])
    cut(atlas, 956, ([(2, 602), (2, -602)], lambda x, y, z: np.abs(z) < 602))
    front = [sheet(-926, -799, foot, 604), sheet(-814, -799, lambda x: 603., 800.)]
    swap(atlas, 956, {metal: front+[flip(q) for q in front]})
    for i, s in ((960, 1), (961, -1)):
        cut(atlas, i, ([(0, -400), (2, 230*s), (2, 186*s)], lambda x, y, z: ((x < -400) & (np.abs(z) < 230)) | (np.abs(z) < 186)))
        q = sheet(-801, -398, foot, 231)
        swap(atlas, i, {atlas.parts(i)[0]['material']: [q if s > 0 else flip(q)]})


def arches(atlas):
    """Coada plană a pasajului de roată se oprește la cutie: în fotografia 207 suportul de picior stă pe podeaua înclinată până la Z ≈ 640,
    iar în planșa 54/075 suportul ABS stă pe peretele despărțitor, în spatele turnului."""
    for i, y1 in ((65, 790), (70, 790)):
        cut(atlas, i, ([(0, -1099), (1, y1)], lambda x, y, z: (x > -1099) & (y < y1)))


def rails(atlas):
    """Lonjeroanele se prelungesc sub cutii și sub podea, ca profile în U sudate cu marginile."""
    top = PchipInterpolator([-1128, -1050, -985, -950, -915, -885, -860, -760, -620], [400, 314.5, 242, 199, 168.6, 170.4, 172, 178, 183.6])
    low = PchipInterpolator([-1128, -1085, -1030, -975, -920, -860, -760, -620], [222, 214, 186, 158, 139, 131, 134, 152])
    xs = np.arange(-1108, -619, 11.)
    rings = []
    for inner in (0., 2.):
        g = []
        for x in xs:
            t, b = float(top(x))-1.8, float(low(x))+inner
            g.append([(x, y, z) for y, z in ((t, 392.+8+inner), (b+12, 406+inner), (b+3, 410+inner), (b, 420), (b, 462), (b+3, 472-inner), (b+12, 476-inner), (t, 482-inner))])
        rings.append(np.array(g))
    s = solid(rings[0], rings[1])
    lip = [solid(np.array([[(x, float(top(x))-1.7, z) for z in q] for x in xs]), np.array([[(x, float(top(x))-3.5, z) for z in q] for x in xs])) for q in ((384., 402.), (480., 498.))]
    body = union([s, *lip, box((-1108.5, 312, 393), (-1106.5, float(top(-1108))-2, 481))])
    put(atlas, 957, {atlas.parts(957)[0]['material']: [body, flip(body)]})


def support(atlas):
    """Traversa cutiei de viteze: tablă ambutisată în formă de lentilă, cu ramă, umeri și două șuruburi; tamponul de cauciuc pe ea."""
    cx, bz = -625., 162.
    plan = CrossSection.batch_hull([disc((cx, s*bz), 22, 32) for s in (1, -1)]+[shape_of([(cx-54, -62, 20), (cx+54, -62, 20), (cx+54, 62, 20), (cx-54, 62, 20)])])

    ring = np.asarray(max(plan.to_polygons(), key=len))

    def reach_(z):
        """Semilățimea conturului la Z dat."""
        a, b = ring, np.roll(ring, -1, 0)
        k = (np.minimum(a[:, 1], b[:, 1]) <= z) & (np.maximum(a[:, 1], b[:, 1]) >= z) & (np.abs(a[:, 1]-b[:, 1]) > 1e-9)
        return np.abs(a[k, 0]+(b[k, 0]-a[k, 0])*(z-a[k, 1])/(b[k, 1]-a[k, 1])-cx).max() if k.any() else 0.

    def lift(z):
        """Înălțimea feței de sus peste ramă, pe mijloc."""
        a = np.abs(z)
        long = 45-32*ease((a-60)/74)
        ridge = 3*(ease((a-17)/3)*(1-ease((a-60)/8)))-4.5*np.maximum(1-np.abs(a-19)/4.5, 0)       # treapta de mijloc și cele două canale
        return (long+ridge)*ease((186-a)/12)
    # Grilă aliniată cu rama și cu umerii, ca muchiile să iasă curate.
    half = np.r_[0:14:4j, 14.5, 16.7, 19, 21.3, 23.5, 27:60:6j, 62:134:13j, 138:172:6j, 174:187:7j]
    grid = []
    for z in np.r_[-half[:0:-1], half]:
        w = max(reach_(z)-7, 9)
        q = np.interp(abs(z), [110, 145], [13, 4.5])             # lângă șuruburi rămâne un scaun plat
        w = max(w, 9+q)
        x = np.r_[0:w-q:5j, np.linspace(w-q, w, 9)[1:], w+4, w+12]
        y = 160+lift(z)*ease((w-x)/q)
        grid.append(np.c_[np.r_[cx-x[:0:-1], cx+x], np.r_[y[:0:-1], y], np.full(2*len(x)-1, z)])
    grid = np.array(grid)
    body = solid(grid+[0, 2.4, 0], grid) ^ upright(plan, 100, 260)
    holes = [cylinder([cx, 100, s*bz], [cx, 240, s*bz], 6, n=20) for s in (1, -1)]+[cylinder([cx, 100, s*100], [cx, 240, s*100], 11, n=28) for s in (1, -1)]
    # Fereastra din marginea lungă și semnul triunghiular, din 54064.
    holes.append(rbox((cx+37, 164, -12), (cx+52, 186, 12), 1, 0))
    body -= union(holes+[cylinder([cx, 100, s*44], [cx, 240, s*44], 5, n=18) for s in (1, -1)])
    y = 160+13+2.4
    spacer = [cylinder([cx, y, s*bz], [cx, 183, s*bz], 13, n=28)-cylinder([cx, y-1, s*bz], [cx, 190, s*bz], 5.4, n=18) for s in (1, -1)]
    bolts = [bolt([cx, 160+13, s*bz], [0, -1, 0], 17, 9, 24, 5, 11) for s in (1, -1)]
    t = 160+45+2.4
    rubber = hull([(cx+a*w, h, b*d) for a in (1, -1) for b in (1, -1) for w, h, d in ((30, t, 44), (30, t+5, 44), (20, 221, 30))])
    plate_ = box((cx-26, 220, -34), (cx+26, 223.4, 34))
    nut_ = [bolt([cx, t-2.4, s*44], [0, -1, 0], 13, 7, 6, 4, 9) for s in (1, -1)]
    put(atlas, 1118, {14: [rubber], 2: [body], 3: [plate_, *spacer, *bolts, *nut_]})


def hanger(atlas):
    """Banda care ține țeava din față de cutia de viteze, după 54063 (varianta cu două țevi), adaptată la țeava unică a dieselului."""
    import post
    cx = -586.
    path = [(224.5, -14), (223.5, -50), (214, -84), (194, -122), (170, -158), (165.6, -176), (165.6, -240)]
    c = np.array(smooth_path(np.array([(0, a, b) for a, b in path], float), 4, 20))[:, 1:]
    d = np.gradient(c, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]]/np.hypot(*d.T)[:, None]
    n *= -np.sign(n[:1, :1])
    grid = lambda q: np.array([[(cx+w, *p) for w in np.linspace(-12.5, 12.5, 5)] for p in q])
    strap = solid(grid(c), grid(c-n*3))
    # Colierul în U se mută la bandă, apoi banda primește găurile lui.
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(1234)])
    mid = (v[:, 0].min()+v[:, 0].max())/2
    post.shifted(atlas, 1234, lambda q: q+[cx-mid, 0, 0])
    bolts = [bolt([cx, y, z], [0, -1, 0], 13, 8, 14, 4, 9) for y, z in ((221.4, -20), (220.4, -48))]
    put(atlas, 1233, {17: [strap], 21: bolts})


def shield(atlas):
    """Scutul termic din fața cutiei din dreapta: tablă cu distanțe, pe panta ei."""
    mat = atlas.parts(1046)[0]['material']
    side = shape_of(RIGHT_SIDE)
    strip = side.offset(13, JoinType.Round, 2, 24)-side.offset(12, JoinType.Round, 2, 24)
    window = shape_of([(-1300, 278, 0), (-1000, 278, 0), (-1000, 470, 0), (-1300, 470, 0)])
    plan = shape_of(RIGHT_PLAN).offset(13, JoinType.Round, 2, 24)-shape_of(RIGHT_PLAN).offset(12, JoinType.Round, 2, 24)
    body = (across(strip, 196, 430) ^ across(window, 100, 700)) ^ upright(shape_of(RIGHT_PLAN).offset(13, JoinType.Round, 2, 24), 100, 700) ^ box((-1300, 100, 0), (-900, 700, 378))
    body += (upright(plan, 278, 470) ^ across(side.offset(13, JoinType.Round, 2, 24), 100, 700)) ^ box((-1300, 278, 196), (-1010, 470, 378))
    put(atlas, 1046, {mat: [flip(body)]})
    # Cele două șuruburi din față urmează scutul; restul prind scuturile de sub podea.
    v, _, f = mesh(flip(body), 34)
    heads = []
    for y, z in ((312, -350), (438, -300)):
        rows = []
        for t in v[f]:
            q = np.c_[t[:, 1:], np.ones(3)]
            if abs(np.linalg.det(q)) > 1e-6:
                w = np.array([y, z, 1.])@np.linalg.inv(q)
                if (w > -1e-6).all():
                    m = np.cross(t[1]-t[0], t[2]-t[0])
                    rows.append((w@t[:, 0], m/np.linalg.norm(m)))
        x, m = min(rows, key=lambda r: r[0])
        heads.append(screw(np.array([x, y, z])+m*.2, m*-np.sign(m[0]), 6, 2.2, 12, 2))
    steel = atlas.parts(1050)[0]['material']
    cut(atlas, 1050, ([(0, -974)], lambda x, y, z: (x < -974)))
    put(atlas, 1050, {steel: heads}, atlas.parts(1050))


def routes_(atlas):
    m = material_of(atlas, 475, 'Conductă')
    respan(atlas, 475, m, [(-1150, 478, 436), (-1106, 440, 408), (-1098, 380, 384), (-1096, 285, 366), (-1086, 250, 365), (-1040, 232, 376), (-1000, 223.5, 386.5), (-926, 208.5, 400), (-865, 174, 400), (-830, 167, 400), (-800, 165, 400), (-740, 173, 400), (-710, 174.7, 400.3), (-656, 177, 401), (-588, 180.2, 401)],
           [(-1170, 481, 436), (-1168, 440, 424), (-1163, 380, 396), (-1146, 300, 376), (-1090, 232, 372), (-1010, 172, 376), (-950, 146, 384), (-880, 142, 384), (-820, 160, 384), (-740, 170, 386), (-640, 175, 388), (-606, 179.6, 401)], 3, 24)
    # Conducta de vacuum trece pe lângă bosaj și întâlnește perechea ei din habitaclu, prin garnitura panoului.
    m = material_of(atlas, 968, 'Plastic negru')
    respan(atlas, 968, m, [(-1113, 607, 299), (-1100, 614, 299), (-1088, 621.3, 304), (-1076.7, 627, 300), (-1064, 633, 288), (-1051, 640, 275), (-1039, 645.6, 264), (-1028, 651, 254), (-1016, 655.6, 244.5), (-1003, 659, 237.5), (-992, 660, 235)],
           [(-1122, 605, 300), (-1114, 607, 268), (-1100, 612, 240), (-1062, 616, 226), (-1028, 648, 212), (-1012, 684, 203), (-1003, 702, 200)], 3.6, 20)
    # Izolația se oprește la bosaj.
    cut(atlas, 930, ([(2, 238), (2, 164), (2, 146), (1, 640), (1, 791.5)], lambda x, y, z: (y < 791.5) & ((((z > 164) | ((z > 146) & (y < 640))) & (x > -990)) | ((z > 238) & (x < -1060)))))



def update(atlas, text, roof):
    import footpedals
    gate = footpedals.gates(atlas)
    body, bolts = left_box()
    hole = pot(atlas)
    put(atlas, 926, {BLACK_IN: [body[0]-hole, body[1]], STEEL: bolts})
    body, plug = right_box()
    put(atlas, 927, {BLACK_IN: body, RUBBER_IN: plug})
    panel(atlas, gate, roof)
    saddle(atlas, roof)
    liners(atlas)
    floors(atlas)
    rails(atlas)
    arches(atlas)
    support(atlas)
    hanger(atlas)
    shield(atlas)
    routes_(atlas)
    text.update({925: 'Panoul 62/045:5 refăcut, cu bosajul adânc pentru servofrână și coloană', 926: 'Cutia adâncă pentru picioarele șoferului, 62/045:8', 927: 'Cutia adâncă pentru picioarele pasagerului, 62/045:11, cu deschiderea și locașul din desen',
                 928: 'Șaua peste tunel, 62/045:23: bandă și două urechi', 931: 'Oala din podeaua înclinată, sub capătul accelerației, 62/045:14', 778: 'Izolație mulată în cutie și pe perete, 68/085:5', 780: 'Izolație mulată în cutie și pe perete, 68/085:8',
                 779: 'Capse pe izolația nouă', 781: 'Capse pe izolația nouă', 956: 'Oprită la cutii și decupată sub tunel', 960: 'Decupată sub tunel', 961: 'Decupată sub tunel', 957: 'Lonjeroanele continuă sub cutii și sub podea',
                 1118: 'Traversa în formă de lentilă, după 54064, cu tamponul ei', 1233: 'Bandă de la cutia de viteze la țeavă, după 54063', 1234: 'Mutată la bandă', 65: 'Coada plană se oprește la cutia pentru picioare', 70: 'Coada plană se oprește la cutia pentru picioare', 1046: 'Așezat în fața cutiei din dreapta', 1050: 'Cele două șuruburi din față urmează scutul', 968: 'Capătul din spate ocolește bosajul', 930: 'Oprită la bosaj', 1081: 'Furtunul spre pompa ambreiajului intră prin peretele bosajului', 475: 'Traseu nou, pe sub podeaua șoferului'})
