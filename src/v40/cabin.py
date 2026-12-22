"""Polița spate cu ramă și zăvor, trusa medicală, grilele difuzoarelor, scrumiera spate și capacul de sub bord.

Forme urmărite după fotografiile listate în docs/V40.md. Dimensiunile sunt estimate din fotografii și
din piesele vecine ale modelului. Milimetri, axe glTF: X spre spate, Y în sus, Z spre stânga mașinii.
"""
import importlib.util
from pathlib import Path

import numpy as np
from doors import poly, smooth
from manifold3d import Manifold, OpType
from solid import box, circle, cylinder, hull, loft, merge, mesh, rounded

spec = importlib.util.spec_from_file_location('pillars_v38', Path(__file__).resolve().parent.parent/'v38/pillars.py')
pillars = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pillars)
shell = pillars.shell

PLASTIC, BLACK, STEEL, CHROME, FELT, WOOD, GREEN, WHITE, PAD = 35, 30, 20, 32, 69, 79, 40, 136, 104
UV = 31482.                         # mm pe unitate, ca la mochetă; textura se repetă la 200 mm
FIELD = 946.                        # fața poliței, păstrată din V8: pe ea stau dopurile 419


def plate(contour, y0, y1, r=0):
    """Placă orizontală cu conturul dat în X, Z."""
    s = poly(contour, r) if r is not None else contour
    return s.extrude(y1-y0).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def prism(contour, z0, z1, r=0):
    """Bară de-a lungul lui Z cu conturul dat în X, Y."""
    return poly(contour, r).extrude(z1-z0).translate([0, 0, z0])


def beads(points, r):
    """Înveliș convex cu muchii rotunjite: sfere de rază r în puncte."""
    ball = Manifold.sphere(r, 24)
    return Manifold.batch_hull([ball.translate(list(map(float, p))) for p in points])


# --- polița ---------------------------------------------------------------------------------------------
FRONT, HALF = 1262., 603.


def rear(z):
    """Marginea din spate urmează buza de jos a garniturii lunetei (nodul 742)."""
    a = np.abs(z)
    return np.interp(a, [0, 100, 200, 300, 400, 450, 500, 540, 570, 590, 603],
                     [1642.5, 1640.5, 1635.5, 1628, 1618.5, 1611.5, 1602, 1589, 1567, 1540, 1502])


def under_seal(z):
    return np.interp(np.abs(z), [0, 300, 400, 450, 500, 540, 580, 603], [967.5, 967.5, 965.5, 963.5, 961.5, 958.5, 952.5, 949])-1


def half(x):
    """Lățimea: în față trece de spătar, apoi stă lângă ornamentele montanților C."""
    return np.interp(x, [1262, 1275, 1310, 1340, 1370, 1400, 1470, 1500, 1560], [603, 603, 600, 595, 591, 589, 589, 590, 591])


def height(x, z):
    """Rulou rotunjit în față, șanț îngust în spatele lui, câmp plan și marginea ridicată spre lunetă."""
    d = x-FRONT
    roll = 9*smooth(d/11)*(1-smooth((d-23)/13))-10*(1-smooth(d/9))**2-2.2*np.exp(-((d-37)/3.2)**2)
    end = under_seal(z)-FIELD
    return FIELD+roll+end*smooth((d-(rear(z)-FRONT-46))/44)+3*smooth((np.abs(z)-half(x)+13)/12)*smooth((d-30)/30)


def shelf():
    s = np.r_[np.linspace(0, .115, 26), np.linspace(.125, .84, 12), np.linspace(.855, 1, 13)]
    t = np.sin(np.linspace(-1, 1, 81)*np.pi/2)
    P = np.empty((len(s), len(t), 3))
    for j, q in enumerate(t):
        z = q*HALF
        for _ in range(3):
            x = FRONT+s*(rear(z)-FRONT)
            w = q*half(x)
            z = w[-1]
        P[:, j] = np.c_[x, height(x, w), w]
    return shell(P, 7, (0, 1, 0))


TEXTURE = 'Textura bordurii, fără dungi în jumătatea din față'
SPEAKERS = [(1500., 412.), (1500., -412.)]
FRAME = dict(x0=1304., x1=1534., half=212., bar=12.)


def lid_frame():
    """Ramă în U deschisă spre lunetă, cu colțuri rotunjite, și zăvorul din mijloc cu semnul de prim ajutor."""
    x0, x1, w, b = (FRAME[k] for k in ('x0', 'x1', 'half', 'bar'))
    outer = poly([(x0, -w, 22), (x1, -w, 2), (x1, w, 2), (x0, w, 22)], 2)
    inner = poly([(x0+b, -w+b, 12), (x1+20, -w+b, 1), (x1+20, w-b, 1), (x0+b, w-b, 12)], 1)
    ring = outer-inner
    frame = plate(ring, FIELD-3, FIELD+1.2, None)+plate(ring.offset(-.7), FIELD+1.1, FIELD+2, None)
    # Colțurile sunt piese separate: rostul se vede în fotografia 54046.
    for s in (-1, 1):
        frame -= box((x0-1, FIELD+.9, s*(w-26)-.4), (x0+b+1, FIELD+4, s*(w-26)+.4))
    latch = beads([(x, y, z) for x in (1311, 1333) for y in (FIELD-2, FIELD+4.5) for z in (-32.5, 32.5)], 2.4)
    latch -= box((1322.5, FIELD+6.2, -7.4), (1337.3, FIELD+9, 7.4))
    mark = plate(rounded(14, 14, 1.5)+[1330, 0], FIELD+5.5, FIELD+6.7)
    cross = [(1330+a, b) for a, b in ((-5, -1.7), (-1.7, -1.7), (-1.7, -5), (1.7, -5), (1.7, -1.7), (5, -1.7), (5, 1.7), (1.7, 1.7), (1.7, 5), (-1.7, 5), (-1.7, 1.7), (-5, 1.7))]
    hook = box((1306, 926, -14), (1311, FIELD-1, 14))+box((1306, 926, -14), (1318, 929, 14))
    # Lamelele negre de sub marginea din spate și clemele de sub ruloul din față.
    tabs = [box((rear(z)-34, 939, z-14), (rear(z)-3, 942, z+14)) for z in (-300, 300)]
    clips = [cylinder((1286, 928, z), (1286, 943, z), 6)+cylinder((1286, 925, z), (1286, 928, z), 9, n=24) for z in (-470, -160, 160, 470)]
    return {BLACK: [frame, latch+hook, *tabs, *clips], GREEN: [mark], WHITE: [plate(cross, FIELD+6.4, FIELD+7.1)]}


def first_aid():
    """Tava neagră de sub capac și cutia trusei din ea."""
    def tub(grow, y0, y1, d=0):
        a = [(1318-grow, -184-grow, 22), (1520+grow, -184-grow, 5), (1520+grow, 184+grow, 5), (1318-grow, 184+grow, 22)]
        top = poly([(x, z, r) for x, z, r in a], 5)
        return plate(top.offset(-5), y0, y1, None)+plate(top, y1-9, y1, None) if not d else plate(top.offset(-5), y0, y1, None)
    tray = tub(0, 911, 936)-tub(-2, 913, 940, 1)
    rim = plate([(1307, -196, 26), (1530, -196, 6), (1530, 196, 6), (1307, 196, 26)], 934.4, 936.4, 5)-tub(-2, 930, 940, 1)
    tray = tray+rim
    tray -= box((1300, 931, -20), (1320.5, 938, 20))                       # locul cârligului
    for z in (-150, 150):
        tray -= box((1512, 930, z-9), (1532, 938, z+9))
    kit = beads([(x, y, z) for x in (1334, 1498) for y in (916.5, 932) for z in (-151, 151)], 3)
    kit -= box((1329, 925.6, -160), (1503, 926.4, -152.5))+box((1329, 925.6, 152.5), (1503, 926.4, 160))+box((1329, 925.6, -160), (1332.2, 926.4, 160))
    latches = [box((1329.4, 921, z-11), (1332, 931, z+11)) for z in (-90, 90)]
    arm, w = 26, 8
    cross = [(1416+a, b) for a, b in ((-arm, -w), (-w, -w), (-w, -arm), (w, -arm), (w, -w), (arm, -w), (arm, w), (w, w), (w, arm), (-w, arm), (-w, w), (-arm, w))]
    return {BLACK: [tray, kit+latches[0]+latches[1]], WHITE: [plate(cross, 934.6, 935.4)]}


def speakers():
    out = {PLASTIC: [], BLACK: [], STEEL: []}
    for x, z in SPEAKERS:
        w, d = 186., 150.                                                   # pe Z și pe X
        rim = lambda q, r: rounded(d-2*q, w-2*q, r)+[x, z]
        body = loft([np.c_[c[:, 0], np.full(len(c), y), c[:, 1]] for c, y in
                     ((rim(0, 15), FIELD-1.5), (rim(0, 15), FIELD+4.2), (rim(1.2, 14), FIELD+5.6), (rim(9, 10), FIELD+9.6))])
        # Fața ușor bombată, cu nervuri fine de-a lungul mașinii.
        dome = Manifold.sphere(1, 96).scale([95, 5, 116]).translate([x, FIELD+9.3, z])
        body += dome ^ plate(rim(9, 10), FIELD+9, FIELD+16)
        k = np.arange(-27, 28)*3.
        cuts = Manifold.batch_boolean([box((x-64, FIELD+8.2, z+q-.75), (x+64, FIELD+20, z+q+.75)) for q in k], OpType.Add)
        holes = [(x+a*52, z+b*66) for a in (-1, 1) for b in (-1, 1)]
        for a, b in holes:
            cuts -= cylinder((a, FIELD, b), (a, FIELD+20, b), 9.5, n=32)
        body -= cuts
        for a, b in holes:
            body -= cylinder((a, FIELD+6, b), (a, FIELD+20, b), 7, n=32)
            screw = cylinder((a, FIELD-14, b), (a, FIELD+5.5, b), 2, n=16)+cylinder((a, FIELD+5, b), (a, FIELD+8.2, b), 3, 5.6, 24)
            screw -= box((a-3.4, FIELD+7, b-.6), (a+3.4, FIELD+9, b+.6))+box((a-.6, FIELD+7, b-3.4), (a+.6, FIELD+9, b+3.4))
            out[STEEL].append(screw)
        out[PLASTIC].append(body)
        # Difuzorul rotund pe flanșă pătrată, prins de dedesubt (82/300:47).
        ring = lambda r, y: np.c_[x+circle(r, 48)[:, 0], np.full(48, y), z+circle(r, 48)[:, 1]]
        flange = plate(rounded(132, 132, 12)+[x, z], 934.5, 937.5)-cylinder((x, 930, z), (x, 940, z), 55)
        basket = loft([ring(60, 935), ring(57, 920), ring(36, 896), ring(36, 890)])-loft([ring(57, 940), ring(54.5, 921), ring(34, 897), ring(34, 894)])
        out[STEEL] += [flange+basket, cylinder((x, 879, z), (x, 890.5, z), 34)]
        cone = loft([ring(55, 931), ring(20, 906), ring(17, 906), ring(52, 933)])
        cap = Manifold.sphere(1, 32).scale([20, 9, 20]).translate([x, 905.5, z]) ^ box((x-30, 904.5, z-30), (x+30, 920, z+30))
        out[BLACK] += [cone+cap]
    return out


# --- scrumiera ------------------------------------------------------------------------------------------
def tunnel(z):
    """Fața mochetei de pe tunel în spatele consolei (nodul 771)."""
    return np.interp(np.abs(z), [0, 20, 40, 60, 74, 88, 100], [469, 468.8, 465.5, 461, 456.5, 449.5, 441])


def ashtray():
    r = 4.5
    def halfwidth(x, y):                                    # fața privită din spate este un trapez
        return 80-13.5*(np.clip(y, 460, 520)-460)/60
    def block(points, r=r):
        return beads([(x, y, s*(halfwidth(x, y)-r)) for x, y in points for s in (-1, 1)], r)
    side = [(21.5, 460), (21.5, 516), (47, 516), (69, 508.5), (93, 481), (89, 460)]
    whole = block(side)
    seam = [(44.6, 540), (44.6, 511), (49, 499), (70, 479), (77, 475.5), (120, 475.5), (120, 540)]
    lid = whole ^ prism([(x+.55, y+.55) for x, y in seam], -100, 100, 3)
    # Locașul lung pentru degete, aproape de muchia de sus a capacului.
    slope = np.array([22, -7.5])/np.hypot(22, 7.5)
    c = np.array([57.5, 517.2])
    scoop = Manifold.sphere(1, 32).scale([5.6, 7.5, 6])
    scoop = Manifold.batch_hull([scoop.translate([0, 0, z]) for z in (-46, 46)]).rotate([0, 0, float(np.degrees(np.arctan2(slope[1], slope[0])))])
    lid -= scoop.translate([float(c[0]), float(c[1]), 0])
    base = whole-prism(seam, -100, 100, 3)
    # Fusta de peste tunel, cu arcadă și două picioare.
    z = np.linspace(-90, 90, 46)
    skirt = Manifold.batch_boolean([beads([(x, y, s*(halfwidth(x, y)-3)) for x, y in ((70, 474), (95.5, 477), (111, 457), (111, 446), (70, 446)) for s in (-1, 1)], 3)], OpType.Add)
    arch = poly([(-90, 420), *[(q, tunnel(q)+2+2*np.sqrt(max(1-(q/88)**2, 0))) for q in z], (90, 420)], 0)
    skirt -= arch.extrude(200).transform([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]])
    skirt -= prism(seam, -100, 100, 3)
    base += skirt
    # Interiorul gol; carcasa sertarului și plăcuța cromată de stins rămân vizibile de dedesubt.
    base -= block([(24.5, 450), (24.5, 513.5), (40.5, 513.5), (45.5, 494), (67, 475.5), (90, 470.5), (90, 450)], 1.5)
    keep = arch.extrude(200).transform([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]])
    base -= keep
    base -= box((0, 440, -90), (68, 456.5, 90))
    drawer = hull([(x, y, z) for z in (-54, 54) for x, y in ((27, 478), (27, 508), (42, 508), (48, 493), (62, 477), (62, 474), (30, 474))])
    drawer -= box((0, 482, -15), (31, 502, 15))
    plate_ = box((30.4, 482.5, -14.5), (31.2, 501.5, 14.5))
    return {PLASTIC: [base, lid, drawer], CHROME: [plate_]}


# --- capacul de sub bord, partea șoferului ---------------------------------------------------------------
INNER, OUTER = 156., 700.
CONTOUR = [(-693, INNER+4, 4), (-693, OUTER-6, 4), (-712, OUTER, 4), (-762, OUTER-6, 14), (-846, 612, 16), (-908, 566, 10), (-924, 560, 6),
           (-924, 528, 6), (-852, 526, 16), (-846, 338, 16), (-928, 334, 6), (-934, 300, 6), (-934, 268, 8), (-868, 262, 14), (-862, INNER+2, 6),
           (-770, INNER, 8), (-752, INNER+16, 10), (-732, INNER+16, 8), (-722, INNER, 4)]
SLOT = [(-924, 528, 6), (-852, 526, 16), (-846, 338, 16), (-928, 334, 6), (-980, 334, 1), (-980, 528, 1)]


def under_dash(x, z):
    """De la buza bordului coboară în două trepte spre peretele despărțitor; bombeu spre tunel."""
    d = -690.-x
    y = 632-21*smooth((d-34)/22)-15*smooth((d-92)/20)-.17*np.clip(d-20, 0, None)
    bulge = np.exp(-(((z-298)/46)**4))*smooth((d-60)/50)*9
    wing = 9*(1-smooth((z-INNER)/34))*smooth((d-45)/30)*(1-smooth((d-95)/30))
    return y-bulge+wing


def lower_cover():
    x, z = np.linspace(-690, -938, 63), np.linspace(INNER-4, OUTER+4, 70)
    X, Z = np.meshgrid(x, z, indexing='ij')
    P = np.stack([X, under_dash(X, Z), Z], 2)
    cut = poly(CONTOUR, 4)
    cover = shell(P, 3, (0, -1, 0)) ^ plate(cut, 400, 700, None)
    low = P.copy()
    low[..., 1] -= 1.4
    slot = poly(SLOT, 6)
    felt = shell(low, 6, (0, -1, 0)) ^ plate(slot-slot.offset(-5), 400, 700, None) ^ plate([(-926, 300), (-830, 300), (-830, 560), (-926, 560)], 400, 700)
    screws, pad = [], []
    for q in (212, 440, 640):                                # trei șuruburi pe marginea dreaptă
        y = float(under_dash(np.array(-704.), np.array(float(q))))
        cover -= cylinder((-704, y-3, q), (-704, y+1.2, q), 6.4, n=32)+cylinder((-704, y, q), (-704, y+6, q), 2.6, n=16)
        s = cylinder((-704, y-.6, q), (-704, y+1.6, q), 3.8, 5.4, 24)+cylinder((-704, y+1, q), (-704, y+3.5, q), 2, n=16)
        screws.append(s-box((-707.2, y-1, q-.6), (-700.8, y+.5, q+.6))-box((-704.6, y-1, q-3.2), (-703.4, y+.5, q+3.2)))
    # Urechea de prindere de pe piciorul dinspre tunel.
    y = float(under_dash(np.array(-934.), np.array(284.)))
    ear = plate([(-950, 276, 2), (-928, 276, 1), (-928, 292, 1), (-950, 292, 2)], y-.2, y+2.4)-cylinder((-943, y-5, 284), (-943, y+5, 284), 2.8, n=20)
    # Pâsla de pe spatele panoului.
    high = P.copy()
    high[..., 1] += 2.8
    inner = poly([(-740, INNER+26), (-740, OUTER-24), (-764, OUTER-26), (-838, 596), (-838, 532), (-836, 330), (-852, 322), (-852, INNER+14)], 6)
    pad.append(shell(high, 4, (0, -1, 0)) ^ plate(inner, 400, 700, None))
    return {PLASTIC: [cover+ear], PAD: [felt, *pad], STEEL: screws}





def update(atlas):
    body = shelf()
    for x, z in SPEAKERS:
        body -= cylinder((x, 900, z), (x, 990, z), 62, n=64)
    # Miezul din fibră de lemn rămâne la vedere pe muchia din față, ca în fotografie.
    core = box((1263.5, 931.5, -590), (1300, 934.5, 590))-Manifold.batch_boolean([box((1260, 930, z-22), (1268, 936, z+22)) for z in (-440, -210, 210, 440)], OpType.Add)
    body -= box((1262, 931.4, -591), (1300, 934.6, 591))
    made = {
        963: {FELT: [body], WOOD: [core]},
        964: lid_frame(),
        965: first_aid(),
        981: speakers(),
        485: ashtray(),
        210: lower_cover(),
    }
    for i, groups in made.items():
        new = []
        for m, items in groups.items():
            v, n, f = merge(*[mesh(s.simplify(.02) if m == FELT else s, 40) for s in items])
            new.append(atlas.primitive(m, v, n, f, uv=np.c_[v[:, 0]+v[:, 1]*.6, v[:, 2]+v[:, 1]*.35+2000]/UV if m == FELT else None))
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = new
    # În V39 textura bordurii din față ieșea din intervalul [0, 1] și se întindea în dungi. Mutăm originea ei.
    for i in (303, 311):
        parts = atlas.parts(i)
        for k, p in enumerate(parts):
            if p['material'] == FELT:
                v, n, f, _, _ = atlas.data_of(p)
                w = v*[1, 1, np.sign(v[:, 2].mean())]
                parts[k] = atlas.primitive(FELT, v, n, f, uv=np.c_[w[:, 0]+w[:, 2]*.3+4000, w[:, 1]+w[:, 2]*.7]/UV)
    return {
        303: TEXTURE, 311: TEXTURE,
        963: 'Poliță îmbrăcată în mochetă, cu rulou în față și marginea din spate curbată după lunetă',
        964: 'Ramă neagră în U, zăvor cu semn de prim ajutor, cleme și lamele',
        965: 'Tavă neagră sub capacul poliței și trusa din ea',
        981: 'Grile dreptunghiulare cu nervuri fine și patru șuruburi, difuzoare rotunde pe flanșă pătrată',
        485: 'Capac trapezoidal cu locaș pentru degete și fustă arcuită peste tunel',
        210: 'Capac în trepte cu decupaj pentru pedale, margine de pâslă și trei șuruburi',
    }
